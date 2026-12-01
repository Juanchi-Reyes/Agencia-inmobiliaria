
from io import BytesIO

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import FileResponse
from django.http import Http404

from django.contrib.auth.decorators import (
    login_required,
    permission_required,
)
from django.views.decorators.http import (
    require_GET,
    require_http_methods,
    require_POST,
)
from django.views.decorators.cache import never_cache

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, DatabaseError
from django.db.models import Count, Exists, OuterRef, Prefetch, Q
from django.utils import timezone

from apps.cuentas.decorators import rol_requerido
from apps.cuentas.roles import obtener_rol

from .models import (
    Cliente,
    Inmueble,
    Piso,
    Casa,
    Villa,
    Local,
    Oferta,
    Vivienda,
    ViviendaEstancia,
    InmuebleCaracteristica,
    Propietario,
    Caracteristica,
    Estancia,
    Visita,
    Oficina,
    Zona,
    ESTADOS_VISITA,
)

from .forms import (
    ClienteForm,
    CrearInmuebleForm,
    EditarInmuebleForm,
    OfertaForm,
    PropietarioForm,
    FORMULARIOS_TIPO,
    CaracteristicaCatalogoForm,
    EstanciaCatalogoForm,
    AsignarCaracteristicaForm,
    EditarCaracteristicaAsignadaForm,
    AsignarEstanciaForm,
    EditarEstanciaAsignadaForm,
    VisitaForm,
    VincularUsuarioClienteForm,
    OficinaForm,
    ZonaForm,
    SolicitarVisitaForm,
)
from .forms import BusquedaInmuebleForm

from .busqueda_services import (
    buscar_inmuebles,
    catalogo_activo,
)
from .ubicaciones_services import (
    crear_ubicacion,
    actualizar_ubicacion,
    desactivar_ubicacion,
    inmuebles_asociados,
)
from .clientes_services import (
    crear_cliente,
    actualizar_cliente,
    vincular_usuario,
    desactivar_cliente,
)
from .services import (
    crear_inmueble,
    actualizar_inmueble,
    desactivar_inmueble,
)
from .ofertas_services import (
    crear_oferta,
    actualizar_oferta,
    desactivar_oferta,
)
from .propietarios_services import (
    crear_propietario,
    actualizar_propietario,
    desactivar_propietario,
)
from .atributos_services import (
    asignar_caracteristica,
    actualizar_caracteristica_asignada,
    quitar_caracteristica,
    asignar_estancia,
    actualizar_estancia_asignada,
    quitar_estancia,
    desactivar_caracteristica_catalogo,
    desactivar_estancia_catalogo,
)
from .visitas_services import (
    crear_visita,
    actualizar_visita,
    desactivar_visita,
    ESTADOS_ABIERTOS,
    TRANSICIONES_VISITA,
    obtener_cliente_autenticado,
    solicitar_visita,
    cancelar_visita_cliente,
    cambiar_estado_visita,
    motivo_cambio_estado,
    motivo_cancelacion_cliente,
    motivo_visita_duplicada,
)
from .models import FichaVisita
from .fichas_visitas_services import (
    ESTADOS_CON_FICHA,
    anotar_ficha_visita,
)
from .models import InmuebleImagen

from .forms import (
    CargarImagenesForm,
    EditarImagenForm,
)

from .imagenes_services import (
    MAX_IMAGENES,
    almacenamiento_imagenes,
    registrar_imagenes,
    establecer_imagen_principal,
    actualizar_imagen,
    desactivar_imagen,
    imagenes_activas,
    existe_archivo,
    preparar_portadas,
    obtener_galeria_publica,
)


# ============================================================
# 1. CATÁLOGO PÚBLICO DE INMUEBLES
# ============================================================

def preparar_ofertas_inmuebles(inmuebles):
    """
    Adjunta las ofertas comerciales activas
    a cada inmueble.
    """

    for inmueble in inmuebles:
        ofertas = [
            oferta
            for oferta in inmueble.ofertas_precargadas
            if oferta.activo
        ]

        inmueble.oferta_venta = next(
            (
                oferta for oferta in ofertas
                if oferta.modalidad == "VENTA"
            ),
            None
        )

        inmueble.oferta_alquiler = next(
            (
                oferta for oferta in ofertas
                if oferta.modalidad == "ALQUILER"
            ),
            None
        )

    return inmuebles


@require_GET
def lista_inmuebles(request):

    formulario = BusquedaInmuebleForm(
        request.GET
    )

    if formulario.is_valid():

        inmuebles = buscar_inmuebles(
            formulario.cleaned_data
        )

    else:

        inmuebles = Inmueble.objects.none()

    paginador = Paginator(
        inmuebles,
        9
    )

    pagina = paginador.get_page(
        request.GET.get("page")
    )

    registros = list(
        pagina.object_list
    )

    preparar_ofertas_inmuebles(
        registros
    )
    preparar_portadas(
        registros
    )

    nombres_basicos = [
        "q",
        "tipo",
        "modalidad",
        "zona",
        "orden",
    ]

    nombres_avanzados = [
        "referencia",
        "direccion",
        "precio_min",
        "precio_max",
        "superficie_min",
        "superficie_max",
        "estancia_cantidad",
        "cantidad_min",
    ]

    contexto = {

        "formulario": formulario,

        "campos_basicos": [
            formulario[nombre]
            for nombre in nombres_basicos
        ],

        "campos_avanzados": [
            formulario[nombre]
            for nombre in nombres_avanzados
        ],

        "inmuebles": registros,

        "pagina": pagina,

        "total_resultados": paginador.count,

        "filtros_aplicados": formulario.has_changed(),

    }

    return render(
        request,
        "inmuebles/lista.html",
        contexto
    )


# ============================================================
# 2. LISTADO ADMINISTRATIVO DE INMUEBLES
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
def gestionar_inmuebles(request):
    """
    Muestra el listado administrativo de inmuebles.

    Solo pueden acceder administradores y vendedores
    con el permiso correspondiente.
    """

    if not (
        request.user.is_superuser
        or request.user.groups.filter(
            name__in=["Administrador", "Vendedor"]
        ).exists()
    ):
        raise PermissionDenied

    busqueda = request.GET.get("q", "").strip()
    tipo = request.GET.get("tipo", "").strip()

    inmuebles = Inmueble.objects.activos()

    if busqueda:
        inmuebles = inmuebles.filter(
            Q(referencia__icontains=busqueda)
            | Q(direccion__icontains=busqueda)
        )

    tipos_validos = ["PISO", "CASA", "VILLA", "LOCAL"]

    if tipo in tipos_validos:
        inmuebles = inmuebles.filter(tipo=tipo)
    else:
        tipo = ""

    inmuebles = list(
        inmuebles.prefetch_related(
            Prefetch(
                "oferta_set",
                queryset=(
                    Oferta.objects.activos()
                    .order_by("modalidad")
                ),
                to_attr="ofertas_precargadas"
            )
        ).order_by("referencia")
    )

    preparar_ofertas_inmuebles(inmuebles)

    return render(
        request,
        "inmuebles/gestion/listar.html",
        {
            "inmuebles": inmuebles,
            "busqueda": busqueda,
            "tipo_seleccionado": tipo,
            "puede_desactivar_inmuebles": (
                obtener_rol(request.user) == "Administrador"
                and request.user.has_perm(
                    "inmuebles.delete_inmueble"
                )
            ),
        }
    )


# ============================================================
# 3. REDIRECCIÓN SEGÚN EL ROL
# ============================================================

def redireccion_inmuebles(request):
    """
    Redirige al usuario según su rol:

    Administrador -> Gestión de inmuebles
    Vendedor      -> Gestión de inmuebles
    Cliente       -> Catálogo público
    Visitante     -> Catálogo público
    """

    rol = obtener_rol(request.user)

    if rol in ["Administrador", "Vendedor"]:
        return redirect("inmuebles:gestionar")

    return redirect("inmuebles:lista")


# ============================================================
# 4. PÁGINA PRINCIPAL
# ============================================================

def inicio(request):

    inmuebles_destacados = preparar_portadas(

        catalogo_activo()
        .order_by("-id_inmueble")[:3]

    )

    return render(
        request,
        "inmuebles/index.html",
        {
            "inmuebles_destacados": (
                inmuebles_destacados
            ),
        }
    )


# ============================================================
# 5. REGISTRAR UN NUEVO INMUEBLE
# ============================================================

