from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    Inmueble,
    Vivienda,
    Caracteristica,
    Estancia,
    InmuebleCaracteristica,
    ViviendaEstancia,
)


# ============================================================
# VALIDACIONES AUXILIARES
# ============================================================

def obtener_inmueble_activo(inmueble_id):

    try:

        return (
            Inmueble.objects.activos()
            .select_for_update()
            .get(pk=inmueble_id)
        )

    except Inmueble.DoesNotExist:

        raise ValidationError(
            "El inmueble no existe o se encuentra "
            "desactivado."
        )


def obtener_catalogo_activo(modelo, registro_id):

    try:

        return (
            modelo.objects.activos()
            .select_for_update()
            .get(pk=registro_id)
        )

    except modelo.DoesNotExist:

        raise ValidationError(
            "El elemento del catálogo no existe "
            "o se encuentra desactivado."
        )


def obtener_vivienda(inmueble):

    if inmueble.tipo not in (
        "PISO", "CASA", "VILLA"
    ):

        raise ValidationError(
            "Solo las viviendas pueden tener estancias."
        )

    try:

        return Vivienda.objects.get(
            pk=inmueble.pk
        )

    except Vivienda.DoesNotExist:

        raise ValidationError(
            "No existe la vivienda asociada al inmueble."
        )


# ============================================================
# CARACTERÍSTICAS ASIGNADAS
# ============================================================

