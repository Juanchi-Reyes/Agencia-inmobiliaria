from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):

    """
    Modelo personalizado para los usuarios del sistema.

    Hereda de AbstractUser para utilizar la autenticación,
    contraseñas y permisos de Django.
    """

    email = models.EmailField(
        unique=True,
        verbose_name="Correo electrónico"
    )

    telefono = models.CharField(
        max_length=25,
        blank=True,
        default="",
        verbose_name="Teléfono"
    )

    def __str__(self):

        return self.username

