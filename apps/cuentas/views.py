
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView
from django.core.exceptions import (
    ObjectDoesNotExist,
    PermissionDenied,
    ValidationError,
)
from django.core.paginator import Paginator
from django.db import (
    transaction,
    IntegrityError,
    DatabaseError,
)
from django.http import Http404
from django.shortcuts import render, redirect
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST
from apps.inmuebles.busqueda_services import catalogo_activo
from apps.inmuebles.models import Cliente, Inmueble, Propietario, Oficina, Visita, Zona

from .decorators import rol_requerido
from .forms import (
    CrearUsuarioAdminForm,
    EditarUsuarioAdminForm,
    RegistroUsuarioForm,
    SolicitarRecuperacionForm,
    VerificarCodigoRecuperacionForm,
)
from .roles import obtener_rol

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import permission_required
from django.shortcuts import get_object_or_404

from .servicios import (
    administradores_activos,
    motivo_bloqueo_desactivacion,
    motivo_bloqueo_reactivacion,
    desactivar_cuenta_usuario,
    reactivar_cuenta_usuario,
    actualizar_usuario_con_perfil,
)
from .recuperacion_services import (
    CLAVE_CODIGO_VISIBLE,
    limpiar_recuperacion,
    puede_solicitar_codigo,
    generar_codigo,
    obtener_estado,
    comprobar_codigo,
    cuentas_recuperables,
)
from .desactivados_services import (
    obtener_categoria,
    permiso_reactivacion,
    resumen_desactivados,
    buscar_desactivados,
    interpretar_identificador,
    obtener_queryset_detallado,
    preparar_elemento,
    preparar_detalle,
    reactivar_elemento,
)

Usuario = get_user_model()

def registro(request):

    if request.user.is_authenticated:
        return redirect("cuentas:panel")

    if request.method == "POST":
        formulario = RegistroUsuarioForm(request.POST)

        if formulario.is_valid():

            with transaction.atomic():

                # 1. Crear la cuenta de usuario
                usuario = formulario.save()

                # 2. Asignar el grupo Cliente
                grupo_cliente = Group.objects.get(
                    name="Cliente"
                )

                usuario.groups.add(grupo_cliente)

                # 3. Construir el nombre completo
                nombre_completo = (
                    f"{usuario.first_name} {usuario.last_name}"
                ).strip()

                # 4. Crear el perfil comercial
                Cliente.objects.create(
                    usuario=usuario,
                    nombre=nombre_completo,
                    telefono=formulario.cleaned_data["telefono"]
                )

            # 5. Iniciar sesión
            login(request, usuario)

            messages.success(
                request,
                "Tu cuenta fue creada correctamente."
            )

            return redirect("cuentas:panel")

    else:
        formulario = RegistroUsuarioForm()

    return render(
        request,
        "cuentas/registro.html",
        {"formulario": formulario}
    )


class InicioSesionView(LoginView):
    template_name = "cuentas/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("cuentas:panel")




@login_required
def panel(request):

    rol = obtener_rol(request.user)

    if rol == "Administrador":
        return redirect("cuentas:panel_administrador")

    if rol == "Vendedor":
        return redirect("cuentas:panel_vendedor")

    if rol == "Cliente":
        return redirect("cuentas:panel_cliente")

    return render(
        request,
        "cuentas/sin_rol.html",
        status=403
    )


@rol_requerido("Administrador")
def panel_administrador(request):

    total_propietarios = (
        Propietario.objects.activos().count()
    )
    total_clientes = Cliente.objects.activos().count()
    contexto = {
        "total_usuarios": (
            Usuario.objects.filter(
                is_active=True
            ).count()
        ),
        "total_clientes": total_clientes,
        "total_inmuebles": Inmueble.objects.activos().count(),
        "total_propietarios": total_propietarios,
        "total_oficinas": Oficina.objects.activos().count(),
        "total_zonas": Zona.objects.activos().count(),
        "es_administrador": True,
    }
    return render(
        request,
        "cuentas/panel_administrador.html",
        contexto
    )


