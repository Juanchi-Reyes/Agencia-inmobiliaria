from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Visita, Inmueble, Cliente


# ============================================================
# VALIDACIONES AUXILIARES
# ============================================================

def obtener_cliente_activo(cliente_id):
    """
    Recupera y bloquea un cliente activo.

    Debe ejecutarse dentro de una transacción.
    """

    try:

        return (
            Cliente.objects.activos()
            .select_for_update()
            .get(pk=cliente_id)
        )

    except Cliente.DoesNotExist:

        raise ValidationError(
            "El cliente seleccionado no existe "
            "o se encuentra desactivado."
        )


def obtener_inmueble_activo(inmueble_id):
    """
    Recupera y bloquea un inmueble activo.

    Debe ejecutarse dentro de una transacción.
    """

    try:

        return (
            Inmueble.objects.activos()
            .select_for_update()
            .get(pk=inmueble_id)
        )

    except Inmueble.DoesNotExist:

        raise ValidationError(
            "El inmueble seleccionado no existe "
            "o se encuentra desactivado."
        )


def obtener_visita_bloqueada(visita_id):
    """
    Recupera y bloquea una visita.

    Incluye registros activos y desactivados.
    """

    return (
        Visita.objects
        .select_for_update()
        .get(pk=visita_id)
    )


# ============================================================
# CREAR VISITA
# ============================================================

@transaction.atomic
def crear_visita(formulario):

    cliente = obtener_cliente_activo(
        formulario.cleaned_data["id_cliente"].pk
    )

    inmueble = obtener_inmueble_activo(
        formulario.cleaned_data["id_inmueble"].pk
    )

    visita = formulario.save(commit=False)

    visita.id_cliente = cliente

    visita.id_inmueble = inmueble

    visita.activo = True

    visita.save()

    return visita


# ============================================================
# ACTUALIZAR VISITA
# ============================================================

@transaction.atomic
def actualizar_visita(visita_id, formulario):
    """
    Actualiza una visita activa utilizando
    clientes e inmuebles activos.
    """

    cliente = obtener_cliente_activo(
        formulario.cleaned_data["id_cliente"].pk
    )

    inmueble = obtener_inmueble_activo(
        formulario.cleaned_data["id_inmueble"].pk
    )

    visita = obtener_visita_bloqueada(
        visita_id
    )

    if not visita.activo:

        raise ValidationError(
            "No se puede modificar una visita "
            "desactivada."
        )

    visita.id_cliente = cliente

    visita.id_inmueble = inmueble

    visita.fecha_hora = formulario.cleaned_data[
        "fecha_hora"
    ]

    visita.comentario = formulario.cleaned_data[
        "comentario"
    ]

    visita.save(update_fields=[
        "id_cliente",
        "id_inmueble",
        "fecha_hora",
        "comentario",
    ])

    return visita


# ============================================================
# DESACTIVAR VISITA
# ============================================================

@transaction.atomic
def desactivar_visita(visita_id):
    """
    Desactiva una visita sin eliminarla.

    No modifica el cliente ni el inmueble
    relacionados.
    """

    visita = obtener_visita_bloqueada(
        visita_id
    )

    if not visita.activo:

        raise ValidationError(
            "La visita ya se encuentra desactivada."
        )

    visita.desactivar()

    return visita


# ============================================================
# REACTIVAR VISITA
# ============================================================

@transaction.atomic
def reactivar_visita(visita_id):
    """
    Reactiva una visita conservando sus datos.

    Requiere que el cliente y el inmueble
    asociados se encuentren activos.
    """

    relaciones = (
        Visita.objects
        .values(
            "id_cliente_id",
            "id_inmueble_id"
        )
        .get(pk=visita_id)
    )

    cliente = obtener_cliente_activo(
        relaciones["id_cliente_id"]
    )

    inmueble = obtener_inmueble_activo(
        relaciones["id_inmueble_id"]
    )

    visita = obtener_visita_bloqueada(
        visita_id
    )

    if visita.activo:

        raise ValidationError(
            "La visita ya se encuentra activa."
        )

    if (
        visita.id_cliente_id != cliente.pk
        or visita.id_inmueble_id != inmueble.pk
    ):

        raise ValidationError(
            "Las relaciones de la visita cambiaron. "
            "Intenta realizar la operación nuevamente."
        )

    visita.reactivar()

    return visita
