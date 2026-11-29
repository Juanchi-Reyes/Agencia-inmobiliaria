
from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Visita, Inmueble, Cliente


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
    try:
        return (
            Inmueble.objects.activos()
            .select_for_update()
            .get(pk=inmueble_id)
        )
    except Inmueble.DoesNotExist:
        raise ValidationError(
            "El inmueble ya no se encuentra activo."
        )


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
    visita.save()
    return visita


@transaction.atomic
def actualizar_visita(visita_id, formulario):
    """
    Actualiza una visita existente utilizando
    clientes e inmuebles activos.
    """
    cliente = obtener_cliente_activo(
        formulario.cleaned_data["id_cliente"].pk
    )
    inmueble = obtener_inmueble_activo(
        formulario.cleaned_data["id_inmueble"].pk
    )
    visita = (
        Visita.objects
        .select_for_update()
        .get(pk=visita_id)
    )
    visita.id_cliente = cliente
    visita.id_inmueble = inmueble
    visita.fecha_hora = formulario.cleaned_data["fecha_hora"]
    visita.comentario = formulario.cleaned_data["comentario"]

    visita.save(update_fields=[
        "id_cliente",
        "id_inmueble",
        "fecha_hora",
        "comentario",
    ])

    return visita


@transaction.atomic
def eliminar_visita(visita_id):
    """
    Elimina una visita sin modificar al cliente
    ni al inmueble relacionado.
    """

    visita = (
        Visita.objects
        .select_for_update()
        .get(pk=visita_id)
    )

    visita.delete()
