from datetime import timedelta

from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.inmuebles.models import (
    TIPOS_INMUEBLE,
    MODALIDADES,
    Oficina,
    Zona,
    Propietario,
    Cliente,
)

from .models import PERIODOS
from .indicadores import OPCIONES_INDICADORES

Usuario = get_user_model()


class CampoNombre(forms.ModelChoiceField):

    def label_from_instance(self, obj):

        return f"{obj.nombre} (ID: {obj.pk})"


class ReporteForm(forms.Form):

    nombre = forms.CharField(
        label="Nombre del reporte",
        max_length=150
    )

    indicadores = forms.MultipleChoiceField(
        label="Indicadores",
        choices=OPCIONES_INDICADORES,
        widget=forms.CheckboxSelectMultiple,
        initial=["total_inmuebles"],
    )

    tipo_inmueble = forms.ChoiceField(
        label="Tipo de inmueble",
        choices=[("", "Todos")] + TIPOS_INMUEBLE,
        required=False
    )

    modalidad = forms.ChoiceField(
        label="Modalidad comercial",
        choices=[("", "Todas")] + MODALIDADES,
        required=False
    )

    zona = CampoNombre(
        queryset=Zona.objects.none(),
        label="Zona",
        required=False,
        empty_label="Todas"
    )

    oficina = CampoNombre(
        queryset=Oficina.objects.none(),
        label="Oficina de gestión",
        required=False,
        empty_label="Todas"
    )

    propietario = CampoNombre(
        queryset=Propietario.objects.none(),
        label="Propietario",
        required=False,
        empty_label="Todos"
    )

    cliente = CampoNombre(
        queryset=Cliente.objects.none(),
        label="Cliente",
        required=False,
        empty_label="Todos"
    )

    usuario = forms.ModelChoiceField(
        queryset=Usuario.objects.none(),
        label="Usuario",
        required=False,
        empty_label="Todos"
    )

    nombre_persona = forms.CharField(
        label="Buscar por nombre de persona",
        max_length=150,
        required=False
    )

    referencia = forms.CharField(
        label="Referencia del inmueble",
        max_length=20,
        required=False
    )

    periodo = forms.ChoiceField(
        label="Periodo consultado",
        choices=PERIODOS,
        initial="todos"
    )

    fecha_inicio = forms.DateField(
        label="Fecha inicial",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"})
    )

    fecha_fin = forms.DateField(
        label="Fecha final",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"})
    )

    agrupacion = forms.ChoiceField(
        label="Agrupar visitas por",
        choices=[
            ("dia", "Día"),
            ("semana", "Semana"),
            ("quincena", "Quincena"),
            ("mes", "Mes"),
        ],
        initial="semana"
    )

    precio_min = forms.DecimalField(
        label="Precio mínimo",
        required=False,
        min_value=0,
        max_digits=15,
        decimal_places=2
    )

    precio_max = forms.DecimalField(
        label="Precio máximo",
        required=False,
        min_value=0,
        max_digits=15,
        decimal_places=2
    )

    orden = forms.ChoiceField(
        label="Ordenamiento por cantidad",
        choices=[
            ("desc", "De mayor a menor"),
            ("asc", "De menor a mayor"),
        ],
        initial="desc"
    )

    limite = forms.TypedChoiceField(
        label="Límite de rankings",
        choices=[
            (5, "Top 5"),
            (10, "Top 10"),
            (20, "Top 20"),
        ],
        coerce=int,
        initial=10
    )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for campo, modelo in (
            ("zona", Zona),
            ("oficina", Oficina),
            ("propietario", Propietario),
            ("cliente", Cliente),
        ):

            self.fields[campo].queryset = (
                modelo.objects.activos()
                .order_by("nombre", "pk")
            )

        self.fields["usuario"].queryset = (
            Usuario.objects.filter(is_active=True)
            .order_by("username")
        )

    def clean(self):

        datos = super().clean()

        periodo = datos.get("periodo")

        inicio = datos.get("fecha_inicio")
        fin = datos.get("fecha_fin")

        hoy = timezone.localdate()

        dias = {
            "semanal": 7,
            "quincenal": 15,
            "mensual": 30,
        }

        if periodo == "todos":

            inicio = None
            fin = None

        elif periodo in dias:

            fin = hoy
            inicio = hoy - timedelta(
                days=dias[periodo] - 1
            )

        elif periodo == "personalizado":

            if not inicio:
                self.add_error(
                    "fecha_inicio",
                    "Selecciona la fecha inicial."
                )

            if not fin:
                self.add_error(
                    "fecha_fin",
                    "Selecciona la fecha final."
                )

        if inicio and fin:

            if inicio > fin:

                self.add_error(
                    "fecha_fin",
                    "La fecha final debe ser igual "
                    "o posterior a la inicial."
                )

        datos["fecha_inicio"] = inicio
        datos["fecha_fin"] = fin

        minimo = datos.get("precio_min")
        maximo = datos.get("precio_max")

        if minimo is not None and maximo is not None:

            if minimo > maximo:

                self.add_error(
                    "precio_max",
                    "El precio máximo no puede ser "
                    "inferior al mínimo."
                )

        return datos


class HistorialReporteForm(forms.Form):

    q = forms.CharField(
        label="Nombre, ID o responsable",
        max_length=150,
        required=False
    )

    periodo = forms.ChoiceField(
        label="Periodo consultado",
        choices=[("", "Todos")] + PERIODOS,
        required=False
    )

    estado_pdf = forms.ChoiceField(
        label="Estado PDF",
        choices=[
            ("", "Todos"),
            ("generado", "Generado"),
            ("pendiente", "Pendiente"),
        ],
        required=False
    )

    desde = forms.DateField(
        label="Generado desde",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"})
    )

    hasta = forms.DateField(
        label="Generado hasta",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"})
    )

    def clean(self):

        datos = super().clean()

        desde = datos.get("desde")
        hasta = datos.get("hasta")

        if desde and hasta and desde > hasta:

            self.add_error(
                "hasta",
                "El rango de fechas no es válido."
            )

        return datos

