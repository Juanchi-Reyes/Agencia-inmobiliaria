import re

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from apps.inmuebles.models import (
    Inmueble,
    Oferta,
    Propietario,
    Cliente,
    Visita,
    Oficina,
    Zona,
    Caracteristica,
    Estancia,
    InmuebleCaracteristica,
    ViviendaEstancia,
)

from apps.inmuebles.models import InmuebleImagen

from apps.inmuebles.services import reactivar_inmueble

from apps.inmuebles.imagenes_services import (
    reactivar_imagen,
    motivo_reactivacion_imagen,
)

from apps.inmuebles.ofertas_services import (
    reactivar_oferta,
)

from apps.inmuebles.propietarios_services import (
    reactivar_propietario,
)

from apps.inmuebles.clientes_services import (
    reactivar_cliente,
)

from apps.inmuebles.visitas_services import (
    ESTADOS_ABIERTOS,
    motivo_visita_duplicada,
    reactivar_visita,
)

from apps.inmuebles.ubicaciones_services import (
    reactivar_oficina,
    reactivar_zona,
)

from apps.inmuebles.atributos_services import (
    reactivar_caracteristica_catalogo,
    reactivar_estancia_catalogo,
    reactivar_caracteristica_asignada,
    reactivar_estancia_asignada,
)

from .servicios import (
    reactivar_cuenta_usuario,
    motivo_bloqueo_reactivacion,
)

from apps.reportes.models import Reporte

from apps.reportes.services import (
    reactivar_reporte,
)

Usuario = get_user_model()

# ============================================================
# CONFIGURACIÓN DE CATEGORÍAS PERMITIDAS
# ============================================================