@login_required
@permission_required(
    "inmuebles.add_inmueble",
    raise_exception=True
)
def registrar_inmueble(request):
    """
    Permite registrar inmuebles de tipo:

    - PISO
    - CASA
    - VILLA
    - LOCAL

    Valida los datos generales y específicos
    antes de ejecutar el guardado transaccional.
    """

    # --------------------------------------------------------
    # 1. Verificar que sea personal interno
    # --------------------------------------------------------

    usuario = request.user

    personal_interno = (
        usuario.is_superuser
        or usuario.groups.filter(
            name__in=["Administrador", "Vendedor"]
        ).exists()
    )

    if not personal_interno:
        raise PermissionDenied

    # --------------------------------------------------------
    # 2. Inicializar variables
    # --------------------------------------------------------

    tipo_seleccionado = ""
    formulario_especifico = None

    # --------------------------------------------------------
    # 3. Procesar el formulario enviado
    # --------------------------------------------------------

    if request.method == "POST":

        formulario = CrearInmuebleForm(request.POST)

        tipo_seleccionado = request.POST.get(
            "tipo", ""
        )

        clase_formulario = FORMULARIOS_TIPO.get(
            tipo_seleccionado
        )

        # Crear formulario específico según el tipo.
        if clase_formulario is not None:

            formulario_especifico = clase_formulario(
                request.POST,
                prefix="especifico"
            )

        # ----------------------------------------------------
        # 4. Validar ambos formularios
        # ----------------------------------------------------

        formulario_valido = formulario.is_valid()

        especifico_valido = (
            formulario_especifico is not None
            and formulario_especifico.is_valid()
        )

        # ----------------------------------------------------
        # 5. Guardar si todos los datos son válidos
        # ----------------------------------------------------

        if formulario_valido and especifico_valido:

            try:

                inmueble = crear_inmueble(
                    formulario,
                    formulario_especifico.cleaned_data
                )

            except ValidationError as error:

                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except (IntegrityError, DatabaseError):

                messages.error(
                    request,
                    "No fue posible registrar el inmueble. "
                    "Verifica que los datos no estén "
                    "duplicados y que las relaciones "
                    "sean válidas."
                )

            else:

                messages.success(
                    request,
                    f"El inmueble {inmueble.referencia} "
                    "se registró correctamente."
                )

                return redirect(
                    "inmuebles:gestionar"
                )

    # --------------------------------------------------------
    # 6. Mostrar formulario vacío (GET)
    # --------------------------------------------------------

    else:

        formulario = CrearInmuebleForm()

    # --------------------------------------------------------
    # 7. Preparar formularios para la plantilla
    # --------------------------------------------------------

    formularios_tipos = {}

    for tipo, clase in FORMULARIOS_TIPO.items():

        # Mantener los datos y errores del formulario
        # específico que el usuario estaba completando.
        if (
            request.method == "POST"
            and tipo == tipo_seleccionado
            and formulario_especifico is not None
        ):

            formularios_tipos[tipo] = formulario_especifico

        else:

            formularios_tipos[tipo] = clase(
                prefix="especifico"
            )

    # --------------------------------------------------------
    # 8. Renderizar la página
    # --------------------------------------------------------

    contexto = {
        "formulario": formulario,
        "formularios_tipos": formularios_tipos,
        "tipo_seleccionado": tipo_seleccionado,
    }

    return render(
        request,
        "inmuebles/gestion/crear.html",
        contexto
    )


# ============================================================
# 6. EDITAR UN INMUEBLE EXISTENTE
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def editar_inmueble(request, inmueble_id):
    """
    Edita los datos generales y específicos de
    un inmueble, sin permitir cambiar su tipo.
    """

    usuario = request.user

    personal_interno = (
        usuario.is_superuser
        or usuario.groups.filter(
            name__in=["Administrador", "Vendedor"]
        ).exists()
    )

    if not personal_interno:
        raise PermissionDenied

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    tipo = inmueble.tipo

    clase_formulario = FORMULARIOS_TIPO.get(tipo)

    if clase_formulario is None:
        raise ValidationError(
            "El inmueble tiene un tipo no válido."
        )

    # --------------------------------------------------------
    # 1. Obtener los datos específicos existentes
    # --------------------------------------------------------

    try:
        if tipo == "PISO":

            especializacion = Piso.objects.get(
                id_inmueble_id=inmueble.pk,
                tipo="PISO"
            )

            datos_iniciales = {
                "estado": especializacion.estado
            }

        elif tipo == "CASA":

            Casa.objects.get(
                id_inmueble_id=inmueble.pk,
                tipo="CASA"
            )

            datos_iniciales = {}

        elif tipo == "VILLA":

            especializacion = Villa.objects.get(
                id_inmueble_id=inmueble.pk,
                tipo="VILLA"
            )

            datos_iniciales = {
                "superficie_parcela_m2": (
                    especializacion.superficie_parcela_m2
                ),
                "urbanizacion": especializacion.urbanizacion,
            }

        else:

            especializacion = Local.objects.get(
                id_inmueble_id=inmueble.pk,
                tipo="LOCAL"
            )

            datos_iniciales = {
                "numero_puertas": especializacion.numero_puertas,
                "es_diafano": (
                    ""
                    if especializacion.es_diafano is None
                    else "1" if especializacion.es_diafano else "0"
                ),
                "esta_acondicionado": (
                    ""
                    if especializacion.esta_acondicionado is None
                    else "1" if especializacion.esta_acondicionado else "0"
                ),
            }

    except (
        Piso.DoesNotExist,
        Casa.DoesNotExist,
        Villa.DoesNotExist,
        Local.DoesNotExist,
    ):
        messages.error(
            request,
            "Este inmueble no tiene una especialización "
            "válida. Revisa sus registros relacionados."
        )

        return redirect("inmuebles:gestionar")

    # --------------------------------------------------------
    # 2. Procesar formulario
    # --------------------------------------------------------

    if request.method == "POST":

        formulario = EditarInmuebleForm(
            request.POST,
            instance=inmueble
        )

        formulario_especifico = clase_formulario(
            request.POST,
            prefix="especifico"
        )

        general_valido = formulario.is_valid()
        especifico_valido = formulario_especifico.is_valid()

        if general_valido and especifico_valido:

            try:

                inmueble_actualizado = actualizar_inmueble(
                    inmueble.pk,
                    formulario,
                    formulario_especifico.cleaned_data
                )

            except ValidationError as error:

                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except (
                IntegrityError,
                DatabaseError,
                Inmueble.DoesNotExist
            ):

                messages.error(
                    request,
                    "No fue posible actualizar el inmueble. "
                    "Verifica sus datos e inténtalo nuevamente."
                )

            else:

                messages.success(
                    request,
                    f"El inmueble "
                    f"{inmueble_actualizado.referencia} "
                    "se actualizó correctamente."
                )

                return redirect("inmuebles:gestionar")

    else:

        formulario = EditarInmuebleForm(
            instance=inmueble
        )

        formulario_especifico = clase_formulario(
            initial=datos_iniciales,
            prefix="especifico"
        )

    # --------------------------------------------------------
    # 3. Renderizar
    # --------------------------------------------------------

    contexto = {
        "inmueble": inmueble,
        "formulario": formulario,
        "formulario_especifico": formulario_especifico,
    }

    return render(
        request,
        "inmuebles/gestion/editar.html",
        contexto
    )


# ============================================================
# 7. ELIMINAR UN INMUEBLE
# ============================================================

