from collections import Counter
from datetime import datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, Count, Avg, Min, Max
from django.utils import timezone

from apps.inmuebles.models import (
    Inmueble,
    Oferta,
    Propietario,
    Cliente,
    Visita,
    TIPOS_INMUEBLE,
)
from apps.inmuebles.models import ESTADOS_VISITA

from .models import Reporte, PERIODOS
from .indicadores import TITULOS_INDICADORES

Usuario = get_user_model()

TIPOS = dict(TIPOS_INMUEBLE)

MODALIDADES = {
    "VENTA": "Venta",
    "ALQUILER": "Alquiler",
}


def filtrar_fechas(queryset, campo, inicio, fin):

    if inicio:

        comienzo = timezone.make_aware(
            datetime.combine(inicio, time.min)
        )

        queryset = queryset.filter(**{
            f"{campo}__gte": comienzo
        })

    if fin:

        final = timezone.make_aware(
            datetime.combine(fin, time.max)
        )

        queryset = queryset.filter(**{
            f"{campo}__lte": final
        })

    return queryset


def formato_precio(valor):

    if valor is None:
        return "Sin datos"

    return f"{valor:.2f}"


def etiqueta_registro(nombre, identificador):

    if identificador is None:
        return "Sin asignar"

    return f"{nombre} (#{identificador})"

def construir_consultas(datos):

    # INMUEBLES Y DEPENDENCIAS

    inmuebles = Inmueble.objects.activos().filter(
        id_propietario__activo=True,
        id_oficina_gestion__activo=True
    ).filter(
        Q(id_oficina_llaves__isnull=True)
        | Q(id_oficina_llaves__activo=True)
    ).filter(
        Q(id_zona__isnull=True)
        | Q(id_zona__activo=True)
    )

    filtros_inmueble = {
        "tipo_inmueble": "tipo",
        "zona": "id_zona",
        "oficina": "id_oficina_gestion",
        "propietario": "id_propietario",
    }

    for clave, campo in filtros_inmueble.items():

        if datos.get(clave):

            inmuebles = inmuebles.filter(**{
                campo: datos[clave]
            })

    if datos.get("referencia"):

        inmuebles = inmuebles.filter(
            referencia__icontains=datos["referencia"]
        )

    # OFERTAS

    ofertas = Oferta.objects.activos()

    modalidad = datos.get("modalidad")
    minimo = datos.get("precio_min")
    maximo = datos.get("precio_max")

    if modalidad:

        ofertas = ofertas.filter(
            modalidad=modalidad
        )

    if minimo is not None or maximo is not None:

        ofertas = ofertas.filter(
            a_convenir=False,
            precio__isnull=False
        )

    if minimo is not None:

        ofertas = ofertas.filter(
            precio__gte=minimo
        )

    if maximo is not None:

        ofertas = ofertas.filter(
            precio__lte=maximo
        )

    if (
        modalidad
        or minimo is not None
        or maximo is not None
    ):

        inmuebles = inmuebles.filter(
            pk__in=ofertas.values("id_inmueble_id")
        )

    ofertas = ofertas.filter(
        id_inmueble_id__in=inmuebles.values("pk")
    )

    ofertas_con_precio = ofertas.filter(
        a_convenir=False,
        precio__isnull=False
    )

    # PROPIETARIOS

    propietarios = Propietario.objects.activos()

    if datos.get("propietario"):

        propietarios = propietarios.filter(
            pk=datos["propietario"].pk
        )

    if (
        any(datos.get(c) for c in (
            "tipo_inmueble",
            "zona",
            "oficina",
            "referencia",
            "modalidad",
        ))
        or minimo is not None
        or maximo is not None
    ):

        propietarios = propietarios.filter(
            pk__in=inmuebles.values("id_propietario_id")
        )

    # CLIENTES

    clientes = Cliente.objects.activos()

    if datos.get("cliente"):

        clientes = clientes.filter(
            pk=datos["cliente"].pk
        )

    if datos.get("usuario"):

        clientes = clientes.filter(
            usuario_id=datos["usuario"].pk
        )

    # USUARIOS

    usuarios = Usuario.objects.filter(
        is_active=True
    ).filter(
        Q(perfil_cliente__isnull=True)
        | Q(perfil_cliente__activo=True)
    )

    if datos.get("usuario"):

        usuarios = usuarios.filter(
            pk=datos["usuario"].pk
        )

    if datos.get("cliente"):

        usuarios = usuarios.filter(
            perfil_cliente__pk=datos["cliente"].pk
        )

    # FILTRO POR NOMBRE DE PERSONA

    nombre = datos.get("nombre_persona")

    if nombre:

        propietarios = propietarios.filter(
            nombre__icontains=nombre
        )

        clientes = clientes.filter(
            nombre__icontains=nombre
        )

        for palabra in nombre.split():

            usuarios = usuarios.filter(
                Q(first_name__icontains=palabra)
                | Q(last_name__icontains=palabra)
                | Q(username__icontains=palabra)
            )

    # VISITAS

    visitas = Visita.objects.activos().filter(
        id_inmueble_id__in=inmuebles.values("pk"),
        id_cliente_id__in=clientes.values("pk")
    )

    inicio = datos.get("fecha_inicio")
    fin = datos.get("fecha_fin")

    visitas = filtrar_fechas(
        visitas,
        "fecha_hora",
        inicio,
        fin
    )

    usuarios = filtrar_fechas(
        usuarios,
        "date_joined",
        inicio,
        fin
    )

    return {
        "inmuebles": inmuebles,

        "ofertas": ofertas,

        "precios": ofertas_con_precio,

        "propietarios": propietarios,

        "clientes": clientes,

        "usuarios": usuarios,

        "visitas_todas": visitas,

        "visitas": visitas.filter(
            estado__in=[
                "CONFIRMADA",
                "REALIZADA",
            ]
        ),
    }


