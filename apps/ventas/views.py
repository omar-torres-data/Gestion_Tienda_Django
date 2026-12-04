from django.views.generic import TemplateView

from apps.caja.mixins import TurnoAbiertoRequeridoMixin
from apps.core.constantes import Rol
from apps.core.mixins import RolRequeridoMixins


class PuntoVentaView(RolRequeridoMixins, TurnoAbiertoRequeridoMixin, TemplateView):
    """Punto de venta. Solo EMPLEADO con turno abierto; sin turno lo manda a abrir caja (RF-18)."""
    template_name = "ventas/pos.html"
    roles_permitidos = [Rol.EMPLEADO]

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["turno"] = self.turno
        return contexto