@login_required
@permission_required(
    "inmuebles.delete_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_inmueble_view(request, inmueble_id):
    """
    Desactiva un inmueble mediante
    una solicitud HTTP POST.
    """

    usuario = request.user

    es_administrador = (
        usuario.is_superuser
        or usuario.groups.filter(
            name="Administrador"
        ).exists()
    )

    if not es_administrador:
        raise PermissionDenied

    try:

        referencia = desactivar_inmueble(
            inmueble_id
        )

    except Inmueble.DoesNotExist:

        messages.error(
            request,
            "El inmueble solicitado no existe."
        )

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except (IntegrityError, DatabaseError):

        messages.error(
            request,
            "No fue posible desactivar el inmueble."
        )

    else:

        messages.success(
            request,
            f"El inmueble {referencia} "
            "se desactivó correctamente. "
            "Su información permanece almacenada."
        )

    return redirect(
        "inmuebles:gestionar"
    )


# ============================================================
# GESTIÓN DE OFERTAS COMERCIALES
# ============================================================

def verificar_personal_interno(usuario):
    """
    Verifica que el usuario pertenezca al personal
    autorizado de la inmobiliaria.
    """

    if not (
        usuario.is_superuser
        or usuario.groups.filter(
            name__in=["Administrador", "Vendedor"]
        ).exists()
    ):
        raise PermissionDenied


# ============================================================
# 1. LISTAR OFERTAS DE UN INMUEBLE
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def listar_ofertas(request, inmueble_id):

    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    # Todas las ofertas registradas.
    ofertas_registradas = Oferta.objects.filter(
        id_inmueble=inmueble
    )

    # Solo ofertas activas para el listado.
    ofertas = (
        ofertas_registradas.activos()
        .order_by("modalidad")
    )

    modalidades_existentes = set(
        ofertas_registradas.values_list(
            "modalidad",
            flat=True
        )
    )

    contexto = {
        "inmueble": inmueble,
        "ofertas": ofertas,
        "puede_crear": (
            request.user.has_perm(
                "inmuebles.add_inmueble"
            )
            and len(modalidades_existentes) < 2
        ),
    }

    return render(
        request,
        "inmuebles/ofertas/listar.html",
        contexto
    )


# ============================================================
# 2. CREAR OFERTA
# ============================================================

@login_required
@permission_required(
    "inmuebles.add_inmueble",
    raise_exception=True
)
def registrar_oferta(request, inmueble_id):

    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    modalidades_existentes = set(
        Oferta.objects.filter(
            id_inmueble=inmueble
        ).values_list(
            "modalidad",
            flat=True
        )
    )

    if {"VENTA", "ALQUILER"}.issubset(
        modalidades_existentes
    ):
        messages.warning(
            request,
            "Las dos modalidades comerciales ya están "
            "registradas. Si alguna está desactivada, "
            "deberás solicitar su reactivación."
        )

        return redirect(
            "inmuebles:ofertas",
            inmueble_id=inmueble.pk
        )

    if request.method == "POST":

        formulario = OfertaForm(
            request.POST,
            inmueble=inmueble
        )

        if formulario.is_valid():

            try:
                oferta = crear_oferta(
                    inmueble.pk,
                    formulario
                )

            except ValidationError as error:
                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except (IntegrityError, DatabaseError):
                formulario.add_error(
                    None,
                    "No fue posible registrar la oferta. "
                    "Comprueba que no exista otra oferta "
                    "de la misma modalidad."
                )

            else:
                messages.success(
                    request,
                    f"Oferta de {oferta.get_modalidad_display()} "
                    "registrada correctamente."
                )

                return redirect(
                    "inmuebles:ofertas",
                    inmueble_id=inmueble.pk
                )

    else:
        formulario = OfertaForm(
            inmueble=inmueble
        )

    return render(
        request,
        "inmuebles/ofertas/formulario.html",
        {
            "inmueble": inmueble,
            "formulario": formulario,
            "modo": "crear",
        }
    )


# ============================================================
# 3. EDITAR OFERTA
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def editar_oferta(request, oferta_id):

    verificar_personal_interno(request.user)

    oferta = get_object_or_404(

        Oferta.objects.activos()
        .filter(
            id_inmueble__activo=True
        )
        .select_related("id_inmueble"),

        pk=oferta_id
    )

    inmueble = oferta.id_inmueble

    if request.method == "POST":

        formulario = OfertaForm(
            request.POST,
            instance=oferta,
            inmueble=inmueble
        )

        if formulario.is_valid():

            try:

                oferta_actualizada = actualizar_oferta(
                    oferta.pk,
                    formulario
                )

            except ValidationError as error:

                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except (
                IntegrityError,
                DatabaseError,
                Oferta.DoesNotExist
            ):

                formulario.add_error(
                    None,
                    "No fue posible actualizar la oferta."
                )

            else:

                messages.success(
                    request,
                    "Oferta comercial actualizada "
                    "correctamente."
                )

                return redirect(
                    "inmuebles:ofertas",
                    inmueble_id=oferta_actualizada.id_inmueble_id
                )

    else:

        formulario = OfertaForm(
            instance=oferta,
            inmueble=inmueble
        )

    return render(
        request,
        "inmuebles/ofertas/formulario.html",
        {
            "inmueble": inmueble,
            "formulario": formulario,
            "modo": "editar",
        }
    )

# ============================================================
# 4. DESACTIVAR OFERTA
# ============================================================


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_oferta_view(request, oferta_id):
    """
    Desactiva una oferta mediante
    una solicitud HTTP POST.
    """

    verificar_personal_interno(
        request.user
    )

    oferta = get_object_or_404(
        Oferta.objects.activos().filter(
            id_inmueble__activo=True
        ),
        pk=oferta_id
    )

    inmueble_id = oferta.id_inmueble_id

    try:
        desactivar_oferta(
            oferta.pk
        )

    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )

    except Oferta.DoesNotExist:
        messages.error(
            request,
            "La oferta ya no existe."
        )

    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible desactivar la oferta."
        )

    else:
        messages.success(
            request,
            "La oferta comercial fue desactivada."
        )

    return redirect(
        "inmuebles:ofertas",
        inmueble_id=inmueble_id
    )


# ============================================================
# DETALLE PÚBLICO Y ADMINISTRATIVO DE UN INMUEBLE
# ============================================================

def detalle_inmueble(request, inmueble_id):

    inmueble = get_object_or_404(
        Inmueble.objects.activos().select_related(
            "id_propietario",
            "id_oficina_gestion",
            "id_oficina_llaves",
            "id_zona",
        ).prefetch_related(
            Prefetch(
                "oferta_set",
                queryset=(
                    Oferta.objects.activos()
                    .order_by("modalidad")
                ),
                to_attr="ofertas_precargadas"
            )
        ),
        pk=inmueble_id
    )

    preparar_ofertas_inmuebles([inmueble])

    # --------------------------------------------------------
    # 1. Determinar permisos
    # --------------------------------------------------------

    usuario = request.user

    personal_interno = (
        usuario.is_authenticated
        and (
            usuario.is_superuser
            or usuario.groups.filter(
                name__in=["Administrador", "Vendedor"]
            ).exists()
        )
    )

    administrador = (
        usuario.is_authenticated
        and (
            usuario.is_superuser
            or usuario.groups.filter(
                name="Administrador"
            ).exists()
        )
    )

    puede_editar = (
        personal_interno
        and usuario.has_perm("inmuebles.change_inmueble")
    )

    puede_crear_oferta = (
        personal_interno
        and usuario.has_perm("inmuebles.add_inmueble")
    )

    puede_eliminar = (
        administrador
        and usuario.has_perm("inmuebles.delete_inmueble")
    )

    # --------------------------------------------------------
    # 2. Recuperar información específica
    # --------------------------------------------------------

    datos_especificos = []

    if inmueble.tipo == "PISO":

        piso = Piso.objects.filter(
            id_inmueble_id=inmueble.pk
        ).first()

        if piso:
            datos_especificos.append(
                ("Estado", piso.get_estado_display())
            )

    elif inmueble.tipo == "CASA":

        # La tabla casa no tiene atributos adicionales.
        pass

    elif inmueble.tipo == "VILLA":

        villa = Villa.objects.filter(
            id_inmueble_id=inmueble.pk
        ).first()

        if villa:
            datos_especificos.extend([
                (
                    "Superficie de parcela",
                    f"{villa.superficie_parcela_m2} m²"
                ),
                (
                    "Urbanización",
                    villa.urbanizacion
                ),
            ])

    elif inmueble.tipo == "LOCAL":

        local = Local.objects.filter(
            id_inmueble_id=inmueble.pk
        ).first()

        if local:

            def mostrar_booleano(valor):
                if valor is None:
                    return "Sin especificar"
                return "Sí" if valor else "No"

            datos_especificos.extend([
                (
                    "Número de puertas",
                    local.numero_puertas
                    if local.numero_puertas is not None
                    else "Sin especificar"
                ),
                (
                    "Diáfano",
                    mostrar_booleano(local.es_diafano)
                ),
                (
                    "Acondicionado",
                    mostrar_booleano(local.esta_acondicionado)
                ),
            ])

    # --------------------------------------------------------
    # 3. Características registradas
    # --------------------------------------------------------

    caracteristicas = (
        InmuebleCaracteristica.objects.activos()
        .filter(
            id_inmueble_id=inmueble.pk,
            id_caracteristica__activo=True
        )
        .select_related("id_caracteristica")
        .order_by("id_caracteristica__nombre")
    )

    # --------------------------------------------------------
    # 4. Estancias de las viviendas
    # --------------------------------------------------------

    estancias = []

    if inmueble.tipo in ("PISO", "CASA", "VILLA"):

        estancias = (
            ViviendaEstancia.objects.activos()
            .filter(
                id_inmueble_id=inmueble.pk,
                id_estancia__activo=True
            )
            .select_related("id_estancia")
            .order_by("id_estancia__nombre")
        )

    es_cliente = (
        usuario.is_authenticated
        and usuario.is_active
        and obtener_rol(usuario) == "Cliente"
    )

    motivo_solicitud = ""

    if es_cliente:

        if not Cliente.objects.activos().filter(
            usuario_id=usuario.pk
        ).exists():

            motivo_solicitud = (
                "Tu cuenta no tiene un perfil "
                "de cliente activo asociado."
            )

        elif not inmueble.ofertas_precargadas:

            motivo_solicitud = (
                "Este inmueble no tiene ofertas "
                "comerciales activas."
            )

    # --------------------------------------------------------
    # 5. Renderizar
    # --------------------------------------------------------

    return render(
        request,
        "inmuebles/detalle.html",
        {
            "inmueble": inmueble,
            "galeria": obtener_galeria_publica(
                inmueble.pk
            ),
            "datos_especificos": datos_especificos,
            "caracteristicas": caracteristicas,
            "estancias": estancias,
            "personal_interno": personal_interno,
            "puede_editar": puede_editar,
            "puede_crear_oferta": puede_crear_oferta,
            "puede_eliminar": puede_eliminar,
            "es_cliente": es_cliente,
            "puede_solicitar_visita": (
                es_cliente and not motivo_solicitud
            ),
            "motivo_solicitud": motivo_solicitud,
        }
    )


# ============================================================
# GESTIÓN DE PROPIETARIOS
# ============================================================


# ============================================================
# 1. LISTAR PROPIETARIOS
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def listar_propietarios(request):

    verificar_personal_interno(request.user)

    administrador = (
        request.user.is_superuser
        or request.user.groups.filter(
            name="Administrador"
        ).exists()
    )
    puede_eliminar_propietarios = (
        administrador
        and request.user.has_perm(
            "inmuebles.delete_inmueble"
        )
    )

    busqueda = request.GET.get("q", "").strip()

    propietarios = Propietario.objects.activos()

    if busqueda:
        propietarios = propietarios.filter(
            Q(nombre__icontains=busqueda)
            | Q(telefono__icontains=busqueda)
        )

    propietarios = propietarios.order_by(
        "nombre",
        "id_propietario"
    )

    # Número de inmuebles asociados a cada propietario.
    from django.db.models import Count

    propietarios = propietarios.annotate(

    total_inmuebles=Count(
        "inmueble",

            filter=Q(
                inmueble__activo=True
            )
        )
    )

    paginador = Paginator(propietarios, 10)
    pagina = paginador.get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "inmuebles/propietarios/listar.html",
        {
            "propietarios": pagina,
            "busqueda": busqueda,
            "puede_eliminar_propietarios": puede_eliminar_propietarios,
        }
    )