def resultado_numero(clave, valor):

    return {
        "clave": clave,
        "titulo": TITULOS_INDICADORES[clave],
        "tipo": "numero",
        "valor": valor,
        "columnas": [],
        "filas": [],
        "barras": [],
    }


def resultado_tabla(
    clave,
    columnas,
    filas,
    grafico=False
):

    filas = list(filas)

    barras = []

    if grafico and filas:

        maximo = max(
            fila[-1] for fila in filas
        ) or 1

        barras = [
            {
                "etiqueta": fila[0],
                "valor": fila[-1],
                "maximo": maximo,
            }
            for fila in filas
        ]

    return {
        "clave": clave,
        "titulo": TITULOS_INDICADORES[clave],
        "tipo": "tabla",
        "valor": None,
        "columnas": columnas,
        "filas": filas,
        "barras": barras,
    }


def distribucion(
    clave,
    queryset,
    campos,
    etiqueta,
    columna,
    orden="desc",
    limite=None
):

    orden_cantidad = (
        "-cantidad"
        if orden == "desc"
        else "cantidad"
    )

    grupos = (
        queryset.order_by()
        .values(*campos)
        .annotate(cantidad=Count("pk"))
        .order_by(orden_cantidad, *campos)
    )

    if limite is not None:

        grupos = grupos[:limite]

    filas = [
        [
            etiqueta(grupo),
            grupo["cantidad"]
        ]
        for grupo in grupos
    ]

    return resultado_tabla(
        clave,
        [columna, "Cantidad"],
        filas,
        grafico=True
    )


