from django.contrib.auth import get_user_model
from django.db import transaction
from django.core.exceptions import (
    ValidationError,
    PermissionDenied,
)
from django.utils import timezone

from apps.cuentas.roles import obtener_rol

from .fichas_visitas_services import guardar_ficha_visita

from .models import (
    Visita,
    Inmueble,
    Cliente,
    Oferta,
)

Usuario = get_user_model()

ESTADOS_ABIERTOS = (
    "PENDIENTE",
    "CONFIRMADA",
)

TRANSICIONES_VISITA = {
    "PENDIENTE": (
        "CONFIRMADA",
        "CANCELADA",
    ),
    "CONFIRMADA": (
        "REALIZADA",
        "CANCELADA",
    ),
    "REALIZADA": (),
    "CANCELADA": (),
}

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


def tiene_oferta_activa(inmueble_id):

    return Oferta.objects.activos().filter(
        id_inmueble_id=inmueble_id
    ).exists()


def motivo_visita_duplicada(
    cliente_id,
    inmueble_id,
    fecha_hora,
    excluir_id=None
):

    visitas = Visita.objects.activos().filter(
        id_cliente_id=cliente_id,
        id_inmueble_id=inmueble_id,
        fecha_hora=fecha_hora,
        estado__in=ESTADOS_ABIERTOS
    )

    if excluir_id is not None:

        visitas = visitas.exclude(
            pk=excluir_id
        )

    if visitas.exists():

        return (
            "Ya existe una visita pendiente o "
            "confirmada para este cliente, inmueble "
            "y horario."
        )

    return ""


def validar_visita_duplicada(
    cliente_id,
    inmueble_id,
    fecha_hora,
    excluir_id=None
):

    motivo = motivo_visita_duplicada(
        cliente_id,
        inmueble_id,
        fecha_hora,
        excluir_id
    )

    if motivo:

        raise ValidationError(motivo)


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


def motivo_cambio_estado(visita, destino):

    if not visita.activo:

        return "La visita se encuentra desactivada."

    permitidos = TRANSICIONES_VISITA.get(
        visita.estado,
        ()
    )

    if destino not in permitidos:

        return (
            "No se permite esta transición "
            "desde el estado actual."
        )

    ahora = timezone.now()

    if destino == "CONFIRMADA":

        if not visita.id_cliente.activo:

            return "El cliente está desactivado."

        if not visita.id_inmueble.activo:

            return "El inmueble está desactivado."

        if visita.fecha_hora <= ahora:

            return (
                "La fecha solicitada ya pasó. "
                "Reprograma la visita primero."
            )

        if not tiene_oferta_activa(
            visita.id_inmueble_id
        ):

            return (
                "El inmueble no tiene ofertas "
                "comerciales activas."
            )

    elif destino == "REALIZADA":

        if visita.fecha_hora > ahora:

            return (
                "No puedes marcar como realizada "
                "una visita cuya fecha aún no llega."
            )

    return ""


@transaction.atomic
def cambiar_estado_visita(visita_id, destino):

    relaciones = Visita.objects.values(
        "id_cliente_id",
        "id_inmueble_id"
    ).get(pk=visita_id)

    cliente = Cliente.objects.select_for_update().get(
        pk=relaciones["id_cliente_id"]
    )

    inmueble = Inmueble.objects.select_for_update().get(
        pk=relaciones["id_inmueble_id"]
    )

    visita = obtener_visita_bloqueada(
        visita_id
    )

    if (
        visita.id_cliente_id != cliente.pk
        or visita.id_inmueble_id != inmueble.pk
    ):

        raise ValidationError(
            "Las relaciones de la visita cambiaron."
        )

    visita.id_cliente = cliente
    visita.id_inmueble = inmueble

    motivo = motivo_cambio_estado(
        visita,
        destino
    )

    if motivo:

        raise ValidationError(motivo)

    visita.estado = destino

    visita.save(update_fields=["estado"])

    if destino == "CONFIRMADA":

        guardar_ficha_visita(visita)

    return visita


def obtener_cliente_autenticado(usuario, bloquear=False):

    if (
        not usuario.is_authenticated
        or not usuario.is_active
        or obtener_rol(usuario) != "Cliente"
    ):

        raise PermissionDenied(
            "Esta funcionalidad está reservada "
            "para clientes activos."
        )

    clientes = Cliente.objects.activos()

    if bloquear:

        clientes = clientes.select_for_update()

    cliente = clientes.filter(
        usuario_id=usuario.pk
    ).first()

    if cliente is None:

        raise PermissionDenied(
            "Tu cuenta no tiene un perfil "
            "de cliente activo asociado."
        )

    return cliente


def bloquear_cuenta_cliente(usuario_id):

    usuario = (
        Usuario.objects
        .select_for_update()
        .get(pk=usuario_id)
    )

    return obtener_cliente_autenticado(
        usuario,
        bloquear=True
    )


