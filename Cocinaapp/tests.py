"""Pruebas de las reglas principales del módulo de cocina."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, close_old_connections, connection, connections
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.test import SimpleTestCase, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import DetallePedido, EstadoPreparacion, Historial, Pedido, Producto
from .services import cambiar_estado_pedido, obtener_consolidado, validar_transicion


class ValidarTransicionUnitTests(SimpleTestCase):
    """Pruebas unitarias de la regla de transición, sin base de datos."""

    def test_avance_de_un_paso_se_acepta_sin_justificacion(self) -> None:
        """Los dos avances permitidos no necesitan motivo."""
        self.assertEqual(validar_transicion("pendiente", "en_preparacion"), "")
        self.assertEqual(validar_transicion("en_preparacion", "preparado"), "")

    def test_salto_repeticion_y_estado_desconocido_se_rechazan(self) -> None:
        """Valores límite e inválidos: salto, mismo estado y texto manipulado."""
        casos_invalidos = [
            ("pendiente", "preparado"),
            ("preparado", "pendiente"),
            ("pendiente", "pendiente"),
            ("pendiente", "cancelado"),
            ("pendiente", "' OR 1=1 --"),
        ]
        for estado_actual, nuevo_estado in casos_invalidos:
            with self.subTest(actual=estado_actual, nuevo=nuevo_estado):
                with self.assertRaises(ValueError):
                    validar_transicion(estado_actual, nuevo_estado, "motivo")

    def test_retroceso_exige_motivo_y_lo_normaliza(self) -> None:
        """Sin motivo o con solo espacios se rechaza; con texto se limpia."""
        for motivo in ("", "   "):
            with self.subTest(motivo=repr(motivo)):
                with self.assertRaises(ValueError):
                    validar_transicion("preparado", "en_preparacion", motivo)

        self.assertEqual(
            validar_transicion("preparado", "en_preparacion", "  Falta salsa  "), "Falta salsa"
        )


class CocinaModuloCTests(TestCase):
    """Prueba las consultas, permisos y cambios de estado del módulo."""

    def setUp(self) -> None:
        """Crea los usuarios y el producto que se ocupan en las pruebas."""
        self.grupo_cocina, _ = Group.objects.get_or_create(name="Cocina")
        self.grupo_trabajador, _ = Group.objects.get_or_create(name="Trabajador")

        self.clave_cocina = "CocinaTest123!"
        self.clave_trabajador = "TrabajadorTest123!"

        self.usuario_cocina = User.objects.create_user(
            username="cocinero_prueba", password=self.clave_cocina
        )
        self.usuario_cocina.groups.add(self.grupo_cocina)

        self.trabajador1 = User.objects.create_user(
            username="trab_prueba1", password=self.clave_trabajador
        )
        self.trabajador1.groups.add(self.grupo_trabajador)

        self.trabajador2 = User.objects.create_user(
            username="trab_prueba2", password=self.clave_trabajador
        )
        self.trabajador2.groups.add(self.grupo_trabajador)

        self.trabajador3 = User.objects.create_user(
            username="trab_prueba3", password=self.clave_trabajador
        )
        self.trabajador3.groups.add(self.grupo_trabajador)

        self.producto = Producto.objects.create(
            nombre="Pollo con arroz", precio=Decimal("4500.00"), activo=True
        )
        self.hoy = timezone.localdate()

    def test_consolidado_suma_confirmados_y_no_cuenta_cancelados(self) -> None:
        """Tres pedidos de dos porciones y uno cancelado de cinco suman seis."""
        for trabajador in (self.trabajador1, self.trabajador2, self.trabajador3):
            pedido = Pedido.objects.create(
                usuario=trabajador,
                fecha_servicio=self.hoy,
                estado="confirmado",
                estado_preparacion="pendiente",
            )
            DetallePedido.objects.create(pedido=pedido, producto=self.producto, cantidad=2)

        pedido_cancelado = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="cancelado",
            estado_preparacion="pendiente",
        )
        DetallePedido.objects.create(pedido=pedido_cancelado, producto=self.producto, cantidad=5)

        consolidado = list(obtener_consolidado(self.hoy))
        self.assertEqual(len(consolidado), 1)
        self.assertEqual(consolidado[0]["producto__nombre"], "Pollo con arroz")
        self.assertEqual(consolidado[0]["total"], 6)

        # La pantalla debe mostrar el mismo total que entrega el servicio.
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        respuesta = self.client.get(reverse("consolidado_cocina"), {"fecha": self.hoy.isoformat()})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["total_porciones"], 6)

    def test_cambio_de_estado_guarda_el_pedido_y_el_historial(self) -> None:
        """Un pedido puede avanzar de pendiente a preparado en dos pasos."""
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        cambiar_estado_pedido(
            pedido_id=pedido.id, nuevo_estado="en_preparacion", usuario=self.usuario_cocina
        )
        cambiar_estado_pedido(
            pedido_id=pedido.id, nuevo_estado="preparado", usuario=self.usuario_cocina
        )

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "preparado")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=pedido).count(), 2)
        self.assertEqual(Historial.objects.filter(entidad=f"Pedido {pedido.id}").count(), 2)

    def test_un_fallo_al_guardar_historial_revierte_el_cambio(self) -> None:
        """El estado y el historial de preparación se revierten si falla el registro."""
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        # Simulamos el error después de guardar el cambio de preparación.
        with patch(
            "Cocinaapp.services.Historial.objects.create",
            side_effect=RuntimeError("Fallo simulado al guardar el historial"),
        ):
            with self.assertRaises(RuntimeError):
                cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina)

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "pendiente")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=pedido).count(), 0)
        self.assertEqual(Historial.objects.filter(entidad=f"Pedido {pedido.id}").count(), 0)

    def test_no_se_repite_un_cambio_que_ya_se_realizo(self) -> None:
        """La segunda solicitud igual se rechaza porque el pedido ya avanzó."""
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina)

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina)

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "en_preparacion")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=pedido).count(), 1)

    def test_no_se_puede_saltar_una_etapa(self) -> None:
        """No se permite pasar directamente de pendiente a preparado."""
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(
                pedido_id=pedido.id, nuevo_estado="preparado", usuario=self.usuario_cocina
            )

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "pendiente")
        self.assertFalse(EstadoPreparacion.objects.filter(pedido=pedido).exists())
        self.assertFalse(Historial.objects.filter(entidad=f"Pedido {pedido.id}").exists())

    def test_acceso_segun_el_grupo_del_usuario(self) -> None:
        """Cocina puede entrar, Trabajador recibe 403 y un visitante va al login."""
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        respuesta_anonimo = self.client.get(reverse("lista_pedidos"))
        self.assertEqual(respuesta_anonimo.status_code, 302)
        self.assertIn(reverse("login"), respuesta_anonimo["Location"])

        self.client.login(username="trab_prueba1", password=self.clave_trabajador)
        self.assertEqual(self.client.get(reverse("lista_pedidos")).status_code, 403)
        self.assertEqual(self.client.get(reverse("consolidado_cocina")).status_code, 403)
        self.assertEqual(self.client.get(reverse("historial_operaciones")).status_code, 403)
        respuesta_actualizacion = self.client.post(
            reverse("actualizar_pedido", args=[pedido.id]), {"estado": "en_preparacion"}
        )
        self.assertEqual(respuesta_actualizacion.status_code, 403)

        self.client.logout()
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        self.assertEqual(self.client.get(reverse("lista_pedidos")).status_code, 200)
        self.assertEqual(self.client.get(reverse("consolidado_cocina")).status_code, 200)
        self.assertEqual(self.client.get(reverse("historial_operaciones")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("historial_pedido", args=[pedido.id])).status_code, 200
        )

    def test_credenciales_invalidas_no_inician_sesion(self) -> None:
        """Una clave incorrecta no abre sesión ni deja registro de acceso."""
        respuesta = self.client.post(
            reverse("login"), {"username": "cocinero_prueba", "password": "ClaveIncorrecta1!"}
        )

        # El formulario se vuelve a mostrar en lugar de redirigir.
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertFalse(Historial.objects.filter(entidad="Sesion").exists())
        self.assertEqual(self.client.get(reverse("lista_pedidos")).status_code, 302)

    def test_clave_con_hash_y_filtro_manipulado_se_ignora(self) -> None:
        """La clave no se guarda en texto plano y un filtro alterado no cambia la consulta."""
        self.assertNotEqual(self.usuario_cocina.password, self.clave_cocina)
        self.assertTrue(self.usuario_cocina.check_password(self.clave_cocina))

        Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )
        Pedido.objects.create(
            usuario=self.trabajador2,
            fecha_servicio=self.hoy,
            estado="cancelado",
            estado_preparacion="pendiente",
        )
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)

        respuesta = self.client.get(
            reverse("lista_pedidos"), {"fecha": self.hoy.isoformat(), "estado": "' OR 1=1 --"}
        )

        # El valor no permitido se descarta y se siguen viendo solo confirmados.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["estado"], "")
        self.assertEqual(len(respuesta.context["pedidos"]), 1)

    def test_cierre_de_sesion_vuelve_a_exigir_autenticacion(self) -> None:
        """Después del logout las páginas de Cocina redirigen al login."""
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        self.assertEqual(self.client.get(reverse("lista_pedidos")).status_code, 200)

        respuesta_logout = self.client.post(reverse("logout"))
        self.assertEqual(respuesta_logout.status_code, 302)

        respuesta = self.client.get(reverse("lista_pedidos"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta["Location"])

    def test_para_retroceder_se_necesita_una_justificacion(self) -> None:
        """El retroceso se guarda solo cuando el usuario explica el motivo."""
        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="preparado",
        )

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina, "")

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina, "   ")

        pedido.refresh_from_db()
        self.assertEqual(pedido.estado_preparacion, "preparado")
        self.assertFalse(EstadoPreparacion.objects.filter(pedido=pedido).exists())

        motivo = "Faltó agregar ensalada al pedido"
        cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina, motivo)

        pedido.refresh_from_db()
        registro = EstadoPreparacion.objects.get(pedido=pedido)
        self.assertEqual(pedido.estado_preparacion, "en_preparacion")
        self.assertEqual(registro.justificacion, motivo)

    def test_pedidos_cancelados_no_se_muestran_ni_se_pueden_modificar(self) -> None:
        """Los pedidos cancelados quedan fuera de cocina y del cambio de estado."""
        confirmado = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )
        cancelado = Pedido.objects.create(
            usuario=self.trabajador2,
            fecha_servicio=self.hoy,
            estado="cancelado",
            estado_preparacion="pendiente",
        )

        self.client.login(username="cocinero_prueba", password=self.clave_cocina)
        respuesta = self.client.get(reverse("lista_pedidos"), {"fecha": self.hoy.isoformat()})
        ids_mostrados = [pedido.id for pedido in respuesta.context["pedidos"]]

        self.assertIn(confirmado.id, ids_mostrados)
        self.assertNotIn(cancelado.id, ids_mostrados)
        self.assertTrue(Pedido.objects.filter(pk=cancelado.id, estado="cancelado").exists())

        with self.assertRaises(ValueError):
            cambiar_estado_pedido(cancelado.id, "en_preparacion", self.usuario_cocina)

    def test_fecha_sin_pedidos_y_filtro_por_estado(self) -> None:
        """La pantalla acepta fechas vacías y filtra por estado de preparación."""
        otra_fecha = date(2030, 5, 10)
        self.client.login(username="cocinero_prueba", password=self.clave_cocina)

        respuesta_vacia = self.client.get(
            reverse("consolidado_cocina"), {"fecha": otra_fecha.isoformat()}
        )
        self.assertEqual(respuesta_vacia.status_code, 200)
        self.assertContains(respuesta_vacia, "No hay pedidos confirmados para esta fecha.")

        pedido_pendiente = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )
        Pedido.objects.create(
            usuario=self.trabajador2,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="preparado",
        )

        respuesta_filtrada = self.client.get(
            reverse("lista_pedidos"), {"fecha": self.hoy.isoformat(), "estado": "pendiente"}
        )
        pedidos_mostrados = [pedido.id for pedido in respuesta_filtrada.context["pedidos"]]
        self.assertEqual(pedidos_mostrados, [pedido_pendiente.id])

    def test_historial_y_restricciones_de_los_registros(self) -> None:
        """El sistema registra el login y protege datos usados por los pedidos."""
        respuesta_login = self.client.post(
            reverse("login"), {"username": "cocinero_prueba", "password": self.clave_cocina}
        )
        self.assertEqual(respuesta_login.status_code, 302)

        evento_login = Historial.objects.filter(
            usuario=self.usuario_cocina, entidad="Sesion"
        ).first()
        self.assertIsNotNone(evento_login)
        self.assertNotIn(self.clave_cocina, evento_login.accion)

        pedido = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )
        DetallePedido.objects.create(pedido=pedido, producto=self.producto, cantidad=1)

        # No se puede borrar un producto que ya forma parte de un pedido.
        with self.assertRaises(ProtectedError):
            self.producto.delete()

        cambiar_estado_pedido(pedido.id, "en_preparacion", self.usuario_cocina)
        registro = EstadoPreparacion.objects.get(pedido=pedido)

        with self.assertRaises(ValidationError):
            registro.justificacion = "Texto cambiado"
            registro.save()

        with self.assertRaises(ValidationError):
            registro.delete()

        # La base de datos tampoco permite repetir el mismo producto en el pedido.
        with self.assertRaises(IntegrityError):
            DetallePedido.objects.create(pedido=pedido, producto=self.producto, cantidad=2)

    def test_carga_demo_agrega_catalogo_y_no_duplica_pedidos(self) -> None:
        """La carga agrega 45 productos y 15 pedidos, y se puede repetir."""
        call_command("cargar_datos_demo")

        self.assertEqual(Producto.objects.count(), 45)
        self.assertEqual(Pedido.objects.count(), 15)

        pedidos_repetidos = (
            Pedido.objects.exclude(estado="cancelado")
            .values("usuario", "fecha_servicio")
            .annotate(total=Count("id"))
            .filter(total__gt=1)
        )
        self.assertFalse(pedidos_repetidos.exists())

        # El primer día sigue el ejemplo del profesor: 6 confirmadas y 5 canceladas.
        consolidado = list(obtener_consolidado(timezone.localdate()))
        self.assertEqual(len(consolidado), 1)
        self.assertEqual(consolidado[0]["producto__nombre"], "Pollo con arroz")
        self.assertEqual(consolidado[0]["total"], 6)

        # La segunda ejecución no debe crear otra tanda de pedidos.
        call_command("cargar_datos_demo")
        self.assertEqual(Pedido.objects.count(), 15)
        self.assertEqual(Producto.objects.count(), 45)

    def test_carga_demo_puede_reiniciar_solo_los_pedidos_de_prueba(self) -> None:
        """La opción --reiniciar reemplaza los pedidos demo y deja los demás."""
        pedido_real = Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        call_command("cargar_datos_demo")
        self.assertEqual(Pedido.objects.count(), 16)

        call_command("cargar_datos_demo", reiniciar=True)

        self.assertEqual(Pedido.objects.count(), 16)
        self.assertTrue(Pedido.objects.filter(pk=pedido_real.pk).exists())
        pedidos_demo = Pedido.objects.filter(
            usuario__username__startswith="trabajador_demo"
        ).count()
        self.assertEqual(pedidos_demo, 15)

    def test_carga_demo_se_detiene_si_ya_hay_pedidos_activos_repetidos(self) -> None:
        """La carga no continúa cuando detecta dos pedidos activos de una persona."""
        Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )
        Pedido.objects.create(
            usuario=self.trabajador1,
            fecha_servicio=self.hoy,
            estado="confirmado",
            estado_preparacion="pendiente",
        )

        with self.assertRaises(CommandError):
            call_command("cargar_datos_demo")

        # La transacción también revierte los productos y usuarios que se
        # habían preparado antes de encontrar el problema.
        self.assertFalse(User.objects.filter(username="cocina_demo1").exists())
        self.assertEqual(Producto.objects.count(), 1)
        self.assertEqual(Pedido.objects.count(), 2)


class CocinaConcurrenciaTests(TransactionTestCase):
    """Comprueba que dos cambios simultáneos no avancen dos veces un pedido."""

    reset_sequences = True

    def setUp(self) -> None:
        """Prepara dos usuarios de Cocina y un mismo pedido pendiente."""
        grupo_cocina = Group.objects.create(name="Cocina")
        self.usuario_uno = User.objects.create_user(
            username="cocina_concurrente1", password="Prueba123!"
        )
        self.usuario_uno.groups.add(grupo_cocina)
        self.usuario_dos = User.objects.create_user(
            username="cocina_concurrente2", password="Prueba123!"
        )
        self.usuario_dos.groups.add(grupo_cocina)

        trabajador = User.objects.create_user(
            username="trabajador_concurrente", password="Prueba123!"
        )
        self.pedido = Pedido.objects.create(
            usuario=trabajador,
            fecha_servicio=timezone.localdate(),
            estado="confirmado",
            estado_preparacion="pendiente",
        )

    def test_dos_usuarios_no_aplican_el_mismo_cambio_a_la_vez(self) -> None:
        """Solo una solicitud puede pasar el pedido a en_preparacion."""
        # SQLite no aplica bloqueos SELECT FOR UPDATE. Esta prueba se ejecuta
        # cuando el proyecto está conectado a MySQL o MariaDB.
        if connection.vendor != "mysql" or not connection.features.has_select_for_update:
            self.skipTest("Esta prueba necesita MySQL o MariaDB con bloqueo de filas.")

        salida = Barrier(2)

        def intentar_cambio(usuario_id: int) -> str:
            """Intenta el mismo avance usando una conexión propia del hilo."""
            close_old_connections()
            try:
                usuario = User.objects.get(pk=usuario_id)
                salida.wait(timeout=10)

                try:
                    cambiar_estado_pedido(self.pedido.id, "en_preparacion", usuario)
                    return "actualizado"
                except ValueError:
                    # La otra solicitud alcanzó a cambiar el estado primero.
                    return "rechazado"
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as ejecutor:
            resultados = list(
                ejecutor.map(intentar_cambio, [self.usuario_uno.id, self.usuario_dos.id])
            )

        self.pedido.refresh_from_db()
        self.assertCountEqual(resultados, ["actualizado", "rechazado"])
        self.assertEqual(self.pedido.estado_preparacion, "en_preparacion")
        self.assertEqual(EstadoPreparacion.objects.filter(pedido=self.pedido).count(), 1)
        self.assertEqual(Historial.objects.filter(entidad=f"Pedido {self.pedido.id}").count(), 1)
