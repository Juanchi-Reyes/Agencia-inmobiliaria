from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Inmueble, Propietario


# ============================================================
# CREAR PROPIETARIO
# ============================================================

@transaction.atomic
def crear_propietario(formulario):
    """
    Registra un nuevo propietario activo.
    """

    propietario = formulario.save(commit=False)

    propietario.activo = True

    propietario.save()

    return propietario


# ============================================================
# ACTUALIZAR PROPIETARIO
# ============================================================

@transaction.atomic
def actualizar_propietario(propietario_id, formulario):
    """
    Actualiza nombre y teléfono de un propietario activo.
    """

    propietario = (
        Propietario.objects
        .select_for_update()
        .get(pk=propietario_id)
    )

    if not propietario.activo:

        raise ValidationError(
            "No se puede modificar un propietario "
            "desactivado."
        )

    propietario.nombre = formulario.cleaned_data[
        "nombre"
    ]

    propietario.telefono = formulario.cleaned_data[
        "telefono"
    ]

    propietario.save(
        update_fields=[
            "nombre",
            "telefono"
        ]
    )

    return propietario


# ============================================================
# DESACTIVAR PROPIETARIO
# ============================================================

@transaction.atomic
def desactivar_propietario(propietario_id):
    """
    Desactiva un propietario sin eliminar
    físicamente sus datos.

    No permite desactivar propietarios que
    tengan inmuebles activos asociados.
    """

    propietario = (
        Propietario.objects
        .select_for_update()
        .get(pk=propietario_id)
    )

    if not propietario.activo:

        raise ValidationError(
            "El propietario ya se encuentra "
            "desactivado."
        )

    tiene_inmuebles_activos = (
        Inmueble.objects.activos()
        .filter(
            id_propietario_id=propietario.pk
        )
        .select_for_update()
        .exists()
    )

    if tiene_inmuebles_activos:

        raise ValidationError(
            "No puedes desactivar este propietario "
            "porque tiene inmuebles activos asociados. "
            "Primero debes desactivar o reasignar "
            "dichos inmuebles."
        )

    nombre = propietario.nombre

    propietario.desactivar()

    return nombre


# ============================================================
# REACTIVAR PROPIETARIO
# ============================================================

@transaction.atomic
def reactivar_propietario(propietario_id):
    """
    Reactiva un propietario conservando
    sus datos y relaciones originales.
    """

    propietario = (
        Propietario.objects
        .select_for_update()
        .get(pk=propietario_id)
    )

    if propietario.activo:

        raise ValidationError(
            "El propietario ya se encuentra activo."
        )

    propietario.reactivar()

    return propietario
