"""
Ayudas para las pruebas automáticas (TestCase).
Crean datos SOLO en la base de pruebas que Django arma y borra en cada corrida;
nunca tocan las tablas reales.
"""
from decimal import Decimal
from itertools import count

from apps.caja.models import Caja
from apps.core.constantes import ClasificacionIVA, Rol
from apps.empleados.models import Cargo, Empleado
from apps.productos.models import Categoria, Producto
from apps.usuarios.models import Usuario

_secuencia = count(1)


def crear_usuario(rol=Rol.CLIENTE, **datos):
    n = next(_secuencia)
    valores = {
        "email": f"usuario{n}@prueba.co",
        "password": "Clave-Segura-123",
        "first_name": f"Nombre{n}",
        "last_name": "Prueba",
        "documento": f"{1000000 + n}",
        "rol": rol,
    }
    valores.update(datos)
    return Usuario.objects.create_user(**valores)


def crear_empleado(**datos):
    cargo, _ = Cargo.objects.get_or_create(nombre="Cajero", defaults={"salario_base": Decimal("1500000")})
    usuario = datos.pop("usuario", None) or crear_usuario(Rol.EMPLEADO)
    valores = {"usuario": usuario, "cargo": cargo, "salario": Decimal("1500000")}
    valores.update(datos)
    return Empleado.objects.create(**valores)


def crear_caja(**datos):
    n = next(_secuencia)
    valores = {"nombre": f"Caja {n}"}
    valores.update(datos)
    return Caja.objects.create(**valores)


def crear_producto(**datos):
    n = next(_secuencia)
    categoria = datos.pop("categoria", None) or Categoria.objects.get_or_create(nombre="General")[0]
    valores = {
        "codigo": f"P{n:05d}",
        "nombre": f"Producto {n}",
        "categoria": categoria,
        "precio_compra": Decimal("1000"),
        "precio_venta": Decimal("2000"),
        "porcentaje_iva": Decimal("19"),
        "clasificacion_iva": ClasificacionIVA.GRAVADO,
        "stock": 10,
    }
    valores.update(datos)
    return Producto.objects.create(**valores)