# ============================================================
# 2. DETALLE DE PROPIETARIO
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def detalle_propietario(request, propietario_id):

    verificar_personal_interno(request.user)

    propietario = get_object_or_404(
        Propietario.objects.activos(),
        pk=propietario_id
    )

    inmuebles = (
        Inmueble.objects.activos()
        .filter(id_propietario=propietario)
        .order_by("referencia")
    )

    administrador = (
        request.user.is_superuser
        or request.user.groups.filter(
            name="Administrador"
        ).exists()
    )

    return render(
        request,
        "inmuebles/propietarios/detalle.html",
        {
            "propietario": propietario,
            "inmuebles": inmuebles,
            "puede_editar": request.user.has_perm(
                "inmuebles.change_inmueble"
            ),
            "puede_eliminar": (
                administrador
                and request.user.has_perm(
                    "inmuebles.delete_inmueble"
                )
                and not inmuebles.exists()
            ),
        }
    )


# ============================================================
# 3. CREAR PROPIETARIO
# ============================================================

@login_required
@permission_required(
    "inmuebles.add_inmueble",
    raise_exception=True
)
def registrar_propietario(request):

    verificar_personal_interno(request.user)

    if request.method == "POST":

        formulario = PropietarioForm(request.POST)

        if formulario.is_valid():

            try:
                propietario = crear_propietario(
                    formulario
                )

            except (IntegrityError, DatabaseError):
                formulario.add_error(
                    None,
                    "No fue posible registrar el propietario."
                )

            else:
                messages.success(
                    request,
                    f"El propietario {propietario.nombre} "
                    "se registró correctamente."
                )

                return redirect(
                    "inmuebles:propietarios"
                )

    else:
        formulario = PropietarioForm()

    return render(
        request,
        "inmuebles/propietarios/formulario.html",
        {
            "formulario": formulario,
            "modo": "crear",
        }
    )


# ============================================================
# 4. EDITAR PROPIETARIO
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def editar_propietario(request, propietario_id):

    verificar_personal_interno(request.user)

    propietario = get_object_or_404(
        Propietario.objects.activos(),
        pk=propietario_id
    )

    if request.method == "POST":

        formulario = PropietarioForm(
            request.POST,
            instance=propietario
        )

        if formulario.is_valid():

            try:
                propietario_actualizado = (
                    actualizar_propietario(
                        propietario.pk,
                        formulario
                    )
                )

            except ValidationError as error:
                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except (
                IntegrityError,
                DatabaseError,
                Propietario.DoesNotExist
            ):
                formulario.add_error(
                    None,
                    "No fue posible actualizar el propietario."
                )

            else:
                messages.success(
                    request,
                    "Los datos del propietario "
                    "se actualizaron correctamente."
                )

                return redirect(
                    "inmuebles:detalle_propietario",
                    propietario_id=propietario_actualizado.pk
                )

    else:
        formulario = PropietarioForm(
            instance=propietario
        )

    return render(
        request,
        "inmuebles/propietarios/formulario.html",
        {
            "formulario": formulario,
            "propietario": propietario,
            "modo": "editar",
        }
    )


# ============================================================
# 5. ELIMINAR PROPIETARIO
# ============================================================

@login_required
@permission_required(
    "inmuebles.delete_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_propietario_view(request, propietario_id):
    """
    Desactiva un propietario mediante
    una solicitud HTTP POST.
    """
    administrador = (
        request.user.is_superuser
        or request.user.groups.filter(
            name="Administrador"
        ).exists()
    )

    if not administrador:
        raise PermissionDenied

    try:
        nombre = desactivar_propietario(
            propietario_id
        )

    except Propietario.DoesNotExist:
        messages.error(
            request,
            "El propietario solicitado no existe."
        )

    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )

    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible desactivar el propietario."
        )

    else:
        messages.success(
            request,
            f"El propietario {nombre} se desactivó "
            "correctamente. Su información permanece "
            "almacenada."
        )

    return redirect(
        "inmuebles:propietarios"
    )


# ============================================================
# GESTIÓN DE CARACTERÍSTICAS Y ESTANCIAS
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def gestionar_atributos(request, inmueble_id):

    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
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

    estancias = []

    es_vivienda = inmueble.tipo in (
        "PISO", "CASA", "VILLA"
    )

    if es_vivienda:
        estancias = (
            ViviendaEstancia.objects.activos()
            .filter(
                id_inmueble_id=inmueble.pk,
                id_estancia__activo=True
            )
            .select_related("id_estancia")
            .order_by("id_estancia__nombre")
        )

    formulario_caracteristica = (
        AsignarCaracteristicaForm(inmueble=inmueble)
    )

    formulario_estancia = (
        AsignarEstanciaForm(inmueble=inmueble)
        if es_vivienda
        else None
    )

    return render(
        request,
        "inmuebles/atributos/gestionar.html",
        {
            "inmueble": inmueble,
            "caracteristicas": caracteristicas,
            "estancias": estancias,
            "es_vivienda": es_vivienda,
            "formulario_caracteristica": formulario_caracteristica,
            "formulario_estancia": formulario_estancia,
            "puede_administrar_catalogos": (
                request.user.is_superuser
                or request.user.groups.filter(
                    name="Administrador"
                ).exists()
            ),
        }
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def agregar_caracteristica(request, inmueble_id):

    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    formulario = AsignarCaracteristicaForm(
        request.POST,
        inmueble=inmueble
    )

    if formulario.is_valid():

        try:
            asignar_caracteristica(
                inmueble.pk,
                formulario.cleaned_data["caracteristica"].pk,
                formulario.cleaned_data["detalle"],
            )

        except ValidationError as error:
            messages.error(
                request,
                " ".join(error.messages)
            )
        except (IntegrityError, DatabaseError):
            messages.error(
                request,
                "No fue posible asignar la característica."
            )

        else:
            messages.success(
                request,
                "Característica agregada correctamente."
            )

    else:
        messages.error(
            request,
            "Selecciona una característica válida "
            "y revisa el detalle."
        )

    return redirect(
        "inmuebles:gestionar_atributos",
        inmueble_id=inmueble.pk
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def modificar_caracteristica(
    request,
    inmueble_id,
    caracteristica_id,
):
    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    formulario = EditarCaracteristicaAsignadaForm(
        request.POST
    )

    if formulario.is_valid():
        try:
            actualizar_caracteristica_asignada(
                inmueble.pk,
                caracteristica_id,
                formulario.cleaned_data["detalle"],
            )
        except ValidationError as error:
            messages.error(
                request,
                " ".join(error.messages)
            )
        except (
            InmuebleCaracteristica.DoesNotExist,
            IntegrityError,
            DatabaseError,
        ):
            messages.error(
                request,
                "No fue posible actualizar la característica."
            )
        else:
            messages.success(
                request,
                "Característica actualizada."
            )
    else:
        messages.error(
            request,
            "El detalle de la característica no es válido."
        )

    return redirect(
        "inmuebles:gestionar_atributos",
        inmueble_id=inmueble.pk
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_caracteristica_asignada(
    request,
    inmueble_id,
    caracteristica_id,
):
    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    try:
        quitar_caracteristica(
            inmueble.pk,
            caracteristica_id
        )
    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )
    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible desactivar la característica."
        )
    else:
        messages.success(
            request,
            "Característica desactivada."
        )

    return redirect(
        "inmuebles:gestionar_atributos",
        inmueble_id=inmueble.pk
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def agregar_estancia(request, inmueble_id):

    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    if inmueble.tipo == "LOCAL":
        raise PermissionDenied(
            "Los locales no admiten estancias."
        )

    formulario = AsignarEstanciaForm(
        request.POST,
        inmueble=inmueble
    )

    if formulario.is_valid():
        try:
            asignar_estancia(
                inmueble.pk,
                formulario.cleaned_data["estancia"].pk,
                formulario.cleaned_data["cantidad"],
            )
        except ValidationError as error:
            messages.error(
                request,
                " ".join(error.messages)
            )
        except (
            Vivienda.DoesNotExist,
            IntegrityError,
            DatabaseError,
        ):
            messages.error(
                request,
                "No fue posible registrar la estancia."
            )
        else:
            messages.success(
                request,
                "Estancia registrada correctamente."
            )
    else:
        messages.error(
            request,
            "Selecciona una estancia válida y una cantidad "
            "mayor que cero."
        )

    return redirect(
        "inmuebles:gestionar_atributos",
        inmueble_id=inmueble.pk
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def modificar_estancia(
    request,
    inmueble_id,
    estancia_id,
):
    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    formulario = EditarEstanciaAsignadaForm(
        request.POST
    )

    if formulario.is_valid():
        try:
            actualizar_estancia_asignada(
                inmueble.pk,
                estancia_id,
                formulario.cleaned_data["cantidad"],
            )
        except ValidationError as error:
            messages.error(
                request,
                " ".join(error.messages)
            )
        except (
            ViviendaEstancia.DoesNotExist,
            IntegrityError,
            DatabaseError,
        ):
            messages.error(
                request,
                "No fue posible actualizar la estancia."
            )
        else:
            messages.success(
                request,
                "Cantidad de estancias actualizada."
            )
    else:
        messages.error(
            request,
            "La cantidad debe ser mayor que cero."
        )

    return redirect(
        "inmuebles:gestionar_atributos",
        inmueble_id=inmueble.pk
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_estancia_asignada(
    request,
    inmueble_id,
    estancia_id,
):
    verificar_personal_interno(request.user)

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    try:
        quitar_estancia(
            inmueble.pk,
            estancia_id
        )
    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )
    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible quitar la estancia."
        )
    else:
        messages.success(
            request,
            "Estancia retirada de la vivienda."
        )

    return redirect(
        "inmuebles:gestionar_atributos",
        inmueble_id=inmueble.pk
    )


# ============================================================
# CATÁLOGOS DE CARACTERÍSTICAS Y ESTANCIAS
# ============================================================

def verificar_administrador_atributos(usuario):

    if not (
        usuario.is_superuser
        or usuario.groups.filter(
            name="Administrador"
        ).exists()
    ):
        raise PermissionDenied


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def catalogos_atributos(request):

    verificar_administrador_atributos(request.user)

    return render(
        request,
        "inmuebles/atributos/catalogos.html",
        {
            "caracteristicas": (
                Caracteristica.objects.activos()
                .order_by("nombre")
            ),
            "estancias": (
                Estancia.objects.activos()
                .order_by("nombre")
            ),
            "puede_desactivar_catalogos": (
                request.user.has_perm(
                    "inmuebles.delete_inmueble"
                )
            ),
            "formulario_caracteristica": (
                CaracteristicaCatalogoForm()
            ),
            "formulario_estancia": (
                EstanciaCatalogoForm()
            ),
        }
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def crear_caracteristica_catalogo(request):

    verificar_administrador_atributos(request.user)

    formulario = CaracteristicaCatalogoForm(request.POST)

    if formulario.is_valid():
        try:
            formulario.save()
        except (IntegrityError, DatabaseError):
            messages.error(
                request,
                "No fue posible crear la característica."
            )
        else:
            messages.success(
                request,
                "Característica creada correctamente."
            )
    else:
        for errores in formulario.errors.values():
            for error in errores:
                messages.error(
                    request,
                    error
                )

    return redirect("inmuebles:catalogos_atributos")


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def crear_estancia_catalogo(request):

    verificar_administrador_atributos(request.user)

    formulario = EstanciaCatalogoForm(request.POST)

    if formulario.is_valid():
        try:
            formulario.save()
        except (IntegrityError, DatabaseError):
            messages.error(
                request,
                "No fue posible crear la estancia."
            )
        else:
            messages.success(
                request,
                "Estancia creada correctamente."
            )
    else:
        for errores in formulario.errors.values():
            for error in errores:
                messages.error(
                    request,
                    error
                )

    return redirect("inmuebles:catalogos_atributos")


@login_required
@permission_required(
    "inmuebles.delete_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_caracteristica_catalogo_view(
    request,
    caracteristica_id
):

    verificar_administrador_atributos(
        request.user
    )

    try:
        desactivar_caracteristica_catalogo(
            caracteristica_id
        )
    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )
    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible desactivar la característica."
        )
    else:
        messages.success(
            request,
            "Característica desactivada."
        )

    return redirect("inmuebles:catalogos_atributos")


@login_required
@permission_required(
    "inmuebles.delete_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_estancia_catalogo_view(
    request,
    estancia_id
):

    verificar_administrador_atributos(
        request.user
    )

    try:
        desactivar_estancia_catalogo(
            estancia_id
        )
    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )
    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible desactivar la estancia."
        )
    else:
        messages.success(
            request,
            "Estancia desactivada."
        )

    return redirect("inmuebles:catalogos_atributos")


