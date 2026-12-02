from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User, Group
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError

from .models import Producto, Pedido, DetallePedido, EstadoPreparacion, Historial
from .services import obtener_consolidado, cambiar_estado_pedido


class CocinaModuloCTests(TestCase):

    def setUp(self):
        # Grupos principales del módulo
        self.grupo_cocina, _ = Group.objects.get_or_create(name="Cocina")
        self.grupo_trabajador, _ = Group.objects.get_or_create(name="Trabajador")

        self.clave_cocina = "CocinaTest123!"
        self.clave_trabajador = "TrabajadorTest123!"

        # Usuario autorizado de Cocina
        self.usuario_cocina = User.objects.create_user(
            username="cocinero_prueba",
            password=self.clave_cocina
        )
        self.usuario_cocina.groups.add(self.grupo_cocina)

        # Usuarios de rol Trabajador
        self.trabajador1 = User.objects.create_user(
            username="trab_prueba1",
            password=self.clave_trabajador
        )
        self.trabajador1.groups.add(self.grupo_trabajador)

        self.trabajador2 = User.objects.create_user(
            username="trab_prueba2",
            password=self.clave_trabajador
        )
        self.trabajador2.groups.add(self.grupo_trabajador)

        self.trabajador3 = User.objects.create_user(
            username="trab_prueba3",
            password=self.clave_trabajador
        )
        self.trabajador3.groups.add(self.grupo_trabajador)

        self.producto_x = Producto.objects.create(
            nombre="Pollo con arroz",
            precio=Decimal("4500.00"),
            activo=True
        )

        self.hoy = timezone.localdate()

    # P1: 3 pedidos confirmados con 2 porciones y 1 cancelado con 5 -> debe sumar 6, no 11
    def test_p1_consolidado_sin_pedidos_cancelados(self):
        for trab in [self.trabajador1, self.trabajador2, self.trabajador3]:
            pedido = Pedido.objects.create(
                usuario=trab,
                fecha_servicio=self.hoy,
                estado="confirmado",
                estado_preparacion="pendiente"
            )
            DetallePedido.objects.create(
                pedido=pedido,
                producto=self.producto_x,
                cantidad=2
            )

        pedido_cancelado = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="cancelado",
            estado_preparacion="pendiente"
        )
        DetallePedido.objects.create(
            pedido=pedido_cancelado,
            producto=self.producto_x,
            cantidad=5
        )

        consolidado = list(obtener_consolidado(self.hoy))
        self.assertEqual(len(consolidado), 1)
        self.assertEqual(consolidado[0]["producto__nombre"], "Pollo con arroz")
        self.assertEqual(consolidado[0]["total"], 6)
        self.assertNotEqual(consolidado[0]["total"], 11)

        # También comprobamos que la vista muestre el mismo total
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        respuesta = self.client.get(reverse("consolidado_cocina"), {"fecha": self.hoy.isoformat()})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["total_porciones"], 6)

    # P2 (parte válida): pasar de pendiente a en_preparacion guarda el cambio y el historial
    def test_p2_transicion_valida_guarda_estado_e_historial(self):
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente"
        )

        cambiar_estado_pedido(
            pedido_id=pedido.id,
            nuevo_estado="en_preparacion",
            usuario=self.usuario_cocina
        )

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "en_preparacion")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=pedido).count(), 1)
        self.assertEqual(Historial.objects.filter(entidad=f"Pedido {pedido.id}").count(), 1)

    # P2 (parte inválida): saltar de pendiente a preparado se rechaza y no ensucia la BD
    def test_p2_transicion_invalida_rechaza_salto_de_etapa(self):
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente"
        )

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(
                pedido_id=pedido.id,
                nuevo_estado="preparado",
                usuario=self.usuario_cocina
            )

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "pendiente")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=pedido).count(), 0)
        self.assertEqual(Historial.objects.filter(entidad=f"Pedido {pedido.id}").count(), 0)

    # P3: Cocina entra con 200, Trabajador recibe 403 y visitante sin login redirige a /login/
    def test_p3_control_de_acceso_por_roles(self):
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente"
        )

        # 1. Sin iniciar sesión redirige al login (302)
        resp_anonimo = self.client.get(reverse("lista_pedidos"))
        self.assertEqual(resp_anonimo.status_code, 302)
        self.assertIn(reverse("login"), resp_anonimo["Location"])

        # 2. Usuario Trabajador recibe HTTP 403 en las páginas y al intentar actualizar
        self.client.login(username="trab_prueba1", password=self.clave_trabajador)
        self.assertEqual(self.client.get(reverse("lista_pedidos")).status_code, 403)
        self.assertEqual(self.client.get(reverse("consolidado_cocina")).status_code, 403)
        self.assertEqual(self.client.get(reverse("historial_operaciones")).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse("actualizar_pedido", args=[pedido.id]),
                {"estado": "en_preparacion"}
            ).status_code,
            403
        )
        self.client.logout()

        # 3. Usuario Cocina entra normalmente (200)
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        self.assertEqual(self.client.get(reverse("lista_pedidos")).status_code, 200)
        self.assertEqual(self.client.get(reverse("consolidado_cocina")).status_code, 200)
        self.assertEqual(self.client.get(reverse("historial_operaciones")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("historial_pedido", args=[pedido.id])).status_code,
            200
        )

    def test_retroceso_exige_justificacion_y_la_guarda_en_historial(self):
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="preparado"
        )

        # Sin justificación o con puros espacios debe fallar
        with self.assertRaises(ValueError):
            cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina, "")

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina, "    ")

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "preparado")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=pedido).count(), 0)

        # Con justificación válida sí permite volver atrás un paso
        cambiar_estado_pedido(
            pedido.id,
            "en_preparacion",
            self.usuario_cocina,
            "Faltó agregar ensalada al pedido"
        )
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "en_preparacion")

        registro = EstadoPreparacion.objects.get(pedido=pedido)
        self.assertEqual(registro.justificacion, "Faltó agregar ensalada al pedido")

    def test_pedidos_cancelados_excluidos_y_bloqueados(self):
        confirmado = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente"
        )
        cancelado = Pedido.objects.create(
            usuario=self.trabajador2,
            fecha_servicio=self.hoy,
            estado="cancelado",
            estado_preparacion="pendiente"
        )

        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        respuesta = self.client.get(reverse("lista_pedidos"), {"fecha": self.hoy.isoformat()})
        ids_en_lista = [p.id for p in respuesta.context["pedidos"]]

        self.assertIn(confirmado.id, ids_en_lista)
        self.assertNotIn(cancelado.id, ids_en_lista)
        self.assertTrue(Pedido.objects.filter(id=cancelado.id, estado="cancelado").exists())

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(cancelado.id, "en_preparacion", self.usuario_cocina)

    def test_consolidado_fecha_sin_pedidos_y_filtros_de_estado(self):
        otra_fecha = date(2030, 5, 10)
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)

        resp_vacia = self.client.get(
            reverse("consolidado_cocina"),
            {"fecha": otra_fecha.isoformat()}
        )
        self.assertEqual(resp_vacia.status_code, 200)
        self.assertContains(resp_vacia, "No hay pedidos confirmados para esta fecha.")

        p1 = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente"
        )
        Pedido.objects.create(
            usuario=self.trabajador2,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="preparado"
        )

        resp_filtro = self.client.get(
            reverse("lista_pedidos"),
            {"fecha": self.hoy.isoformat(), "estado": "pendiente"}
        )
        self.assertEqual([p.id for p in resp_filtro.context["pedidos"]], [p1.id])

    def test_integridad_historial_login_y_restricciones_bd(self):
        # Login registra evento en Historial sin guardar la contraseña
        resp_login = self.client.post(
            reverse("login"),
            {"username": "cocinero_prueba", "password": self.clave_cocina}
        )
        self.assertEqual(resp_login.status_code, 302)
        evento = Historial.objects.filter(usuario=self.usuario_cocina, entidad="Sesion").first()
        self.assertIsNotNone(evento)
        self.assertNotIn(self.clave_cocina, evento.accion)

        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente"
        )
        DetallePedido.objects.create(pedido=pedido, producto=self.producto_x, cantidad=1)

        # PROTECT impide borrar un producto que ya está en un pedido
        with self.assertRaises(ProtectedError):
            self.producto_x.delete()

        # El historial de estados no permite editarse ni borrarse una vez creado
        cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina)
        historial_estado = EstadoPreparacion.objects.get(pedido=pedido)

        with self.assertRaises(ValidationError):
            historial_estado.justificacion = "Texto cambiado"
            historial_estado.save()

        with self.assertRaises(ValidationError):
            historial_estado.delete()

        # No deja repetir el mismo producto dentro del mismo pedido
        with self.assertRaises(IntegrityError):
            DetallePedido.objects.create(pedido=pedido, producto=self.producto_x, cantidad=2)

    def test_comando_datos_demo_no_duplica_al_repetirse(self):
        call_command("cargar_datos_demo")
        total_primera_vez = Pedido.objects.count()
        self.assertEqual(total_primera_vez, 15)

        call_command("cargar_datos_demo")
        total_segunda_vez = Pedido.objects.count()
        self.assertEqual(total_segunda_vez, 15)
