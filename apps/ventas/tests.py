import threading
from decimal import Decimal

from django.db import connection, transaction
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from apps.caja.exceptions import TurnoError
from apps.caja.models import SesionCaja
from apps.caja.services import abrir_turno
from apps.core.constantes import Rol
from apps.core.pruebas import crear_caja, crear_empleado, crear_usuario
from apps.ventas.exceptions import ConsecutivoNoExiste
from apps.ventas.models import Consecutivo
from apps.ventas.services import formatear_numero, siguiente_numero


class ConsecutivoTests(TestCase):
    def test_la_migracion_crea_v_fv_rc_en_cero(self):
        self.assertEqual(
            list(Consecutivo.objects.order_by("prefijo").values_list("prefijo", "ultimo_numero")),
            [("FV", 0), ("RC", 0), ("V", 0)],
        )

    def test_numeros_seguidos(self):
        with transaction.atomic():
            self.assertEqual(siguiente_numero("V"), 1)
            self.assertEqual(siguiente_numero("V"), 2)
            self.assertEqual(siguiente_numero("FV"), 1)

    def test_si_la_transaccion_falla_no_quedan_huecos(self):
        class FalloDePrueba(Exception):
            pass

        with self.assertRaises(FalloDePrueba), transaction.atomic():
            siguiente_numero("V")
            raise FalloDePrueba
        with transaction.atomic():
            self.assertEqual(siguiente_numero("V"), 1)

    def test_prefijo_inexistente(self):
        with self.assertRaises(ConsecutivoNoExiste), transaction.atomic():
            siguiente_numero("XX")

    def test_formato(self):
        self.assertEqual(formatear_numero("V", 125), "V-000125")


class AdminSoloLecturaTests(TestCase):
    def test_el_admin_no_puede_editar_consecutivos(self):
        admin = crear_usuario(Rol.ADMIN, is_staff=True, is_superuser=True)
        self.client.force_login(admin)
        consecutivo = Consecutivo.objects.get(prefijo="V")
        self.assertEqual(self.client.get(reverse("admin:ventas_consecutivo_changelist")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:ventas_consecutivo_add")).status_code, 403)
        respuesta = self.client.post(reverse("admin:ventas_consecutivo_change", args=[consecutivo.pk]),
                                     {"prefijo": "V", "descripcion": "x", "ultimo_numero": 99})
        consecutivo.refresh_from_db()
        self.assertEqual(consecutivo.ultimo_numero, 0)
        self.assertEqual(respuesta.status_code, 403)


class ConcurrenciaTests(TransactionTestCase):
    """Pruebas con hilos de verdad en PostgreSQL (Guía, fases 5 y 7)."""

    def _en_hilos(self, cantidad, tarea):
        errores = []

        def correr():
            try:
                tarea()
            except Exception as e:
                errores.append(e)
            finally:
                connection.close()

        hilos = [threading.Thread(target=correr) for _ in range(cantidad)]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join()
        return errores

    def test_dos_cajeros_a_la_vez_no_repiten_numero(self):
        Consecutivo.objects.get_or_create(prefijo="V", defaults={"descripcion": "Ventas"})
        numeros = []
        candado = threading.Lock()

        def cobrar_varias_veces():
            for _ in range(15):
                with transaction.atomic():
                    numero = siguiente_numero("V")
                with candado:
                    numeros.append(numero)

        errores = self._en_hilos(2, cobrar_varias_veces)
        self.assertEqual(errores, [])
        self.assertEqual(sorted(numeros), list(range(1, 31)))

    def test_dos_empleados_abren_la_misma_caja_a_la_vez(self):
        caja = crear_caja()
        empleados = [crear_empleado(), crear_empleado()]
        cola = list(empleados)
        candado = threading.Lock()

        def abrir():
            with candado:
                empleado = cola.pop()
            abrir_turno(empleado, caja, Decimal("0"))

        errores = self._en_hilos(2, abrir)
        self.assertEqual(SesionCaja.objects.filter(caja=caja, estado="ABIERTA").count(), 1)
        self.assertEqual(len(errores), 1)
        self.assertIsInstance(errores[0], TurnoError)
