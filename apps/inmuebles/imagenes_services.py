import logging

from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.db import transaction

from PIL import Image, ImageOps

from .models import Inmueble, InmuebleImagen


logger = logging.getLogger(__name__)

MAX_IMAGENES = 10

MAX_ARCHIVO = 10 * 1024 * 1024

MAX_CARGA = 40 * 1024 * 1024

MAX_PIXELES = 20_000_000

FORMATOS_PERMITIDOS = {
    "JPEG",
    "PNG",
    "WEBP",
}


def almacenamiento_imagenes():

    return FileSystemStorage(
        location=settings.MEDIA_ROOT
    )
    

# ============================================================
# PROCESAMIENTO DE IMÁGENES
# ============================================================

def normalizar_imagen(archivo):

    if archivo.size > MAX_ARCHIVO:

        raise ValidationError(
            "Cada fotografía debe pesar máximo 10 MiB."
        )

    try:

        archivo.seek(0)

        with Image.open(archivo) as origen:

            if origen.format not in FORMATOS_PERMITIDOS:

                raise ValidationError(
                    "Solo se admiten imágenes JPG, "
                    "PNG y WebP."
                )

            ancho, alto = origen.size

            if min(ancho, alto) < 200:

                raise ValidationError(
                    "La fotografía debe tener "
                    "al menos 200 × 200 píxeles."
                )

            if (
                max(ancho, alto) > 6000
                or ancho * alto > MAX_PIXELES
            ):

                raise ValidationError(
                    "Las dimensiones de la imagen "
                    "superan el límite permitido."
                )

            if getattr(origen, "n_frames", 1) != 1:

                raise ValidationError(
                    "No se admiten imágenes animadas."
                )

            # Comprobar la integridad del archivo.

            origen.verify()

        archivo.seek(0)

        with Image.open(archivo) as origen:

            imagen = ImageOps.exif_transpose(
                origen
            )

            # Sustituir transparencias por fondo blanco.

            rgba = imagen.convert("RGBA")

            fondo = Image.new(
                "RGB",
                rgba.size,
                "white"
            )

            fondo.paste(
                rgba,
                mask=rgba.getchannel("A")
            )

            imagen = fondo

            imagen.thumbnail(
                (1600, 1600),
                Image.Resampling.LANCZOS
            )

            buffer = BytesIO()

            imagen.save(
                buffer,
                format="JPEG",
                quality=82,
                optimize=True
            )

            return (
                buffer.getvalue(),
                imagen.width,
                imagen.height
            )

    except (
        OSError,
        ValueError,
        SyntaxError,
        Image.DecompressionBombError,
    ) as error:

        raise ValidationError(
            "El archivo no es una imagen válida "
            "o está dañado."
        ) from error
        

# ============================================================
# CONSULTAS Y VALIDACIONES
# ============================================================

def obtener_inmueble_bloqueado(inmueble_id):

    return (
        Inmueble.objects.activos()
        .select_for_update()
        .get(pk=inmueble_id)
    )


def obtener_imagen_bloqueada(
    inmueble_id,
    imagen_id
):

    return (
        InmuebleImagen.objects.activos()
        .select_for_update()
        .get(
            pk=imagen_id,
            id_inmueble_id=inmueble_id
        )
    )


def imagenes_activas(inmueble_id):

    return (
        InmuebleImagen.objects.activos()
        .filter(
            id_inmueble_id=inmueble_id
        )
        .order_by(
            "-es_principal",
            "pk"
        )
    )


def existe_archivo(imagen):

    try:

        return almacenamiento_imagenes().exists(
            imagen.ruta_imagen
        )

    except (OSError, ValueError):

        return False


def validar_capacidad(inmueble_id, cantidad=1):

    total = imagenes_activas(
        inmueble_id
    ).count()

    if total + cantidad > MAX_IMAGENES:

        raise ValidationError(
            f"El inmueble admite máximo "
            f"{MAX_IMAGENES} fotografías activas."
        )
        

def guardar_imagen_normalizada(
    inmueble,
    datos,
    rutas_creadas,
    descripcion="",
    es_principal=False
):

    contenido, ancho, alto = datos

    ruta = (
        f"inmuebles/{inmueble.pk}/"
        f"{uuid4().hex}.jpg"
    )

    ruta_guardada = almacenamiento_imagenes().save(
        ruta,
        ContentFile(contenido)
    )

    rutas_creadas.append(
        ruta_guardada
    )

    return InmuebleImagen.objects.create(

        id_inmueble=inmueble,

        ruta_imagen=ruta_guardada,

        descripcion=descripcion,

        es_principal=es_principal,

        ancho=ancho,

        alto=alto,

        activo=True,

    )