def visitas_por_periodo(visitas, agrupacion):

    conteos = Counter()

    fechas = visitas.order_by().values_list(
        "fecha_hora",
        flat=True
    ).iterator(chunk_size=2000)

    for fecha in fechas:

        dia = timezone.localtime(fecha).date()

        if agrupacion == "semana":

            dia -= timedelta(
                days=dia.weekday()
            )

        elif agrupacion == "quincena":

            dia = dia.replace(
                day=1 if dia.day <= 15 else 16
            )

        elif agrupacion == "mes":

            dia = dia.replace(day=1)

        conteos[dia] += 1

    filas = [
        [dia.isoformat(), cantidad]
        for dia, cantidad in sorted(conteos.items())
    ]

    return resultado_tabla(
        "visitas_periodo",
        ["Inicio del intervalo", "Visitas"],
        filas,
        grafico=True
    )


def contar_roles(usuarios):

    administradores = usuarios.filter(
        Q(is_superuser=True)
        | Q(groups__name="Administrador")
    ).distinct()

    vendedores = (
        usuarios.filter(
            is_superuser=False,
            groups__name="Vendedor"
        )
        .exclude(groups__name="Administrador")
        .distinct()
    )

    clientes = (
        usuarios.filter(
            is_superuser=False,
            groups__name="Cliente"
        )
        .exclude(
            groups__name__in=[
                "Administrador",
                "Vendedor",
            ]
        )
        .distinct()
    )

    cantidades = {
        "Administrador": administradores.count(),
        "Vendedor": vendedores.count(),
        "Cliente": clientes.count(),
    }

    cantidades["Sin rol reconocido"] = (
        usuarios.count()
        - sum(cantidades.values())
    )

    return cantidades


def precios_extremos(precios):

    grupos = (
        precios.order_by()
        .values("modalidad")
        .annotate(
            minimo=Min("precio"),
            maximo=Max("precio"),
        )
        .order_by("modalidad")
    )

    filas = [
        [
            MODALIDADES[g["modalidad"]],
            formato_precio(g["minimo"]),
            formato_precio(g["maximo"]),
        ]
        for g in grupos
    ]

    return resultado_tabla(
        "precios_extremos",
        ["Modalidad", "Precio mínimo", "Precio máximo"],
        filas
    )


def precios_agrupados(clave, precios):

    if clave == "precios_tipo":

        campos = ["id_inmueble__tipo"]

        def obtener_nombre(grupo):

            return TIPOS[grupo["id_inmueble__tipo"]]

        columna = "Tipo"

    else:

        campos = [
            "id_inmueble__id_zona_id",
            "id_inmueble__id_zona__nombre",
        ]

        def obtener_nombre(grupo):

            return etiqueta_registro(
                grupo["id_inmueble__id_zona__nombre"],
                grupo["id_inmueble__id_zona_id"]
            )

        columna = "Zona"

    grupos = (
        precios.order_by()
        .values("modalidad", *campos)
        .annotate(
            promedio=Avg("precio"),
            cantidad=Count("pk")
        )
        .order_by("modalidad", *campos)
    )

    filas = [
        [
            obtener_nombre(g),
            MODALIDADES[g["modalidad"]],
            formato_precio(g["promedio"]),
            g["cantidad"],
        ]
        for g in grupos
    ]

    return resultado_tabla(
        clave,
        [columna, "Modalidad", "Promedio", "Ofertas"],
        filas
    )


def ranking_precios(clave, precios, limite):

    sentido = (
        "-precio"
        if clave == "top_precios"
        else "precio"
    )

    filas = []

    for modalidad, nombre in MODALIDADES.items():

        registros = (
            precios.filter(modalidad=modalidad)
            .select_related("id_inmueble")
            .order_by(sentido, "pk")[:limite]
        )

        for posicion, oferta in enumerate(
            registros,
            start=1
        ):

            filas.append([
                posicion,
                oferta.id_inmueble.referencia,
                nombre,
                formato_precio(oferta.precio),
            ])

    return resultado_tabla(
        clave,
        ["Posición", "Inmueble", "Modalidad", "Precio"],
        filas
    )


