from django.test import SimpleTestCase

from apps.inmuebles.fichas_visitas_services import (
    construir_pdf_ficha,
    texto_seguro,
)

from .forms import BusquedaInmuebleForm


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