# ============================================================
# GESTIÓN DE VISITAS
# ============================================================

def verificar_administrador_visitas(usuario):
    if not (
        usuario.is_superuser
        or usuario.groups.filter(
            name="Administrador"
        ).exists()
    ):
        raise PermissionDenied


@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def listar_visitas(request):

    verificar_personal_interno(request.user)

    busqueda = request.GET.get(
        "q", ""
    ).strip()

    filtro = request.GET.get(
        "estado", "todas"
    )

    situacion = request.GET.get(
        "situacion",
        ""
    )

    if situacion not in dict(ESTADOS_VISITA):
        situacion = ""

    visitas = (
        Visita.objects.activos()
        .select_related(
            "id_cliente",
            "id_inmueble"
        )
    )

    if situacion:
        visitas = visitas.filter(
            estado=situacion
        )

    if busqueda:

        visitas = visitas.filter(
            Q(id_cliente__nombre__icontains=busqueda)
            | Q(id_inmueble__referencia__icontains=busqueda)
            | Q(id_inmueble__direccion__icontains=busqueda)
        )

    ahora = timezone.now()

    # Próximas visitas disponibles.

    if filtro == "proximas":

        visitas = visitas.filter(
            fecha_hora__gte=ahora,
            id_cliente__activo=True,
            id_inmueble__activo=True,
            estado__in=ESTADOS_ABIERTOS
        )

    # Visitas históricas.

    elif filtro == "pasadas":

        visitas = visitas.filter(
            fecha_hora__lt=ahora
        )

    # Próximas visitas con dependencias desactivadas.

    elif filtro == "no_disponibles":

        visitas = visitas.filter(
            fecha_hora__gte=ahora,
            estado__in=ESTADOS_ABIERTOS
        ).filter(
            Q(id_cliente__activo=False)
            | Q(id_inmueble__activo=False)
        )

    else:

        filtro = "todas"

    visitas = anotar_ficha_visita(visitas)

    visitas = visitas.order_by(
        "-fecha_hora",
        "-id_visita"
    )

    pagina = Paginator(
        visitas, 10
    ).get_page(
        request.GET.get("page")
    )

    administrador = (
        request.user.is_superuser
        or request.user.groups.filter(
            name="Administrador"
        ).exists()
    )

    return render(
        request,
        "inmuebles/visitas/listar.html",
        {
            "visitas": pagina,
            "busqueda": busqueda,
            "filtro": filtro,
            "situacion": situacion,
            "estados_visita": ESTADOS_VISITA,
            "ahora": ahora,

            "puede_eliminar": (
                administrador
                and request.user.has_perm(
                    "inmuebles.delete_inmueble"
                )
            ),
        }
    )


@login_required
@permission_required(
    "inmuebles.add_inmueble",
    raise_exception=True
)
def registrar_visita(request):

    verificar_personal_interno(request.user)

    inmueble_inicial = request.GET.get("inmueble")

    if request.method == "POST":
        formulario = VisitaForm(request.POST)
    else:
        initial = {}

        if inmueble_inicial:
            inmueble = get_object_or_404(
                Inmueble.objects.activos(),
                pk=inmueble_inicial
            )
            initial["id_inmueble"] = inmueble.pk

        formulario = VisitaForm(initial=initial)

    if request.method == "POST" and formulario.is_valid():
        try:
            visita = crear_visita(formulario)

        except ValidationError as error:
            formulario.add_error(
                None,
                " ".join(error.messages)
            )

        except (IntegrityError, DatabaseError):
            formulario.add_error(
                None,
                "No fue posible registrar la visita."
            )

        else:
            messages.success(
                request,
                "La visita se programó correctamente "
                "y su ficha PDF está disponible."
            )

            return redirect(
                "inmuebles:detalle_visita",
                visita_id=visita.pk
            )

    return render(
        request,
        "inmuebles/visitas/formulario.html",
        {
            "formulario": formulario,
            "modo": "crear",
        }
    )