def motivo_cancelacion_cliente(visita):

    if not visita.activo:

        return "La visita está desactivada."

    if visita.estado not in ESTADOS_ABIERTOS:

        return (
            "Solo se pueden cancelar visitas "
            "pendientes o confirmadas."
        )

    if visita.fecha_hora <= timezone.now():

        return (
            "La fecha de la visita ya llegó o pasó. "
            "Contacta con la inmobiliaria."
        )

    return ""


@transaction.atomic
def cancelar_visita_cliente(usuario_id, visita_id):

    cliente = bloquear_cuenta_cliente(
        usuario_id
    )

    visita = (
        Visita.objects.activos()
        .select_for_update()
        .get(
            pk=visita_id,
            id_cliente_id=cliente.pk
        )
    )

    motivo = motivo_cancelacion_cliente(
        visita
    )

    if motivo:

        raise ValidationError(motivo)

    visita.estado = "CANCELADA"

    visita.save(update_fields=["estado"])

    return visita


@transaction.atomic
def solicitar_visita(
    usuario_id,
    inmueble_id,
    fecha_hora,
    comentario=""
):

    cliente = bloquear_cuenta_cliente(
        usuario_id
    )

    inmueble = obtener_inmueble_activo(
        inmueble_id
    )

    if not tiene_oferta_activa(inmueble.pk):

        raise ValidationError(
            "Este inmueble no dispone de "
            "ofertas comerciales activas."
        )

    if fecha_hora <= timezone.now():

        raise ValidationError(
            "La fecha de la visita debe ser futura."
        )

    comentario = (comentario or "").strip()

    if len(comentario) > 1000:

        raise ValidationError(
            "Las observaciones no pueden superar "
            "los 1000 caracteres."
        )

    validar_visita_duplicada(
        cliente.pk,
        inmueble.pk,
        fecha_hora
    )

    return Visita.objects.create(

        id_cliente=cliente,

        id_inmueble=inmueble,

        fecha_hora=fecha_hora,

        comentario=comentario,

        estado="PENDIENTE",

        activo=True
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

    if visita.fecha_hora <= timezone.now():

        raise ValidationError(
            "La fecha de la visita debe ser futura."
        )

    validar_visita_duplicada(
        cliente.pk,
        inmueble.pk,
        visita.fecha_hora
    )

    visita.id_cliente = cliente

    visita.id_inmueble = inmueble

    visita.estado = "CONFIRMADA"

    visita.activo = True

    visita.save()

    guardar_ficha_visita(visita)

    return visita


# ============================================================
# ACTUALIZAR VISITA
# ============================================================

@transaction.atomic
def actualizar_visita(visita_id, formulario):

    relaciones = Visita.objects.values(
        "id_cliente_id",
        "id_inmueble_id"
    ).get(pk=visita_id)

    cliente = obtener_cliente_activo(
        relaciones["id_cliente_id"]
    )

    inmueble = obtener_inmueble_activo(
        relaciones["id_inmueble_id"]
    )

    visita = obtener_visita_bloqueada(
        visita_id
    )

    if not visita.activo:

        raise ValidationError(
            "No se puede modificar una visita "
            "desactivada."
        )

    if (
        visita.id_cliente_id != cliente.pk
        or visita.id_inmueble_id != inmueble.pk
    ):

        raise ValidationError(
            "Las relaciones de la visita cambiaron. "
            "Intenta nuevamente."
        )

    if visita.estado not in ESTADOS_ABIERTOS:

        raise ValidationError(
            "Las visitas realizadas o canceladas "
            "no se pueden modificar."
        )

    if (
        formulario.cleaned_data["id_cliente"].pk
        != visita.id_cliente_id
        or formulario.cleaned_data["id_inmueble"].pk
        != visita.id_inmueble_id
    ):

        raise ValidationError(
            "No puedes cambiar el cliente ni "
            "el inmueble de una visita existente."
        )

    fecha = formulario.cleaned_data["fecha_hora"]

    if fecha <= timezone.now():

        raise ValidationError(
            "Selecciona una fecha futura "
            "para reprogramar la visita."
        )

    validar_visita_duplicada(
        cliente.pk,
        inmueble.pk,
        fecha,
        excluir_id=visita.pk
    )

    visita.fecha_hora = fecha

    visita.comentario = formulario.cleaned_data[
        "comentario"
    ]

    visita.save(update_fields=[
        "fecha_hora",
        "comentario",
    ])

    if visita.estado == "CONFIRMADA":

        guardar_ficha_visita(visita)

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

    if (
        visita.estado in ESTADOS_ABIERTOS
        and visita.fecha_hora > timezone.now()
    ):

        validar_visita_duplicada(
            visita.id_cliente_id,
            visita.id_inmueble_id,
            visita.fecha_hora,
            excluir_id=visita.pk
        )

    visita.reactivar()

    return visita
