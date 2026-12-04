"""
Migración de datos (D-10): crea los consecutivos V, FV y RC en 0.
- V  = número de venta      (V-000001)
- FV = número de factura    (FV-000001)
- RC = número de recibo     (RC-000001)
Si ya existen no los toca, así se puede correr más de una vez sin dañar la numeración.
"""
from django.db import migrations

CONSECUTIVOS = [
    ("V", "Ventas"),
    ("FV", "Facturas de venta"),
    ("RC", "Recibos de caja"),
]


def crear_consecutivos(apps, schema_editor):
    Consecutivo = apps.get_model("ventas", "Consecutivo")
    for prefijo, descripcion in CONSECUTIVOS:
        Consecutivo.objects.get_or_create(prefijo=prefijo, defaults={"descripcion": descripcion, "ultimo_numero": 0})


def borrar_consecutivos(apps, schema_editor):
    """Al revertir, solo borra los que siguen en 0 (nunca una numeración ya usada)."""
    Consecutivo = apps.get_model("ventas", "Consecutivo")
    Consecutivo.objects.filter(prefijo__in=[p for p, _ in CONSECUTIVOS], ultimo_numero=0).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("ventas", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(crear_consecutivos, borrar_consecutivos),
    ]