def calcular_indicador(clave, consultas, datos):

    inmuebles = consultas["inmuebles"]
    ofertas = consultas["ofertas"]
    precios = consultas["precios"]
    propietarios = consultas["propietarios"]
    clientes = consultas["clientes"]
    usuarios = consultas["usuarios"]
    visitas = consultas["visitas"]
    visitas_todas = consultas["visitas_todas"]

    estados_indicadores = {
        "visitas_pendientes": "PENDIENTE",
        "visitas_confirmadas": "CONFIRMADA",
        "visitas_realizadas": "REALIZADA",
        "visitas_canceladas": "CANCELADA",
    }

    if clave in estados_indicadores:
        cantidad = visitas_todas.filter(
            estado=estados_indicadores[clave]
        ).count()

        return resultado_numero(
            clave,
            cantidad
        )

    if clave == "visitas_estado":
        grupos = (
            visitas_todas.order_by()
            .values("estado")
            .annotate(cantidad=Count("pk"))
        )

        cantidades = {
            grupo["estado"]: grupo["cantidad"]
            for grupo in grupos
        }

        filas = [
            [
                etiqueta,
                cantidades.get(estado, 0)
            ]
            for estado, etiqueta in ESTADOS_VISITA
        ]

        filas.sort(
            key=lambda fila: fila[1],
            reverse=(datos["orden"] == "desc")
        )

        return resultado_tabla(
            clave,
            ["Estado", "Cantidad"],
            filas,
            grafico=True
        )

    orden = datos["orden"]
    limite = datos["limite"]

    # ========================================================
    # INDICADORES NUMÉRICOS GENERALES
    # ========================================================

    totales = {
        "total_inmuebles": inmuebles,
        "total_propietarios": propietarios,
        "total_clientes": clientes,
        "total_usuarios": usuarios,
        "total_visitas": visitas,
    }

    if clave in totales:

        return resultado_numero(
            clave,
            totales[clave].count()
        )

    tipos = {
        "total_pisos": "PISO",
        "total_casas": "CASA",
        "total_villas": "VILLA",
        "total_locales": "LOCAL",
    }

    if clave in tipos:

        return resultado_numero(
            clave,
            inmuebles.filter(
                tipo=tipos[clave]
            ).count()
        )

    # ========================================================
    # INMUEBLES POR MODALIDAD
    # ========================================================

    if clave in (
        "inmuebles_venta",
        "inmuebles_alquiler"
    ):

        modalidad = (
            "VENTA"
            if clave == "inmuebles_venta"
            else "ALQUILER"
        )

        cantidad = (
            ofertas.filter(modalidad=modalidad)
            .order_by()
            .values("id_inmueble_id")
            .distinct()
            .count()
        )

        return resultado_numero(clave, cantidad)

    # ========================================================
    # DISTRIBUCIONES DE INMUEBLES
    # ========================================================

    if clave == "inmuebles_tipo":

        return distribucion(
            clave,
            inmuebles,
            ["tipo"],
            lambda g: TIPOS[g["tipo"]],
            "Tipo",
            orden
        )

    if clave == "inmuebles_zona":

        return distribucion(
            clave,
            inmuebles,
            ["id_zona_id", "id_zona__nombre"],
            lambda g: etiqueta_registro(
                g["id_zona__nombre"],
                g["id_zona_id"]
            ),
            "Zona",
            orden
        )

    if clave == "inmuebles_oficina":

        return distribucion(
            clave,
            inmuebles,
            [
                "id_oficina_gestion_id",
                "id_oficina_gestion__nombre",
            ],
            lambda g: etiqueta_registro(
                g["id_oficina_gestion__nombre"],
                g["id_oficina_gestion_id"]
            ),
            "Oficina",
            orden
        )

    if clave in (
        "inmuebles_propietario",
        "top_propietarios"
    ):

        registros = inmuebles.filter(
            id_propietario_id__in=(
                propietarios.values("pk")
            )
        )

        return distribucion(
            clave,
            registros,
            [
                "id_propietario_id",
                "id_propietario__nombre",
            ],
            lambda g: etiqueta_registro(
                g["id_propietario__nombre"],
                g["id_propietario_id"]
            ),
            "Propietario",
            orden,
            limite if clave == "top_propietarios" else None
        )

    # ========================================================
    # USUARIOS
    # ========================================================

    if clave in (
        "usuarios_rol",
        "total_administradores",
        "total_vendedores",
        "total_usuarios_cliente",
    ):

        roles = contar_roles(usuarios)

        if clave == "usuarios_rol":

            filas = sorted(
                roles.items(),
                key=lambda x: x[1],
                reverse=(orden == "desc")
            )

            return resultado_tabla(
                clave,
                ["Rol", "Usuarios"],
                filas,
                grafico=True
            )

        nombres_roles = {
            "total_administradores": "Administrador",
            "total_vendedores": "Vendedor",
            "total_usuarios_cliente": "Cliente",
        }

        return resultado_numero(
            clave,
            roles[nombres_roles[clave]]
        )

    # ========================================================
    # VISITAS
    # ========================================================

    if clave == "visitas_periodo":

        return visitas_por_periodo(
            visitas,
            datos["agrupacion"]
        )

    if clave in (
        "visitas_inmueble",
        "top_inmuebles"
    ):

        return distribucion(
            clave,
            visitas,
            [
                "id_inmueble_id",
                "id_inmueble__referencia"
            ],
            lambda g: g["id_inmueble__referencia"],
            "Inmueble",
            orden,
            limite if clave == "top_inmuebles" else None
        )

    if clave in (
        "visitas_cliente",
        "top_clientes"
    ):

        return distribucion(
            clave,
            visitas,
            [
                "id_cliente_id",
                "id_cliente__nombre",
            ],
            lambda g: etiqueta_registro(
                g["id_cliente__nombre"],
                g["id_cliente_id"]
            ),
            "Cliente",
            orden,
            limite if clave == "top_clientes" else None
        )

    if clave == "visitas_zona":

        return distribucion(
            clave,
            visitas,
            [
                "id_inmueble__id_zona_id",
                "id_inmueble__id_zona__nombre",
            ],
            lambda g: etiqueta_registro(
                g["id_inmueble__id_zona__nombre"],
                g["id_inmueble__id_zona_id"]
            ),
            "Zona",
            orden
        )

    # ========================================================
    # OFERTAS
    # ========================================================

    if clave in (
        "ofertas_venta",
        "ofertas_alquiler"
    ):

        modalidad = (
            "VENTA"
            if clave == "ofertas_venta"
            else "ALQUILER"
        )

        return resultado_numero(
            clave,
            ofertas.filter(
                modalidad=modalidad
            ).count()
        )

    if clave in (
        "promedio_venta",
        "promedio_alquiler"
    ):

        modalidad = (
            "VENTA"
            if clave == "promedio_venta"
            else "ALQUILER"
        )

        promedio = (
            precios.filter(modalidad=modalidad)
            .aggregate(valor=Avg("precio"))
            ["valor"]
        )

        return resultado_numero(
            clave,
            formato_precio(promedio)
        )

    if clave == "precios_extremos":

        return precios_extremos(precios)

    if clave in (
        "precios_tipo",
        "precios_zona"
    ):

        return precios_agrupados(
            clave,
            precios
        )

    if clave in (
        "top_precios",
        "menores_precios"
    ):

        return ranking_precios(
            clave,
            precios,
            limite
        )

    raise ValidationError(
        "El indicador seleccionado no es válido."
    )