@rol_requerido("Vendedor")
def panel_vendedor(request):

    total_clientes = Cliente.objects.activos().count()
    contexto = {
        "total_inmuebles": Inmueble.objects.activos().count(),
        "total_propietarios": (
            Propietario.objects.activos().count()
        ),
        "total_clientes": total_clientes,
        "es_vendedor": True,
    }
    return render(
        request,
        "cuentas/panel_vendedor.html",
        contexto
    )


@rol_requerido("Cliente")
@require_GET
@never_cache
def panel_cliente(request):

    if Cliente.objects.desactivados().filter(
        usuario=request.user
    ).exists():

        raise PermissionDenied(
            "Tu perfil de cliente se encuentra "
            "desactivado."
        )

    cliente = Cliente.objects.activos().filter(
        usuario=request.user
    ).first()

    visitas = Visita.objects.none()

    if cliente is not None:

        visitas = Visita.objects.activos().filter(
            id_cliente_id=cliente.pk,
            id_cliente__usuario_id=request.user.pk,
            id_cliente__activo=True
        )

    contexto = {

        "cliente": cliente,

        "total_inmuebles": (
            catalogo_activo()
            .filter(oferta__activo=True)
            .distinct()
            .count()
        ),

        "total_visitas": visitas.count(),

        "visitas_pendientes": visitas.filter(
            estado="PENDIENTE"
        ).count(),

        "visitas_confirmadas": visitas.filter(
            estado="CONFIRMADA",
            fecha_hora__gt=timezone.now(),
            id_inmueble__activo=True
        ).count(),

        "visitas_realizadas": visitas.filter(
            estado="REALIZADA"
        ).count(),

        "visitas_canceladas": visitas.filter(
            estado="CANCELADA"
        ).count(),

    }

    return render(
        request,
        "cuentas/panel_cliente.html",
        contexto
    )


@login_required
@require_POST
def cerrar_sesion(request):
    from django.contrib.auth import logout

    logout(request)

    messages.success(
        request,
        "Has cerrado sesión correctamente."
    )

    return redirect("cuentas:login")


@rol_requerido("Administrador")
@permission_required(
    "cuentas.view_usuario",
    raise_exception=True
)
@require_GET
def listar_usuarios(request):

    # Compatibilidad con el listado anterior.

    if request.GET.get("estado") == "desactivados":

        return redirect(
            "cuentas:listar_desactivados",
            tipo="usuarios"
        )

    usuarios = list(

        Usuario.objects.filter(
            is_active=True
        )
        .prefetch_related("groups")
        .order_by("id")

    )

    total_administradores = (
        administradores_activos().count()
    )

    for usuario in usuarios:

        usuario.motivo_bloqueo = (
            motivo_bloqueo_desactivacion(
                usuario,
                request.user.pk,
                total_administradores
            )
        )

    return render(
        request,
        "cuentas/usuarios/listar.html",
        {
            "usuarios": usuarios,
            "estado": "activos",

            "total_activos": len(usuarios),

            "total_desactivados": (
                Usuario.objects.filter(
                    is_active=False
                ).count()
            ),
        }
    )


