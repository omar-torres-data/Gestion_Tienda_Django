from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import FormView, ListView

from apps.core.constantes import Rol
from apps.core.mixins import RolRequeridoMixins
from apps.inventario.exceptions import InventarioError
from apps.inventario.forms import AjusteStockForm
from apps.inventario.models import MovimientoInventario
from apps.inventario.services import ajustar_stock
from apps.productos.models import Producto


class KardexView(RolRequeridoMixins, ListView):
    """Kárdex: todos los movimientos de inventario, del más reciente al más antiguo. Filtra por producto."""
    template_name = "inventario/movimientos_lista.html"
    context_object_name = "movimientos"
    roles_permitidos = [Rol.ADMIN]
    paginate_by = 30

    def get_queryset(self):
        movimientos = MovimientoInventario.objects.select_related("producto", "usuario", "venta", "compra")
        self.producto = None
        producto_id = self.request.GET.get("producto", "")
        if producto_id.isdigit():
            self.producto = Producto.objects.filter(pk=producto_id).first()
            movimientos = movimientos.filter(producto_id=producto_id)
        motivo = self.request.GET.get("motivo", "")
        if motivo:
            movimientos = movimientos.filter(motivo=motivo)
        return movimientos.order_by("-fecha", "-pk")

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["producto"] = self.producto
        contexto["productos"] = Producto.objects.order_by("nombre").only("pk", "nombre", "codigo")
        contexto["motivos"] = MovimientoInventario._meta.get_field("motivo").choices
        return contexto


class AjusteStockView(RolRequeridoMixins, FormView):
    """Ajuste manual de stock (solo ADMIN). El servicio cambia el stock y deja el movimiento."""
    template_name = "inventario/ajuste_form.html"
    form_class = AjusteStockForm
    roles_permitidos = [Rol.ADMIN]
    success_url = reverse_lazy("inventario:movimientos")

    def get_initial(self):
        inicial = super().get_initial()
        producto_id = self.request.GET.get("producto", "")
        if producto_id.isdigit():
            inicial["producto"] = producto_id
        return inicial

    def form_valid(self, form):
        datos = form.cleaned_data
        try:
            ajustar_stock(datos["producto"].pk, datos["tipo"], datos["cantidad"], datos["observacion"],
                          self.request.user)
        except InventarioError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)
        messages.success(self.request, f"Stock de {datos['producto'].nombre} ajustado.")
        return super().form_valid(form)


class StockBajoView(RolRequeridoMixins, ListView):
    """Productos activos que llegaron a su stock mínimo (hay que pedir más)."""
    template_name = "inventario/stock_bajo.html"
    context_object_name = "productos"
    roles_permitidos = [Rol.ADMIN, Rol.EMPLEADO]

    def get_queryset(self):
        return Producto.objects.activos().stock_bajo().select_related("categoria", "proveedor").order_by("stock", "nombre")
