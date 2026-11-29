
from django.contrib.auth import get_user_model
from django.db import models

from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.inmuebles.models import Cliente

Usuario = get_user_model()


def es_ultimo_administrador(usuario):
    """
    Comprueba si es el último administrador
    activo de la aplicación.

    Se consideran administradores:
    - Superusuarios activos.
    - Usuarios activos del grupo Administrador.
    """

    if not usuario.is_active:
        return False

    administradores = (
        Usuario.objects.filter(is_active=True)
        .filter(
            models.Q(is_superuser=True)
            | models.Q(groups__name="Administrador")
        )
        .distinct()
    )

    es_administrador = (
        usuario.is_superuser
        or usuario.groups.filter(
            name="Administrador"
        ).exists()
    )

    return (
        es_administrador
        and administradores.count() <= 1
    )

@transaction.atomic
def actualizar_usuario_con_perfil(
    usuario_id,
    formulario
):
    """
    Actualiza una cuenta y protege su relación
    con el perfil comercial del cliente.
    """

    usuario = (
        Usuario.objects
        .select_for_update()
        .get(pk=usuario_id)
    )

    if usuario.is_superuser:

        raise ValidationError(
            "No puedes modificar un superusuario."
        )

    if not usuario.is_active:

        raise ValidationError(
            "Primero debes reactivar esta cuenta."
        )

    nuevo_rol = formulario.cleaned_data["rol"]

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
                "de su perfil de cliente antes de "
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

    usuario.first_name = formulario.cleaned_data[
        "first_name"
    ]

    usuario.last_name = formulario.cleaned_data[
        "last_name"
    ]

    usuario.email = formulario.cleaned_data[
        "email"
    ]

    usuario.save(update_fields=[
        "first_name",
        "last_name",
        "email",
    ])

    grupo = Group.objects.get(
        name=nuevo_rol
    )

    usuario.groups.set([grupo])

    if nuevo_rol == "Cliente":

        nombre_completo = (
            f"{usuario.first_name} "
            f"{usuario.last_name}"
        ).strip()

        if cliente is None:

            Cliente.objects.create(
                usuario=usuario,
                nombre=nombre_completo,
                activo=True
            )

        else:

            cliente.nombre = nombre_completo

            cliente.save(
                update_fields=["nombre"]
            )

    return usuario
