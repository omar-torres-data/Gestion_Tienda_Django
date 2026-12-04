from django.urls import path

from . import views

app_name = 'ventas'

urlpatterns = [
    path("pos/", views.PuntoVentaView.as_view(), name="pos"),
]
