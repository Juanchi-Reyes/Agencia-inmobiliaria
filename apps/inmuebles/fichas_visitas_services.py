import logging

from io import BytesIO
from xml.sax.saxutils import escape

from django.core.exceptions import ValidationError
from django.db.models import Exists, OuterRef
from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm

from reportlab.platypus import Image as ImagenPDF
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    LongTable,
    TableStyle,
)

from .models import (
    FichaVisita,
    Oferta,
    InmuebleCaracteristica,
    ViviendaEstancia,
)

from .imagenes_services import obtener_fotografia_pdf


logger = logging.getLogger(__name__)

AZUL = colors.HexColor("#17365d")
GRIS = colors.HexColor("#64748b")
GRIS_CLARO = colors.HexColor("#e2e8f0")
FONDO = colors.HexColor("#f8fafc")

ESTADOS_CON_FICHA = (
    "CONFIRMADA",
    "REALIZADA",
)

MAXIMO_PDF = 2 * 1024 * 1024


# ============================================================
# FORMATEAR INFORMACIÓN
# ============================================================

def texto_seguro(valor):

    if valor is None or valor == "":

        valor = "No registrado"

    texto = "".join(
        caracter
        for caracter in str(valor)
        if caracter in "\n\t" or caracter.isprintable()
    )

    return escape(texto).replace(
        "\n",
        "<br/>"
    )


def parrafo(valor, estilo):

    return Paragraph(
        texto_seguro(valor),
        estilo
    )


def formatear_fecha(fecha):

    return timezone.localtime(
        fecha
    ).strftime("%d/%m/%Y %H:%M")


def formatear_precio(oferta):

    if (
        oferta.a_convenir
        or oferta.precio is None
    ):

        return "A convenir"

    importe = f"{oferta.precio:,.2f}"

    importe = importe.translate(
        str.maketrans(",.", ".,")
    )

    return f"$ {importe} COP"


# ============================================================
# OBTENER DATOS DE LA FICHA
# ============================================================

def obtener_datos_ficha(visita, fecha_emision):

    inmueble = visita.id_inmueble
    cliente = visita.id_cliente

    ofertas = (
        Oferta.objects.activos()
        .filter(id_inmueble_id=inmueble.pk)
        .order_by("modalidad")
    )

    caracteristicas = (
        InmuebleCaracteristica.objects.activos()
        .filter(
            id_inmueble_id=inmueble.pk,
            id_caracteristica__activo=True
        )
        .select_related("id_caracteristica")
        .order_by("id_caracteristica__nombre")
    )

    estancias = (
        ViviendaEstancia.objects.activos()
        .filter(
            id_inmueble_id=inmueble.pk,
            id_estancia__activo=True
        )
        .select_related("id_estancia")
        .order_by("id_estancia__nombre")
    )

    datos = {

        "id_visita": visita.pk,

        "fecha_emision": formatear_fecha(
            fecha_emision
        ),

        "fecha_visita": formatear_fecha(
            visita.fecha_hora
        ),

        "cliente": cliente.nombre,

        "telefono": (
            cliente.telefono or "No registrado"
        ),

        "comentario": (
            visita.comentario or "Sin observaciones"
        ),

        "referencia": inmueble.referencia,

        "fotografia": obtener_fotografia_pdf(
            inmueble.pk
        ),

        "tipo": inmueble.get_tipo_display(),

        "direccion": inmueble.direccion,

        "superficie": (
            f"{inmueble.superficie_m2} m²"
        ),

        "zona": (
            inmueble.id_zona.nombre
            if inmueble.id_zona
            else "Sin zona asignada"
        ),

        "descripcion": (
            inmueble.descripcion
            or "Sin descripción"
        ),

        "ofertas": [
            [
                oferta.get_modalidad_display(),
                formatear_precio(oferta)
            ]
            for oferta in ofertas
        ],

        "caracteristicas": [
            [
                registro.id_caracteristica.nombre,
                registro.detalle or "Incluida"
            ]
            for registro in caracteristicas
        ],

        "estancias": [
            [
                registro.id_estancia.nombre,
                str(registro.cantidad)
            ]
            for registro in estancias
        ],

    }

    return datos


