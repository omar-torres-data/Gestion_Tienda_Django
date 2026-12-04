from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from apps.caja.exceptions import TurnoError
from apps.caja.models import SesionCaja
from apps.caja.services import abrir_turno, turno_abierto_de
from apps.core.pruebas import crear_caja, crear_empleado
from apps.usuarios.exceptions import EmpleadoError
from apps.usuarios.services import retirar_empleado


class AbrirTurnoTests(TestCase):
    def setUp(self):
        self.empleado = crear_empleado()
        self.caja = crear_caja()

    def test_abre_turno(self):
        turno = abrir_turno(self.empleado, self.caja, Decimal("100000"))
        self.assertEqual(turno.estado, "ABIERTA")
        self.assertEqual(turno_abierto_de(self.empleado), turno)

    def test_empleado_con_turno_no_abre_otro(self):
        abrir_turno(self.empleado, self.caja, Decimal("0"))
        with self.assertRaises(TurnoError):
            abrir_turno(self.empleado, crear_caja(), Decimal("0"))

    def test_caja_ocupada_no_se_abre_dos_veces(self):
        abrir_turno(self.empleado, self.caja, Decimal("0"))
        with self.assertRaises(TurnoError):
            abrir_turno(crear_empleado(), self.caja, Decimal("0"))

    def test_caja_inactiva(self):
        self.caja.activa = False
        self.caja.save()
        with self.assertRaises(TurnoError):
            abrir_turno(self.empleado, self.caja, Decimal("0"))

    def test_la_base_rechaza_dos_turnos_abiertos_en_la_misma_caja(self):
        SesionCaja.objects.create(caja=self.caja, empleado=self.empleado, monto_inicial=0)
        with self.assertRaises(IntegrityError), transaction.atomic():
            SesionCaja.objects.create(caja=self.caja, empleado=crear_empleado(), monto_inicial=0)

    def test_no_se_retira_empleado_con_turno_abierto(self):
        abrir_turno(self.empleado, self.caja, Decimal("0"))
        with self.assertRaises(EmpleadoError):
            retirar_empleado(self.empleado.pk)
        self.empleado.refresh_from_db()
        self.assertEqual(self.empleado.estado, "ACTIVO")


class AperturaYPuntoDeVentaTests(TestCase):
    def setUp(self):
        self.empleado = crear_empleado()
        self.caja = crear_caja()
        self.client.force_login(self.empleado.usuario)

    def test_pos_sin_turno_manda_a_abrir_caja(self):
        respuesta = self.client.get(reverse("ventas:pos"))
        self.assertRedirects(respuesta, reverse("caja:apertura"))

    def test_abrir_turno_desde_la_pantalla_lleva_al_pos(self):
        respuesta = self.client.post(reverse("caja:apertura"),
                                     {"caja": self.caja.pk, "monto_inicial": "50000"})
        self.assertRedirects(respuesta, reverse("ventas:pos"))
        self.assertIsNotNone(turno_abierto_de(self.empleado))
        self.assertEqual(self.client.get(reverse("ventas:pos")).status_code, 200)

    def test_con_turno_la_apertura_lleva_al_pos(self):
        abrir_turno(self.empleado, self.caja, Decimal("0"))
        respuesta = self.client.get(reverse("caja:apertura"))
        self.assertRedirects(respuesta, reverse("ventas:pos"))

    def test_caja_ocupada_no_aparece_en_la_apertura(self):
        abrir_turno(crear_empleado(), self.caja, Decimal("0"))
        respuesta = self.client.get(reverse("caja:apertura"))
        self.assertNotContains(respuesta, self.caja.nombre)