@transaction.atomic
def asignar_caracteristica(
    inmueble_id,
    caracteristica_id,
    detalle
):

    caracteristica = obtener_catalogo_activo(
        Caracteristica,
        caracteristica_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    registro = (
        InmuebleCaracteristica.objects
        .select_for_update()
        .filter(
            id_inmueble_id=inmueble.pk,
            id_caracteristica_id=caracteristica.pk
        )
        .first()
    )

    # La combinación ya existe.

    if registro is not None:

        if registro.activo:

            raise ValidationError(
                "Esta característica ya está "
                "asignada al inmueble."
            )

        # Recuperar la asignación existente.

        registro.detalle = detalle or None

        registro.activo = True

        registro.save(update_fields=[
            "detalle",
            "activo",
        ])

        return registro

    # La combinación todavía no existe.

    return InmuebleCaracteristica.objects.create(
        id_inmueble=inmueble,
        id_caracteristica=caracteristica,
        detalle=detalle or None,
        activo=True
    )


@transaction.atomic
def actualizar_caracteristica_asignada(
    inmueble_id,
    caracteristica_id,
    detalle
):

    obtener_catalogo_activo(
        Caracteristica,
        caracteristica_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    registro = (
        InmuebleCaracteristica.objects.activos()
        .select_for_update()
        .get(
            id_inmueble_id=inmueble.pk,
            id_caracteristica_id=caracteristica_id
        )
    )

    registro.detalle = detalle or None

    registro.save(
        update_fields=["detalle"]
    )

    return registro


@transaction.atomic
def quitar_caracteristica(
    inmueble_id,
    caracteristica_id
):

    obtener_catalogo_activo(
        Caracteristica,
        caracteristica_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    registro = (
        InmuebleCaracteristica.objects
        .select_for_update()
        .filter(
            id_inmueble_id=inmueble.pk,
            id_caracteristica_id=caracteristica_id
        )
        .first()
    )

    if registro is None or not registro.activo:

        raise ValidationError(
            "La característica no está asignada "
            "o ya fue desactivada."
        )

    registro.desactivar()

    return registro


@transaction.atomic
def reactivar_caracteristica_asignada(
    inmueble_id,
    caracteristica_id
):

    obtener_catalogo_activo(
        Caracteristica,
        caracteristica_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    registro = (
        InmuebleCaracteristica.objects
        .select_for_update()
        .get(
            id_inmueble_id=inmueble.pk,
            id_caracteristica_id=caracteristica_id
        )
    )

    if registro.activo:

        raise ValidationError(
            "La asignación ya se encuentra activa."
        )

    registro.reactivar()

    return registro


# ============================================================
# ESTANCIAS ASIGNADAS
# ============================================================

@transaction.atomic
def asignar_estancia(
    inmueble_id,
    estancia_id,
    cantidad
):

    if cantidad < 1:

        raise ValidationError(
            "La cantidad debe ser mayor que cero."
        )

    estancia = obtener_catalogo_activo(
        Estancia,
        estancia_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    vivienda = obtener_vivienda(inmueble)

    registro = (
        ViviendaEstancia.objects
        .select_for_update()
        .filter(
            id_inmueble_id=vivienda.pk,
            id_estancia_id=estancia.pk
        )
        .first()
    )

    if registro is not None:

        if registro.activo:

            raise ValidationError(
                "Esta estancia ya está registrada "
                "en la vivienda."
            )

        # Recuperar la asignación existente.

        registro.cantidad = cantidad

        registro.activo = True

        registro.save(update_fields=[
            "cantidad",
            "activo",
        ])

        return registro

    return ViviendaEstancia.objects.create(
        id_inmueble=vivienda,
        id_estancia=estancia,
        cantidad=cantidad,
        activo=True
    )


@transaction.atomic
def actualizar_estancia_asignada(
    inmueble_id,
    estancia_id,
    cantidad
):

    if cantidad < 1:

        raise ValidationError(
            "La cantidad debe ser mayor que cero."
        )

    obtener_catalogo_activo(
        Estancia,
        estancia_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    vivienda = obtener_vivienda(inmueble)

    registro = (
        ViviendaEstancia.objects.activos()
        .select_for_update()
        .get(
            id_inmueble_id=vivienda.pk,
            id_estancia_id=estancia_id
        )
    )

    registro.cantidad = cantidad

    registro.save(
        update_fields=["cantidad"]
    )

    return registro


@transaction.atomic
def quitar_estancia(
    inmueble_id,
    estancia_id
):

    obtener_catalogo_activo(
        Estancia,
        estancia_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    vivienda = obtener_vivienda(inmueble)

    registro = (
        ViviendaEstancia.objects
        .select_for_update()
        .filter(
            id_inmueble_id=vivienda.pk,
            id_estancia_id=estancia_id
        )
        .first()
    )

    if registro is None or not registro.activo:

        raise ValidationError(
            "La estancia no está registrada "
            "o ya fue desactivada."
        )

    registro.desactivar()

    return registro


@transaction.atomic
def reactivar_estancia_asignada(
    inmueble_id,
    estancia_id
):

    obtener_catalogo_activo(
        Estancia,
        estancia_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    vivienda = obtener_vivienda(inmueble)

    registro = (
        ViviendaEstancia.objects
        .select_for_update()
        .get(
            id_inmueble_id=vivienda.pk,
            id_estancia_id=estancia_id
        )
    )

    if registro.activo:

        raise ValidationError(
            "La asignación ya se encuentra activa."
        )

    registro.reactivar()

    return registro


# ============================================================
# GESTIÓN DE LOS CATÁLOGOS GENERALES
# ============================================================

@transaction.atomic
def cambiar_estado_catalogo(
    modelo,
    registro_id,
    activo
):

    if modelo not in (
        Caracteristica,
        Estancia
    ):

        raise ValidationError(
            "Catálogo no válido."
        )

    try:

        registro = (
            modelo.objects
            .select_for_update()
            .get(pk=registro_id)
        )

    except modelo.DoesNotExist:

        raise ValidationError(
            "El elemento del catálogo no existe."
        )

    if registro.activo == activo:

        raise ValidationError(
            "El elemento ya tiene el estado solicitado."
        )

    if activo:

        registro.reactivar()

    else:

        registro.desactivar()

    return registro


def desactivar_caracteristica_catalogo(
    caracteristica_id
):

    return cambiar_estado_catalogo(
        Caracteristica,
        caracteristica_id,
        False
    )


def reactivar_caracteristica_catalogo(
    caracteristica_id
):

    return cambiar_estado_catalogo(
        Caracteristica,
        caracteristica_id,
        True
    )


def desactivar_estancia_catalogo(
    estancia_id
):

    return cambiar_estado_catalogo(
        Estancia,
        estancia_id,
        False
    )


def reactivar_estancia_catalogo(
    estancia_id
):

    return cambiar_estado_catalogo(
        Estancia,
        estancia_id,
        True
    )