def limpiar_archivos_fallidos(rutas):

    almacenamiento = almacenamiento_imagenes()

    for ruta in rutas:

        try:

            almacenamiento.delete(ruta)

        except OSError:

            logger.exception(
                "No se pudo limpiar el archivo %s",
                ruta
            )
            

def asegurar_imagen_principal(inmueble_id):

    imagenes = imagenes_activas(
        inmueble_id
    )

    if imagenes.filter(
        es_principal=True
    ).exists():

        return

    primera = imagenes.order_by(
        "pk"
    ).first()

    if primera is not None:

        primera.es_principal = True

        primera.save(
            update_fields=["es_principal"]
        )
        

# ============================================================
# REGISTRAR IMÁGENES
# ============================================================

def registrar_imagenes(
    inmueble_id,
    archivos
):

    if not archivos:

        raise ValidationError(
            "Selecciona al menos una fotografía."
        )

    if len(archivos) > MAX_IMAGENES:

        raise ValidationError(
            "No puedes cargar más de "
            "10 fotografías simultáneamente."
        )

    if sum(
        archivo.size for archivo in archivos
    ) > MAX_CARGA:

        raise ValidationError(
            "La carga completa no puede "
            "superar 40 MiB."
        )

    # Validar todas las imágenes antes de escribir.

    normalizadas = [
        normalizar_imagen(archivo)
        for archivo in archivos
    ]

    rutas_creadas = []
    registros = []

    try:

        with transaction.atomic(durable=True):

            inmueble = obtener_inmueble_bloqueado(
                inmueble_id
            )

            validar_capacidad(
                inmueble.pk,
                len(normalizadas)
            )

            for datos in normalizadas:

                imagen = guardar_imagen_normalizada(
                    inmueble,
                    datos,
                    rutas_creadas
                )

                registros.append(imagen)

            asegurar_imagen_principal(
                inmueble.pk
            )

    except Exception:

        limpiar_archivos_fallidos(
            rutas_creadas
        )

        raise

    return registros

# ============================================================
# SELECCIONAR IMAGEN PRINCIPAL
# ============================================================

@transaction.atomic
def establecer_imagen_principal(
    inmueble_id,
    imagen_id
):

    inmueble = obtener_inmueble_bloqueado(
        inmueble_id
    )

    imagen = obtener_imagen_bloqueada(
        inmueble.pk,
        imagen_id
    )

    if not existe_archivo(imagen):

        raise ValidationError(
            "El archivo de la fotografía "
            "no está disponible."
        )

    imagenes_activas(
        inmueble.pk
    ).filter(
        es_principal=True
    ).exclude(
        pk=imagen.pk
    ).update(
        es_principal=False
    )

    imagen.es_principal = True

    imagen.save(
        update_fields=["es_principal"]
    )

    return imagen

# ============================================================
# EDITAR O SUSTITUIR IMAGEN
# ============================================================

def actualizar_imagen(
    inmueble_id,
    imagen_id,
    descripcion,
    archivo=None
):

    descripcion = (descripcion or "").strip()

    if len(descripcion) > 150:

        raise ValidationError(
            "La descripción no puede superar "
            "150 caracteres."
        )

    datos = (
        normalizar_imagen(archivo)
        if archivo is not None
        else None
    )

    rutas_creadas = []

    try:

        with transaction.atomic(durable=True):

            inmueble = obtener_inmueble_bloqueado(
                inmueble_id
            )

            imagen = obtener_imagen_bloqueada(
                inmueble.pk,
                imagen_id
            )

            # Modificar únicamente la descripción.

            if datos is None:

                imagen.descripcion = descripcion

                imagen.save(
                    update_fields=["descripcion"]
                )

                return imagen

            # Sustituir la fotografía conservando
            # el registro anterior.

            era_principal = imagen.es_principal

            imagen.activo = False
            imagen.es_principal = False

            imagen.save(update_fields=[
                "activo",
                "es_principal",
            ])

            nueva = guardar_imagen_normalizada(

                inmueble,

                datos,

                rutas_creadas,

                descripcion=descripcion,

                es_principal=era_principal

            )

            asegurar_imagen_principal(
                inmueble.pk
            )

            return nueva

    except Exception:

        limpiar_archivos_fallidos(
            rutas_creadas
        )

        raise
    

