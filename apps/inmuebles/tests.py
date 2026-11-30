from django.test import SimpleTestCase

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