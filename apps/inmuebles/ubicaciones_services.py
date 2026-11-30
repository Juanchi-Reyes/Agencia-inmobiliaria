from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from .models import (
    Oficina,
    Zona,
    Inmueble,
)


# ============================================================
# VALIDACIONES AUXILIARES
# ============================================================

def validar_modelo_ubicacion(modelo):

    if modelo not in (Oficina, Zona):

        raise ValidationError(
            "El tipo de ubicación no es válido."
        )


def inmuebles_asociados(modelo, registro_id):
    """
    Consulta los inmuebles asociados a una oficina
    o zona, incluyendo activos y desactivados.
    """

    validar_modelo_ubicacion(modelo)

    if modelo is Oficina:

        return Inmueble.objects.filter(
            Q(id_oficina_gestion_id=registro_id)
            | Q(id_oficina_llaves_id=registro_id)
        )

    return Inmueble.objects.filter(
        id_zona_id=registro_id
    )


def obtener_ubicacion_bloqueada(
    modelo,
    registro_id
):

    validar_modelo_ubicacion(modelo)

    try:

        return (
            modelo.objects
            .select_for_update()
            .get(pk=registro_id)
        )

    except modelo.DoesNotExist:

        raise ValidationError(
            "El registro solicitado no existe."
        )


# ============================================================
# CREAR UBICACIÓN
# ============================================================

@transaction.atomic
def crear_ubicacion(formulario):

    modelo = formulario._meta.model

    validar_modelo_ubicacion(modelo)

    registro = formulario.save(commit=False)

    registro.activo = True

    registro.save()

    return registro


# ============================================================
# ACTUALIZAR UBICACIÓN
# ============================================================

@transaction.atomic
def actualizar_ubicacion(
    modelo,
    registro_id,
    formulario
):

    registro = obtener_ubicacion_bloqueada(
        modelo,
        registro_id
    )

    if not registro.activo:

        raise ValidationError(
            "No se puede modificar un registro "
            "desactivado."
        )

    if (
        formulario._meta.model is not modelo
        or formulario.instance.pk != registro.pk
    ):

        raise ValidationError(
            "El formulario no corresponde al registro."
        )

    if modelo is Oficina:

        campos = [
            "nombre",
            "direccion",
            "telefono",
        ]

    else:

        campos = [
            "nombre",
            "descripcion",
        ]

    for campo in campos:

        setattr(
            registro,
            campo,
            formulario.cleaned_data[campo]
        )

    registro.save(
        update_fields=campos
    )

    return registro


# ============================================================
# DESACTIVAR UBICACIÓN
# ============================================================

@transaction.atomic
def desactivar_ubicacion(
    modelo,
    registro_id
):

    registro = obtener_ubicacion_bloqueada(
        modelo,
        registro_id
    )

    if not registro.activo:

        raise ValidationError(
            "El registro ya se encuentra desactivado."
        )

    tiene_inmuebles_activos = (
        inmuebles_asociados(modelo, registro.pk)
        .activos()
        .select_for_update()
        .exists()
    )

    if tiene_inmuebles_activos:

        if modelo is Oficina:

            raise ValidationError(
                "No puedes desactivar esta oficina "
                "porque gestiona inmuebles activos "
                "o custodia sus llaves. Primero debes "
                "reasignarlos o desactivarlos."
            )

        raise ValidationError(
            "No puedes desactivar esta zona porque "
            "tiene inmuebles activos asociados. "
            "Primero debes reasignarlos o desactivarlos."
        )

    registro.desactivar()

    return registro


# ============================================================
# REACTIVAR UBICACIÓN
# ============================================================

@transaction.atomic
def reactivar_ubicacion(
    modelo,
    registro_id
):

    registro = obtener_ubicacion_bloqueada(
        modelo,
        registro_id
    )

    if registro.activo:

        raise ValidationError(
            "El registro ya se encuentra activo."
        )

    registro.reactivar()

    return registro


# ============================================================
# SERVICIOS ESPECÍFICOS DE OFICINAS
# ============================================================

def desactivar_oficina(oficina_id):

    return desactivar_ubicacion(
        Oficina,
        oficina_id
    )


def reactivar_oficina(oficina_id):

    return reactivar_ubicacion(
        Oficina,
        oficina_id
    )


# ============================================================
# SERVICIOS ESPECÍFICOS DE ZONAS
# ============================================================

def desactivar_zona(zona_id):

    return desactivar_ubicacion(
        Zona,
        zona_id
    )


def reactivar_zona(zona_id):

    return reactivar_ubicacion(
        Zona,
        zona_id
    )
