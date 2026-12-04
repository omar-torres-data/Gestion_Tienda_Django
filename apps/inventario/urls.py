from django.urls import path

from . import views

app_name = 'inventario'

urlpatterns = [
    path("", views.KardexView.as_view(), name="movimientos"),
    path("ajuste/", views.AjusteStockView.as_view(), name="ajuste"),
    path("stock_bajo/", views.StockBajoView.as_view(), name="stock_bajo"),
]
