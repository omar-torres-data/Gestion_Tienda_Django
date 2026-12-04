from django.db import transaction
from django.db.models import F

from apps.core.constantes import MotivosMovimiento, TiposMovimiento
from apps.inventario.exceptions import InventarioError, StockInsuficiente
from apps.inventario.models import MovimientoInventario
from apps.productos.models import Producto
from apps.usuarios.models import Usuario


def registrar_movimiento(producto: Producto, tipo: str, cantidad: int, motivo: str, usuario: Usuario,
                         venta=None, compra=None, observacion: str = "") -> MovimientoInventario:
    """
    Cambia el stock del producto y deja el movimiento en el kárdex, SIEMPRE juntos.

    Es una pieza: no abre transacción propia, trabaja dentro de la de quien la llama
    (compra, venta, anulación o ajuste). Si algo falla después, el ROLLBACK deshace las dos cosas.

    La salida usa un UPDATE condicionado (stock >= cantidad): la base revisa y descuenta
    en un solo paso, así dos ventas simultáneas nunca dejan el stock en negativo.
    """
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("registrar_movimiento() debe llamarse dentro de una transacción.")
    if cantidad <= 0:
        raise InventarioError("La cantidad debe ser mayor que cero.")

    if tipo == TiposMovimiento.SALIDA:
        actualizados = Producto.objects.filter(pk=producto.pk, stock__gte=cantidad).update(
            stock=F("stock") - cantidad
        )
        if actualizados == 0:
            disponible = Producto.objects.values_list("stock", flat=True).get(pk=producto.pk)
            raise StockInsuficiente(
                f"Stock insuficiente de {producto.nombre}: hay {disponible} y se necesitan {cantidad}."
            )
    elif tipo == TiposMovimiento.ENTRADA:
        Producto.objects.filter(pk=producto.pk).update(stock=F("stock") + cantidad)
    else:
        raise InventarioError("El tipo de movimiento no es válido.")

    movimiento = MovimientoInventario.objects.create(
        producto=producto,
        tipo=tipo,
        cantidad=cantidad,
        motivo=motivo,
        observacion=observacion,
        venta=venta,
        compra=compra,
        usuario=usuario,
    )
    producto.refresh_from_db(fields=["stock"])
    return movimiento


@transaction.atomic
def ajustar_stock(producto_id: int, tipo: str, cantidad: int, observacion: str,
                  usuario: Usuario) -> MovimientoInventario:
    """
    Ajuste manual del ADMIN (daño, pérdida, conteo físico): motivo AJUSTE, todo o nada.
    Bloquea el producto mientras se ajusta para que nadie lo cambie al mismo tiempo.
    """
    if not observacion.strip():
        raise InventarioError("Escriba el motivo del ajuste en la observación.")
    producto = Producto.objects.select_for_update().get(pk=producto_id)
    return registrar_movimiento(producto, tipo, cantidad, MotivosMovimiento.AJUSTE, usuario,
                                observacion=observacion.strip())
