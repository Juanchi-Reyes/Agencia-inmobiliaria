"""Modelos de lectura/escritura de las 16 tablas SQL existentes.

La estructura la administra db_esquema/schema.sql, no Django.
Las claves foráneas compuestas (id_inmueble, tipo) son validadas por MariaDB;
Django solo representa la relación por id_inmueble y tipo como CharField.
Antes de guardar registros de especialización, validar la coincidencia de tipo.
"""

from django.db import models
from django.conf import settings

from .soft_delete import EliminacionLogicaModel

TIPOS_INMUEBLE = [
    ('PISO', 'Piso'),
    ('CASA', 'Casa'),
    ('VILLA', 'Villa'),
    ('LOCAL', 'Local'),
]
TIPOS_VIVIENDA = TIPOS_INMUEBLE[:3]
MODALIDADES = [('VENTA', 'Venta'), ('ALQUILER', 'Alquiler')]
ESTADOS_PISO = [('NUEVO', 'Nuevo'), ('OCASION', 'Ocasión')]
ESTADOS_VISITA = [
    ("PENDIENTE", "Pendiente"),
    ("CONFIRMADA", "Confirmada"),
    ("REALIZADA", "Realizada"),
    ("CANCELADA", "Cancelada"),
]


class Oficina(EliminacionLogicaModel):

    id_oficina = models.AutoField(
        primary_key=True
    )

    nombre = models.CharField(
        max_length=100
    )

    direccion = models.CharField(
        max_length=200
    )

    telefono = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = "oficina"

    def __str__(self):
        return self.nombre


class Zona(EliminacionLogicaModel):

    id_zona = models.AutoField(
        primary_key=True
    )

    nombre = models.CharField(
        max_length=100
    )

    descripcion = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = "zona"

    def __str__(self):
        return self.nombre


class Propietario(EliminacionLogicaModel):
    id_propietario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    telefono = models.CharField(max_length=25)

    class Meta:
        managed = False
        db_table = "propietario"


class Cliente(EliminacionLogicaModel):
    id_cliente = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    telefono = models.CharField(max_length=25,blank=True,null=True)
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,null=True,blank=True,related_name="perfil_cliente",db_column="usuario_id",)

    class Meta:
        managed = False
        db_table = "cliente"


