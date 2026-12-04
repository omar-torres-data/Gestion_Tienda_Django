from django.contrib import admin

from apps.core.admin_mixins import SoloLecturaAdmin
from .models import MovimientoInventario


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(SoloLecturaAdmin, admin.ModelAdmin):
    list_display = ["fecha", "producto", "tipo", "motivo", "cantidad", "usuario"]
    list_filter = ["tipo", "motivo"]