# ============================================================
# ENCABEZADO Y PIE DE PÁGINA
# ============================================================

def encabezado_pagina(canvas, documento):

    ancho, alto = A4

    canvas.saveState()

    canvas.setFillColor(AZUL)

    canvas.setFont("Helvetica-Bold", 11)

    canvas.drawString(
        1.8 * cm,
        alto - 1.2 * cm,
        "AGENCIA INMOBILIARIA"
    )

    canvas.setStrokeColor(GRIS_CLARO)

    canvas.line(
        1.8 * cm,
        alto - 1.5 * cm,
        ancho - 1.8 * cm,
        alto - 1.5 * cm
    )

    canvas.setFont("Helvetica", 9)

    canvas.setFillColor(GRIS)

    canvas.drawString(
        1.8 * cm,
        1 * cm,
        "Ficha de confirmación de visita"
    )

    canvas.drawRightString(
        ancho - 1.8 * cm,
        1 * cm,
        f"Página {documento.page}"
    )

    canvas.restoreState()


# ============================================================
# CREAR TABLAS
# ============================================================

def construir_tabla(
    columnas,
    filas,
    ancho,
    estilos
):

    contenido = [
        [
            parrafo(
                columna,
                estilos["Normal"]
            )
            for columna in columnas
        ]
    ]

    contenido.extend([
        [
            parrafo(
                valor,
                estilos["Normal"]
            )
            for valor in fila
        ]
        for fila in filas
    ])

    tabla = LongTable(

        contenido,

        colWidths=[
            ancho * 0.34,
            ancho * 0.66,
        ],

        repeatRows=1,

        splitInRow=1
    )

    tabla.setStyle(TableStyle([

        (
            "BACKGROUND",
            (0, 0), (-1, 0),
            GRIS_CLARO
        ),

        (
            "GRID",
            (0, 0), (-1, -1),
            0.4,
            GRIS_CLARO
        ),

        (
            "VALIGN",
            (0, 0), (-1, -1),
            "TOP"
        ),

        (
            "ROWBACKGROUNDS",
            (0, 1), (-1, -1),
            [colors.white, FONDO]
        ),

        (
            "TOPPADDING",
            (0, 0), (-1, -1),
            7
        ),

        (
            "BOTTOMPADDING",
            (0, 0), (-1, -1),
            7
        ),

    ]))

    return tabla


# ============================================================
# CONSTRUIR DOCUMENTO PDF
# ============================================================

