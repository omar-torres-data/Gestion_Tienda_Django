"""
Errores de negocio de la app ventas.

Cada clase hereda de VentaError, así la vista puede atraparlos todos con un solo except
y mostrar el mensaje al usuario.
StockInsuficiente vive en inventario (lo lanza registrar_movimiento) y se reexporta aquí.
"""
from apps.inventario.exceptions import StockInsuficiente  # noqa: F401


class VentaError(Exception):
    """Error de negocio general de ventas."""


class ConsecutivoNoExiste(VentaError):
    """Se pidió un número para un prefijo que no está en la tabla de consecutivos."""


class TurnoCerrado(VentaError):
    """El turno de caja ya no está abierto: no se puede cobrar en él."""


class EfectivoInsuficiente(VentaError):
    """El efectivo recibido no alcanza para pagar el total."""


class VentaYaAnulada(VentaError):
    """La venta ya estaba anulada."""


class VendedorEsCliente(VentaError):
    """Un empleado no puede registrarse una venta a sí mismo."""
