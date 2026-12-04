from django.contrib import messages
from django.shortcuts import redirect

from apps.caja.services import turno_abierto_de


class TurnoAbiertoRequeridoMixin:
    """
    Exige que el empleado tenga un turno de caja ABIERTO (RF-18).
    Sin turno lo manda a abrir caja. Con turno, la vista lo tiene en self.turno.
    Va DESPUÉS de RolRequeridoMixins, que ya comprobó la sesión y el rol EMPLEADO.
    """

    def dispatch(self, request, *args, **kwargs):
        self.turno = turno_abierto_de(request.user.empleado)
        if self.turno is None:
            messages.info(request, "Para vender primero debe abrir un turno de caja.")
            return redirect("caja:apertura")
        return super().dispatch(request, *args, **kwargs)
