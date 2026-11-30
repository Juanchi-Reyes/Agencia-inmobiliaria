
from django.urls import path

from . import views


app_name = "cuentas"


urlpatterns = [
    path(
        "registro/",
        views.registro,
        name="registro"
    ),

    path(
        "login/",
        views.InicioSesionView.as_view(),
        name="login"
    ),

    # ============================================================
    # MI CUENTA
    # ============================================================

    path(
        "mi-cuenta/",
        views.mi_cuenta,
        name="mi_cuenta"
    ),

    path(
        "mi-cuenta/editar/",
        views.editar_mi_perfil,
        name="editar_mi_perfil"
    ),

    path(
        "mi-cuenta/password/",
        views.cambiar_mi_password,
        name="cambiar_mi_password"
    ),

# ============================================================
# RECUPERACIÓN DE CONTRASEÑA
# ============================================================

path(
    "recuperar/",
    views.solicitar_recuperacion,
    name="recuperacion_solicitar"
),

path(
    "recuperar/verificar/",
    views.verificar_recuperacion,
    name="recuperacion_verificar"
),

path(
    "recuperar/nueva-password/",
    views.nueva_password_recuperacion,
    name="recuperacion_nueva_password"
),


    path(
        "panel/",
        views.panel,
        name="panel"
    ),

    path(
        "panel/administrador/",
        views.panel_administrador,
        name="panel_administrador"
    ),

    path(
        "panel/vendedor/",
        views.panel_vendedor,
        name="panel_vendedor"
    ),

    path(
        "panel/cliente/",
        views.panel_cliente,
        name="panel_cliente"
    ),

    path(
        "logout/",
        views.cerrar_sesion,
        name="logout"
    ),
    
    path(
        "usuarios/",
        views.listar_usuarios,
        name="listar_usuarios"
    ),

    path(
        "usuarios/crear/",
        views.crear_usuario,
        name="crear_usuario"
    ),

    path(
        "usuarios/<int:usuario_id>/editar/",
        views.editar_usuario,
        name="editar_usuario"
    ),

    path(
        "usuarios/<int:usuario_id>/desactivar/",
        views.desactivar_usuario,
        name="desactivar_usuario"
    ),
    
    path(
    "usuarios/<int:usuario_id>/reactivar/",
    views.reactivar_usuario,
    name="reactivar_usuario"
    ),

# ============================================================
# MÓDULO CENTRAL DE ELEMENTOS DESACTIVADOS
# ============================================================

path(
    "desactivados/",
    views.panel_desactivados,
    name="panel_desactivados"
),

path(
    "desactivados/<str:tipo>/",
    views.listar_desactivados,
    name="listar_desactivados"
),

path(
    "desactivados/<str:tipo>/<str:identificador>/",
    views.detalle_desactivado,
    name="detalle_desactivado"
),

path(
    "desactivados/<str:tipo>/<str:identificador>/reactivar/",
    views.reactivar_elemento_view,
    name="reactivar_elemento"
),
]

