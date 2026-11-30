
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

Usuario = get_user_model()

ROLES = [
    ("Cliente", "Cliente"),
    ("Vendedor", "Vendedor"),
    ("Administrador", "Administrador"),
]

from django.contrib.auth.forms import PasswordChangeForm

from apps.inmuebles.models import Cliente

from .validaciones import (
    normalizar_telefono,
    construir_nombre_completo,
)


def validar_nombre_perfil(formulario, datos):
    nombre = datos.get("first_name", "").strip()
    apellido = datos.get("last_name", "").strip()
    if not nombre:
        formulario.add_error(
            "first_name",
            "El nombre es obligatorio."
        )
    if not apellido:
        formulario.add_error(
            "last_name",
            "El apellido es obligatorio."
        )
    if len(f"{nombre} {apellido}".strip()) > 150:
        formulario.add_error(
            "last_name",
            "El nombre completo no puede superar "
            "los 150 caracteres."
        )
    return datos


def campo_telefono(obligatorio=False):
    return forms.CharField(
        label="Teléfono",
        max_length=25,
        required=obligatorio,
        widget=forms.TextInput(
            attrs={
                "type": "tel",
                "autocomplete": "tel",
                "placeholder": "Ej. +57 3001234567",
            }
        )
    )


class RegistroUsuarioForm(UserCreationForm):

    first_name = forms.CharField(
        label="Nombre",
        max_length=150,
        required=True
    )

    last_name = forms.CharField(
        label="Apellido",
        max_length=150,
        required=True
    )

    email = forms.EmailField(
        label="Correo electrónico",
        required=True
    )

    telefono = campo_telefono(
        obligatorio=True
    )

    class Meta:
        model = Usuario

        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "telefono",
            "password1",
            "password2",
        ]

    def clean(self):
        datos = super().clean()
        return validar_nombre_perfil(
            self,
            datos
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Este correo electrónico ya está registrado."
            )

        return email

    def clean_telefono(self):
        return normalizar_telefono(
            self.cleaned_data["telefono"],
            obligatorio=True
        )

class CrearUsuarioAdminForm(UserCreationForm):

    rol = forms.ChoiceField(
        choices=ROLES,
        label="Rol del usuario"
    )

    telefono = campo_telefono()

    class Meta:

        model = Usuario

        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "rol",
            "telefono",
            "password1",
            "password2",
        ]

    def clean_email(self):

        email = (
            self.cleaned_data["email"]
            .strip()
            .lower()
        )

        if Usuario.objects.filter(
            email__iexact=email
        ).exists():

            raise forms.ValidationError(
                "Este correo ya está registrado."
            )

        return email

    def clean_telefono(self):

        return normalizar_telefono(
            self.cleaned_data["telefono"]
        )

    def clean(self):

        datos = super().clean()

        if datos.get("rol") == "Cliente":

            validar_nombre_perfil(
                self,
                datos
            )

            if (
                "telefono" in datos
                and not datos["telefono"]
            ):

                self.add_error(
                    "telefono",
                    "El teléfono es obligatorio "
                    "para las cuentas de cliente."
                )

        return datos


class EditarUsuarioAdminForm(forms.ModelForm):

    rol = forms.ChoiceField(
        choices=ROLES,
        label="Rol del usuario"
    )

    telefono = campo_telefono()

    class Meta:

        model = Usuario

        fields = [
            "first_name",
            "last_name",
            "email",
            "rol",
            "telefono",
        ]

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        if self.instance.pk:

            cliente = Cliente.objects.filter(
                usuario_id=self.instance.pk
            ).first()

            if cliente is not None:

                self.initial["telefono"] = (
                    cliente.telefono or ""
                )

    def clean_email(self):

        email = (
            self.cleaned_data["email"]
            .strip()
            .lower()
        )

        if Usuario.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        ).exists():

            raise forms.ValidationError(
                "Este correo ya está registrado."
            )

        return email

    def clean_telefono(self):

        return normalizar_telefono(
            self.cleaned_data["telefono"]
        )

    def clean(self):

        datos = super().clean()

        if datos.get("rol") == "Cliente":

            validar_nombre_perfil(
                self,
                datos
            )

            if (
                "telefono" in datos
                and not datos["telefono"]
            ):

                self.add_error(
                    "telefono",
                    "El teléfono es obligatorio "
                    "para las cuentas de cliente."
                )

        return datos