CATEGORIAS = {

    "inmuebles": {
        "modelo": Inmueble,
        "titulo": "Inmuebles",
        "icono": "home",
        "reactivar": reactivar_inmueble,
        "buscar": (
            "referencia",
            "direccion",
            "tipo",
            "id_propietario__nombre",
        ),
        "relaciones": (
            "id_propietario",
            "id_oficina_gestion",
            "id_oficina_llaves",
            "id_zona",
        ),
        "nombre": "referencia",
        "resumen": "direccion",
        "campos": (
            ("Referencia", "referencia"),
            ("Tipo", "get_tipo_display"),
            ("Dirección", "direccion"),
            ("Superficie (m²)", "superficie_m2"),
            ("Descripción", "descripcion"),
            ("Propietario", "id_propietario.nombre"),
            ("Oficina de gestión", "id_oficina_gestion.nombre"),
            ("Oficina de llaves", "id_oficina_llaves.nombre"),
            ("Zona", "id_zona.nombre"),
        ),
    },

    "imagenes": {
        "modelo": InmuebleImagen,
        "titulo": "Fotografías de inmuebles",
        "icono": "photo_library",
        "reactivar": reactivar_imagen,
        "buscar": (
            "descripcion",
            "id_inmueble__referencia",
            "id_inmueble__direccion",
        ),
        "relaciones": (
            "id_inmueble",
        ),
        "nombre": "id_inmueble.referencia",
        "resumen": "descripcion",
        "campos": (
            ("Inmueble", "id_inmueble.referencia"),
            ("Descripción", "descripcion"),
            ("Ruta del archivo", "ruta_imagen"),
            ("Ancho en píxeles", "ancho"),
            ("Alto en píxeles", "alto"),
            ("Fecha de carga", "fecha_carga"),
        ),
    },

    "ofertas": {
        "modelo": Oferta,
        "titulo": "Ofertas comerciales",
        "icono": "sell",
        "reactivar": reactivar_oferta,
        "buscar": (
            "modalidad",
            "id_inmueble__referencia",
        ),
        "relaciones": ("id_inmueble",),
        "nombre": "id_inmueble.referencia",
        "resumen": "get_modalidad_display",
        "campos": (
            ("Inmueble", "id_inmueble.referencia"),
            ("Modalidad", "get_modalidad_display"),
            ("Precio", "precio"),
            ("A convenir", "a_convenir"),
        ),
    },

    "propietarios": {
        "modelo": Propietario,
        "titulo": "Propietarios",
        "icono": "groups",
        "reactivar": reactivar_propietario,
        "buscar": ("nombre", "telefono"),
        "nombre": "nombre",
        "resumen": "telefono",
        "campos": (
            ("Nombre", "nombre"),
            ("Teléfono", "telefono"),
        ),
    },

    "clientes": {
        "modelo": Cliente,
        "titulo": "Clientes",
        "icono": "contact_page",
        "reactivar": reactivar_cliente,
        "buscar": (
            "nombre",
            "telefono",
            "usuario__username",
        ),
        "relaciones": ("usuario",),
        "nombre": "nombre",
        "resumen": "telefono",
        "campos": (
            ("Nombre", "nombre"),
            ("Teléfono", "telefono"),
            ("Usuario vinculado", "usuario.username"),
            ("Cuenta activa", "usuario.is_active"),
        ),
    },

    "visitas": {
        "modelo": Visita,
        "titulo": "Visitas",
        "icono": "calendar_month",
        "reactivar": reactivar_visita,
        "buscar": (
            "id_cliente__nombre",
            "id_inmueble__referencia",
            "comentario",
            "estado",
        ),
        "relaciones": (
            "id_cliente",
            "id_inmueble",
        ),
        "nombre": "id_inmueble.referencia",
        "resumen": "id_cliente.nombre",
        "campos": (
            ("Inmueble", "id_inmueble.referencia"),
            ("Cliente", "id_cliente.nombre"),
            ("Fecha y hora", "fecha_hora"),
            ("Estado comercial", "get_estado_display"),
            ("Comentario", "comentario"),
        ),
    },

    "oficinas": {
        "modelo": Oficina,
        "titulo": "Oficinas",
        "icono": "business",
        "reactivar": reactivar_oficina,
        "buscar": ("nombre", "direccion", "telefono"),
        "nombre": "nombre",
        "resumen": "direccion",
        "campos": (
            ("Nombre", "nombre"),
            ("Dirección", "direccion"),
            ("Teléfono", "telefono"),
        ),
    },

    "zonas": {
        "modelo": Zona,
        "titulo": "Zonas",
        "icono": "location_on",
        "reactivar": reactivar_zona,
        "buscar": ("nombre", "descripcion"),
        "nombre": "nombre",
        "resumen": "descripcion",
        "campos": (
            ("Nombre", "nombre"),
            ("Descripción", "descripcion"),
        ),
    },

    "caracteristicas": {
        "modelo": Caracteristica,
        "titulo": "Características",
        "icono": "checklist",
        "reactivar": reactivar_caracteristica_catalogo,
        "buscar": ("nombre",),
        "nombre": "nombre",
        "campos": (
            ("Nombre", "nombre"),
        ),
    },

    "estancias": {
        "modelo": Estancia,
        "titulo": "Estancias",
        "icono": "meeting_room",
        "reactivar": reactivar_estancia_catalogo,
        "buscar": ("nombre",),
        "nombre": "nombre",
        "campos": (
            ("Nombre", "nombre"),
        ),
    },

    "caracteristicas-asignadas": {
        "modelo": InmuebleCaracteristica,
        "titulo": "Características asignadas",
        "icono": "link",
        "reactivar": reactivar_caracteristica_asignada,
        "compuesta": True,
        "buscar": (
            "id_inmueble__referencia",
            "id_caracteristica__nombre",
            "detalle",
        ),
        "relaciones": (
            "id_inmueble",
            "id_caracteristica",
        ),
        "nombre": "id_caracteristica.nombre",
        "resumen": "id_inmueble.referencia",
        "campos": (
            ("Inmueble", "id_inmueble.referencia"),
            ("Característica", "id_caracteristica.nombre"),
            ("Detalle", "detalle"),
        ),
    },

    "estancias-asignadas": {
        "modelo": ViviendaEstancia,
        "titulo": "Estancias asignadas",
        "icono": "door_front",
        "reactivar": reactivar_estancia_asignada,
        "compuesta": True,
        "buscar": (
            "id_inmueble__id_inmueble__referencia",
            "id_estancia__nombre",
        ),
        "relaciones": (
            "id_inmueble__id_inmueble",
            "id_estancia",
        ),
        "nombre": "id_estancia.nombre",
        "resumen": "id_inmueble.id_inmueble.referencia",
        "campos": (
            ("Inmueble", "id_inmueble.id_inmueble.referencia"),
            ("Estancia", "id_estancia.nombre"),
            ("Cantidad", "cantidad"),
        ),
    },

    "usuarios": {
        "modelo": Usuario,
        "titulo": "Usuarios",
        "icono": "person",
        "reactivar": reactivar_cuenta_usuario,
        "buscar": (
            "username",
            "first_name",
            "last_name",
            "email",
        ),
        "relaciones": ("perfil_cliente",),
        "nombre": "username",
        "resumen": "email",
        "campos": (
            ("Usuario", "username"),
            ("Nombre completo", "get_full_name"),
            ("Correo electrónico", "email"),
            ("Teléfono de cuenta", "telefono"),
            ("Teléfono comercial", "perfil_cliente.telefono"),
            ("Fecha de registro", "date_joined"),
            ("Último inicio de sesión", "last_login"),
            ("Personal administrativo", "is_staff"),
            ("Superusuario", "is_superuser"),
            ("Perfil comercial", "perfil_cliente.nombre"),
            ("Perfil activo", "perfil_cliente.activo"),
        ),
    },

    "reportes": {
        "modelo": Reporte,
        "titulo": "Reportes",
        "icono": "analytics",
        "reactivar": reactivar_reporte,

        "buscar": (
            "nombre",
            "responsable",
        ),

        "nombre": "nombre",
        "resumen": "responsable",

        "campos": (
            ("Nombre", "nombre"),
            ("Responsable", "responsable"),
            ("Generado", "fecha_generacion"),
            ("Periodo", "get_periodo_display"),
            ("Fecha inicial", "fecha_inicio"),
            ("Fecha final", "fecha_fin"),
            ("PDF registrado", "tiene_pdf"),
            ("Fecha PDF", "fecha_pdf"),
        ),
    },

}

