from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Inmueble, Oferta


# ============================================================
# CONSULTAS Y VALIDACIONES AUXILIARES
# ============================================================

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
            "El inmueble no existe o se encuentra "
            "desactivado."
        )


def obtener_oferta_bloqueada(oferta_id):
    """
    Recupera una oferta y verifica que su
    inmueble se encuentre activo.

    Primero bloquea el inmueble y después
    la oferta para mantener un orden consistente.
    """

    inmueble_id = (
        Oferta.objects
        .values_list("id_inmueble_id", flat=True)
        .get(pk=oferta_id)
    )

    obtener_inmueble_activo(inmueble_id)

    return (
        Oferta.objects
        .select_for_update()
        .get(pk=oferta_id)
    )


# ============================================================
# CREAR OFERTA COMERCIAL
# ============================================================

@transaction.atomic
def crear_oferta(inmueble_id, formulario):
    """
    Registra una oferta comercial.

    No permite duplicar modalidades activas
    ni desactivadas.
    """

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    oferta = formulario.save(commit=False)

    oferta.id_inmueble = inmueble

    existente = (
        Oferta.objects
        .filter(
            id_inmueble=inmueble,
            modalidad=oferta.modalidad
        )
        .first()
    )

    if existente is not None:

        if existente.activo:

            raise ValidationError(
                "El inmueble ya tiene una oferta "
                "activa de esta modalidad."
            )

        raise ValidationError(
            "Existe una oferta desactivada de esta "
            "modalidad. Debe ser reactivada por "
            "un administrador."
        )

    oferta.activo = True

    oferta.save()

    return oferta


# ============================================================
# ACTUALIZAR OFERTA COMERCIAL
# ============================================================

@transaction.atomic
def actualizar_oferta(oferta_id, formulario):
    """
    Actualiza las condiciones comerciales
    de una oferta activa.
    """

    oferta = obtener_oferta_bloqueada(
        oferta_id
    )

    if not oferta.activo:

        raise ValidationError(
            "No se puede modificar una oferta "
            "desactivada."
        )

    oferta.precio = formulario.cleaned_data[
        "precio"
    ]

    oferta.a_convenir = formulario.cleaned_data[
        "a_convenir"
    ]

    oferta.save(
        update_fields=[
            "precio",
            "a_convenir"
        ]
    )

    return oferta


# ============================================================
# DESACTIVAR OFERTA COMERCIAL
# ============================================================

@transaction.atomic
def desactivar_oferta(oferta_id):
    """
    Desactiva una oferta sin eliminarla
    físicamente de MariaDB.
    """

    oferta = obtener_oferta_bloqueada(
        oferta_id
    )

    if not oferta.activo:

        raise ValidationError(
            "La oferta ya se encuentra desactivada."
        )

    inmueble_id = oferta.id_inmueble_id

    modalidad = oferta.modalidad

    oferta.desactivar()

    return inmueble_id, modalidad


# ============================================================
# REACTIVAR OFERTA COMERCIAL
# ============================================================

@transaction.atomic
def reactivar_oferta(oferta_id):
    """
    Reactiva una oferta previamente desactivada.

    Conserva su identificador y sus condiciones
    comerciales originales.
    """

    oferta = obtener_oferta_bloqueada(
        oferta_id
    )

    if oferta.activo:

        raise ValidationError(
            "La oferta ya se encuentra activa."
        )

    oferta.reactivar()

    return oferta