@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def detalle_visita(request, visita_id):

    verificar_personal_interno(request.user)

    visita = get_object_or_404(
        anotar_ficha_visita(
            Visita.objects.activos()
            .select_related(
                "id_cliente",
                "id_inmueble"
            )
        ),
        pk=visita_id
    )

    administrador = (
        request.user.is_superuser
        or request.user.groups.filter(
            name="Administrador"
        ).exists()
    )

    opciones_estado = []

    acciones_estado = {
        "CONFIRMADA": (
            "Confirmar visita",
            "event_available",
        ),

        "REALIZADA": (
            "Marcar como realizada",
            "task_alt",
        ),

        "CANCELADA": (
            "Cancelar visita",
            "event_busy",
        ),
    }

    for destino in TRANSICIONES_VISITA.get(
        visita.estado,
        ()
    ):

        etiqueta, icono = acciones_estado[destino]

        motivo = motivo_cambio_estado(
            visita,
            destino
        )

        opciones_estado.append({
            "destino": destino,
            "etiqueta": etiqueta,
            "icono": icono,
            "motivo": motivo,
        })

    motivo_edicion = ""

    if visita.estado not in ESTADOS_ABIERTOS:

        motivo_edicion = (
            "Las visitas realizadas o canceladas "
            "no pueden editarse."
        )

    elif (
        not visita.id_cliente.activo
        or not visita.id_inmueble.activo
    ):

        motivo_edicion = (
            "El cliente o el inmueble asociado "
            "está desactivado."
        )

    return render(
        request,
        "inmuebles/visitas/detalle.html",
        {
            "visita": visita,
            "ahora": timezone.now(),
            "opciones_estado": opciones_estado,
            "motivo_edicion": motivo_edicion,
            "puede_editar": request.user.has_perm(
                "inmuebles.change_inmueble"
            ),
            "puede_eliminar": (
                administrador
                and request.user.has_perm(
                    "inmuebles.delete_inmueble"
                )
            ),
        }
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def editar_visita(request, visita_id):

    verificar_personal_interno(request.user)

    visita = get_object_or_404(
        Visita.objects.activos(),
        pk=visita_id
    )

    if visita.estado not in ESTADOS_ABIERTOS:

        messages.error(
            request,
            "Las visitas realizadas o canceladas "
            "no pueden editarse."
        )

        return redirect(
            "inmuebles:detalle_visita",
            visita_id=visita.pk
        )

    if (
        not visita.id_cliente.activo
        or not visita.id_inmueble.activo
    ):

        messages.error(
            request,
            "Primero debes recuperar las "
            "dependencias de la visita."
        )

        return redirect(
            "inmuebles:detalle_visita",
            visita_id=visita.pk
        )

    if request.method == "POST":
        formulario = VisitaForm(
            request.POST,
            instance=visita
        )
    else:
        formulario = VisitaForm(instance=visita)

    if request.method == "POST" and formulario.is_valid():
        try:
            actualizar_visita(
                visita.pk,
                formulario
            )

        except ValidationError as error:
            formulario.add_error(
                None,
                " ".join(error.messages)
            )

        except (
            IntegrityError,
            DatabaseError,
            Visita.DoesNotExist
        ):

            formulario.add_error(
                None,
                "No fue posible actualizar la visita."
            )

        else:
            messages.success(
                request,
                "La visita se actualizó correctamente."
            )

            return redirect(
                "inmuebles:detalle_visita",
                visita_id=visita.pk
            )

    return render(
        request,
        "inmuebles/visitas/formulario.html",
        {
            "formulario": formulario,
            "modo": "editar",
            "visita": visita,
        }
    )


@login_required
@permission_required(
    "inmuebles.delete_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_visita_view(request, visita_id):
    """
    Desactiva una visita sin eliminar
    físicamente sus registros.
    """

    verificar_administrador_visitas(
        request.user
    )

    try:

        visita = desactivar_visita(
            visita_id
        )

    except Visita.DoesNotExist:

        messages.error(
            request,
            "La visita solicitada no existe."
        )

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except (
        IntegrityError,
        DatabaseError
    ):

        messages.error(
            request,
            "No fue posible desactivar la visita."
        )

    else:

        messages.success(
            request,
            f"La visita #{visita.pk} fue "
            "desactivada correctamente. "
            "Su información permanece almacenada."
        )

    return redirect(
        "inmuebles:visitas"
    )


# ============================================================
# MÓDULO DE CLIENTES
# ============================================================

def es_administrador_clientes(usuario):
    return (
        usuario.is_superuser
        or usuario.groups.filter(
            name="Administrador"
        ).exists()
    )


@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def listar_clientes(request):

    verificar_personal_interno(request.user)

    busqueda = request.GET.get("q", "").strip()

    clientes = (
        Cliente.objects.activos()
        .select_related("usuario")
        .annotate(

            total_visitas=Count(
                "visita",
                filter=Q(
                    visita__activo=True
                )
            )

        )
    )

    if busqueda:
        clientes = clientes.filter(
            Q(nombre__icontains=busqueda)
            | Q(telefono__icontains=busqueda)
            | Q(usuario__email__icontains=busqueda)
        )

    clientes = clientes.order_by(
        "nombre", "id_cliente"
    )

    pagina = Paginator(clientes, 10).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "inmuebles/clientes/listar.html",
        {
            "clientes": pagina,
            "busqueda": busqueda,
            "puede_eliminar": (
                es_administrador_clientes(request.user)
                and request.user.has_perms([
                    "inmuebles.delete_inmueble",
                    "cuentas.delete_usuario",
                ])
            ),
        }
    )


@login_required
@permission_required(
    "inmuebles.add_inmueble",
    raise_exception=True
)
def registrar_cliente(request):

    verificar_personal_interno(request.user)

    formulario = ClienteForm(
        request.POST or None
    )

    if request.method == "POST" and formulario.is_valid():
        try:
            cliente = crear_cliente(formulario)

        except (IntegrityError, DatabaseError):
            formulario.add_error(
                None,
                "No fue posible registrar el cliente."
            )

        else:
            messages.success(
                request,
                "Cliente registrado correctamente."
            )

            return redirect(
                "inmuebles:detalle_cliente",
                cliente_id=cliente.pk
            )

    return render(
        request,
        "inmuebles/clientes/formulario.html",
        {
            "formulario": formulario,
            "modo": "crear",
        }
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def editar_cliente(request, cliente_id):

    verificar_personal_interno(request.user)

    cliente = get_object_or_404(
        Cliente.objects.activos(),
        pk=cliente_id
    )

    formulario = ClienteForm(
        request.POST or None,
        instance=cliente
    )

    if request.method == "POST" and formulario.is_valid():
        try:
            actualizar_cliente(
                cliente.pk,
                formulario
            )

        except ValidationError as error:
            formulario.add_error(
                None,
                " ".join(error.messages)
            )

        except (
            IntegrityError,
            DatabaseError,
            Cliente.DoesNotExist
        ):
            formulario.add_error(
                None,
                "No fue posible actualizar el cliente."
            )

        else:
            messages.success(
                request,
                "Cliente actualizado correctamente."
            )

            return redirect(
                "inmuebles:detalle_cliente",
                cliente_id=cliente.pk
            )

    return render(
        request,
        "inmuebles/clientes/formulario.html",
        {
            "formulario": formulario,
            "modo": "editar",
            "cliente": cliente,
        }
    )


@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
def detalle_cliente(request, cliente_id):

    verificar_personal_interno(request.user)

    cliente = get_object_or_404(
        Cliente.objects.activos()
        .select_related("usuario"),
        pk=cliente_id
    )

    visitas = (
        Visita.objects.activos()
        .filter(id_cliente_id=cliente.pk)
        .select_related("id_inmueble")
        .order_by("-fecha_hora")
    )

    administrador = es_administrador_clientes(
        request.user
    )

    return render(
        request,
        "inmuebles/clientes/detalle.html",
        {
            "cliente": cliente,
            "visitas": visitas,
            "puede_editar": request.user.has_perm(
                "inmuebles.change_inmueble"
            ),
            "puede_vincular": (
                administrador
                and request.user.has_perm(
                    "inmuebles.change_inmueble"
                )
            ),
            "puede_eliminar": (
                administrador
                and request.user.has_perms([
                    "inmuebles.delete_inmueble",
                    "cuentas.delete_usuario",
                ])
            ),
        }
    )


@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
def vincular_cuenta_cliente(request, cliente_id):

    if not es_administrador_clientes(request.user):
        raise PermissionDenied

    cliente = get_object_or_404(
        Cliente.objects.activos(),
        pk=cliente_id
    )

    formulario = VincularUsuarioClienteForm(
        request.POST or None,
        cliente=cliente
    )

    if request.method == "POST" and formulario.is_valid():

        try:
            vincular_usuario(
                cliente.pk,
                formulario.cleaned_data["usuario"]
            )

        except ValidationError as error:
            formulario.add_error(
                "usuario",
                " ".join(error.messages)
            )

        except (
            IntegrityError,
            DatabaseError,
            Cliente.DoesNotExist
        ):
            formulario.add_error(
                "usuario",
                "No fue posible vincular la cuenta."
            )

        else:
            messages.success(
                request,
                "La vinculación se actualizó correctamente."
            )

            return redirect(
                "inmuebles:detalle_cliente",
                cliente_id=cliente.pk
            )

    return render(
        request,
        "inmuebles/clientes/vincular.html",
        {
            "cliente": cliente,
            "formulario": formulario,
        }
    )


@login_required
@permission_required(
    (
        "inmuebles.delete_inmueble",
        "cuentas.delete_usuario",
    ),
    raise_exception=True
)
@require_POST
def desactivar_cliente_view(request, cliente_id):
    """
    Desactiva un cliente y su cuenta vinculada,
    conservando sus registros históricos.
    """
    if not es_administrador_clientes(request.user):
        raise PermissionDenied

    try:
        nombre = desactivar_cliente(cliente_id)
    except Cliente.DoesNotExist:
        messages.error(
            request,
            "El cliente solicitado no existe."
        )
    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages)
        )
    except (IntegrityError, DatabaseError):
        messages.error(
            request,
            "No fue posible desactivar el cliente."
        )
    else:
        messages.success(
            request,
            f"El cliente {nombre} se desactivó "
            "correctamente. Su información permanece "
            "almacenada."
        )

    return redirect("inmuebles:clientes")

# ============================================================
# GESTIÓN DE OFICINAS Y ZONAS
# ============================================================

UBICACIONES = {

    "oficinas": {
        "modelo": Oficina,
        "formulario": OficinaForm,
        "singular": "oficina",
        "plural": "oficinas",
        "icono": "business",
    },

    "zonas": {
        "modelo": Zona,
        "formulario": ZonaForm,
        "singular": "zona",
        "plural": "zonas",
        "icono": "location_on",
    },

}


# ============================================================
# VALIDACIONES AUXILIARES
# ============================================================

def verificar_administrador_ubicaciones(usuario):

    if not (
        usuario.is_superuser
        or usuario.groups.filter(
            name="Administrador"
        ).exists()
    ):

        raise PermissionDenied