def construir_pdf_ficha(datos):

    buffer = BytesIO()

    documento = SimpleDocTemplate(

        buffer,

        pagesize=A4,

        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=2.2 * cm,
        bottomMargin=1.8 * cm,

        title=(
            f"Ficha de visita #{datos['id_visita']}"
        ),

        author="Agencia Inmobiliaria"
    )

    estilos = getSampleStyleSheet()

    estilos["Title"].textColor = AZUL
    estilos["Heading2"].textColor = AZUL

    estilos["Normal"].fontSize = 10
    estilos["Normal"].leading = 14

    ancho = documento.width - 12

    contenido = [

        parrafo(
            "Ficha de confirmación de visita",
            estilos["Title"]
        ),

        parrafo(
            f"VISITA #{datos['id_visita']}",
            estilos["Heading2"]
        ),

        parrafo(
            f"Fecha programada: "
            f"{datos['fecha_visita']} "
            f"(hora de Colombia)",
            estilos["Heading2"]
        ),

        Spacer(1, 12),

    ]

    fotografia = datos.get(
        "fotografia"
    )

    if fotografia:

        imagen_pdf = ImagenPDF(
            BytesIO(fotografia)
        )

        proporcion = min(

            ancho / imagen_pdf.imageWidth,

            (6 * cm) / imagen_pdf.imageHeight,

            1

        )

        imagen_pdf.drawWidth = (
            imagen_pdf.imageWidth * proporcion
        )

        imagen_pdf.drawHeight = (
            imagen_pdf.imageHeight * proporcion
        )

        imagen_pdf.hAlign = "CENTER"

        contenido.extend([

            parrafo(
                "Fotografía principal del inmueble",
                estilos["Heading2"]
            ),

            imagen_pdf,

            Spacer(1, 12),

        ])

    secciones = [

        (
            "01. Información de la visita",

            ["Campo", "Información"],

            [
                ["Identificador", datos["id_visita"]],
                ["Cliente", datos["cliente"]],
                ["Teléfono", datos["telefono"]],
                ["Fecha programada", datos["fecha_visita"]],
                ["Fecha de emisión", datos["fecha_emision"]],
                ["Observaciones", datos["comentario"]],
            ]
        ),

        (
            "02. Información del inmueble",

            ["Campo", "Información"],

            [
                ["Referencia", datos["referencia"]],
                ["Tipo", datos["tipo"]],
                ["Dirección", datos["direccion"]],
                ["Superficie", datos["superficie"]],
                ["Zona", datos["zona"]],
                ["Descripción", datos["descripcion"]],
            ]
        ),

        (
            "03. Ofertas comerciales activas",

            ["Modalidad", "Precio"],

            datos["ofertas"]
        ),

        (
            "04. Características del inmueble",

            ["Característica", "Detalle"],

            datos["caracteristicas"]
        ),

        (
            "05. Estancias de la vivienda",

            ["Estancia", "Cantidad"],

            datos["estancias"]
        ),

    ]

    for titulo, columnas, filas in secciones:

        contenido.append(
            parrafo(
                titulo,
                estilos["Heading2"]
            )
        )

        if filas:

            contenido.append(
                construir_tabla(
                    columnas,
                    filas,
                    ancho,
                    estilos
                )
            )

        else:

            contenido.append(
                parrafo(
                    "Sin información registrada.",
                    estilos["Normal"]
                )
            )

        contenido.append(
            Spacer(1, 12)
        )

    contenido.append(
        parrafo(
            "Este documento registra la confirmación "
            "y los datos de la visita al momento "
            "de emisión de la ficha. Consulta el "
            "estado actual en el sistema. "
            "No constituye un contrato comercial "
            "ni acredita que la visita se haya realizado.",
            estilos["Normal"]
        )
    )

    documento.build(

        contenido,

        onFirstPage=encabezado_pagina,

        onLaterPages=encabezado_pagina

    )

    return buffer.getvalue()


# ============================================================
# GUARDAR FICHA EN MARÍA DB
# ============================================================

def guardar_ficha_visita(visita):

    """
    Debe ejecutarse dentro de la misma transacción
    que crea, confirma o actualiza la visita.
    """

    if (
        not visita.activo
        or visita.estado not in ESTADOS_CON_FICHA
    ):

        raise ValidationError(
            "La visita no admite la emisión "
            "de una ficha PDF."
        )

    fecha_emision = timezone.now()

    datos = obtener_datos_ficha(
        visita,
        fecha_emision
    )

    try:

        contenido = construir_pdf_ficha(datos)

    except Exception as error:

        logger.exception(
            "No fue posible construir la ficha "
            "de la visita %s",
            visita.pk
        )

        raise ValidationError(
            "No fue posible generar la ficha PDF. "
            "La operación no fue guardada."
        ) from error

    if (
        not contenido.startswith(b"%PDF-")
        or len(contenido) > MAXIMO_PDF
    ):

        raise ValidationError(
            "El documento generado no es válido "
            "o supera el tamaño permitido."
        )

    ficha, _ = FichaVisita.objects.update_or_create(

        visita_id=visita.pk,

        defaults={

            "archivo_pdf": contenido,

            "fecha_emision": fecha_emision,

        }
    )

    return ficha


# ============================================================
# DISPONIBILIDAD DE FICHAS
# ============================================================

def anotar_ficha_visita(visitas):

    return visitas.annotate(

        ficha_disponible=Exists(

            FichaVisita.objects.filter(

                visita_id=OuterRef("pk"),

                visita__activo=True,

                visita__estado__in=ESTADOS_CON_FICHA

            )

        )

    )