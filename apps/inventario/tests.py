from django.db import transaction
from django.test import TestCase
from django.urls import reverse

from apps.core.constantes import MotivosMovimiento, Rol, TiposMovimiento
from apps.core.pruebas import crear_empleado, crear_producto, crear_usuario
from apps.inventario.exceptions import InventarioError, StockInsuficiente
from apps.inventario.models import MovimientoInventario
from apps.inventario.services import ajustar_stock, registrar_movimiento
from apps.productos.models import Producto


class RegistrarMovimientoTests(TestCase):
    def setUp(self):
        self.admin = crear_usuario(Rol.ADMIN)
        self.producto = crear_producto(stock=10)

    def test_exige_estar_dentro_de_una_transaccion(self):
        # TestCase ya envuelve cada prueba en una transacción; se simula estar fuera.
        conexion = transaction.get_connection()
        estado = conexion.in_atomic_block
        conexion.in_atomic_block = False
        try:
            with self.assertRaises(RuntimeError):
                registrar_movimiento(self.producto, TiposMovimiento.ENTRADA, 1, MotivosMovimiento.AJUSTE, self.admin)
        finally:
            conexion.in_atomic_block = estado

    def test_salida_descuenta_y_deja_movimiento(self):
        with transaction.atomic():
            registrar_movimiento(self.producto, TiposMovimiento.SALIDA, 3, MotivosMovimiento.AJUSTE, self.admin,
                                 observacion="rotos")
        self.assertEqual(self.producto.stock, 7)
        self.assertEqual(MovimientoInventario.objects.get().cantidad, 3)

    def test_salida_sin_stock_no_cambia_nada(self):
        with self.assertRaises(StockInsuficiente), transaction.atomic():
            registrar_movimiento(self.producto, TiposMovimiento.SALIDA, 11, MotivosMovimiento.AJUSTE, self.admin)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 10)
        self.assertFalse(MovimientoInventario.objects.exists())


class AjustarStockTests(TestCase):
    def setUp(self):
        self.admin = crear_usuario(Rol.ADMIN)
        self.producto = crear_producto(stock=5)

    def test_ajuste_de_entrada(self):
        ajustar_stock(self.producto.pk, TiposMovimiento.ENTRADA, 4, "conteo físico", self.admin)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 9)
        movimiento = MovimientoInventario.objects.get()
        self.assertEqual(movimiento.motivo, MotivosMovimiento.AJUSTE)
        self.assertEqual(movimiento.usuario, self.admin)

    def test_ajuste_exige_motivo(self):
        with self.assertRaises(InventarioError):
            ajustar_stock(self.producto.pk, TiposMovimiento.ENTRADA, 1, "   ", self.admin)

    def test_ajuste_que_deja_negativo_se_rechaza(self):
        with self.assertRaises(StockInsuficiente):
            ajustar_stock(self.producto.pk, TiposMovimiento.SALIDA, 6, "pérdida", self.admin)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 5)


class StockBajoTests(TestCase):
    def test_consulta_stock_bajo(self):
        bajo = crear_producto(stock=2, stock_minimo=5)
        crear_producto(stock=20, stock_minimo=5)
        crear_producto(stock=0, stock_minimo=5, activo=False)
        self.assertEqual(list(Producto.objects.activos().stock_bajo()), [bajo])


class InventarioVistasTests(TestCase):
    def setUp(self):
        self.admin = crear_usuario(Rol.ADMIN)
        self.empleado = crear_empleado().usuario
        self.producto = crear_producto(nombre="Arroz", stock=1, stock_minimo=3)

    def test_ajuste_desde_la_pantalla(self):
        self.client.force_login(self.admin)
        respuesta = self.client.post(reverse("inventario:ajuste"), {
            "producto": self.producto.pk, "tipo": "ENTRADA", "cantidad": 10, "observacion": "llegó pedido sin factura",
        })
        self.assertRedirects(respuesta, reverse("inventario:movimientos"))
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 11)
        kardex = self.client.get(reverse("inventario:movimientos"), {"producto": self.producto.pk})
        self.assertContains(kardex, "llegó pedido sin factura")

    def test_ajuste_sin_stock_muestra_error(self):
        self.client.force_login(self.admin)
        respuesta = self.client.post(reverse("inventario:ajuste"), {
            "producto": self.producto.pk, "tipo": "SALIDA", "cantidad": 5, "observacion": "pérdida",
        })
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Stock insuficiente")

    def test_empleado_ve_stock_bajo_pero_no_el_kardex(self):
        self.client.force_login(self.empleado)
        self.assertContains(self.client.get(reverse("inventario:stock_bajo")), "Arroz")
        self.assertEqual(self.client.get(reverse("inventario:movimientos")).status_code, 403)
        self.assertEqual(self.client.get(reverse("inventario:ajuste")).status_code, 403)