# ============================================================
# FORMULARIOS DE RECUPERACIÓN DE CONTRASEÑA
# ============================================================


class SolicitarRecuperacionForm(forms.Form):
    """
    Identifica la cuenta que desea recuperar.
    """

    identificador = forms.CharField(
        label="Usuario o correo electrónico",
        max_length=254,
        widget=forms.TextInput(attrs={
            "placeholder": "Ingresa tu usuario o correo",
            "autocomplete": "username",
            "autofocus": True,
        }),
    )

    def clean_identificador(self):
        return self.cleaned_data["identificador"].strip()


class VerificarCodigoRecuperacionForm(forms.Form):
    """
    Valida el formato del código de seis dígitos.
    La comprobación real se realiza en el servicio.
    """

    codigo = forms.RegexField(
        regex=r"^[0-9]{6}$",
        label="Código de verificación",
        error_messages={
            "invalid": "Ingresa un código de 6 dígitos."
        },
        widget=forms.TextInput(attrs={
            "placeholder": "000000",
            "maxlength": "6",
            "minlength": "6",
            "inputmode": "numeric",
            "pattern": "[0-9]{6}",
            "autocomplete": "one-time-code",
        }),
    )

# ============================================================
# MI CUENTA Y SEGURIDAD
# ============================================================

class MiPerfilForm(forms.Form):

    first_name = forms.CharField(
        label="Nombre",
        max_length=150,
        widget=forms.TextInput(
            attrs={"autocomplete": "given-name"}
        )
    )

    last_name = forms.CharField(
        label="Apellidos",
        max_length=150,
        widget=forms.TextInput(
            attrs={"autocomplete": "family-name"}
        )
    )

    email = forms.EmailField(
        label="Correo electrónico",
        max_length=254,
        widget=forms.EmailInput(
            attrs={"autocomplete": "email"}
        )
    )

    telefono = campo_telefono()

    def __init__(
        self,
        *args,
        usuario,
        rol,
        telefono="",
        **kwargs
    ):

        self.usuario = usuario

        super().__init__(*args, **kwargs)

        self.fields["telefono"].required = (
            rol == "Cliente"
        )

        self.initial.update({
            "first_name": usuario.first_name,
            "last_name": usuario.last_name,
            "email": usuario.email,
            "telefono": telefono,
        })

    def clean_email(self):

        email = (
            self.cleaned_data["email"]
            .strip()
            .lower()
        )

        existe = Usuario.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.usuario.pk
        ).exists()

        if existe:

            raise forms.ValidationError(
                "Este correo está asociado "
                "a otra cuenta."
            )

        return email

    def clean_telefono(self):

        return normalizar_telefono(
            self.cleaned_data["telefono"],

            obligatorio=self.fields[
                "telefono"
            ].required
        )

    def clean(self):

        datos = super().clean()

        if (
            "first_name" in datos
            and "last_name" in datos
        ):

            try:

                construir_nombre_completo(
                    datos["first_name"],
                    datos["last_name"]
                )

            except ValidationError as error:

                self.add_error(
                    "last_name",
                    error
                )

        return datos
    

class CambiarMiPasswordForm(PasswordChangeForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["old_password"].label = (
            "Contraseña actual"
        )

        self.fields["new_password1"].label = (
            "Nueva contraseña"
        )

        self.fields["new_password2"].label = (
            "Confirmar nueva contraseña"
        )
        

