from django.db import transaction
from django.core.exceptions import ValidationError

from .models import (
    Inmueble,
    Vivienda,
    Piso,
    Casa,
    Villa,
    Local,
    Propietario,
    Oficina,
    Zona,
)


def obtener_propietario_activo(propietario_id):
    """
    Recupera y bloquea un propietario activo.
    Debe ejecutarse dentro de una transacción.
    """
    try:
        return (
            Propietario.objects.activos()
            .select_for_update()
            .get(pk=propietario_id)
        )
    except Propietario.DoesNotExist:
        raise ValidationError(
            "El propietario seleccionado no existe "
            "o se encuentra desactivado."
        )


def validar_ubicaciones_activas(
    oficina_gestion_id,
    oficina_llaves_id=None,
    zona_id=None
):
    """
    Comprueba y bloquea las oficinas y la zona.

    Debe ejecutarse dentro de una transacción.
    """

    if oficina_gestion_id is None:

        raise ValidationError(
            "Debes seleccionar una oficina de gestión."
        )

    oficinas_ids = {
        oficina_gestion_id
    }

    if oficina_llaves_id is not None:

        oficinas_ids.add(
            oficina_llaves_id
        )

    oficinas = {
        oficina.pk: oficina

        for oficina in (
            Oficina.objects
            .select_for_update()
            .filter(pk__in=oficinas_ids)
            .order_by("pk")
        )
    }

    for oficina_id in sorted(oficinas_ids):

        oficina = oficinas.get(oficina_id)

        if oficina is None or not oficina.activo:

            raise ValidationError(
                f"La oficina con ID {oficina_id} "
                "no existe o está desactivada."
            )

    if zona_id is not None:

        try:

            zona = (
                Zona.objects
                .select_for_update()
                .get(pk=zona_id)
            )

        except Zona.DoesNotExist:

            raise ValidationError(
                "La zona seleccionada no existe."
            )

        if not zona.activo:

            raise ValidationError(
                "La zona seleccionada está desactivada."
            )


@transaction.atomic
def crear_inmueble(datos_generales, datos_especificos):
    """
    Crea un inmueble y su especialización.

    Si falla alguna inserción, se revierte
    toda la transacción.
    """

    inmueble = datos_generales.save(commit=False)
    inmueble.id_propietario = obtener_propietario_activo(
        inmueble.id_propietario_id
    )
    validar_ubicaciones_activas(
        oficina_gestion_id=inmueble.id_oficina_gestion_id,
        oficina_llaves_id=inmueble.id_oficina_llaves_id,
        zona_id=inmueble.id_zona_id
    )
    tipo = inmueble.tipo

    if tipo not in ("PISO", "CASA", "VILLA", "LOCAL"):
        raise ValueError("Tipo de inmueble no válido.")

    # Validación defensiva adicional
    if tipo == "VILLA" and inmueble.id_zona_id is not None:
        raise ValueError(
            "Una villa no puede tener zona asignada."
        )

    # 1. Guardar inmueble principal
    inmueble.save()

    # 2. Guardar especialización
    if tipo in ("PISO", "CASA", "VILLA"):

        vivienda = Vivienda.objects.create(
            id_inmueble=inmueble,
            tipo=tipo
        )

        if tipo == "PISO":
            Piso.objects.create(
                id_inmueble=vivienda,
                tipo="PISO",
                estado=datos_especificos["estado"]
            )

        elif tipo == "CASA":
            Casa.objects.create(
                id_inmueble=vivienda,
                tipo="CASA"
            )

        elif tipo == "VILLA":
            Villa.objects.create(
                id_inmueble=vivienda,
                tipo="VILLA",
                superficie_parcela_m2=datos_especificos[
                    "superficie_parcela_m2"
                ],
                urbanizacion=datos_especificos["urbanizacion"]
            )

    elif tipo == "LOCAL":
        Local.objects.create(
            id_inmueble=inmueble,
            tipo="LOCAL",
            numero_puertas=datos_especificos.get(
                "numero_puertas"
            ),
            es_diafano=datos_especificos.get(
                "es_diafano"
            ),
            esta_acondicionado=datos_especificos.get(
                "esta_acondicionado"
            ),
        )

    return inmueble


