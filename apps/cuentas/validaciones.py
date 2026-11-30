import re

from django.core.exceptions import ValidationError


def normalizar_telefono(valor, obligatorio=False):

    telefono = (valor or "").strip()

    if not telefono:

        if obligatorio:

            raise ValidationError(
                "El número de teléfono es obligatorio."
            )

        return ""

    if len(telefono) > 25:

        raise ValidationError(
            "El teléfono no puede superar 25 caracteres."
        )

    if not re.fullmatch(
        r"\+?[0-9 ()-]+",
        telefono
    ):

        raise ValidationError(
            "Ingresa un número de teléfono válido."
        )

    internacional = telefono.startswith("+")

    digitos = re.sub(
        r"[^0-9]",
        "",
        telefono
    )

    if not 7 <= len(digitos) <= 15:

        raise ValidationError(
            "El teléfono debe contener entre "
            "7 y 15 dígitos."
        )

    return (
        f"+{digitos}"
        if internacional
        else digitos
    )


def construir_nombre_completo(nombre, apellido):

    nombre = (nombre or "").strip()

    apellido = (apellido or "").strip()

    if not nombre or not apellido:

        raise ValidationError(
            "El nombre y el apellido son obligatorios."
        )

    completo = f"{nombre} {apellido}"

    if len(completo) > 150:

        raise ValidationError(
            "El nombre completo no puede superar "
            "los 150 caracteres."
        )

    return completo