# ============================================================
# CONSULTAS GENERALES
# ============================================================

def obtener_categoria(tipo):

    configuracion = CATEGORIAS.get(tipo)

    if configuracion is None:

        raise ValidationError(
            "La categoría solicitada no existe."
        )

    return configuracion


def permiso_reactivacion(tipo):

    obtener_categoria(tipo)

    if tipo == "usuarios":

        return "cuentas.change_usuario"

    if tipo == "reportes":

        return "reportes.change_reporte"

    return "inmuebles.change_inmueble"


def consultar_desactivados(tipo):

    configuracion = obtener_categoria(tipo)

    modelo = configuracion["modelo"]

    if tipo == "usuarios":

        registros = modelo.objects.filter(
            is_active=False
        )

    else:

        registros = modelo.objects.desactivados()

    return registros


def resumen_desactivados():

    categorias = []

    for tipo, configuracion in CATEGORIAS.items():

        cantidad = consultar_desactivados(
            tipo
        ).count()

        categorias.append({
            "tipo": tipo,
            "titulo": configuracion["titulo"],
            "icono": configuracion["icono"],
            "cantidad": cantidad,
        })

    return categorias


def total_desactivados():

    return sum(
        categoria["cantidad"]
        for categoria in resumen_desactivados()
    )


def obtener_queryset_detallado(tipo):

    configuracion = obtener_categoria(tipo)

    registros = consultar_desactivados(tipo)

    relaciones = configuracion.get(
        "relaciones", ()
    )

    if relaciones:

        registros = registros.select_related(
            *relaciones
        )

    if tipo == "usuarios":

        registros = registros.prefetch_related(
            "groups"
        )

    return registros.order_by("pk")

# ============================================================
# IDENTIFICADORES SIMPLES Y COMPUESTOS
# ============================================================

def codificar_identificador(registro):

    if isinstance(registro.pk, tuple):

        return "-".join(
            str(valor)
            for valor in registro.pk
        )

    return str(registro.pk)


def interpretar_identificador(tipo, identificador):

    configuracion = obtener_categoria(tipo)

    identificador = str(identificador)

    compuesta = configuracion.get(
        "compuesta", False
    )

    patron = (
        r"[1-9][0-9]{0,18}-[1-9][0-9]{0,18}"
        if compuesta
        else r"[1-9][0-9]{0,18}"
    )

    if not re.fullmatch(
        patron,
        identificador
    ):

        raise ValidationError(
            "El identificador no es válido."
        )

    valores = tuple(
        int(valor)
        for valor in identificador.split("-")
    )

    if any(
        valor > 9223372036854775807
        for valor in valores
    ):

        raise ValidationError(
            "El identificador está fuera del rango permitido."
        )

    if compuesta:

        return valores

    return valores[0]


# ============================================================
# BÚSQUEDA
# ============================================================

def buscar_desactivados(tipo, busqueda=""):

    configuracion = obtener_categoria(tipo)

    registros = obtener_queryset_detallado(tipo)

    busqueda = busqueda.strip()

    if not busqueda:

        return registros

    filtro = Q()

    for campo in configuracion["buscar"]:

        filtro |= Q(**{
            f"{campo}__icontains": busqueda
        })

    try:

        identificador = interpretar_identificador(
            tipo,
            busqueda
        )

    except ValidationError:

        pass

    else:

        filtro |= Q(pk=identificador)

    return registros.filter(filtro)

# ============================================================
# VALIDACIONES DE DISPONIBILIDAD
# ============================================================