def preparar_parametros(datos):

    parametros = {
        "Periodo": dict(PERIODOS)[datos["periodo"]],
        "Orden por cantidad": (
            "Descendente"
            if datos["orden"] == "desc"
            else "Ascendente"
        ),
        "Límite de rankings": datos["limite"],
        "Agrupación de visitas": datos["agrupacion"],
        "Criterio temporal": (
            "Fecha programada de visitas y fecha "
            "de registro de usuarios. Los demás "
            "indicadores reflejan el estado actual."
        ),
        "Criterio de precios": (
            "Se excluyen precios a convenir y "
            "valores sin registrar."
        ),
    }
    parametros["Criterio de visitas"] = (
        "Los indicadores generales de visitas incluyen "
        "visitas confirmadas y realizadas. Los indicadores "
        "por estado incluyen todas las visitas activas "
        "con dependencias activas. Las fechas corresponden "
        "a la programación de las visitas."
    )

    if datos.get("tipo_inmueble"):

        parametros["Tipo de inmueble"] = (
            TIPOS[datos["tipo_inmueble"]]
        )

    if datos.get("modalidad"):

        parametros["Modalidad"] = (
            MODALIDADES[datos["modalidad"]]
        )

    for campo, etiqueta in (
        ("zona", "Zona"),
        ("oficina", "Oficina de gestión"),
        ("propietario", "Propietario"),
        ("cliente", "Cliente"),
    ):

        registro = datos.get(campo)

        if registro:

            parametros[etiqueta] = etiqueta_registro(
                registro.nombre,
                registro.pk
            )

    if datos.get("usuario"):

        usuario = datos["usuario"]

        parametros["Usuario"] = (
            f"{usuario.username} (#{usuario.pk})"
        )

    for campo, etiqueta in (
        ("nombre_persona", "Nombre"),
        ("referencia", "Referencia"),
    ):

        if datos.get(campo):

            parametros[etiqueta] = datos[campo]

    for campo, etiqueta in (
        ("precio_min", "Precio mínimo"),
        ("precio_max", "Precio máximo"),
    ):

        if datos.get(campo) is not None:

            parametros[etiqueta] = formato_precio(
                datos[campo]
            )

    for campo, etiqueta in (
        ("fecha_inicio", "Fecha inicial"),
        ("fecha_fin", "Fecha final"),
    ):

        if datos.get(campo):

            parametros[etiqueta] = (
                datos[campo].isoformat()
            )

    return parametros


