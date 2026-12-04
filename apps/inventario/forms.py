from django import forms

from apps.core.constantes import TiposMovimiento
from apps.core.forms import BootstrapFormMixin
from apps.productos.models import Producto


class AjusteStockForm(BootstrapFormMixin, forms.Form):
    """Ajuste manual de stock (solo ADMIN): producto, entrada o salida, cantidad y motivo."""

    producto = forms.ModelChoiceField(
        queryset=Producto.objects.activos().order_by("nombre"),
        label="Producto",
        empty_label="Seleccione un producto",
    )
    tipo = forms.ChoiceField(
        choices=TiposMovimiento.choices,
        label="Tipo de ajuste",
        help_text="Entrada suma unidades; salida las resta (daño, pérdida, vencimiento).",
    )
    cantidad = forms.IntegerField(min_value=1, label="Cantidad")
    observacion = forms.CharField(
        max_length=200,
        label="Motivo del ajuste",
        widget=forms.TextInput(attrs={"placeholder": "Ej.: 2 unidades rotas, conteo físico del 04/12"}),
    )
