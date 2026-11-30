from django.db.models import (
    Q,
    Exists,
    OuterRef,
    Subquery,
    F,
    Prefetch,
)

from .models import (
    Inmueble,
    Oferta,
    InmuebleCaracteristica,
    ViviendaEstancia,
)


# ============================================================
# CATÁLOGO BASE
# ============================================================

def catalogo_activo():

    return (
        Inmueble.objects.activos()
        .filter(
            id_propietario__activo=True,
            id_oficina_gestion__activo=True
        )
        .filter(
            Q(id_oficina_llaves__isnull=True)
            | Q(id_oficina_llaves__activo=True)
        )
        .filter(
            Q(id_zona__isnull=True)
            | Q(id_zona__activo=True)
        )
    )
    

# ============================================================
# FILTROS GENERALES
# ============================================================

def filtrar_datos_generales(inmuebles, datos):

    busqueda = datos.get("q")

    if busqueda:

        inmuebles = inmuebles.filter(
            Q(referencia__icontains=busqueda)
            | Q(direccion__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)
        )

    if datos.get("referencia"):

        inmuebles = inmuebles.filter(
            referencia__icontains=datos["referencia"]
        )

    if datos.get("direccion"):

        inmuebles = inmuebles.filter(
            direccion__icontains=datos["direccion"]
        )

    if datos.get("tipo"):

        inmuebles = inmuebles.filter(
            tipo=datos["tipo"]
        )

    if datos.get("zona"):

        inmuebles = inmuebles.filter(
            id_zona_id=datos["zona"].pk
        )

    if datos.get("superficie_min") is not None:

        inmuebles = inmuebles.filter(
            superficie_m2__gte=datos["superficie_min"]
        )

    if datos.get("superficie_max") is not None:

        inmuebles = inmuebles.filter(
            superficie_m2__lte=datos["superficie_max"]
        )

    return inmuebles

# ============================================================
# FILTROS DE OFERTAS COMERCIALES
# ============================================================

def construir_ofertas_coincidentes(datos):

    ofertas = Oferta.objects.activos().filter(
        id_inmueble_id=OuterRef("pk")
    )

    modalidad = datos.get("modalidad")

    precio_min = datos.get("precio_min")
    precio_max = datos.get("precio_max")

    if modalidad:

        ofertas = ofertas.filter(
            modalidad=modalidad
        )

    if (
        precio_min is not None
        or precio_max is not None
    ):

        ofertas = ofertas.filter(
            a_convenir=False,
            precio__isnull=False
        )

    if precio_min is not None:

        ofertas = ofertas.filter(
            precio__gte=precio_min
        )

    if precio_max is not None:

        ofertas = ofertas.filter(
            precio__lte=precio_max
        )

    return ofertas


def filtrar_ofertas(inmuebles, datos):

    aplicar_filtro = (
        bool(datos.get("modalidad"))
        or datos.get("precio_min") is not None
        or datos.get("precio_max") is not None
    )

    if aplicar_filtro:

        ofertas = construir_ofertas_coincidentes(
            datos
        )

        inmuebles = inmuebles.filter(
            Exists(ofertas)
        )

    return inmuebles

# ============================================================
# FILTROS DE CARACTERÍSTICAS
# ============================================================

def filtrar_caracteristicas(inmuebles, datos):

    for caracteristica in datos.get(
        "caracteristicas", ()
    ):

        asignaciones = (
            InmuebleCaracteristica.objects.activos()
            .filter(
                id_inmueble_id=OuterRef("pk"),

                id_caracteristica_id=caracteristica.pk,

                id_caracteristica__activo=True
            )
        )

        inmuebles = inmuebles.filter(
            Exists(asignaciones)
        )

    return inmuebles

# ============================================================
# FILTROS DE ESTANCIAS
# ============================================================

def filtrar_estancias(inmuebles, datos):

    for estancia in datos.get(
        "estancias", ()
    ):

        asignaciones = (
            ViviendaEstancia.objects.activos()
            .filter(
                id_inmueble_id=OuterRef("pk"),

                id_estancia_id=estancia.pk,

                id_estancia__activo=True
            )
        )

        inmuebles = inmuebles.filter(
            Exists(asignaciones)
        )

    estancia_cantidad = datos.get(
        "estancia_cantidad"
    )

    cantidad_min = datos.get(
        "cantidad_min"
    )

    if (
        estancia_cantidad is not None
        and cantidad_min is not None
    ):

        asignaciones = (
            ViviendaEstancia.objects.activos()
            .filter(
                id_inmueble_id=OuterRef("pk"),

                id_estancia_id=estancia_cantidad.pk,

                id_estancia__activo=True,

                cantidad__gte=cantidad_min
            )
        )

        inmuebles = inmuebles.filter(
            Exists(asignaciones)
        )

    return inmuebles

# ============================================================
# ORDENAMIENTO DE RESULTADOS
# ============================================================

def ordenar_inmuebles(inmuebles, datos):

    orden = datos.get("orden")

    ordenamientos = {

        "": ("referencia", "pk"),

        "referencia_desc": (
            "-referencia", "pk"
        ),

        "recientes": (
            "-id_inmueble",
        ),

        "superficie_asc": (
            "superficie_m2", "pk"
        ),

        "superficie_desc": (
            "-superficie_m2", "pk"
        ),

    }

    if orden in (
        "precio_asc",
        "precio_desc"
    ):

        ofertas = (
            construir_ofertas_coincidentes(datos)
            .filter(
                a_convenir=False,
                precio__isnull=False
            )
            .order_by("pk")
        )

        inmuebles = inmuebles.annotate(

            precio_orden=Subquery(
                ofertas.values("precio")[:1]
            )

        )

        if orden == "precio_asc":

            return inmuebles.order_by(
                F("precio_orden").asc(
                    nulls_last=True
                ),
                "referencia",
                "pk"
            )

        return inmuebles.order_by(
            F("precio_orden").desc(
                nulls_last=True
            ),
            "referencia",
            "pk"
        )

    return inmuebles.order_by(
        *ordenamientos.get(
            orden,
            ("referencia", "pk")
        )
    )
    

# ============================================================
# BÚSQUEDA AVANZADA
# ============================================================

def buscar_inmuebles(datos):

    inmuebles = catalogo_activo()

    inmuebles = filtrar_datos_generales(
        inmuebles,
        datos
    )

    inmuebles = filtrar_ofertas(
        inmuebles,
        datos
    )

    inmuebles = filtrar_caracteristicas(
        inmuebles,
        datos
    )

    inmuebles = filtrar_estancias(
        inmuebles,
        datos
    )

    inmuebles = ordenar_inmuebles(
        inmuebles,
        datos
    )

    return inmuebles.select_related(
        "id_zona"
    ).prefetch_related(

        Prefetch(
            "oferta_set",

            queryset=(
                Oferta.objects.activos()
                .order_by("modalidad")
            ),

            to_attr="ofertas_precargadas"
        )

    )
    

