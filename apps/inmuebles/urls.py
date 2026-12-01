
from django.urls import path
from . import views

app_name = "inmuebles"

urlpatterns = [
    path("", views.lista_inmuebles, name="lista"),

    path(
        "gestion/",
        views.gestionar_inmuebles,
        name="gestionar"
    ),
    
    path(
    "acceder/",
    views.redireccion_inmuebles,
    name="acceder"
    ),
    
    path(
    "gestion/crear/",
    views.registrar_inmueble,
    name="crear"
    ),
    
    path(
    "gestion/<int:inmueble_id>/editar/",
    views.editar_inmueble,
    name="editar"
    ),
    
    path(
    "gestion/<int:inmueble_id>/desactivar/",
    views.desactivar_inmueble_view,
    name="desactivar"
    ),
    
    # ============================================================
    # GESTIÓN DE OFERTAS COMERCIALES
    # ============================================================
    path(
        "gestion/<int:inmueble_id>/ofertas/",
        views.listar_ofertas,
        name="ofertas"
    ),
    path(
        "gestion/<int:inmueble_id>/ofertas/crear/",
        views.registrar_oferta,
        name="crear_oferta"
    ),
    path(
        "gestion/ofertas/<int:oferta_id>/editar/",
        views.editar_oferta,
        name="editar_oferta"
    ),
    path(
        "gestion/ofertas/<int:oferta_id>/desactivar/",
        views.desactivar_oferta_view,
        name="desactivar_oferta"
    ),
    
    path(
    "<int:inmueble_id>/",
    views.detalle_inmueble,
    name="detalle"
    ),


    # ============================================================
    # PROPIETARIOS
    # ============================================================

    path(
        "gestion/propietarios/",
        views.listar_propietarios,
        name="propietarios"
    ),

    path(
        "gestion/propietarios/crear/",
        views.registrar_propietario,
        name="crear_propietario"
    ),

    path(
        "gestion/propietarios/<int:propietario_id>/",
        views.detalle_propietario,
        name="detalle_propietario"
    ),

    path(
        "gestion/propietarios/<int:propietario_id>/editar/",
        views.editar_propietario,
        name="editar_propietario"
    ),

    path(
        "gestion/propietarios/<int:propietario_id>/desactivar/",
        views.desactivar_propietario_view,
        name="desactivar_propietario"
    ),

    # ============================================================
    # ATRIBUTOS DE INMUEBLES
    # ============================================================

    path(
        "gestion/<int:inmueble_id>/atributos/",
        views.gestionar_atributos,
        name="gestionar_atributos"
    ),

    path(
        "gestion/<int:inmueble_id>/atributos/caracteristicas/agregar/",
        views.agregar_caracteristica,
        name="agregar_caracteristica"
    ),

    path(
        "gestion/<int:inmueble_id>/atributos/caracteristicas/<int:caracteristica_id>/editar/",
        views.modificar_caracteristica,
        name="modificar_caracteristica"
    ),

    path(
        "gestion/<int:inmueble_id>/atributos/caracteristicas/<int:caracteristica_id>/desactivar/",
        views.desactivar_caracteristica_asignada,
        name="desactivar_caracteristica_asignada"
    ),

    path(
        "gestion/<int:inmueble_id>/atributos/estancias/agregar/",
        views.agregar_estancia,
        name="agregar_estancia"
    ),

    path(
        "gestion/<int:inmueble_id>/atributos/estancias/<int:estancia_id>/editar/",
        views.modificar_estancia,
        name="modificar_estancia"
    ),

    path(
        "gestion/<int:inmueble_id>/atributos/estancias/<int:estancia_id>/desactivar/",
        views.desactivar_estancia_asignada,
        name="desactivar_estancia_asignada"
    ),

    # CATÁLOGOS GENERALES

    path(
        "gestion/atributos/catalogos/",
        views.catalogos_atributos,
        name="catalogos_atributos"
    ),

    path(
        "gestion/atributos/catalogos/caracteristicas/crear/",
        views.crear_caracteristica_catalogo,
        name="crear_caracteristica_catalogo"
    ),

    path(
        "gestion/atributos/catalogos/estancias/crear/",
        views.crear_estancia_catalogo,
        name="crear_estancia_catalogo"
    ),

    path(
        "gestion/atributos/catalogos/caracteristicas/<int:caracteristica_id>/desactivar/",
        views.desactivar_caracteristica_catalogo_view,
        name="desactivar_caracteristica_catalogo"
    ),

    path(
        "gestion/atributos/catalogos/estancias/<int:estancia_id>/desactivar/",
        views.desactivar_estancia_catalogo_view,
        name="desactivar_estancia_catalogo"
    ),

    # ============================================================
    # GESTIÓN DE VISITAS
    # ============================================================

    path(
        "gestion/visitas/",
        views.listar_visitas,
        name="visitas"
    ),

    path(
        "gestion/visitas/crear/",
        views.registrar_visita,
        name="crear_visita"
    ),

    path(
        "gestion/visitas/<int:visita_id>/",
        views.detalle_visita,
        name="detalle_visita"
    ),

    path(
        "gestion/visitas/<int:visita_id>/editar/",
        views.editar_visita,
        name="editar_visita"
    ),

    path(
        "gestion/visitas/<int:visita_id>/desactivar/",
        views.desactivar_visita_view,
        name="desactivar_visita"
    ),

    # ============================================================
    # CLIENTES
    # ============================================================

    path(
        "gestion/clientes/",
        views.listar_clientes,
        name="clientes"
    ),

    path(
        "gestion/clientes/crear/",
        views.registrar_cliente,
        name="crear_cliente"
    ),

    path(
        "gestion/clientes/<int:cliente_id>/",
        views.detalle_cliente,
        name="detalle_cliente"
    ),

    path(
        "gestion/clientes/<int:cliente_id>/editar/",
        views.editar_cliente,
        name="editar_cliente"
    ),

    path(
        "gestion/clientes/<int:cliente_id>/vincular/",
        views.vincular_cuenta_cliente,
        name="vincular_cuenta_cliente"
    ),

    path(
        "gestion/clientes/<int:cliente_id>/desactivar/",
        views.desactivar_cliente_view,
        name="desactivar_cliente"
    ),

    # ============================================================
    # GESTIÓN DE OFICINAS Y ZONAS
    # ============================================================
    path(
        "gestion/ubicaciones/<str:tipo>/",
        views.listar_ubicaciones,
        name="ubicaciones"
    ),

    path(
        "gestion/ubicaciones/<str:tipo>/crear/",
        views.registrar_ubicacion,
        name="crear_ubicacion"
    ),

    path(
        "gestion/ubicaciones/<str:tipo>/<int:registro_id>/",
        views.detalle_ubicacion,
        name="detalle_ubicacion"
    ),

    path(
        "gestion/ubicaciones/<str:tipo>/<int:registro_id>/editar/",
        views.editar_ubicacion,
        name="editar_ubicacion"
    ),

    path(
        "gestion/ubicaciones/<str:tipo>/<int:registro_id>/desactivar/",
        views.desactivar_ubicacion_view,
        name="desactivar_ubicacion"
    ),

    # ============================================================
    # PORTAL DEL CLIENTE
    # ============================================================
    path(
        "<int:inmueble_id>/solicitar-visita/",
        views.solicitar_visita_cliente,
        name="solicitar_visita"
    ),

    path(
        "mis-visitas/",
        views.mis_visitas,
        name="mis_visitas"
    ),

    path(
        "mis-visitas/<int:visita_id>/",
        views.detalle_mi_visita,
        name="detalle_mi_visita"
    ),

    path(
        "mis-visitas/<int:visita_id>/cancelar/",
        views.cancelar_mi_visita,
        name="cancelar_mi_visita"
    ),

    # ============================================================
    # GESTIÓN ADMINISTRATIVA DE ESTADOS
    # ============================================================
    path(
        "gestion/visitas/<int:visita_id>/estado/",
        views.cambiar_estado_visita_view,
        name="cambiar_estado_visita"
    ),

    # ============================================================
    # FICHAS PDF DE VISITAS
    # ============================================================
    path(
        "visitas/<int:visita_id>/pdf/",
        views.consultar_ficha_visita,
        {"descargar": False},
        name="ver_ficha_visita"
    ),

    path(
        "visitas/<int:visita_id>/pdf/descargar/",
        views.consultar_ficha_visita,
        name="descargar_ficha_visita"
    ),

    # ============================================================
    # GESTIÓN DE IMÁGENES
    # ============================================================

    path(
        "gestion/<int:inmueble_id>/imagenes/",
        views.gestionar_imagenes,
        name="gestionar_imagenes"
    ),

    path(
        "gestion/<int:inmueble_id>/imagenes/<int:imagen_id>/editar/",
        views.editar_imagen_view,
        name="editar_imagen"
    ),

    path(
        "gestion/<int:inmueble_id>/imagenes/<int:imagen_id>/principal/",
        views.imagen_principal_view,
        name="imagen_principal"
    ),

    path(
        "gestion/<int:inmueble_id>/imagenes/<int:imagen_id>/desactivar/",
        views.desactivar_imagen_view,
        name="desactivar_imagen"
    ),

    path(
        "imagenes/<int:imagen_id>/archivo/",
        views.ver_imagen,
        name="ver_imagen"
    ),

]
