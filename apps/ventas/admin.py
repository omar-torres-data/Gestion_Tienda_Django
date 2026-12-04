from django.contrib import admin

from apps.core.admin_mixins import SoloLecturaAdmin
from .models import Consecutivo, Venta, DetalleVenta, Factura


@admin.register(Consecutivo)
class ConsecutivoAdmin(SoloLecturaAdmin, admin.ModelAdmin):
    list_display = ["prefijo", "descripcion", "ultimo_numero"]


class DetalleVentaInline(SoloLecturaAdmin, admin.TabularInline):
    model = DetalleVenta
    extra = 0


@admin.register(Venta)
class VentaAdmin(SoloLecturaAdmin, admin.ModelAdmin):
    list_display = ["numero_venta", "fecha", "cliente", "empleado", "total", "estado"]
    list_filter = ["estado", "fecha"]
    search_fields = ["numero_venta"]
    inlines = [DetalleVentaInline]


@admin.register(Factura)
class FacturaAdmin(SoloLecturaAdmin, admin.ModelAdmin):
    list_display = ["__str__", "fecha_emision", "total", "estado"]
    list_filter = ["estado"]