def obtener_configuracion_ubicacion(request, tipo):

    verificar_administrador_ubicaciones(
        request.user
    )

    configuracion = UBICACIONES.get(tipo)

    if configuracion is None:

        raise Http404(
            "El módulo solicitado no existe."
        )

    return configuracion


# ============================================================
# LISTAR OFICINAS Y ZONAS
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
def listar_ubicaciones(request, tipo):

    configuracion = obtener_configuracion_ubicacion(
        request,
        tipo
    )

    modelo = configuracion["modelo"]

    busqueda = request.GET.get(
        "q", ""
    ).strip()

    registros = modelo.objects.activos()

    if busqueda:

        registros = registros.filter(
            nombre__icontains=busqueda
        )

    registros = registros.annotate(

        en_uso=Exists(

            inmuebles_asociados(
                modelo,
                OuterRef("pk")
            ).activos()

        )

    ).order_by("nombre", "pk")

    pagina = Paginator(
        registros,
        10
    ).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "inmuebles/ubicaciones/listar.html",
        {
            "tipo": tipo,
            "configuracion": configuracion,
            "registros": pagina,
            "busqueda": busqueda,

            "puede_desactivar": (
                request.user.has_perm(
                    "inmuebles.delete_inmueble"
                )
            ),
        }
    )


# ============================================================
# REGISTRAR OFICINA O ZONA
# ============================================================

@login_required
@permission_required(
    "inmuebles.add_inmueble",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
def registrar_ubicacion(request, tipo):

    configuracion = obtener_configuracion_ubicacion(
        request,
        tipo
    )

    clase_formulario = configuracion["formulario"]

    if request.method == "POST":

        formulario = clase_formulario(
            request.POST
        )

        if formulario.is_valid():

            try:

                registro = crear_ubicacion(
                    formulario
                )

            except ValidationError as error:

                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except DatabaseError:

                formulario.add_error(
                    None,
                    "No fue posible guardar el registro."
                )

            else:

                messages.success(
                    request,
                    f"Se registró correctamente: "
                    f"{registro.nombre}."
                )

                return redirect(
                    "inmuebles:detalle_ubicacion",
                    tipo=tipo,
                    registro_id=registro.pk
                )

    else:

        formulario = clase_formulario()

    return render(
        request,
        "inmuebles/ubicaciones/formulario.html",
        {
            "tipo": tipo,
            "configuracion": configuracion,
            "formulario": formulario,
            "modo": "crear",
        }
    )


# ============================================================
# DETALLE DE OFICINA O ZONA
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
def detalle_ubicacion(
    request,
    tipo,
    registro_id
):

    configuracion = obtener_configuracion_ubicacion(
        request,
        tipo
    )

    modelo = configuracion["modelo"]

    registro = get_object_or_404(
        modelo.objects.activos(),
        pk=registro_id
    )

    asociados = inmuebles_asociados(
        modelo,
        registro.pk
    )

    inmuebles = (
        asociados.activos()
        .order_by("referencia")
    )

    return render(
        request,
        "inmuebles/ubicaciones/detalle.html",
        {
            "tipo": tipo,
            "configuracion": configuracion,
            "registro": registro,
            "inmuebles": inmuebles,

            "total_activos": (
                inmuebles.count()
            ),

            "total_desactivados": (
                asociados.desactivados().count()
            ),
        }
    )


# ============================================================
# EDITAR OFICINA O ZONA
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
def editar_ubicacion(
    request,
    tipo,
    registro_id
):

    configuracion = obtener_configuracion_ubicacion(
        request,
        tipo
    )

    modelo = configuracion["modelo"]

    clase_formulario = configuracion["formulario"]

    registro = get_object_or_404(
        modelo.objects.activos(),
        pk=registro_id
    )

    if request.method == "POST":

        formulario = clase_formulario(
            request.POST,
            instance=registro
        )

        if formulario.is_valid():

            try:

                actualizado = actualizar_ubicacion(
                    modelo,
                    registro.pk,
                    formulario
                )

            except ValidationError as error:

                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except DatabaseError:

                formulario.add_error(
                    None,
                    "No fue posible actualizar el registro."
                )

            else:

                messages.success(
                    request,
                    f"{actualizado.nombre} se "
                    "actualizó correctamente."
                )

                return redirect(
                    "inmuebles:detalle_ubicacion",
                    tipo=tipo,
                    registro_id=actualizado.pk
                )

    else:

        formulario = clase_formulario(
            instance=registro
        )

    return render(
        request,
        "inmuebles/ubicaciones/formulario.html",
        {
            "tipo": tipo,
            "configuracion": configuracion,
            "formulario": formulario,
            "registro": registro,
            "modo": "editar",
        }
    )


# ============================================================
# DESACTIVAR OFICINA O ZONA
# ============================================================

@login_required
@permission_required(
    "inmuebles.delete_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_ubicacion_view(
    request,
    tipo,
    registro_id
):

    configuracion = obtener_configuracion_ubicacion(
        request,
        tipo
    )

    modelo = configuracion["modelo"]

    try:

        registro = desactivar_ubicacion(
            modelo,
            registro_id
        )

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible desactivar el registro."
        )

    else:

        messages.success(
            request,
            f"{registro.nombre} fue desactivada "
            "correctamente. Su información "
            "permanece almacenada."
        )

    return redirect(
        "inmuebles:ubicaciones",
        tipo=tipo
    )

# ============================================================
# PORTAL DEL CLIENTE
# ============================================================

@rol_requerido("Cliente")
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
@never_cache
def solicitar_visita_cliente(request, inmueble_id):

    cliente = obtener_cliente_autenticado(
        request.user
    )

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    if not Oferta.objects.activos().filter(
        id_inmueble_id=inmueble.pk
    ).exists():

        messages.error(
            request,
            "Este inmueble no dispone de "
            "ofertas comerciales activas."
        )

        return redirect(
            "inmuebles:detalle",
            inmueble_id=inmueble.pk
        )

    formulario = SolicitarVisitaForm(
        request.POST
        if request.method == "POST"
        else None
    )

    if request.method == "POST" and formulario.is_valid():

        try:

            visita = solicitar_visita(
                usuario_id=request.user.pk,
                inmueble_id=inmueble.pk,
                fecha_hora=formulario.cleaned_data[
                    "fecha_hora"
                ],
                comentario=formulario.cleaned_data[
                    "comentario"
                ]
            )

        except ValidationError as error:

            formulario.add_error(
                None,
                " ".join(error.messages)
            )

        except DatabaseError:

            formulario.add_error(
                None,
                "No fue posible registrar la solicitud."
            )

        else:

            messages.success(
                request,
                "Tu solicitud fue registrada correctamente. "
                "Espera la confirmación de la inmobiliaria."
            )

            return redirect(
                "inmuebles:detalle_mi_visita",
                visita_id=visita.pk
            )

    return render(
        request,
        "inmuebles/visitas/solicitar.html",
        {
            "cliente": cliente,
            "inmueble": inmueble,
            "formulario": formulario,
        }
    )
    

def consultar_visitas_cliente(usuario):

    cliente = obtener_cliente_autenticado(
        usuario
    )

    visitas = (
        Visita.objects.activos()
        .filter(
            id_cliente_id=cliente.pk,
            id_cliente__usuario_id=usuario.pk,
            id_cliente__activo=True
        )
        .select_related(
            "id_cliente",
            "id_inmueble"
        )
    )

    return anotar_ficha_visita(visitas)
    

@rol_requerido("Cliente")
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
@never_cache
def mis_visitas(request):

    visitas = consultar_visitas_cliente(
        request.user
    )

    estado = request.GET.get(
        "estado",
        ""
    )

    estados_validos = dict(ESTADOS_VISITA)

    if estado in estados_validos:

        visitas = visitas.filter(
            estado=estado
        )

    else:

        estado = ""

    visitas = visitas.order_by(
        "-fecha_hora",
        "-pk"
    )

    pagina = Paginator(
        visitas,
        10
    ).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "inmuebles/visitas/mis_visitas.html",
        {
            "visitas": pagina,
            "estado": estado,
            "estados": ESTADOS_VISITA,
            "ahora": timezone.now(),
        }
    )
    

@rol_requerido("Cliente")
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
@never_cache
def detalle_mi_visita(request, visita_id):

    visita = get_object_or_404(
        consultar_visitas_cliente(request.user),
        pk=visita_id
    )

    motivo = motivo_cancelacion_cliente(
        visita
    )

    return render(
        request,
        "inmuebles/visitas/mi_detalle.html",
        {
            "visita": visita,
            "ahora": timezone.now(),

            "puede_cancelar": not bool(motivo),

            "motivo_cancelacion": motivo,
        }
    )
    

@rol_requerido("Cliente")
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_POST
def cancelar_mi_visita(request, visita_id):

    try:

        cancelar_visita_cliente(
            usuario_id=request.user.pk,
            visita_id=visita_id
        )

    except Visita.DoesNotExist as error:

        raise Http404(
            "La visita solicitada no existe."
        ) from error

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible cancelar la visita."
        )

    else:

        messages.success(
            request,
            "Tu visita fue cancelada correctamente."
        )

    return redirect(
        "inmuebles:detalle_mi_visita",
        visita_id=visita_id
    )
    

