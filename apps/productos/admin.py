from django.contrib import admin
from .models import Categoria, Producto

admin.site.register(Categoria)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    """El stock no se edita aquí: solo cambia con movimientos de inventario (compras, ventas, ajustes)."""
    list_display = ["codigo", "nombre", "categoria", "precio_venta", "stock", "stock_minimo", "activo"]
    search_fields = ["codigo", "nombre"]
    readonly_fields = ["stock"]
