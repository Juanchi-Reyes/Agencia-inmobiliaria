from datetime import timedelta

from django.test import SimpleTestCase
from django.utils import timezone

from .forms import ReporteForm
from .indicadores import TITULOS_INDICADORES
from .models import Reporte
from .pdf_services import construir_pdf
from .services import resultado_numero


class ReporteFormTests(SimpleTestCase):

    def datos_base(self):

        return {
            "nombre": "Reporte de prueba",
            "indicadores": ["total_inmuebles"],
            "periodo": "todos",
            "agrupacion": "semana",
            "orden": "desc",
            "limite": "10",
        }

    def test_formulario_valido(self):

        formulario = ReporteForm(
            self.datos_base()
        )

        self.assertTrue(
            formulario.is_valid(),
            formulario.errors
        )

    def test_indicador_invalido(self):

        datos = self.datos_base()

        datos["indicadores"] = [
            "indicador_inexistente"
        ]

        formulario = ReporteForm(datos)

        self.assertFalse(formulario.is_valid())

    def test_indicadores_obligatorios(self):

        datos = self.datos_base()

        datos["indicadores"] = []

        formulario = ReporteForm(datos)

        self.assertFalse(formulario.is_valid())

    def test_rango_de_precios_invalido(self):

        datos = self.datos_base()

        datos["precio_min"] = "1000"
        datos["precio_max"] = "100"

        formulario = ReporteForm(datos)

        self.assertFalse(formulario.is_valid())

    def test_rango_de_fechas_invalido(self):

        datos = self.datos_base()

        datos["periodo"] = "personalizado"
        datos["fecha_inicio"] = "2026-11-30"
        datos["fecha_fin"] = "2026-11-01"

        formulario = ReporteForm(datos)

        self.assertFalse(formulario.is_valid())

    def test_periodo_semanal(self):

        datos = self.datos_base()

        datos["periodo"] = "semanal"

        formulario = ReporteForm(datos)

        self.assertTrue(formulario.is_valid())

        self.assertEqual(
            formulario.cleaned_data["fecha_fin"],
            timezone.localdate()
        )

        self.assertEqual(
            formulario.cleaned_data["fecha_inicio"],
            timezone.localdate() - timedelta(days=6)
        )

    def test_cantidad_indicadores(self):

        self.assertEqual(
            len(TITULOS_INDICADORES),
            35
        )


class PdfTests(SimpleTestCase):

    def test_generacion_pdf(self):

        reporte = Reporte(
            pk=1,
            nombre="Informe de prueba",
            responsable="Administrador",
            fecha_generacion=timezone.now(),
            periodo="todos",
            parametros={
                "Periodo": "Todos los registros"
            },
            resultados=[
                resultado_numero(
                    "total_inmuebles",
                    4
                )
            ]
        )

        contenido = construir_pdf(reporte)

        self.assertTrue(
            contenido.startswith(b"%PDF")
        )

        self.assertGreater(
            len(contenido),
            100
        )