@rol_requerido("Administrador")
@permission_required(
    "cuentas.add_usuario",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
def crear_usuario(request):

    if request.method == "POST":
        formulario = CrearUsuarioAdminForm(
            request.POST
        )

        if formulario.is_valid():

            with transaction.atomic():

                usuario = formulario.save(
                    commit=False
                )

                usuario.is_staff = False
                usuario.is_superuser = False
                usuario.is_active = True
                usuario.save()

                rol = formulario.cleaned_data["rol"]

                grupo = Group.objects.get(
                    name=rol
                )

                usuario.groups.set([grupo])

                if rol == "Cliente":

                    nombre_completo = (
                        f"{usuario.first_name} "
                        f"{usuario.last_name}"
                    ).strip()

                    Cliente.objects.create(
                        usuario=usuario,
                        nombre=nombre_completo,
                    )

            messages.success(
                request,
                "Usuario creado correctamente."
            )

            return redirect(
                "cuentas:listar_usuarios"
            )

    else:
        formulario = CrearUsuarioAdminForm()

    return render(
        request,
        "cuentas/usuarios/formulario.html",
        {
            "formulario": formulario,
            "titulo": "Crear usuario",
        }
    )


@rol_requerido("Administrador")
@permission_required(
    "cuentas.change_usuario",
    raise_exception=True
)
@require_http_methods(["GET", "POST"])
def editar_usuario(request, usuario_id):

    usuario = get_object_or_404(
        Usuario,
        pk=usuario_id,
        is_active=True
    )

    if usuario.is_superuser or usuario.is_staff:

        messages.error(
            request,
            "Esta cuenta administrativa está protegida."
        )

        return redirect(
            "cuentas:listar_usuarios"
        )

    if request.method == "POST":

        formulario = EditarUsuarioAdminForm(
            request.POST,
            instance=usuario
        )

        if formulario.is_valid():

            try:

                actualizar_usuario_con_perfil(
                    usuario.pk,
                    formulario,
                    request.user.pk
                )

            except ValidationError as error:

                formulario.add_error(
                    None,
                    " ".join(error.messages)
                )

            except (
                DatabaseError,
                Usuario.DoesNotExist
            ):

                formulario.add_error(
                    None,
                    "No fue posible actualizar el usuario."
                )

            else:

                messages.success(
                    request,
                    "Usuario actualizado correctamente."
                )

                return redirect(
                    "cuentas:listar_usuarios"
                )

    else:

        rol_actual = obtener_rol(usuario)

        formulario = EditarUsuarioAdminForm(
            instance=usuario,
            initial={
                "rol": rol_actual
            }
        )

    return render(
        request,
        "cuentas/usuarios/formulario.html",
        {
            "formulario": formulario,
            "titulo": "Editar usuario",
        }
    )


@rol_requerido("Administrador")
@permission_required(
    "cuentas.delete_usuario",
    raise_exception=True
)
@require_POST
def desactivar_usuario(request, usuario_id):

    try:

        usuario = desactivar_cuenta_usuario(
            usuario_id,
            request.user.pk
        )

    except Usuario.DoesNotExist:

        messages.error(
            request,
            "La cuenta solicitada no existe."
        )

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible desactivar el usuario."
        )

    else:

        messages.success(
            request,
            f"El usuario {usuario.username} fue "
            "desactivado correctamente. "
            "Su información permanece almacenada."
        )

    return redirect(
        "cuentas:listar_usuarios"
    )


def reactivar_usuario(request, usuario_id):
    return reactivar_elemento_view(
        request,
        tipo="usuarios",
        identificador=str(usuario_id)
    )


# ============================================================
# RECUPERACIÓN DE CONTRASEÑA - DEMOSTRACIÓN LOCAL
# ============================================================


def solo_recuperacion_local(vista):
    """
    Impide utilizar este sistema de demostración
    fuera del entorno de desarrollo local.

    No sustituye la verificación de identidad.
    """

    @wraps(vista)
    def protegida(request, *args, **kwargs):

        direccion = request.META.get(
            "REMOTE_ADDR", ""
        )

        if not settings.DEBUG or direccion not in (
            "127.0.0.1",
            "::1",
        ):
            raise Http404(
                "Recuperación de demostración no disponible."
            )

        return vista(request, *args, **kwargs)

    return protegida


# ============================================================
# PASO 1 - IDENTIFICAR LA CUENTA
# ============================================================

@never_cache
@solo_recuperacion_local
@require_http_methods(["GET", "POST"])
def solicitar_recuperacion(request):

    if request.user.is_authenticated:
        return redirect("cuentas:panel")

    formulario = SolicitarRecuperacionForm(
        request.POST or None
    )

    if request.method == "POST" and formulario.is_valid():

        identificador = formulario.cleaned_data[
            "identificador"
        ]

        espera = puede_solicitar_codigo(request)

        if espera > 0:
            formulario.add_error(
                None,
                f"Espera {espera} segundos antes "
                "de solicitar otro código."
            )

        else:
            # Primero buscar por nombre de usuario.
            usuario = cuentas_recuperables().filter(
                username__iexact=identificador
            ).first()

            # Si no existe, buscar por correo.
            if usuario is None:
                usuario = cuentas_recuperables().filter(
                    email__iexact=identificador
                ).first()

            if usuario is None:
                formulario.add_error(
                    "identificador",
                    "La cuenta no está disponible para "
                    "la recuperación de demostración."
                )

            else:
                generar_codigo(request, usuario)

                return redirect(
                    "cuentas:recuperacion_verificar"
                )

    return render(
        request,
        "cuentas/recuperacion/solicitar.html",
        {
            "formulario": formulario,
        }
    )