@transaction.atomic
def actualizar_inmueble(
    inmueble_id,
    formulario_general,
    datos_especificos
):
    """
    Actualiza un inmueble y sus datos específicos
    dentro de una única transacción.
    """

    propietario = obtener_propietario_activo(
        formulario_general.cleaned_data[
            "id_propietario"
        ].pk
    )

    datos = formulario_general.cleaned_data

    validar_ubicaciones_activas(
        oficina_gestion_id=(
            datos["id_oficina_gestion"].pk
        ),
        oficina_llaves_id=(
            datos["id_oficina_llaves"].pk
            if datos["id_oficina_llaves"] is not None
            else None
        ),
        zona_id=(
            datos["id_zona"].pk
            if datos["id_zona"] is not None
            else None
        ),
    )

    # Bloquear el registro mientras se actualiza.
    inmueble = Inmueble.objects.select_for_update().get(
        pk=inmueble_id
    )
    if not inmueble.activo:
        raise ValidationError(
            "No se puede modificar un inmueble desactivado."
        )

    # Asegurar que el formulario corresponde al inmueble.
    if formulario_general.instance.pk != inmueble.pk:
        raise ValidationError(
            "El formulario no corresponde al inmueble."
        )

    tipo = inmueble.tipo

    # No permitir modificaciones del tipo.
    if tipo not in ("PISO", "CASA", "VILLA", "LOCAL"):
        raise ValidationError(
            "El inmueble tiene un tipo no válido."
        )

    # Copiar únicamente los campos generales editables.
    campos_editables = [
        "referencia",
        "direccion",
        "superficie_m2",
        "descripcion",
        "id_propietario",
        "id_oficina_gestion",
        "id_oficina_llaves",
        "id_zona",
    ]

    for campo in campos_editables:
        setattr(
            inmueble,
            campo,
            formulario_general.cleaned_data[campo]
        )

    inmueble.id_propietario = propietario

    if tipo == "VILLA" and inmueble.id_zona_id is not None:
        raise ValidationError(
            "Una villa no puede tener zona asignada."
        )

    # Guardar datos generales.
    inmueble.save(update_fields=campos_editables)

    # Actualizar únicamente la especialización existente.
    if tipo == "PISO":

        piso = Piso.objects.select_for_update().get(
            id_inmueble_id=inmueble.pk,
            tipo="PISO"
        )

        piso.estado = datos_especificos["estado"]
        piso.save(update_fields=["estado"])

    elif tipo == "CASA":

        # La casa no tiene campos específicos adicionales.
        # Verificamos que su registro exista.
        Casa.objects.get(
            id_inmueble_id=inmueble.pk,
            tipo="CASA"
        )

    elif tipo == "VILLA":

        villa = Villa.objects.select_for_update().get(
            id_inmueble_id=inmueble.pk,
            tipo="VILLA"
        )

        villa.superficie_parcela_m2 = (
            datos_especificos["superficie_parcela_m2"]
        )
        villa.urbanizacion = datos_especificos["urbanizacion"]

        villa.save(update_fields=[
            "superficie_parcela_m2",
            "urbanizacion",
        ])

    elif tipo == "LOCAL":

        local = Local.objects.select_for_update().get(
            id_inmueble_id=inmueble.pk,
            tipo="LOCAL"
        )

        local.numero_puertas = datos_especificos.get(
            "numero_puertas"
        )
        local.es_diafano = datos_especificos.get(
            "es_diafano"
        )
        local.esta_acondicionado = datos_especificos.get(
            "esta_acondicionado"
        )

        local.save(update_fields=[
            "numero_puertas",
            "es_diafano",
            "esta_acondicionado",
        ])

    return inmueble


@transaction.atomic
def desactivar_inmueble(inmueble_id):
    """
    Desactiva un inmueble sin eliminar
    físicamente sus registros.
    Conserva las ofertas, visitas,
    características, estancias y
    especializaciones relacionadas.
    """
    inmueble = (
        Inmueble.objects
        .select_for_update()
        .get(pk=inmueble_id)
    )
    if not inmueble.activo:
        raise ValidationError(
            "El inmueble ya se encuentra desactivado."
        )
    referencia = inmueble.referencia
    inmueble.desactivar()
    return referencia


# ============================================================
# REACTIVAR INMUEBLE
# ============================================================

@transaction.atomic
def reactivar_inmueble(inmueble_id):
    """
    Reactiva un inmueble únicamente cuando
    todas sus dependencias están activas.
    """

    campos_relaciones = (
        "id_propietario_id",
        "id_oficina_gestion_id",
        "id_oficina_llaves_id",
        "id_zona_id",
    )

    relaciones = (
        Inmueble.objects
        .values(*campos_relaciones)
        .get(pk=inmueble_id)
    )

    # 1. Validar propietario.

    obtener_propietario_activo(
        relaciones["id_propietario_id"]
    )

    # 2. Validar oficinas y zona.

    validar_ubicaciones_activas(

        oficina_gestion_id=(
            relaciones["id_oficina_gestion_id"]
        ),

        oficina_llaves_id=(
            relaciones["id_oficina_llaves_id"]
        ),

        zona_id=(
            relaciones["id_zona_id"]
        ),

    )

    # 3. Bloquear inmueble.

    inmueble = (
        Inmueble.objects
        .select_for_update()
        .get(pk=inmueble_id)
    )

    if inmueble.activo:

        raise ValidationError(
            "El inmueble ya se encuentra activo."
        )

    # 4. Verificar que las relaciones no cambiaron.

    for campo in campos_relaciones:

        if getattr(inmueble, campo) != relaciones[campo]:

            raise ValidationError(
                "Las relaciones del inmueble cambiaron "
                "durante la operación. Intenta nuevamente."
            )

    # 5. Validar la restricción de villas.

    if (
        inmueble.tipo == "VILLA"
        and inmueble.id_zona_id is not None
    ):

        raise ValidationError(
            "Una villa no puede tener zona asignada."
        )

    # 6. Reactivar.

    inmueble.reactivar()

    return inmueble


