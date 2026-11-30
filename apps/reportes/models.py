from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models

from apps.inmuebles.soft_delete import (
    EliminacionLogicaModel,
)


PERIODOS = [
    ("todos", "Todos los registros"),
    ("semanal", "Últimos 7 días"),
    ("quincenal", "Últimos 15 días"),
    ("mensual", "Últimos 30 días"),
    ("personalizado", "Rango personalizado"),
]


def almacenamiento_reportes():

    return FileSystemStorage(
        location=settings.REPORTES_ROOT,
        file_permissions_mode=0o600,
        directory_permissions_mode=0o700
    )


class Reporte(EliminacionLogicaModel):

    id_reporte = models.BigAutoField(
        primary_key=True
    )

    nombre = models.CharField(
        max_length=150
    )

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reportes_generados"
    )

    responsable = models.CharField(
        max_length=310
    )

    fecha_generacion = models.DateTimeField(
        auto_now_add=True
    )

    periodo = models.CharField(
        max_length=20,
        choices=PERIODOS,
        default="todos"
    )

    fecha_inicio = models.DateField(
        null=True,
        blank=True
    )

    fecha_fin = models.DateField(
        null=True,
        blank=True
    )

    indicadores = models.JSONField(
        default=list
    )

    parametros = models.JSONField(
        default=dict
    )

    resultados = models.JSONField(
        default=list
    )

    archivo_pdf = models.FileField(
        storage=almacenamiento_reportes,
        upload_to="reportes/",
        max_length=255,
        blank=True
    )

    fecha_pdf = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:

        db_table = "reporte"

        ordering = ["-fecha_generacion"]

        indexes = [
            models.Index(
                fields=["activo", "fecha_generacion"]
            )
        ]

    def __str__(self):

        return self.nombre

    @property
    def tiene_pdf(self):

        return bool(self.archivo_pdf)
    

