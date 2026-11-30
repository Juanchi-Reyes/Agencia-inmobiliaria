import logging

from django.contrib import messages
from django.contrib.auth.decorators import permission_required

from django.core.exceptions import ValidationError
from django.core.paginator import Paginator

from django.db import DatabaseError
from django.db.models import Q

from django.http import FileResponse, Http404

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)

from django.views.decorators.cache import never_cache

from django.views.decorators.http import (
    require_GET,
    require_POST,
    require_http_methods,
)

from apps.cuentas.decorators import rol_requerido

from .models import Reporte

from .forms import (
    ReporteForm,
    HistorialReporteForm,
)

from .services import (
    generar_reporte,
    desactivar_reporte,
    filtrar_fechas,
)

from .pdf_services import guardar_pdf_reporte


logger = logging.getLogger(__name__)


# ============================================================
# GENERAR REPORTE
# ============================================================

@rol_requerido("Administrador")
@permission_required(
    ("reportes.add_reporte", "reportes.view_reporte"),
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
def generar(request):

    formulario = ReporteForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and formulario.is_valid():

        try:

            reporte = generar_reporte(
                formulario.cleaned_data,
                request.user
            )

        except ValidationError as error:

            formulario.add_error(
                None,
                " ".join(error.messages)
            )

        except DatabaseError:

            logger.exception("Error al generar reporte")

            formulario.add_error(
                None,
                "No fue posible generar el reporte."
            )

        else:

            messages.success(
                request,
                "Reporte generado y guardado en el historial."
            )

            return redirect(
                "reportes:resultado",
                reporte_id=reporte.pk
            )

    return render(
        request,
        "reportes/generar.html",
        {"formulario": formulario}
    )


# ============================================================
# RESULTADOS
# ============================================================

@rol_requerido("Administrador")
@permission_required(
    "reportes.view_reporte",
    raise_exception=True
)
@require_GET
@never_cache
def resultado(request, reporte_id):

    reporte = get_object_or_404(
        Reporte.objects.activos(),
        pk=reporte_id
    )

    return render(
        request,
        "reportes/resultado.html",
        {"reporte": reporte}
    )


# ============================================================
# HISTORIAL
# ============================================================

@rol_requerido("Administrador")
@permission_required(
    "reportes.view_reporte",
    raise_exception=True
)
@require_GET
@never_cache
def listado(request):

    formulario = HistorialReporteForm(
        request.GET
    )

    registros = (
        Reporte.objects.activos()
        .select_related("usuario")
        .defer(
            "resultados",
            "parametros",
            "indicadores"
        )
        .order_by("-fecha_generacion", "-pk")
    )

    if formulario.is_valid():

        datos = formulario.cleaned_data

        busqueda = datos.get("q")

        if busqueda:

            filtro = (
                Q(nombre__icontains=busqueda)
                | Q(responsable__icontains=busqueda)
                | Q(usuario__username__icontains=busqueda)
            )

            if (
                busqueda.isascii()
                and busqueda.isdigit()
                and len(busqueda) <= 19
                and int(busqueda) <= 9223372036854775807
            ):

                filtro |= Q(pk=int(busqueda))

            registros = registros.filter(filtro)

        if datos.get("periodo"):

            registros = registros.filter(
                periodo=datos["periodo"]
            )

        if datos.get("estado_pdf") == "generado":

            registros = registros.exclude(
                archivo_pdf=""
            )

        elif datos.get("estado_pdf") == "pendiente":

            registros = registros.filter(
                archivo_pdf=""
            )

        registros = filtrar_fechas(
            registros,
            "fecha_generacion",
            datos.get("desde"),
            datos.get("hasta")
        )

    else:

        registros = registros.none()

    pagina = Paginator(
        registros,
        10
    ).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "reportes/listado.html",
        {
            "formulario": formulario,
            "reportes": pagina,
        }
    )


# ============================================================
# GUARDAR PDF
# ============================================================

@rol_requerido("Administrador")
@permission_required(
    ("reportes.view_reporte", "reportes.change_reporte"),
    raise_exception=True
)
@require_POST
def guardar_pdf(request, reporte_id):

    get_object_or_404(
        Reporte.objects.activos(),
        pk=reporte_id
    )

    try:

        guardar_pdf_reporte(reporte_id)

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except Exception:

        logger.exception(
            "Error al guardar PDF del reporte %s",
            reporte_id
        )

        messages.error(
            request,
            "No fue posible guardar el PDF. "
            "Revisa el registro de errores del servidor."
        )

    else:

        messages.success(
            request,
            "El PDF está guardado y disponible."
        )

    return redirect(
        "reportes:resultado",
        reporte_id=reporte_id
    )


# ============================================================
# VISUALIZAR Y DESCARGAR PDF
# ============================================================

@rol_requerido("Administrador")
@permission_required(
    "reportes.view_reporte",
    raise_exception=True
)
@require_GET
@never_cache
def consultar_pdf(
    request,
    reporte_id,
    descargar=False
):

    reporte = get_object_or_404(
        Reporte.objects.activos(),
        pk=reporte_id
    )

    if not reporte.archivo_pdf:

        raise Http404(
            "El reporte aún no tiene un PDF."
        )

    try:

        archivo = reporte.archivo_pdf.open("rb")

    except OSError as error:

        raise Http404(
            "El archivo PDF no está disponible."
        ) from error

    return FileResponse(
        archivo,
        content_type="application/pdf",
        as_attachment=descargar,
        filename=f"reporte_{reporte.pk}.pdf"
    )


# ============================================================
# DESACTIVAR REPORTE
# ============================================================

@rol_requerido("Administrador")
@permission_required(
    ("reportes.view_reporte", "reportes.delete_reporte"),
    raise_exception=True
)
@require_POST
def desactivar(request, reporte_id):

    try:

        desactivar_reporte(reporte_id)

    except Reporte.DoesNotExist:

        messages.error(
            request,
            "El reporte solicitado no existe."
        )

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible desactivar el reporte."
        )

    else:

        messages.success(
            request,
            "Reporte desactivado. Su información "
            "y su PDF permanecen almacenados."
        )

    return redirect("reportes:listado")

