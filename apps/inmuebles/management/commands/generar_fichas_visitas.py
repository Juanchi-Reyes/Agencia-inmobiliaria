from django.core.management.base import (
    BaseCommand,
    CommandError,
)

from django.db import transaction

from apps.inmuebles.models import (
    Visita,
    FichaVisita,
)

from apps.inmuebles.fichas_visitas_services import (
    ESTADOS_CON_FICHA,
    guardar_ficha_visita,
)


class Command(BaseCommand):

    help = (
        "Genera las fichas PDF faltantes de "
        "visitas confirmadas y realizadas."
    )

    def handle(self, *args, **options):

        identificadores = list(

            Visita.objects.activos()

            .filter(
                estado__in=ESTADOS_CON_FICHA
            )

            .exclude(
                pk__in=FichaVisita.objects.values(
                    "visita_id"
                )
            )

            .order_by("pk")

            .values_list("pk", flat=True)

        )

        generadas = 0
        omitidas = 0
        errores = 0

        for visita_id in identificadores:

            try:

                with transaction.atomic():

                    visita = (
                        Visita.objects
                        .select_for_update()
                        .get(pk=visita_id)
                    )

                    if (
                        not visita.activo

                        or visita.estado not in
                        ESTADOS_CON_FICHA

                        or FichaVisita.objects.filter(
                            pk=visita_id
                        ).exists()
                    ):

                        omitidas += 1
                        continue

                    guardar_ficha_visita(visita)

            except Exception as error:

                errores += 1

                self.stderr.write(

                    self.style.ERROR(
                        f"Visita #{visita_id}: {error}"
                    )

                )

            else:

                generadas += 1

                self.stdout.write(

                    self.style.SUCCESS(
                        f"Ficha #{visita_id} generada."
                    )

                )

        self.stdout.write(
            f"Fichas generadas: {generadas}"
        )

        self.stdout.write(
            f"Fichas omitidas: {omitidas}"
        )

        self.stdout.write(
            f"Errores: {errores}"
        )

        if errores:

            raise CommandError(
                "Algunas fichas no pudieron generarse."
            )