def motivo_bloqueo_elemento(tipo, registro):

    if tipo == "usuarios":

        return motivo_bloqueo_reactivacion(
            registro
        )

    if registro.activo:

        return "El registro ya está activo."

    if tipo == "inmuebles":

        if not registro.id_propietario.activo:

            return (
                "Primero debes reactivar "
                "el propietario asociado."
            )

        if not registro.id_oficina_gestion.activo:

            return (
                "Primero debes reactivar "
                "la oficina de gestión."
            )

        if (
            registro.id_oficina_llaves_id is not None
            and not registro.id_oficina_llaves.activo
        ):

            return (
                "Primero debes reactivar "
                "la oficina de llaves."
            )

        if (
            registro.tipo == "VILLA"
            and registro.id_zona_id is not None
        ):

            return (
                "La villa tiene una zona asignada "
                "y requiere una corrección."
            )

        if (
            registro.id_zona_id is not None
            and not registro.id_zona.activo
        ):

            return (
                "Primero debes reactivar "
                "la zona asociada."
            )

    elif tipo == "ofertas":

        if not registro.id_inmueble.activo:

            return (
                "Primero debes reactivar "
                "el inmueble asociado."
            )

    elif tipo == "visitas":

        if not registro.id_cliente.activo:

            return (
                "Primero debes reactivar "
                "el cliente asociado."
            )

        if not registro.id_inmueble.activo:

            return (
                "Primero debes reactivar "
                "el inmueble asociado."
            )

        if (
            registro.estado in ESTADOS_ABIERTOS
            and registro.fecha_hora > timezone.now()
        ):

            motivo = motivo_visita_duplicada(
                registro.id_cliente_id,
                registro.id_inmueble_id,
                registro.fecha_hora,
                excluir_id=registro.pk
            )

            if motivo:

                return motivo

    elif tipo == "caracteristicas-asignadas":

        if not registro.id_caracteristica.activo:

            return (
                "Primero debes reactivar "
                "la característica del catálogo."
            )

        if not registro.id_inmueble.activo:

            return (
                "Primero debes reactivar "
                "el inmueble asociado."
            )

    elif tipo == "estancias-asignadas":

        vivienda = registro.id_inmueble

        inmueble = vivienda.id_inmueble

        if not registro.id_estancia.activo:

            return (
                "Primero debes reactivar "
                "la estancia del catálogo."
            )

        if not inmueble.activo:

            return (
                "Primero debes reactivar "
                "el inmueble asociado."
            )

        if inmueble.tipo not in (
            "PISO", "CASA", "VILLA"
        ):

            return (
                "El inmueble no corresponde "
                "a una vivienda válida."
            )

    elif tipo == "imagenes":

        return motivo_reactivacion_imagen(
            registro
        )

    return ""

# ============================================================
# PREPARACIÓN DE INFORMACIÓN PARA LOS TEMPLATES
# ============================================================

def obtener_valor(registro, ruta):

    valor = registro

    for atributo in ruta.split("."):

        if valor is None:

            return None

        valor = getattr(
            valor,
            atributo,
            None
        )

        if callable(valor):

            valor = valor()

    return valor


def formatear_valor(valor):

    if valor is None or valor == "":

        return "Sin registrar"

    if isinstance(valor, bool):

        return "Sí" if valor else "No"

    return valor


def preparar_elemento(tipo, registro):

    configuracion = obtener_categoria(tipo)

    motivo = motivo_bloqueo_elemento(
        tipo,
        registro
    )

    nombre = obtener_valor(
        registro,
        configuracion["nombre"]
    )

    resumen = ""

    if configuracion.get("resumen"):

        resumen = obtener_valor(
            registro,
            configuracion["resumen"]
        )

    return {

        "identificador": codificar_identificador(
            registro
        ),

        "nombre": formatear_valor(nombre),

        "resumen": resumen or "",

        "motivo_bloqueo": motivo,

        "puede_reactivar": not bool(motivo),

    }


def preparar_detalle(tipo, registro):

    configuracion = obtener_categoria(tipo)

    datos = preparar_elemento(
        tipo,
        registro
    )

    campos = []

    for etiqueta, ruta in configuracion["campos"]:

        valor = obtener_valor(
            registro,
            ruta
        )

        campos.append({

            "etiqueta": etiqueta,

            "valor": formatear_valor(valor),

        })

    if tipo == "usuarios":

        roles = ", ".join(
            grupo.name
            for grupo in registro.groups.all()
        )

        campos.append({

            "etiqueta": "Roles",

            "valor": roles or "Sin rol",

        })

    datos["campos"] = campos

    return datos

# ============================================================
# REACTIVACIÓN CENTRALIZADA
# ============================================================

def reactivar_elemento(
    tipo,
    identificador,
    administrador_id
):

    configuracion = obtener_categoria(
        tipo
    )

    clave = interpretar_identificador(
        tipo,
        identificador
    )

    servicio = configuracion["reactivar"]

    if tipo == "usuarios":

        return servicio(
            clave,
            administrador_id
        )

    if configuracion.get(
        "compuesta", False
    ):

        return servicio(
            *clave
        )

    return servicio(clave)