# ============================================================
# PASO 2 - VERIFICAR CÓDIGO
# ============================================================

@never_cache
@solo_recuperacion_local
@require_http_methods(["GET", "POST"])
def verificar_recuperacion(request):

    if request.user.is_authenticated:
        return redirect("cuentas:panel")

    estado, usuario = obtener_estado(request)

    if estado is None:
        messages.error(
            request,
            "No existe una recuperación vigente. "
            "Solicita un nuevo código."
        )

        return redirect(
            "cuentas:recuperacion_solicitar"
        )

    if estado.get("verificado"):
        return redirect(
            "cuentas:recuperacion_nueva_password"
        )

    # El código de demostración se muestra
    # una única vez, al abrir esta página.
    codigo_demo = None

    if request.method == "GET":
        codigo_demo = request.session.pop(
            CLAVE_CODIGO_VISIBLE,
            None
        )

    formulario = VerificarCodigoRecuperacionForm(
        request.POST or None
    )

    if request.method == "POST" and formulario.is_valid():

        correcto, mensaje = comprobar_codigo(
            request,
            formulario.cleaned_data["codigo"]
        )

        if correcto:
            messages.success(
                request,
                "Código verificado. "
                "Ahora puedes cambiar tu contraseña."
            )

            return redirect(
                "cuentas:recuperacion_nueva_password"
            )

        formulario.add_error(
            "codigo",
            mensaje
        )

    return render(
        request,
        "cuentas/recuperacion/verificar.html",
        {
            "formulario": formulario,
            "codigo_demo": codigo_demo,
            "usuario": usuario,
        }
    )


# ============================================================
# PASO 3 - ESTABLECER NUEVA CONTRASEÑA
# ============================================================

@never_cache
@solo_recuperacion_local
@require_http_methods(["GET", "POST"])
@transaction.atomic
def nueva_password_recuperacion(request):

    if request.user.is_authenticated:

        return redirect("cuentas:panel")

    estado, usuario = obtener_estado(
        request,
        bloquear=(request.method == "POST")
    )

    if estado is None:

        messages.error(
            request,
            "La recuperación expiró o la cuenta "
            "ya no está disponible."
        )

        return redirect(
            "cuentas:recuperacion_solicitar"
        )

    if not estado.get("verificado"):

        return redirect(
            "cuentas:recuperacion_verificar"
        )

    formulario = SetPasswordForm(
        usuario,
        request.POST or None
    )

    if request.method == "POST" and formulario.is_valid():

        usuario = formulario.save(
            commit=False
        )

        usuario.save(
            update_fields=["password"]
        )

        limpiar_recuperacion(request)

        messages.success(
            request,
            "Tu contraseña fue actualizada "
            "correctamente. Inicia sesión."
        )

        return redirect(
            "cuentas:login"
        )

    return render(
        request,
        "cuentas/recuperacion/nueva_password.html",
        {
            "formulario": formulario,
        }
    )

# ============================================================
# MÓDULO CENTRAL DE ELEMENTOS DESACTIVADOS
# ============================================================

def obtener_configuracion_desactivados(request, tipo):

    if (
        tipo == "reportes"
        and not request.user.has_perm(
            "reportes.view_reporte"
        )
    ):

        raise PermissionDenied(
            "No tienes permiso para consultar reportes."
        )

    try:

        return obtener_categoria(tipo)

    except ValidationError as error:

        raise Http404(
            "La categoría solicitada no existe."
        ) from error


def obtener_clave_desactivados(tipo, identificador):

    try:

        return interpretar_identificador(
            tipo,
            identificador
        )

    except ValidationError as error:

        raise Http404(
            "El identificador solicitado no es válido."
        ) from error
        

