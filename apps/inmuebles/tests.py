from io import BytesIO

from PIL import Image

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from django.utils.datastructures import MultiValueDict

from apps.inmuebles.fichas_visitas_services import (
    construir_pdf_ficha,
    texto_seguro,
)

from .forms import BusquedaInmuebleForm, CargarImagenesForm
from .imagenes_services import normalizar_imagen


class BusquedaInmuebleFormTests(SimpleTestCase):

    def test_busqueda_sin_filtros(self):

        formulario = BusquedaInmuebleForm({})

        self.assertTrue(
            formulario.is_valid()
        )

    def test_busqueda_combinada(self):

        formulario = BusquedaInmuebleForm({
            "tipo": "CASA",
            "modalidad": "VENTA",
            "precio_min": "100000000",
            "precio_max": "300000000",
            "superficie_min": "80",
            "superficie_max": "200",
            "orden": "precio_asc",
        })

        self.assertTrue(
            formulario.is_valid()
        )

    def test_rango_precio_invalido(self):

        formulario = BusquedaInmuebleForm({
            "precio_min": "500000000",
            "precio_max": "100000000",
        })

        self.assertFalse(
            formulario.is_valid()
        )

        self.assertIn(
            "precio_max",
            formulario.errors
        )

    def test_precio_negativo(self):

        formulario = BusquedaInmuebleForm({
            "precio_min": "-1000"
        })

        self.assertFalse(
            formulario.is_valid()
        )

    def test_rango_superficie_invalido(self):

        formulario = BusquedaInmuebleForm({
            "superficie_min": "200",
            "superficie_max": "50",
        })

        self.assertFalse(
            formulario.is_valid()
        )

        self.assertIn(
            "superficie_max",
            formulario.errors
        )

    def test_tipo_inexistente(self):

        formulario = BusquedaInmuebleForm({
            "tipo": "INEXISTENTE"
        })

        self.assertFalse(
            formulario.is_valid()
        )

    def test_ordenamiento_invalido(self):

        formulario = BusquedaInmuebleForm({
            "orden": "campo_inexistente"
        })

        self.assertFalse(
            formulario.is_valid()
        )

    def test_precio_sin_modalidad(self):

        formulario = BusquedaInmuebleForm({
            "orden": "precio_asc"
        })

        self.assertFalse(
            formulario.is_valid()
        )

        self.assertIn(
            "modalidad",
            formulario.errors
        )

    def test_cantidad_sin_estancia(self):

        formulario = BusquedaInmuebleForm({
            "cantidad_min": "3"
        })

        self.assertFalse(
            formulario.is_valid()
        )

        self.assertIn(
            "estancia_cantidad",
            formulario.errors
        )
        

class FichaVisitaTests(SimpleTestCase):

    def datos_prueba(self):

        return {

            "id_visita": 1,

            "fecha_emision": "30/11/2026 10:00",

            "fecha_visita": "05/12/2026 15:00",

            "cliente": "Cliente de prueba",

            "telefono": "3001234567",

            "comentario": "Visita de prueba",

            "referencia": "INM-001",

            "tipo": "Casa",

            "direccion": "Dirección de prueba",

            "superficie": "120 m²",

            "zona": "Zona de prueba",

            "descripcion": "Vivienda de prueba",

            "ofertas": [
                ["Venta", "$ 280.000.000 COP"]
            ],

            "caracteristicas": [
                ["Garaje", "Incluido"]
            ],

            "estancias": [
                ["Habitaciones", "3"],
                ["Baños", "2"]
            ],

        }

    def test_generar_pdf(self):

        contenido = construir_pdf_ficha(
            self.datos_prueba()
        )

        self.assertTrue(
            contenido.startswith(b"%PDF-")
        )

        self.assertGreater(
            len(contenido),
            100
        )

    def test_pdf_sin_atributos(self):

        datos = self.datos_prueba()

        datos["ofertas"] = []
        datos["caracteristicas"] = []
        datos["estancias"] = []

        contenido = construir_pdf_ficha(datos)

        self.assertTrue(
            contenido.startswith(b"%PDF-")
        )

    def test_escape_texto(self):

        self.assertEqual(

            texto_seguro("Casa < jardín & garaje"),

            "Casa &lt; jardín &amp; garaje"

        )

    def test_pdf_con_descripcion_extensa(self):

        datos = self.datos_prueba()

        datos["descripcion"] = (
            "Descripción extensa del inmueble. "
            * 150
        )

        contenido = construir_pdf_ficha(datos)

        self.assertTrue(
            contenido.startswith(b"%PDF-")
        )

    def test_pdf_con_fotografia(self):

        datos = self.datos_prueba()

        buffer = BytesIO()

        imagen = Image.new(
            "RGB",
            (800, 600),
            color="blue"
        )

        imagen.save(
            buffer,
            format="JPEG"
        )

        datos["fotografia"] = (
            buffer.getvalue()
        )

        contenido = construir_pdf_ficha(
            datos
        )

        self.assertTrue(
            contenido.startswith(b"%PDF-")
        )

        self.assertIn(
            b"/Subtype /Image",
            contenido
        )


class ImagenInmuebleTests(SimpleTestCase):

    def crear_imagen(
        self,
        formato="JPEG",
        dimensiones=(800, 600)
    ):

        buffer = BytesIO()

        imagen = Image.new(
            "RGB",
            dimensiones,
            color="blue"
        )

        imagen.save(
            buffer,
            format=formato
        )

        return SimpleUploadedFile(

            f"prueba.{formato.lower()}",

            buffer.getvalue(),

            content_type=f"image/{formato.lower()}"

        )

    def test_imagen_jpeg_valida(self):

        archivo = self.crear_imagen()

        contenido, ancho, alto = (
            normalizar_imagen(archivo)
        )

        self.assertTrue(
            contenido.startswith(b"\xff\xd8")
        )

        self.assertEqual(
            (ancho, alto),
            (800, 600)
        )

    def test_conversion_png_a_jpeg(self):

        archivo = self.crear_imagen(
            formato="PNG"
        )

        contenido, _, _ = normalizar_imagen(
            archivo
        )

        with Image.open(
            BytesIO(contenido)
        ) as imagen:

            self.assertEqual(
                imagen.format,
                "JPEG"
            )

    def test_redimensionamiento(self):

        archivo = self.crear_imagen(
            dimensiones=(3200, 2400)
        )

        contenido, ancho, alto = (
            normalizar_imagen(archivo)
        )

        self.assertEqual(
            (ancho, alto),
            (1600, 1200)
        )

    def test_archivo_falso(self):

        archivo = SimpleUploadedFile(

            "imagen.jpg",

            b"Este archivo no es una imagen.",

            content_type="image/jpeg"

        )

        with self.assertRaises(ValidationError):

            normalizar_imagen(archivo)

    def test_imagen_demasiado_pequena(self):

        archivo = self.crear_imagen(
            dimensiones=(100, 100)
        )

        with self.assertRaises(ValidationError):

            normalizar_imagen(archivo)

    def test_formato_no_permitido(self):

        archivo = self.crear_imagen(
            formato="GIF"
        )

        with self.assertRaises(ValidationError):

            normalizar_imagen(archivo)

    def test_formulario_multiple(self):

        archivos = MultiValueDict({

            "imagenes": [

                self.crear_imagen(),

                self.crear_imagen(
                    formato="PNG"
                ),

            ]

        })

        formulario = CargarImagenesForm(

            data={},

            files=archivos

        )

        self.assertTrue(
            formulario.is_valid()
        )

        self.assertEqual(

            len(
                formulario.cleaned_data[
                    "imagenes"
                ]
            ),

            2

        )