from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Cliente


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

    cliente = obtener_cliente_bloqueado(
        cliente_id
    )

    if not cliente.activo:

        raise ValidationError(
            "No se puede modificar un cliente "
            "desactivado."
        )

    cliente.nombre = formulario.cleaned_data[
        "nombre"
    ]

    cliente.telefono = formulario.cleaned_data[
        "telefono"
    ]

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

    if usuario is not None:

        # Bloquear primero el usuario.
        try:

            usuario = (
                Usuario.objects
                .select_for_update()
                .get(pk=usuario.pk)
            )

        except Usuario.DoesNotExist:

            raise ValidationError(
                "La cuenta seleccionada ya no existe."
            )

        validar_cuenta_cliente(usuario)

        if not usuario.is_active:

            raise ValidationError(
                "No puedes vincular una cuenta "
                "de usuario desactivada."
            )

    cliente = obtener_cliente_bloqueado(
        cliente_id
    )

    if not cliente.activo:

        raise ValidationError(
            "No puedes vincular cuentas a un "
            "cliente desactivado."
        )

    if usuario is not None:

        ocupado = (
            Cliente.objects
            .filter(usuario=usuario)
            .exclude(pk=cliente.pk)
            .exists()
        )

        if ocupado:

            raise ValidationError(
                "Esta cuenta ya está vinculada "
                "a otro cliente, activo o desactivado."
            )

    cliente.usuario = usuario

    cliente.save(
        update_fields=["usuario"]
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
