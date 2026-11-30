from django.urls import path

from . import views


app_name = "reportes"


urlpatterns = [

    path(
        "",
        views.listado,
        name="listado"
    ),

    path(
        "generar/",
        views.generar,
        name="generar"
    ),

    path(
        "<int:reporte_id>/",
        views.resultado,
        name="resultado"
    ),

    path(
        "<int:reporte_id>/guardar-pdf/",
        views.guardar_pdf,
        name="guardar_pdf"
    ),

    path(
        "<int:reporte_id>/pdf/",
        views.consultar_pdf,
        name="ver_pdf"
    ),

    path(
        "<int:reporte_id>/pdf/descargar/",
        views.consultar_pdf,
        {"descargar": True},
        name="descargar_pdf"
    ),

    path(
        "<int:reporte_id>/desactivar/",
        views.desactivar,
        name="desactivar"
    ),

]