@transaction.atomic
def generar_reporte(datos, administrador):

    if not administrador.is_active:

        raise ValidationError(
            "La cuenta administradora está desactivada."
        )

    indicadores = list(dict.fromkeys(
        datos["indicadores"]
    ))

    if not indicadores:

        raise ValidationError(
            "Selecciona al menos un indicador."
        )

    if any(
        clave not in TITULOS_INDICADORES
        for clave in indicadores
    ):

        raise ValidationError(
            "Existe un indicador no permitido."
        )

    consultas = construir_consultas(datos)

    resultados = [
        calcular_indicador(
            clave,
            consultas,
            datos
        )
        for clave in indicadores
    ]

    return Reporte.objects.create(
        nombre=datos["nombre"],
        usuario=administrador,
        responsable=(
            administrador.get_full_name()
            or administrador.username
        ),
        periodo=datos["periodo"],
        fecha_inicio=datos["fecha_inicio"],
        fecha_fin=datos["fecha_fin"],
        indicadores=indicadores,
        parametros=preparar_parametros(datos),
        resultados=resultados,
        activo=True
    )


@transaction.atomic
def desactivar_reporte(reporte_id):

    reporte = (
        Reporte.objects.select_for_update()
        .get(pk=reporte_id)
    )

    if not reporte.activo:

        raise ValidationError(
            "El reporte ya está desactivado."
        )

    reporte.desactivar()

    return reporte


@transaction.atomic
def reactivar_reporte(reporte_id):

    reporte = (
        Reporte.objects.select_for_update()
        .get(pk=reporte_id)
    )

    if reporte.activo:

        raise ValidationError(
            "El reporte ya está activo."
        )

    reporte.reactivar()

    return reporte


