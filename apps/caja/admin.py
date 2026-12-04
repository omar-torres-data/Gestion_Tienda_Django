from django.contrib import admin

from apps.core.admin_mixins import SoloLecturaAdmin
from .models import Caja, SesionCaja, Pago

admin.site.register(Caja)


@admin.register(SesionCaja)
class SesionCajaAdmin(SoloLecturaAdmin, admin.ModelAdmin):
    list_display = ["caja", "empleado", "fecha_apertura", "monto_inicial", "fecha_cierre", "estado"]
    list_filter = ["estado", "caja"]


@admin.register(Pago)
class PagoAdmin(SoloLecturaAdmin, admin.ModelAdmin):
    list_display = ["numero_recibo", "venta", "monto", "monto_recibido", "cambio", "fecha"]