# ============================================================
# CAMBIOS ADMINISTRATIVOS DE ESTADO DE VISITAS
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def cambiar_estado_visita_view(request, visita_id):

    verificar_personal_interno(
        request.user
    )

    destino = request.POST.get(
        "estado",
        ""
    )

    if destino not in (
        "CONFIRMADA",
        "REALIZADA",
        "CANCELADA",
    ):

        messages.error(
            request,
            "El estado solicitado no es válido."
        )

        return redirect(
            "inmuebles:detalle_visita",
            visita_id=visita_id
        )

    try:

        visita = cambiar_estado_visita(
            visita_id,
            destino
        )

    except Visita.DoesNotExist as error:

        raise Http404(
            "La visita no existe."
        ) from error

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible actualizar el estado."
        )

    else:

        if destino == "CONFIRMADA":

            messages.success(

                request,

                "La visita fue confirmada correctamente. "
                "Su ficha PDF ya está disponible "
                "para visualizar y descargar."

            )

        else:

            messages.success(

                request,

                f"La visita ahora está "
                f"{visita.get_estado_display().lower()}."

            )

    return redirect(
        "inmuebles:detalle_visita",
        visita_id=visita_id
    )
    

# ============================================================
# FICHAS PDF DE VISITAS
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
@never_cache
def consultar_ficha_visita(
    request,
    visita_id,
    descargar=True
):

    rol = obtener_rol(request.user)

    if rol == "Cliente":

        # Solo visitas propias del usuario autenticado.

        visitas = consultar_visitas_cliente(
            request.user
        )

    elif rol in (
        "Administrador",
        "Vendedor"
    ):

        verificar_personal_interno(
            request.user
        )

        visitas = Visita.objects.activos()

    else:

        raise PermissionDenied(
            "No tienes permiso para consultar fichas."
        )

    visitas = visitas.filter(

        pk=visita_id,

        estado__in=ESTADOS_CON_FICHA

    )

    ficha = get_object_or_404(

        FichaVisita.objects.filter(

            visita_id__in=(
                visitas.order_by().values("pk")
            )

        ),

        pk=visita_id

    )

    contenido = BytesIO(
        bytes(ficha.archivo_pdf)
    )

    respuesta = FileResponse(

        contenido,

        content_type="application/pdf",

        as_attachment=descargar,

        filename=f"ficha_visita_{visita_id}.pdf"

    )

    respuesta["X-Content-Type-Options"] = "nosniff"

    return respuesta

# ============================================================
# FICHAS PDF DE VISITAS
# ============================================================

@login_required
@permission_required(
    "inmuebles.view_inmueble",
    raise_exception=True
)
@require_GET
@never_cache
def consultar_ficha_visita(
    request,
    visita_id,
    descargar=True
):

    rol = obtener_rol(request.user)

    if rol == "Cliente":

        # Solo visitas propias del usuario autenticado.

        visitas = consultar_visitas_cliente(
            request.user
        )

    elif rol in (
        "Administrador",
        "Vendedor"
    ):

        verificar_personal_interno(
            request.user
        )

        visitas = Visita.objects.activos()

    else:

        raise PermissionDenied(
            "No tienes permiso para consultar fichas."
        )

    visitas = visitas.filter(

        pk=visita_id,

        estado__in=ESTADOS_CON_FICHA

    )

    ficha = get_object_or_404(

        FichaVisita.objects.filter(

            visita_id__in=(
                visitas.order_by().values("pk")
            )

        ),

        pk=visita_id

    )

    contenido = BytesIO(
        bytes(ficha.archivo_pdf)
    )

    respuesta = FileResponse(

        contenido,

        content_type="application/pdf",

        as_attachment=descargar,

        filename=f"ficha_visita_{visita_id}.pdf"

    )

    respuesta["X-Content-Type-Options"] = "nosniff"

    return respuesta

# ============================================================
# GESTIÓN DE IMÁGENES DE INMUEBLES
# ============================================================

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
@never_cache
def gestionar_imagenes(request, inmueble_id):

    verificar_personal_interno(
        request.user
    )

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    formulario = CargarImagenesForm(
        request.POST
        if request.method == "POST"
        else None,

        request.FILES
        if request.method == "POST"
        else None
    )

    if request.method == "POST" and formulario.is_valid():

        try:

            registros = registrar_imagenes(

                inmueble.pk,

                formulario.cleaned_data[
                    "imagenes"
                ]

            )

        except Inmueble.DoesNotExist as error:

            raise Http404(
                "El inmueble ya no está disponible."
            ) from error

        except ValidationError as error:

            formulario.add_error(
                "imagenes",
                " ".join(error.messages)
            )

        except (DatabaseError, OSError):

            formulario.add_error(
                None,
                "No fue posible almacenar "
                "las fotografías."
            )

        else:

            messages.success(

                request,

                f"Se registraron correctamente "
                f"{len(registros)} fotografías."

            )

            return redirect(
                "inmuebles:gestionar_imagenes",
                inmueble_id=inmueble.pk
            )

    imagenes = list(
        imagenes_activas(inmueble.pk)
    )

    for imagen in imagenes:

        imagen.archivo_disponible = (
            existe_archivo(imagen)
        )

    total = len(imagenes)

    return render(

        request,

        "inmuebles/imagenes/gestionar.html",

        {
            "inmueble": inmueble,

            "formulario": formulario,

            "imagenes": imagenes,

            "total_imagenes": total,

            "maximo_imagenes": MAX_IMAGENES,

            "cupos_disponibles": max(
                0,
                MAX_IMAGENES - total
            ),

            "puede_cargar": total < MAX_IMAGENES,
        }
    )
    

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
@never_cache
def editar_imagen_view(
    request,
    inmueble_id,
    imagen_id
):

    verificar_personal_interno(
        request.user
    )

    inmueble = get_object_or_404(
        Inmueble.objects.activos(),
        pk=inmueble_id
    )

    imagen = get_object_or_404(

        InmuebleImagen.objects.activos(),

        pk=imagen_id,

        id_inmueble_id=inmueble.pk

    )

    formulario = EditarImagenForm(

        request.POST
        if request.method == "POST"
        else None,

        request.FILES
        if request.method == "POST"
        else None,

        initial={
            "descripcion": imagen.descripcion,
        }

    )

    if request.method == "POST" and formulario.is_valid():

        try:

            actualizar_imagen(

                inmueble.pk,

                imagen.pk,

                formulario.cleaned_data[
                    "descripcion"
                ],

                formulario.cleaned_data[
                    "imagen"
                ]

            )

        except (
            Inmueble.DoesNotExist,
            InmuebleImagen.DoesNotExist
        ) as error:

            raise Http404(
                "La fotografía ya no está disponible."
            ) from error

        except ValidationError as error:

            formulario.add_error(
                None,
                " ".join(error.messages)
            )

        except (DatabaseError, OSError):

            formulario.add_error(
                None,
                "No fue posible actualizar "
                "la fotografía."
            )

        else:

            messages.success(
                request,
                "La fotografía fue actualizada."
            )

            return redirect(
                "inmuebles:gestionar_imagenes",
                inmueble_id=inmueble.pk
            )

    return render(

        request,

        "inmuebles/imagenes/editar.html",

        {
            "inmueble": inmueble,

            "imagen": imagen,

            "archivo_disponible": (
                existe_archivo(imagen)
            ),

            "formulario": formulario,
        }
    )
    

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def imagen_principal_view(
    request,
    inmueble_id,
    imagen_id
):

    verificar_personal_interno(
        request.user
    )

    try:

        establecer_imagen_principal(
            inmueble_id,
            imagen_id
        )

    except (
        Inmueble.DoesNotExist,
        InmuebleImagen.DoesNotExist
    ) as error:

        raise Http404 from error

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible cambiar la portada."
        )

    else:

        messages.success(
            request,
            "Imagen principal actualizada."
        )

    return redirect(
        "inmuebles:gestionar_imagenes",
        inmueble_id=inmueble_id
    )
    

@login_required
@permission_required(
    "inmuebles.change_inmueble",
    raise_exception=True
)
@require_POST
def desactivar_imagen_view(
    request,
    inmueble_id,
    imagen_id
):

    verificar_personal_interno(
        request.user
    )

    try:

        desactivar_imagen(
            inmueble_id,
            imagen_id
        )

    except (
        Inmueble.DoesNotExist,
        InmuebleImagen.DoesNotExist
    ) as error:

        raise Http404 from error

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible desactivar "
            "la fotografía."
        )

    else:

        messages.success(
            request,
            "La fotografía fue desactivada. "
            "Puede recuperarse desde el "
            "centro de elementos desactivados."
        )

    return redirect(
        "inmuebles:gestionar_imagenes",
        inmueble_id=inmueble_id
    )
    

# ============================================================
# VISUALIZACIÓN PÚBLICA DE IMÁGENES
# ============================================================

@require_GET
@never_cache
def ver_imagen(request, imagen_id):

    imagen = get_object_or_404(

        InmuebleImagen.objects.activos()
        .filter(
            id_inmueble__activo=True
        ),

        pk=imagen_id

    )

    try:

        archivo = almacenamiento_imagenes().open(
            imagen.ruta_imagen,
            "rb"
        )

    except (OSError, ValueError) as error:

        raise Http404(
            "La fotografía no está disponible."
        ) from error

    respuesta = FileResponse(

        archivo,

        content_type="image/jpeg",

        as_attachment=False,

        filename=f"inmueble_{imagen.pk}.jpg"

    )

    respuesta["X-Content-Type-Options"] = "nosniff"

    return respuesta

