from django.test import SimpleTestCase

from django.core.exceptions import ValidationError

from django.contrib.auth import get_user_model

from .validaciones import (
    normalizar_telefono,
    construir_nombre_completo,
)

from .forms import MiPerfilForm

Usuario = get_user_model()


class ValidacionesContactoTests(SimpleTestCase):

    def test_telefono_nacional(self):

        self.assertEqual(
            normalizar_telefono("300 123 4567"),
            "3001234567"
        )

    def test_telefono_internacional(self):

        self.assertEqual(
            normalizar_telefono("+57 300-123-4567"),
            "+573001234567"
        )

    def test_telefono_con_parentesis(self):

        self.assertEqual(
            normalizar_telefono("(601) 1234567"),
            "6011234567"
        )

    def test_telefono_invalido(self):

        with self.assertRaises(ValidationError):

            normalizar_telefono("ABC1234567")

    def test_telefono_demasiado_corto(self):

        with self.assertRaises(ValidationError):

            normalizar_telefono("123")

    def test_telefono_obligatorio(self):

        with self.assertRaises(ValidationError):

            normalizar_telefono(
                "",
                obligatorio=True
            )

    def test_telefono_opcional(self):

        self.assertEqual(
            normalizar_telefono(""),
            ""
        )

    def test_nombre_completo(self):

        self.assertEqual(
            construir_nombre_completo(
                "Carlos",
                "Martínez"
            ),
            "Carlos Martínez"
        )

    def test_nombre_incompleto(self):

        with self.assertRaises(ValidationError):

            construir_nombre_completo(
                "Carlos",
                ""
            )

    def test_nombre_demasiado_largo(self):

        with self.assertRaises(ValidationError):

            construir_nombre_completo(
                "A" * 100,
                "B" * 100
            )


class MiPerfilFormTests(SimpleTestCase):

    def crear_usuario(self):

        return Usuario(
            username="usuario_prueba",
            first_name="Carlos",
            last_name="Martínez",
            email="prueba@example.com"
        )

    def test_campos_editables(self):

        formulario = MiPerfilForm(
            usuario=self.crear_usuario(),
            rol="Cliente"
        )

        self.assertEqual(
            set(formulario.fields),
            {
                "first_name",
                "last_name",
                "email",
                "telefono",
            }
        )

    def test_telefono_cliente_obligatorio(self):

        formulario = MiPerfilForm(
            usuario=self.crear_usuario(),
            rol="Cliente"
        )

        self.assertTrue(
            formulario.fields["telefono"].required
        )

    def test_telefono_vendedor_opcional(self):

        formulario = MiPerfilForm(
            usuario=self.crear_usuario(),
            rol="Vendedor"
        )

        self.assertFalse(
            formulario.fields["telefono"].required
        )

    def test_telefono_administrador_opcional(self):

        formulario = MiPerfilForm(
            usuario=self.crear_usuario(),
            rol="Administrador"
        )

        self.assertFalse(
            formulario.fields["telefono"].required
        )

    def test_datos_iniciales(self):

        formulario = MiPerfilForm(
            usuario=self.crear_usuario(),
            rol="Cliente",
            telefono="3001234567"
        )

        self.assertEqual(
            formulario.initial["telefono"],
            "3001234567"
        )

        self.assertEqual(
            formulario.initial["first_name"],
            "Carlos"
        )