@rol_requerido("Administrador")
@permission_required(
    (
        "cuentas.view_usuario",
        "inmuebles.view_inmueble",
    ),
    raise_exception=True
)
@require_GET
def panel_desactivados(request):

    categorias = resumen_desactivados()

    if not request.user.has_perm(
        "reportes.view_reporte"
    ):

        categorias = [
            categoria
            for categoria in categorias
            if categoria["tipo"] != "reportes"
        ]

    total = sum(
        categoria["cantidad"]
        for categoria in categorias
    )

    return render(
        request,
        "cuentas/desactivados/panel.html",
        {
            "categorias": categorias,
            "total": total,
            "total_categorias": len(categorias),
        }
    )
    

@rol_requerido("Administrador")
@permission_required(
    (
        "cuentas.view_usuario",
        "inmuebles.view_inmueble",
    ),
    raise_exception=True
)
@require_GET
def listar_desactivados(request, tipo):

    configuracion = (
        obtener_configuracion_desactivados(
            request,
            tipo
        )
    )

    busqueda = request.GET.get(
        "q", ""
    ).strip()[:200]

    registros = buscar_desactivados(
        tipo,
        busqueda
    )

    paginador = Paginator(
        registros,
        10
    )

    pagina = paginador.get_page(
        request.GET.get("page")
    )

    elementos = [

        preparar_elemento(
            tipo,
            registro
        )

        for registro in pagina.object_list

    ]

    puede_reactivar = request.user.has_perm(
        permiso_reactivacion(tipo)
    )

    return render(
        request,
        "cuentas/desactivados/listar.html",
        {
            "tipo": tipo,
            "configuracion": configuracion,
            "elementos": elementos,
            "pagina": pagina,
            "busqueda": busqueda,
            "total_resultados": paginador.count,
            "puede_reactivar": puede_reactivar,
        }
    )
    

@rol_requerido("Administrador")
@permission_required(
    (
        "cuentas.view_usuario",
        "inmuebles.view_inmueble",
    ),
    raise_exception=True
)
@require_GET
def detalle_desactivado(
    request,
    tipo,
    identificador
):

    configuracion = (
        obtener_configuracion_desactivados(
            request,
            tipo
        )
    )

    clave = obtener_clave_desactivados(
        tipo,
        identificador
    )

    registro = get_object_or_404(
        obtener_queryset_detallado(tipo),
        pk=clave
    )

    elemento = preparar_detalle(
        tipo,
        registro
    )

    puede_reactivar = request.user.has_perm(
        permiso_reactivacion(tipo)
    )

    return render(
        request,
        "cuentas/desactivados/detalle.html",
        {
            "tipo": tipo,
            "configuracion": configuracion,
            "elemento": elemento,
            "puede_reactivar": puede_reactivar,
        }
    )
    

@rol_requerido("Administrador")
@permission_required(
    (
        "cuentas.view_usuario",
        "inmuebles.view_inmueble",
    ),
    raise_exception=True
)
@require_POST
def reactivar_elemento_view(
    request,
    tipo,
    identificador
):

    configuracion = (
        obtener_configuracion_desactivados(
            request,
            tipo
        )
    )

    obtener_clave_desactivados(
        tipo,
        identificador
    )

    if not request.user.has_perm(
        permiso_reactivacion(tipo)
    ):

        raise PermissionDenied(
            "No tienes permiso para recuperar "
            "este tipo de registro."
        )

    try:

        reactivar_elemento(
            tipo,
            identificador,
            request.user.pk
        )

    except ObjectDoesNotExist:

        messages.error(
            request,
            "El registro solicitado no existe."
        )

    except ValidationError as error:

        messages.error(
            request,
            " ".join(error.messages)
        )

    except DatabaseError:

        messages.error(
            request,
            "No fue posible reactivar el registro. "
            "Intenta nuevamente."
        )

    else:

        messages.success(
            request,
            f"El registro {identificador} de la "
            f"categoría {configuracion['titulo']} "
            "fue reactivado correctamente."
        )

    return redirect(
        "cuentas:listar_desactivados",
        tipo=tipo
    )
    