class Inmueble(EliminacionLogicaModel):
    id_inmueble = models.AutoField(primary_key=True)
    referencia = models.CharField(unique=True, max_length=20)
    tipo = models.CharField(max_length=5, choices=TIPOS_INMUEBLE)
    direccion = models.CharField(max_length=255)
    superficie_m2 = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.TextField(blank=True, null=True)
    id_propietario = models.ForeignKey(Propietario, models.DO_NOTHING, db_column='id_propietario')
    id_oficina_gestion = models.ForeignKey(Oficina, models.DO_NOTHING, db_column='id_oficina_gestion')
    id_oficina_llaves = models.ForeignKey(Oficina, models.DB_SET_NULL, db_column='id_oficina_llaves', related_name='inmueble_id_oficina_llaves_set', blank=True, null=True)
    id_zona = models.ForeignKey(Zona, models.DO_NOTHING, db_column='id_zona', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'inmueble'
        unique_together = (('id_inmueble', 'tipo'),)


class Oferta(EliminacionLogicaModel):
    id_oferta = models.AutoField(primary_key=True)
    id_inmueble = models.ForeignKey(Inmueble, models.DB_CASCADE, db_column='id_inmueble')
    modalidad = models.CharField(max_length=8, choices=MODALIDADES)
    precio = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    a_convenir = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = 'oferta'
        unique_together = (('id_inmueble', 'modalidad'),)


class Vivienda(models.Model):
    id_inmueble = models.OneToOneField(Inmueble, models.DB_CASCADE, db_column='id_inmueble', primary_key=True, db_constraint=False)
    tipo = models.CharField(max_length=5, choices=TIPOS_INMUEBLE)

    class Meta:
        managed = False
        db_table = 'vivienda'
        unique_together = (('id_inmueble', 'tipo'),)


class Piso(models.Model):
    id_inmueble = models.OneToOneField(Vivienda, models.DB_CASCADE, db_column='id_inmueble', primary_key=True, db_constraint=False)
    tipo = models.CharField(max_length=5, choices=TIPOS_INMUEBLE)
    estado = models.CharField(max_length=7, choices=ESTADOS_PISO)

    class Meta:
        managed = False
        db_table = 'piso'


class Casa(models.Model):
    id_inmueble = models.OneToOneField(Vivienda, models.DB_CASCADE, db_column='id_inmueble', primary_key=True, db_constraint=False)
    tipo = models.CharField(max_length=5, choices=TIPOS_INMUEBLE)

    class Meta:
        managed = False
        db_table = 'casa'


class Villa(models.Model):
    id_inmueble = models.OneToOneField(Vivienda, models.DB_CASCADE, db_column='id_inmueble', primary_key=True, db_constraint=False)
    tipo = models.CharField(max_length=5, choices=TIPOS_INMUEBLE)
    superficie_parcela_m2 = models.DecimalField(max_digits=10, decimal_places=2)
    urbanizacion = models.CharField(max_length=150)

    class Meta:
        managed = False
        db_table = 'villa'


class Local(models.Model):
    id_inmueble = models.OneToOneField(Inmueble, models.DB_CASCADE, db_column='id_inmueble', primary_key=True, db_constraint=False)
    tipo = models.CharField(max_length=5, choices=TIPOS_INMUEBLE)
    numero_puertas = models.IntegerField(blank=True, null=True)
    es_diafano = models.BooleanField(blank=True, null=True)
    esta_acondicionado = models.BooleanField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'local'


class Estancia(EliminacionLogicaModel):

    id_estancia = models.AutoField(
        primary_key=True
    )

    nombre = models.CharField(
        unique=True,
        max_length=50
    )

    class Meta:
        managed = False
        db_table = "estancia"

    def __str__(self):
        return self.nombre

class ViviendaEstancia(EliminacionLogicaModel):

    pk = models.CompositePrimaryKey(
        "id_inmueble",
        "id_estancia"
    )

    id_inmueble = models.ForeignKey(
        Vivienda,
        models.DB_CASCADE,
        db_column="id_inmueble"
    )

    id_estancia = models.ForeignKey(
        Estancia,
        models.DO_NOTHING,
        db_column="id_estancia"
    )

    cantidad = models.IntegerField()

    class Meta:
        managed = False
        db_table = "vivienda_estancia"


class Caracteristica(EliminacionLogicaModel):

    id_caracteristica = models.AutoField(
        primary_key=True
    )

    nombre = models.CharField(
        unique=True,
        max_length=100
    )

    class Meta:
        managed = False
        db_table = "caracteristica"

    def __str__(self):
        return self.nombre

class InmuebleCaracteristica(EliminacionLogicaModel):

    pk = models.CompositePrimaryKey(
        "id_inmueble",
        "id_caracteristica"
    )

    id_inmueble = models.ForeignKey(
        Inmueble,
        models.DB_CASCADE,
        db_column="id_inmueble"
    )

    id_caracteristica = models.ForeignKey(
        Caracteristica,
        models.DO_NOTHING,
        db_column="id_caracteristica"
    )

    detalle = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = "inmueble_caracteristica"


class Visita(EliminacionLogicaModel):

    id_visita = models.AutoField(
        primary_key=True
    )

    estado = models.CharField(
        max_length=10,
        choices=ESTADOS_VISITA,
        default="CONFIRMADA",
        db_default="CONFIRMADA"
    )

    id_inmueble = models.ForeignKey(
        Inmueble,
        models.DO_NOTHING,
        db_column="id_inmueble"
    )

    id_cliente = models.ForeignKey(
        Cliente,
        models.DO_NOTHING,
        db_column="id_cliente"
    )

    fecha_hora = models.DateTimeField()

    comentario = models.TextField(
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = "visita"

class FichaVisita(models.Model):

    visita = models.OneToOneField(
        Visita,
        models.DO_NOTHING,
        primary_key=True,
        db_column="id_visita",
        related_name="ficha_pdf"
    )

    archivo_pdf = models.BinaryField(
        editable=False
    )

    fecha_emision = models.DateTimeField()

    class Meta:

        managed = False

        db_table = "visita_ficha"

    def __str__(self):

        return f"Ficha PDF de visita #{self.pk}"
    

class InmuebleImagen(EliminacionLogicaModel):

    id_imagen = models.AutoField(
        primary_key=True
    )

    id_inmueble = models.ForeignKey(
        Inmueble,
        models.DO_NOTHING,
        db_column="id_inmueble",
        related_name="imagenes"
    )

    ruta_imagen = models.CharField(
        max_length=255,
        unique=True,
        editable=False
    )

    descripcion = models.CharField(
        max_length=150,
        blank=True,
        default=""
    )

    es_principal = models.BooleanField(
        default=False
    )

    ancho = models.PositiveIntegerField(
        editable=False
    )

    alto = models.PositiveIntegerField(
        editable=False
    )

    fecha_carga = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        managed = False

        db_table = "inmueble_imagen"

        ordering = [
            "-es_principal",
            "id_imagen",
        ]

    def __str__(self):

        return (
            f"Imagen #{self.pk} - "
            f"{self.id_inmueble.referencia}"
        )
        

