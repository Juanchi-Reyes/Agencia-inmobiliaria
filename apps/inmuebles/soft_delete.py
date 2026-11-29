from django.db import models


class EliminacionLogicaQuerySet(models.QuerySet):
    """
    Consultas reutilizables para registros
    activos y desactivados.
    """

    def activos(self):
        return self.filter(activo=True)

    def desactivados(self):
        return self.filter(activo=False)


class EliminacionLogicaManager(
    models.Manager.from_queryset(
        EliminacionLogicaQuerySet
    )
):
    """
    Manager que permite acceder a las consultas
    de eliminación lógica.
    """

    pass


class EliminacionLogicaModel(models.Model):
    """
    Modelo abstracto que proporciona el campo
    activo y las operaciones de desactivación
    y reactivación.
    """

    activo = models.BooleanField(
        default=True,
        db_default=True,
        verbose_name="Activo",
        editable=False
    )

    objects = EliminacionLogicaManager()

    class Meta:
        abstract = True

    def desactivar(self):

        if not self.activo:
            return False

        self.activo = False

        self.save(
            update_fields=["activo"]
        )

        return True

    def reactivar(self):

        if self.activo:
            return False

        self.activo = True

        self.save(
            update_fields=["activo"]
        )

        return True