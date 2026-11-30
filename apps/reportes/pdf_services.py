from io import BytesIO
from uuid import uuid4
from xml.sax.saxutils import escape

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm

from reportlab.graphics.shapes import (
    Drawing,
    Rect,
)

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    TableStyle,
    LongTable,
)

from .models import Reporte


AZUL = colors.HexColor("#17365d")
GRIS = colors.HexColor("#64748b")
GRIS_CLARO = colors.HexColor("#e2e8f0")


def texto_seguro(valor):

    texto = str(valor)

    texto = "".join(
        caracter
        for caracter in texto
        if caracter in "\n\t" or ord(caracter) >= 32
    )

    return escape(texto).replace("\n", "<br/>")


def parrafo(valor, estilo):

    return Paragraph(
        texto_seguro(valor),
        estilo
    )


def encabezado_pagina(canvas, documento):

    ancho, alto = A4

    canvas.saveState()

    canvas.setFillColor(AZUL)
    canvas.setFont("Helvetica-Bold", 10)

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

    canvas.setFillColor(GRIS)
    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        1.8 * cm,
        1 * cm,
        "Informe administrativo"
    )

    canvas.drawRightString(
        ancho - 1.8 * cm,
        1 * cm,
        f"Página {documento.page}"
    )

    canvas.restoreState()


def construir_tabla(columnas, filas, ancho, estilos):

    contenido = [
        [
            parrafo(columna, estilos["Normal"])
            for columna in columnas
        ]
    ]

    contenido.extend([
        [
            parrafo(valor, estilos["Normal"])
            for valor in fila
        ]
        for fila in filas
    ])

    tabla = LongTable(
        contenido,
        colWidths=[
            ancho / len(columnas)
        ] * len(columnas),
        repeatRows=1,
        splitInRow=1
    )

    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GRIS_CLARO),

        ("GRID", (0, 0), (-1, -1), 0.4, GRIS_CLARO),

        ("VALIGN", (0, 0), (-1, -1), "TOP"),

        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#f8fafc"),
        ]),

        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    return tabla


def agregar_grafico(contenido, barras, ancho, estilos):

    if not barras:
        return

    contenido.append(
        parrafo("Representación gráfica", estilos["Heading3"])
    )

    ancho_barra = ancho - 20

    for barra in barras[:20]:

        contenido.append(
            parrafo(
                f"{barra['etiqueta']}: {barra['valor']}",
                estilos["Normal"]
            )
        )

        proporcion = (
            barra["valor"] / barra["maximo"]
        )

        dibujo = Drawing(ancho_barra, 15)

        dibujo.add(Rect(
            0, 2, ancho_barra, 10,
            fillColor=GRIS_CLARO,
            strokeColor=None
        ))

        dibujo.add(Rect(
            0, 2, ancho_barra * proporcion, 10,
            fillColor=AZUL,
            strokeColor=None
        ))

        contenido.append(dibujo)
        contenido.append(Spacer(1, 4))

    if len(barras) > 20:

        contenido.append(
            parrafo(
                "Se muestran las primeras 20 barras. "
                "La tabla contiene todos los resultados.",
                estilos["Normal"]
            )
        )


def construir_pdf(reporte):

    buffer = BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=2.2 * cm,
        bottomMargin=1.8 * cm,
        title=reporte.nombre,
        author=reporte.responsable
    )

    estilos = getSampleStyleSheet()

    estilos["Title"].textColor = AZUL
    estilos["Heading2"].textColor = AZUL
    estilos["Normal"].fontSize = 9
    estilos["Normal"].leading = 13

    contenido = []

    contenido.append(
        parrafo(reporte.nombre, estilos["Title"])
    )

    fecha = timezone.localtime(
        reporte.fecha_generacion
    ).strftime("%d/%m/%Y %H:%M")

    metadatos = [
        ["Identificador", reporte.pk],
        ["Responsable", reporte.responsable],
        ["Generado", fecha],
        ["Periodo", reporte.get_periodo_display()],
        [
            "Rango consultado",
            f"{reporte.fecha_inicio} — {reporte.fecha_fin}"
            if reporte.fecha_inicio and reporte.fecha_fin
            else "Todos los registros"
        ],
    ]

    contenido.append(
        construir_tabla(
            ["Información", "Valor"],
            metadatos,
            documento.width,
            estilos
        )
    )

    contenido.append(Spacer(1, 14))

    contenido.append(
        parrafo("Parámetros y filtros", estilos["Heading2"])
    )

    contenido.append(
        construir_tabla(
            ["Parámetro", "Valor"],
            list(reporte.parametros.items()),
            documento.width,
            estilos
        )
    )

    for resultado in reporte.resultados:

        contenido.append(Spacer(1, 18))

        contenido.append(
            parrafo(
                resultado["titulo"],
                estilos["Heading2"]
            )
        )

        if resultado["tipo"] == "numero":

            contenido.append(
                parrafo(
                    resultado["valor"],
                    estilos["Heading1"]
                )
            )

        elif resultado["filas"]:

            contenido.append(
                construir_tabla(
                    resultado["columnas"],
                    resultado["filas"],
                    documento.width,
                    estilos
                )
            )

            agregar_grafico(
                contenido,
                resultado["barras"],
                documento.width,
                estilos
            )

        else:

            contenido.append(
                parrafo(
                    "No se encontraron resultados.",
                    estilos["Normal"]
                )
            )

    contenido.append(Spacer(1, 18))

    contenido.append(
        parrafo(
            "Este documento reproduce los resultados "
            "almacenados en el reporte original.",
            estilos["Normal"]
        )
    )

    documento.build(
        contenido,
        onFirstPage=encabezado_pagina,
        onLaterPages=encabezado_pagina
    )

    return buffer.getvalue()


def guardar_pdf_reporte(reporte_id):

    archivo_nuevo = None
    almacenamiento = None

    try:

        with transaction.atomic():

            reporte = (
                Reporte.objects.select_for_update()
                .get(pk=reporte_id)
            )

            if not reporte.activo:

                raise ValidationError(
                    "No puedes generar el PDF de un "
                    "reporte desactivado."
                )

            almacenamiento = reporte.archivo_pdf.storage

            if (
                reporte.archivo_pdf
                and almacenamiento.exists(
                    reporte.archivo_pdf.name
                )
            ):

                return reporte

            contenido = construir_pdf(reporte)

            nombre = (
                f"reporte_{reporte.pk}_"
                f"{uuid4().hex}.pdf"
            )

            reporte.archivo_pdf.save(
                nombre,
                ContentFile(contenido),
                save=False
            )

            archivo_nuevo = reporte.archivo_pdf.name

            reporte.fecha_pdf = timezone.now()

            reporte.save(update_fields=[
                "archivo_pdf",
                "fecha_pdf",
            ])

        return reporte

    except Exception:

        if archivo_nuevo and almacenamiento:

            almacenamiento.delete(archivo_nuevo)

        raise

