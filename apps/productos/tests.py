from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.core.constantes import Rol
from apps.core.pruebas import crear_empleado, crear_producto, crear_usuario
from apps.productos.models import Categoria, Producto


class ProductoModeloTests(TestCase):
    def test_precio_con_iva_y_margen(self):
        producto = crear_producto(precio_compra=Decimal("1000"), precio_venta=Decimal("2000"),
                                  porcentaje_iva=Decimal("19"))
        self.assertEqual(producto.valor_iva, Decimal("380"))
        self.assertEqual(producto.precio_con_iva, Decimal("2380"))
        self.assertEqual(producto.margen, Decimal("1000"))

    def test_buscar_por_codigo_o_nombre(self):
        crear_producto(codigo="ARZ01", nombre="Arroz Diana")
        crear_producto(codigo="ACE01", nombre="Aceite")
        self.assertEqual(Producto.objects.buscar("arroz").count(), 1)
        self.assertEqual(Producto.objects.buscar("ace01").count(), 1)
        self.assertEqual(Producto.objects.buscar("").count(), 2)


class ProductoVistasTests(TestCase):
    def setUp(self):
        self.producto = crear_producto(nombre="Leche", precio_compra=Decimal("3333"))
        self.inactivo = crear_producto(nombre="Descontinuado", activo=False)
        self.admin = crear_usuario(Rol.ADMIN)
        self.empleado = crear_empleado().usuario
        self.cliente = crear_usuario(Rol.CLIENTE)

    def test_empleado_ve_lista_sin_precio_de_compra(self):
        self.client.force_login(self.empleado)
        respuesta = self.client.get(reverse("productos:producto_list"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Leche")
        self.assertNotContains(respuesta, "3.333")
        self.assertNotContains(respuesta, "Descontinuado")
        self.assertNotContains(respuesta, "Nuevo producto")

    def test_empleado_ve_detalle_sin_precio_de_compra(self):
        self.client.force_login(self.empleado)
        respuesta = self.client.get(reverse("productos:producto_detalle", args=[self.producto.pk]))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, "Precio de compra")
        self.assertNotContains(respuesta, "3.333")

    def test_admin_ve_precio_de_compra_en_detalle(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("productos:producto_detalle", args=[self.producto.pk]))
        self.assertContains(respuesta, "Precio de compra")
        self.assertContains(respuesta, "3.333")

    def test_cliente_no_entra_a_la_lista_interna(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get(reverse("productos:producto_list"))
        self.assertEqual(respuesta.status_code, 403)
        self.assertContains(respuesta, "No tiene permiso", status_code=403)

    def test_busqueda_en_la_lista(self):
        crear_producto(nombre="Pan tajado")
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("productos:producto_list"), {"q": "pan"})
        self.assertContains(respuesta, "Pan tajado")
        self.assertNotContains(respuesta, "Leche")


class CatalogoTests(TestCase):
    def test_catalogo_publico_solo_activos_y_sin_costos(self):
        crear_producto(nombre="Leche", precio_compra=Decimal("3333"))
        crear_producto(nombre="Descontinuado", activo=False)
        oculta = Categoria.objects.create(nombre="Oculta", activo=False)
        crear_producto(nombre="De categoria inactiva", categoria=oculta)

        respuesta = self.client.get(reverse("productos:catalogo"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Leche")
        self.assertNotContains(respuesta, "Descontinuado")
        self.assertNotContains(respuesta, "De categoria inactiva")
        self.assertNotContains(respuesta, "3.333")
