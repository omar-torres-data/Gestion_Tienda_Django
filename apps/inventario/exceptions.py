"""
Errores de negocio de la app inventario.

Cada clase hereda de la clase base Exception (a través de InventarioError).
El servicio la lanza con raise cuando una regla de negocio no se cumple.
"""


class InventarioError(Exception):
    """Error de negocio general del inventario."""


class StockInsuficiente(InventarioError):
    """Una salida dejaría el stock en negativo."""
