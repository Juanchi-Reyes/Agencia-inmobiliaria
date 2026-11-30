from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from django.core.exceptions import (
    ValidationError,
    PermissionDenied,
)

from django.db import transaction
from django.db.models import Q

from apps.inmuebles.models import Cliente

from .roles import obtener_rol

from .validaciones import (
    normalizar_telefono,
    construir_nombre_completo,
)

Usuario = get_user_model()


# ============================================================
# VALIDACIONES AUXILIARES
# ============================================================

def administradores_activos():

    return (
        Usuario.objects.filter(is_active=True)
        .filter(
            Q(is_superuser=True)
            | Q(groups__name="Administrador")
        )
        .distinct()
    )


def es_administrador(usuario):

    return (
        usuario.is_superuser
        or any(
            grupo.name == "Administrador"
            for grupo in usuario.groups.all()
        )
    )


def es_ultimo_administrador(usuario):

    if not usuario.is_active:
        return False

    return (
        es_administrador(usuario)
        and administradores_activos().count() <= 1
    )


def bloquear_gestion_administradores():
    """
    Serializa las operaciones que pueden modificar
    el conjunto de administradores activos.

    Debe ejecutarse dentro de una transacción.
    """

    try:

        return (
            Group.objects
            .select_for_update()
            .get(name="Administrador")
        )

    except Group.DoesNotExist:

        raise ValidationError(
            "El grupo Administrador no está configurado."
        )


def validar_administrador_operacion(
    administrador_id
):

    administrador = Usuario.objects.filter(
        pk=administrador_id,
        is_active=True
    ).first()

    if (
        administrador is None
        or not es_administrador(administrador)
    ):

        raise PermissionDenied(
            "No tienes autorización para administrar cuentas."
        )


def obtener_usuario_bloqueado(usuario_id):

    return (
        Usuario.objects
        .select_for_update()
        .get(pk=usuario_id)
    )


def motivo_bloqueo_desactivacion(
    usuario,
    administrador_id,
    total_administradores=None
):
    """
    Retorna el motivo por el cual una cuenta
    no puede desactivarse.

    Una cadena vacía indica que la operación
    está permitida.
    """

    if not usuario.is_active:

        return "La cuenta ya está desactivada."

    if usuario.pk == administrador_id:

        return "No puedes desactivar tu propia cuenta."

    if usuario.is_superuser:

        return "No se puede desactivar un superusuario."

    if usuario.is_staff:

        return "Esta cuenta tiene acceso administrativo protegido."

    if total_administradores is None:

        total_administradores = (
            administradores_activos().count()
        )

    if (
        es_administrador(usuario)
        and total_administradores <= 1
    ):

        return "No puedes desactivar el último administrador activo."

    return ""


def motivo_bloqueo_reactivacion(usuario):

    if usuario.is_active:

        return "La cuenta ya se encuentra activa."

    if usuario.is_superuser or usuario.is_staff:

        return "Esta cuenta administrativa está protegida."

    if Cliente.objects.desactivados().filter(
        usuario_id=usuario.pk
    ).exists():

        return (
            "Primero debes reactivar el perfil de cliente."
        )

    return ""


# ============================================================
# DESACTIVAR USUARIO
# ============================================================

@transaction.atomic
def desactivar_cuenta_usuario(
    usuario_id,
    administrador_id
):

    bloquear_gestion_administradores()

    validar_administrador_operacion(
        administrador_id
    )

    usuario = obtener_usuario_bloqueado(
        usuario_id
    )

    motivo = motivo_bloqueo_desactivacion(
        usuario,
        administrador_id
    )

    if motivo:

        raise ValidationError(motivo)

    usuario.is_active = False

    usuario.save(
        update_fields=["is_active"]
    )

    return usuario


# ============================================================
# REACTIVAR USUARIO
# ============================================================

@transaction.atomic
def reactivar_cuenta_usuario(
    usuario_id,
    administrador_id=None
):

    bloquear_gestion_administradores()

    if administrador_id is not None:

        validar_administrador_operacion(
            administrador_id
        )

    usuario = obtener_usuario_bloqueado(
        usuario_id
    )

    motivo = motivo_bloqueo_reactivacion(
        usuario
    )

    if motivo:

        raise ValidationError(motivo)

    usuario.is_active = True

    usuario.save(
        update_fields=["is_active"]
    )

    return usuario


# ============================================================
# ACTUALIZAR USUARIO Y PERFIL COMERCIAL
# ============================================================

