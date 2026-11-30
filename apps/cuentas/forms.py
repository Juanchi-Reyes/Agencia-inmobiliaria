
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model


Usuario = get_user_model()

ROLES = [
    ("Cliente", "Cliente"),
    ("Vendedor", "Vendedor"),
    ("Administrador", "Administrador"),
]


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

    telefono = forms.CharField(
        label="Teléfono",
        max_length=25,
        required=False,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Ej. 3001234567",
                "autocomplete": "tel",
            }
        ),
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
        telefono = self.cleaned_data["telefono"].strip()

        if telefono:
            import re

            if not re.fullmatch(r"\+?[0-9 ]{7,25}", telefono):
                raise forms.ValidationError(
                    "Ingresa un número de teléfono válido."
                )

        return telefono

class CrearUsuarioAdminForm(UserCreationForm):

    rol = forms.ChoiceField(
        choices=ROLES,
        label="Rol del usuario"
    )

    class Meta:
        model = Usuario

        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if Usuario.objects.filter(
            email__iexact=email
        ).exists():
            raise forms.ValidationError(
                "Este correo ya está registrado."
            )

        return email

    def clean(self):
        datos = super().clean()
        if datos.get("rol") == "Cliente":
            validar_nombre_perfil(
                self,
                datos
            )
        return datos


class EditarUsuarioAdminForm(forms.ModelForm):

    rol = forms.ChoiceField(
        choices=ROLES,
        label="Rol del usuario"
    )

    class Meta:
        model = Usuario

        fields = [
            "first_name",
            "last_name",
            "email",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if Usuario.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        ).exists():
            raise forms.ValidationError(
                "Este correo ya está registrado."
            )

        return email

    def clean(self):
        datos = super().clean()
        if datos.get("rol") == "Cliente":
            validar_nombre_perfil(
                self,
                datos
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