# ============================================================
# DESACTIVAR IMAGEN
# ============================================================

@transaction.atomic
def desactivar_imagen(
    inmueble_id,
    imagen_id
):

    inmueble = obtener_inmueble_bloqueado(
        inmueble_id
    )

    imagen = obtener_imagen_bloqueada(
        inmueble.pk,
        imagen_id
    )

    imagen.activo = False

    imagen.es_principal = False

    imagen.save(update_fields=[
        "activo",
        "es_principal",
    ])

    asegurar_imagen_principal(
        inmueble.pk
    )

    return imagen

# ============================================================
# REACTIVAR IMAGEN
# ============================================================

def motivo_reactivacion_imagen(imagen):

    if imagen.activo:

        return "La fotografía ya está activa."

    if not imagen.id_inmueble.activo:

        return (
            "Primero debes recuperar "
            "el inmueble asociado."
        )

    if not existe_archivo(imagen):

        return (
            "El archivo físico no está disponible. "
            "Debes restaurarlo desde un respaldo."
        )

    if imagenes_activas(
        imagen.id_inmueble_id
    ).count() >= MAX_IMAGENES:

        return (
            "El inmueble ya tiene "
            "10 fotografías activas."
        )

    return ""


@transaction.atomic
def reactivar_imagen(imagen_id):

    inmueble_id = (
        InmuebleImagen.objects
        .values_list(
            "id_inmueble_id",
            flat=True
        )
        .get(pk=imagen_id)
    )

    inmueble = (
        Inmueble.objects
        .select_for_update()
        .get(pk=inmueble_id)
    )

    imagen = (
        InmuebleImagen.objects
        .select_for_update()
        .get(pk=imagen_id)
    )

    imagen.id_inmueble = inmueble

    motivo = motivo_reactivacion_imagen(
        imagen
    )

    if motivo:

        raise ValidationError(motivo)

    imagen.activo = True

    imagen.es_principal = False

    imagen.save(update_fields=[
        "activo",
        "es_principal",
    ])

    asegurar_imagen_principal(
        inmueble.pk
    )

    return imagen

# ============================================================
# CONSULTAS PARA LA INTERFAZ PÚBLICA
# ============================================================

def preparar_portadas(inmuebles):

    inmuebles = list(inmuebles)

    identificadores = [
        inmueble.pk
        for inmueble in inmuebles
    ]

    principales = (
        InmuebleImagen.objects.activos()
        .filter(
            id_inmueble_id__in=identificadores,
            id_inmueble__activo=True,
            es_principal=True
        )
    )

    portadas = {

        imagen.id_inmueble_id: imagen

        for imagen in principales

        if existe_archivo(imagen)

    }

    for inmueble in inmuebles:

        inmueble.imagen_principal = (
            portadas.get(inmueble.pk)
        )

    return inmuebles


def obtener_galeria_publica(inmueble_id):

    return [

        imagen

        for imagen in imagenes_activas(
            inmueble_id
        ).filter(
            id_inmueble__activo=True
        )

        if existe_archivo(imagen)

    ]
    

# ============================================================
# FOTOGRAFÍA PRINCIPAL PARA FICHAS PDF
# ============================================================

def obtener_fotografia_pdf(inmueble_id):

    imagen = (

        imagenes_activas(inmueble_id)

        .filter(
            es_principal=True,
            id_inmueble__activo=True
        )

        .first()

    )

    if imagen is None:

        return None

    try:

        with almacenamiento_imagenes().open(
            imagen.ruta_imagen,
            "rb"
        ) as archivo:

            with Image.open(archivo) as original:

                fotografia = original.convert("RGB")

                fotografia.thumbnail(
                    (1000, 650),
                    Image.Resampling.LANCZOS
                )

                buffer = BytesIO()

                fotografia.save(

                    buffer,

                    format="JPEG",

                    quality=75,

                    optimize=True

                )

                return buffer.getvalue()

    except (
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):

        logger.warning(
            "No se pudo incorporar la fotografía "
            "del inmueble %s al PDF.",
            inmueble_id
        )

        return None
    