@transaction.atomic
def actualizar_usuario_con_perfil(
    usuario_id,
    formulario,
    administrador_id
):

    bloquear_gestion_administradores()

    validar_administrador_operacion(
        administrador_id
    )

    usuario = obtener_usuario_bloqueado(
        usuario_id
    )

    rol_anterior = obtener_rol(usuario)

    if usuario.is_superuser or usuario.is_staff:

        raise ValidationError(
            "Esta cuenta administrativa está protegida."
        )

    if not usuario.is_active:

        raise ValidationError(
            "Primero debes reactivar esta cuenta."
        )

    nuevo_rol = formulario.cleaned_data["rol"]

    if nuevo_rol not in (
        "Administrador",
        "Vendedor",
        "Cliente"
    ):

        raise ValidationError(
            "El rol seleccionado no es válido."
        )

    if (
        usuario.pk == administrador_id
        and nuevo_rol != "Administrador"
    ):

        raise ValidationError(
            "No puedes retirar tu propio rol de Administrador."
        )

    cliente = (
        Cliente.objects
        .select_for_update()
        .filter(usuario_id=usuario.pk)
        .first()
    )

    if cliente is not None:

        if not cliente.activo:

            raise ValidationError(
                "El perfil de cliente está desactivado."
            )

        if nuevo_rol != "Cliente":

            raise ValidationError(
                "Primero debes desvincular la cuenta "
                "de su perfil comercial antes de "
                "cambiar su rol."
            )

    if (
        nuevo_rol != "Administrador"
        and es_ultimo_administrador(usuario)
    ):

        raise ValidationError(
            "No puedes retirar el rol del último "
            "administrador activo."
        )

    nombre_completo = (
        f"{formulario.cleaned_data['first_name']} "
        f"{formulario.cleaned_data['last_name']}"
    ).strip()

    if nuevo_rol == "Cliente":

        if not nombre_completo:

            raise ValidationError(
                "El cliente debe tener un nombre."
            )

        if len(nombre_completo) > 150:

            raise ValidationError(
                "El nombre completo del cliente "
                "no puede superar los 150 caracteres."
            )

    try:

        grupo = Group.objects.get(
            name=nuevo_rol
        )

    except Group.DoesNotExist:

        raise ValidationError(
            "El grupo correspondiente al rol no existe."
        )

    telefono = normalizar_telefono(
        formulario.cleaned_data["telefono"],
        obligatorio=(nuevo_rol == "Cliente")
    )

    # Crear un perfil cuando una cuenta de otro rol
    # se convierte expresamente en Cliente.

    crear_perfil = (
        nuevo_rol == "Cliente"
        and cliente is None
        and rol_anterior != "Cliente"
    )

    tiene_perfil = (
        cliente is not None
        or crear_perfil
    )

    usuario.first_name = formulario.cleaned_data[
        "first_name"
    ]

    usuario.last_name = formulario.cleaned_data[
        "last_name"
    ]

    usuario.email = formulario.cleaned_data[
        "email"
    ]

    usuario.telefono = (
        ""
        if tiene_perfil
        else telefono
    )

    usuario.save(update_fields=[
        "first_name",
        "last_name",
        "email",
        "telefono",
    ])

    usuario.groups.set([grupo])

    if nuevo_rol == "Cliente":

        if crear_perfil:

            Cliente.objects.create(
                usuario=usuario,
                nombre=nombre_completo,
                telefono=telefono,
                activo=True
            )

        elif cliente is not None:

            cliente.nombre = nombre_completo
            cliente.telefono = telefono

            cliente.save(update_fields=[
                "nombre",
                "telefono",
            ])

    return usuario

# ============================================================
# PERFIL PERSONAL
# ============================================================

def obtener_perfil_comercial(usuario):

    return Cliente.objects.filter(
        usuario_id=usuario.pk
    ).first()


def obtener_telefono_usuario(usuario, cliente):

    if cliente is not None:

        return cliente.telefono or ""

    return usuario.telefono or ""
    

@transaction.atomic
def actualizar_mi_perfil(usuario_id, datos):

    usuario = obtener_usuario_bloqueado(
        usuario_id
    )

    if not usuario.is_active:

        raise PermissionDenied(
            "La cuenta está desactivada."
        )

    rol = obtener_rol(usuario)

    if rol not in (
        "Administrador",
        "Vendedor",
        "Cliente",
    ):

        raise PermissionDenied(
            "La cuenta no tiene un rol reconocido."
        )

    cliente = (
        Cliente.objects.select_for_update()
        .filter(usuario_id=usuario.pk)
        .first()
    )

    if cliente is not None:

        if not cliente.activo:

            raise ValidationError(
                "Tu perfil comercial está desactivado."
            )

        if rol != "Cliente":

            raise ValidationError(
                "La vinculación comercial de tu "
                "cuenta requiere una revisión."
            )

    nombre_completo = construir_nombre_completo(
        datos["first_name"],
        datos["last_name"]
    )

    telefono = normalizar_telefono(
        datos["telefono"],
        obligatorio=(rol == "Cliente")
    )

    email = datos["email"].strip().lower()

    if Usuario.objects.filter(
        email__iexact=email
    ).exclude(
        pk=usuario.pk
    ).exists():

        raise ValidationError(
            "El correo pertenece a otra cuenta."
        )

    usuario.first_name = datos[
        "first_name"
    ].strip()

    usuario.last_name = datos[
        "last_name"
    ].strip()

    usuario.email = email

    usuario.telefono = (
        ""
        if cliente is not None
        else telefono
    )

    usuario.save(update_fields=[
        "first_name",
        "last_name",
        "email",
        "telefono",
    ])

    if cliente is not None:

        cliente.nombre = nombre_completo

        cliente.telefono = telefono

        cliente.save(update_fields=[
            "nombre",
            "telefono",
        ])

    return usuario

