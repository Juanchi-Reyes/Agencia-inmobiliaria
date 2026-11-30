from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Cliente

from apps.cuentas.validaciones import (
    normalizar_telefono,
    construir_nombre_completo,
)

Usuario = get_user_model()


# ============================================================
# VALIDACIONES AUXILIARES
# ============================================================

def validar_cuenta_cliente(usuario):
    """
    Comprueba que la cuenta corresponda
    exclusivamente al rol Cliente.
    """

    if (
        usuario.is_superuser
        or usuario.is_staff
        or not usuario.groups.filter(
            name="Cliente"
        ).exists()
        or usuario.groups.exclude(
            name="Cliente"
        ).exists()
    ):
        raise ValidationError(
            "La cuenta vinculada debe pertenecer "
            "exclusivamente al rol Cliente."
        )


def obtener_cliente_bloqueado(cliente_id):
    """
    Recupera y bloquea un cliente.

    Debe utilizarse dentro de una transacción.
    """

    return (
        Cliente.objects
        .select_for_update()
        .get(pk=cliente_id)
    )


# ============================================================
# CREAR CLIENTE
# ============================================================

@transaction.atomic
def crear_cliente(formulario):

    cliente = formulario.save(commit=False)

    cliente.activo = True

    cliente.save()

    return cliente


# ============================================================
# ACTUALIZAR CLIENTE
# ============================================================

@transaction.atomic
def actualizar_cliente(cliente_id, formulario):

    usuario_id = (
        Cliente.objects.values_list(
            "usuario_id",
            flat=True
        ).get(pk=cliente_id)
    )

    usuario = None

    if usuario_id is not None:

        usuario = (
            Usuario.objects.select_for_update()
            .get(pk=usuario_id)
        )

    cliente = obtener_cliente_bloqueado(
        cliente_id
    )

    if cliente.usuario_id != usuario_id:

        raise ValidationError(
            "La vinculación del cliente cambió. "
            "Vuelve a cargar el formulario."
        )

    if not cliente.activo:

        raise ValidationError(
            "No se puede modificar un cliente "
            "desactivado."
        )

    if usuario is not None:

        validar_cuenta_cliente(usuario)

        cliente.nombre = construir_nombre_completo(
            usuario.first_name,
            usuario.last_name
        )

    else:

        cliente.nombre = (
            formulario.cleaned_data["nombre"]
        )

    cliente.telefono = normalizar_telefono(
        formulario.cleaned_data["telefono"],
        obligatorio=(usuario is not None)
    )

    cliente.save(update_fields=[
        "nombre",
        "telefono",
    ])

    return cliente


# ============================================================
# VINCULAR CUENTA DE USUARIO
# ============================================================

@transaction.atomic
def vincular_usuario(cliente_id, usuario):

    nuevo_usuario_id = (
        usuario.pk
        if usuario is not None
        else None
    )

    usuario_anterior_id = (
        Cliente.objects
        .values_list("usuario_id", flat=True)
        .get(pk=cliente_id)
    )

    usuarios_ids = {
        identificador
        for identificador in (
            nuevo_usuario_id,
            usuario_anterior_id
        )
        if identificador is not None
    }

    # Bloquear las cuentas en un orden consistente.

    usuarios = {
        cuenta.pk: cuenta

        for cuenta in (
            Usuario.objects
            .select_for_update()
            .filter(pk__in=usuarios_ids)
            .order_by("pk")
        )
    }

    cliente = obtener_cliente_bloqueado(
        cliente_id
    )

    if not cliente.activo:

        raise ValidationError(
            "No puedes vincular cuentas a un "
            "cliente desactivado."
        )

    if cliente.usuario_id != usuario_anterior_id:

        raise ValidationError(
            "La vinculación cambió durante la operación. "
            "Intenta nuevamente."
        )

    # Si no cambió la cuenta, conservar la vinculación.

    if nuevo_usuario_id == usuario_anterior_id:

        return cliente

    # Desvinculación voluntaria.

    if nuevo_usuario_id is None:

        if usuario_anterior_id is not None:

            anterior = usuarios[usuario_anterior_id]

            anterior.telefono = cliente.telefono or ""

            anterior.save(
                update_fields=["telefono"]
            )

        cliente.usuario = None

        cliente.save(
            update_fields=["usuario"]
        )

        return cliente

    nuevo_usuario = usuarios.get(
        nuevo_usuario_id
    )

    if nuevo_usuario is None:

        raise ValidationError(
            "La cuenta seleccionada no existe."
        )

    validar_cuenta_cliente(
        nuevo_usuario
    )

    if not nuevo_usuario.is_active:

        raise ValidationError(
            "No puedes vincular una cuenta desactivada."
        )

    ocupado = (
        Cliente.objects
        .filter(usuario_id=nuevo_usuario.pk)
        .exclude(pk=cliente.pk)
        .exists()
    )

    if ocupado:

        raise ValidationError(
            "Esta cuenta ya está vinculada "
            "a otro cliente."
        )

    nombre = construir_nombre_completo(
        nuevo_usuario.first_name,
        nuevo_usuario.last_name
    )

    telefono = normalizar_telefono(
        cliente.telefono or nuevo_usuario.telefono,
        obligatorio=True
    )

    if usuario_anterior_id is not None:

        anterior = usuarios[usuario_anterior_id]

        anterior.telefono = cliente.telefono or ""

        anterior.save(
            update_fields=["telefono"]
        )

    cliente.usuario = nuevo_usuario

    cliente.nombre = nombre

    cliente.telefono = telefono

    cliente.save(update_fields=[
        "usuario",
        "nombre",
        "telefono",
    ])

    nuevo_usuario.telefono = ""

    nuevo_usuario.save(
        update_fields=["telefono"]
    )

    return cliente



# ============================================================
# DESACTIVAR CLIENTE
# ============================================================

@transaction.atomic
def desactivar_cliente(cliente_id):
    """
    Desactiva el cliente y, si existe,
    su cuenta de acceso.

    Conserva todas las visitas y relaciones.
    """

    usuario_id = (
        Cliente.objects
        .values_list("usuario_id", flat=True)
        .get(pk=cliente_id)
    )

    usuario = None

    # Bloquear primero la cuenta vinculada.
    if usuario_id is not None:

        usuario = (
            Usuario.objects
            .select_for_update()
            .get(pk=usuario_id)
        )

        validar_cuenta_cliente(usuario)

    cliente = obtener_cliente_bloqueado(
        cliente_id
    )

    if cliente.usuario_id != usuario_id:

        raise ValidationError(
            "La cuenta vinculada cambió durante "
            "la operación. Intenta nuevamente."
        )

    if not cliente.activo:

        raise ValidationError(
            "El cliente ya se encuentra desactivado."
        )

    nombre = cliente.nombre

    # Desactivar el perfil comercial.
    cliente.desactivar()

    # Desactivar también su acceso al sistema.
    if usuario is not None and usuario.is_active:

        usuario.is_active = False

        usuario.save(
            update_fields=["is_active"]
        )

    return nombre


# ============================================================
# REACTIVAR CLIENTE
# ============================================================

@transaction.atomic
def reactivar_cliente(cliente_id):
    """
    Recupera el perfil comercial.

    La cuenta de usuario deberá reactivarse
    por separado, si corresponde.
    """

    cliente = obtener_cliente_bloqueado(
        cliente_id
    )

    if cliente.activo:

        raise ValidationError(
            "El cliente ya se encuentra activo."
        )

    cliente.reactivar()

    return cliente
