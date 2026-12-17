"""Crea productos, usuarios y pedidos para probar el módulo de cocina."""

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Count
from django.utils import timezone

from Cocinaapp.models import DetallePedido, Pedido, Producto
from Cocinaapp.services import cambiar_estado_pedido


CLAVE_COCINA_DEMO = "DemoCocina2026!"
CLAVE_TRABAJADOR_DEMO = "DemoTrabajador2026!"

# Los nombres del catálogo se mantienen iguales a los que usan los pedidos demo.
PRODUCTOS_DEMO = [
    ("Pollo con arroz", Decimal("4500.00")),
    ("Carne con puré", Decimal("4800.00")),
    ("Ensalada César", Decimal("3500.00")),
    ("Tallarines boloñesa", Decimal("4200.00")),
    ("Lentejas", Decimal("3200.00")),
    ("Pollo al horno con papas", Decimal("4900.00")),
    ("Pollo al jugo con arroz", Decimal("4700.00")),
    ("Pechuga a la plancha", Decimal("5000.00")),
    ("Charquicán con huevo", Decimal("4200.00")),
    ("Pastel de choclo", Decimal("5200.00")),
    ("Porotos granados", Decimal("4300.00")),
    ("Carbonada de vacuno", Decimal("4500.00")),
    ("Cazuela de vacuno", Decimal("5000.00")),
    ("Cazuela de pollo", Decimal("4700.00")),
    ("Pescado al horno con arroz", Decimal("5200.00")),
    ("Merluza con puré", Decimal("5100.00")),
    ("Reineta con ensalada", Decimal("6200.00")),
    ("Carne mechada con arroz", Decimal("5400.00")),
    ("Bistec con papas", Decimal("5500.00")),
    ("Albóndigas con arroz", Decimal("4600.00")),
    ("Lasaña boloñesa", Decimal("4900.00")),
    ("Arroz chaufa de pollo", Decimal("4700.00")),
    ("Salteado de verduras con arroz", Decimal("3900.00")),
    ("Quiche de verduras con ensalada", Decimal("4200.00")),
    ("Tortilla de verduras con arroz", Decimal("3900.00")),
    ("Ensalada mixta", Decimal("3000.00")),
    ("Ensalada chilena", Decimal("2800.00")),
    ("Ensalada de atún", Decimal("3800.00")),
    ("Ensalada de pasta", Decimal("3400.00")),
    ("Papas mayo", Decimal("1800.00")),
    ("Puré de papas", Decimal("1500.00")),
    ("Arroz blanco", Decimal("1200.00")),
    ("Porción de papas fritas", Decimal("2000.00")),
    ("Sopa del día", Decimal("2200.00")),
    ("Pan amasado", Decimal("600.00")),
    ("Jugo natural de naranja", Decimal("1800.00")),
    ("Limonada", Decimal("1500.00")),
    ("Agua mineral", Decimal("1000.00")),
    ("Bebida en lata", Decimal("1500.00")),
    ("Yogur con fruta", Decimal("1200.00")),
    ("Ensalada de frutas", Decimal("1800.00")),
    ("Gelatina", Decimal("900.00")),
    ("Flan casero", Decimal("1500.00")),
    ("Arroz con leche", Decimal("1600.00")),
    ("Brownie", Decimal("1800.00")),
]


class Command(BaseCommand):
    """Carga el catálogo y algunos pedidos para probar el módulo de Cocina."""

    help = "Carga productos, usuarios y pedidos de demostración."

    def add_arguments(self, parser: Any) -> None:
        """Agrega la opción para volver a preparar los datos de prueba."""
        parser.add_argument(
            "--reiniciar",
            action="store_true",
            help=(
                "Borra los pedidos de las cuentas demo y los vuelve a crear. "
                "No modifica pedidos de otros usuarios."
            ),
        )

    def handle(self, *args: Any, **options: Any) -> None:
        """Prepara los datos y comprueba que no se repitan pedidos activos."""
        fecha_base = timezone.localdate()
        pedidos_demo = self.crear_lista_pedidos()
        reiniciar = options.get("reiniciar", False)

        # Revisar la lista antes de guardar nada evita cargar un ejemplo mal armado.
        self.validar_lista_pedidos(pedidos_demo, fecha_base)

        with transaction.atomic():
            grupo_cocina, _ = Group.objects.get_or_create(name="Cocina")
            grupo_trabajador, _ = Group.objects.get_or_create(name="Trabajador")

            usuarios_cocina = self.crear_usuarios(
                [
                    ("cocina_demo1", "Camila", "Soto"),
                    ("cocina_demo2", "Diego", "Rojas"),
                ],
                grupo_cocina,
                CLAVE_COCINA_DEMO,
            )
            usuarios_trabajador = self.crear_usuarios(
                [
                    ("trabajador_demo1", "Valentina", "Muñoz"),
                    ("trabajador_demo2", "Matías", "Contreras"),
                    ("trabajador_demo3", "Fernanda", "Silva"),
                ],
                grupo_trabajador,
                CLAVE_TRABAJADOR_DEMO,
            )

            productos = self.crear_productos()

            if reiniciar:
                pedidos_borrados = self.eliminar_pedidos_demo(usuarios_trabajador)
                self.stdout.write(
                    f"Pedidos de demostración anteriores eliminados: {pedidos_borrados}"
                )

            # También se revisan los datos que ya estaban en la base de datos.
            # Si hay duplicados de cuentas reales, la carga se cancela completa.
            self.validar_pedidos_guardados()

            ya_hay_pedidos_demo = Pedido.objects.filter(
                usuario__in=list(usuarios_trabajador.values())
            ).exists()

            if ya_hay_pedidos_demo:
                self.stdout.write(
                    self.style.WARNING(
                        "Ya existen pedidos de demostración. No se agregaron otros. "
                        "Usa --reiniciar solo si quieres reemplazar esos datos."
                    )
                )
                return

            self.guardar_pedidos(
                pedidos_demo,
                usuarios_trabajador,
                usuarios_cocina,
                productos,
                fecha_base,
            )

            # Si algo quedó mal, se revierte todo antes de terminar el comando.
            self.validar_pedidos_guardados()

        self.stdout.write(
            self.style.SUCCESS("Los datos de demostración se cargaron correctamente.")
        )
        self.stdout.write(f"Productos revisados: {len(PRODUCTOS_DEMO)}")
        self.stdout.write("Pedidos creados: 15, repartidos en cuatro fechas.")
        self.stdout.write(
            "Cocina: cocina_demo1 o cocina_demo2 "
            f"(clave: {CLAVE_COCINA_DEMO})"
        )
        self.stdout.write(
            "Trabajadores: trabajador_demo1, trabajador_demo2 o trabajador_demo3 "
            f"(clave: {CLAVE_TRABAJADOR_DEMO})"
        )

    def crear_lista_pedidos(self) -> list[dict[str, Any]]:
        """Devuelve los pedidos que se usarán en la demostración.

        El primer día reproduce el ejemplo que pidió el profesor: tres personas
        solicitan dos porciones cada una y hay un pedido cancelado de cinco.
        El consolidado debe contar seis porciones, no once.

        Returns:
            Lista con el trabajador, fecha relativa, estado, productos y cambios.
        """
        return [
            # Hoy: tres pedidos confirmados de dos porciones de pollo con arroz.
            {
                "trabajador": "trabajador_demo1",
                "dias": 0,
                "estado": "confirmado",
                "productos": [("Pollo con arroz", 2)],
                "cambios": [],
            },
            {
                "trabajador": "trabajador_demo2",
                "dias": 0,
                "estado": "confirmado",
                "productos": [("Pollo con arroz", 2)],
                "cambios": [],
            },
            {
                "trabajador": "trabajador_demo3",
                "dias": 0,
                "estado": "confirmado",
                "productos": [("Pollo con arroz", 2)],
                "cambios": [],
            },
            {
                "trabajador": "trabajador_demo1",
                "dias": 0,
                "estado": "cancelado",
                "productos": [("Pollo con arroz", 5)],
                "cambios": [],
            },

            # Mañana: pedidos variados para revisar el avance y el historial.
            {
                "trabajador": "trabajador_demo1",
                "dias": 1,
                "estado": "confirmado",
                "productos": [("Carne con puré", 2), ("Ensalada César", 1)],
                "cambios": [("en_preparacion", "cocina_demo1", "")],
            },
            {
                "trabajador": "trabajador_demo2",
                "dias": 1,
                "estado": "confirmado",
                "productos": [("Tallarines boloñesa", 2)],
                "cambios": [
                    ("en_preparacion", "cocina_demo1", ""),
                    ("preparado", "cocina_demo1", ""),
                    (
                        "en_preparacion",
                        "cocina_demo2",
                        "Se detectó falta de guarnición antes de emplatar.",
                    ),
                ],
            },
            {
                "trabajador": "trabajador_demo3",
                "dias": 1,
                "estado": "confirmado",
                "productos": [("Lentejas", 2)],
                "cambios": [("en_preparacion", "cocina_demo2", "")],
            },
            {
                "trabajador": "trabajador_demo2",
                "dias": 1,
                "estado": "cancelado",
                "productos": [("Tallarines boloñesa", 5)],
                "cambios": [],
            },

            # Pasado mañana: otros platos y pedidos en distintas etapas.
            {
                "trabajador": "trabajador_demo1",
                "dias": 2,
                "estado": "confirmado",
                "productos": [("Pollo al horno con papas", 2)],
                "cambios": [
                    ("en_preparacion", "cocina_demo1", ""),
                    ("preparado", "cocina_demo1", ""),
                ],
            },
            {
                "trabajador": "trabajador_demo2",
                "dias": 2,
                "estado": "confirmado",
                "productos": [("Pastel de choclo", 1)],
                "cambios": [("en_preparacion", "cocina_demo2", "")],
            },
            {
                "trabajador": "trabajador_demo3",
                "dias": 2,
                "estado": "confirmado",
                "productos": [("Merluza con puré", 2)],
                "cambios": [
                    ("en_preparacion", "cocina_demo2", ""),
                    ("preparado", "cocina_demo2", ""),
                ],
            },
            {
                "trabajador": "trabajador_demo3",
                "dias": 2,
                "estado": "cancelado",
                "productos": [("Porotos granados", 5)],
                "cambios": [],
            },

            # Dentro de tres días: pedidos pendientes para completar la muestra.
            {
                "trabajador": "trabajador_demo1",
                "dias": 3,
                "estado": "confirmado",
                "productos": [("Ensalada mixta", 1), ("Jugo natural de naranja", 1)],
                "cambios": [],
            },
            {
                "trabajador": "trabajador_demo2",
                "dias": 3,
                "estado": "confirmado",
                "productos": [("Bistec con papas", 2)],
                "cambios": [("en_preparacion", "cocina_demo1", "")],
            },
            {
                "trabajador": "trabajador_demo3",
                "dias": 3,
                "estado": "confirmado",
                "productos": [("Pescado al horno con arroz", 2)],
                "cambios": [],
            },
        ]

    def validar_lista_pedidos(
        self,
        pedidos: list[dict[str, Any]],
        fecha_base: date,
    ) -> None:
        """Comprueba que la lista no repita pedidos activos por persona y fecha.

        Los pedidos cancelados no cuentan para esta regla.

        Args:
            pedidos: Pedidos que se van a guardar.
            fecha_base: Fecha desde la que se calculan los días de servicio.

        Raises:
            CommandError: Si una persona tiene más de un pedido activo el mismo día.
        """
        cantidades: dict[tuple[str, date], int] = {}

        for pedido in pedidos:
            if pedido["estado"] == "cancelado":
                continue

            fecha_pedido = fecha_base + timedelta(days=pedido["dias"])
            clave = (pedido["trabajador"], fecha_pedido)
            cantidades[clave] = cantidades.get(clave, 0) + 1

        repetidos = [
            (trabajador, fecha, total)
            for (trabajador, fecha), total in cantidades.items()
            if total > 1
        ]

        if repetidos:
            detalle = ", ".join(
                f"{trabajador} el {fecha}: {total} pedidos activos"
                for trabajador, fecha, total in repetidos
            )
            raise CommandError(
                "La lista de demostración tiene pedidos activos repetidos: " + detalle
            )

    def validar_pedidos_guardados(self) -> None:
        """Busca pedidos activos repetidos en toda la base de datos.

        Raises:
            CommandError: Si una persona tiene más de un pedido activo en una fecha.
        """
        repetidos = (
            Pedido.objects
            .exclude(estado="cancelado")
            .values("usuario__username", "fecha_servicio")
            .annotate(total=Count("id"))
            .filter(total__gt=1)
        )

        if repetidos.exists():
            detalle = ", ".join(
                f"{pedido['usuario__username']} el {pedido['fecha_servicio']} "
                f"({pedido['total']} pedidos activos)"
                for pedido in repetidos
            )
            raise CommandError(
                "Hay pedidos activos repetidos en la base de datos: "
                + detalle
                + ". Corrige esos registros; si son datos demo, usa --reiniciar."
            )

    def crear_usuarios(
        self,
        datos: list[tuple[str, str, str]],
        grupo: Group,
        clave: str,
    ) -> dict[str, User]:
        """Crea las cuentas de prueba y les asigna el grupo correspondiente.

        Args:
            datos: Nombre de usuario, nombre y apellido de cada persona.
            grupo: Grupo de Django que se asignará a las cuentas.
            clave: Contraseña que se usará para entrar a las cuentas de prueba.

        Returns:
            Usuarios guardados, organizados por nombre de usuario.
        """
        usuarios = {}

        for username, nombre, apellido in datos:
            usuario, _ = User.objects.get_or_create(username=username)
            usuario.first_name = nombre
            usuario.last_name = apellido
            usuario.set_password(clave)
            usuario.save(update_fields=["first_name", "last_name", "password"])
            usuario.groups.add(grupo)
            usuarios[username] = usuario

        return usuarios

    def crear_productos(self) -> dict[str, Producto]:
        """Agrega los productos que falten y devuelve el catálogo por nombre.

        Si un producto ya existe, se respeta su precio y si está activo o no.

        Returns:
            Diccionario que permite encontrar cada producto por su nombre.
        """
        productos = {}

        for nombre, precio in PRODUCTOS_DEMO:
            producto, _ = Producto.objects.get_or_create(
                nombre=nombre,
                defaults={"precio": precio, "activo": True},
            )
            productos[nombre] = producto

        return productos

    def eliminar_pedidos_demo(
        self,
        usuarios_trabajador: dict[str, User],
    ) -> int:
        """Elimina pedidos de las cuentas demo para volver a cargar el ejemplo.

        Solo se usa con la opción --reiniciar. Primero elimina los detalles y los
        estados porque esos registros están protegidos mientras existe el pedido.
        También limpia el historial de esos pedidos de muestra.

        Args:
            usuarios_trabajador: Cuentas demo cuyos pedidos se van a reemplazar.

        Returns:
            Cantidad de pedidos de demostración que se eliminaron.
        """
        ids_pedidos = list(
            Pedido.objects
            .filter(usuario__in=list(usuarios_trabajador.values()))
            .values_list("id", flat=True)
        )

        if not ids_pedidos:
            return 0

        nombres_historial = [f"Pedido {pedido_id}" for pedido_id in ids_pedidos]

        # Este borrado se limita al historial generado por las cuentas de prueba.
        Historial.objects.filter(entidad__in=nombres_historial).delete()
        EstadoPreparacion.objects.filter(pedido_id__in=ids_pedidos).delete()
        DetallePedido.objects.filter(pedido_id__in=ids_pedidos).delete()
        Pedido.objects.filter(id__in=ids_pedidos).delete()

        return len(ids_pedidos)

    def guardar_pedidos(
        self,
        pedidos: list[dict[str, Any]],
        usuarios_trabajador: dict[str, User],
        usuarios_cocina: dict[str, User],
        productos: dict[str, Producto],
        fecha_base: date,
    ) -> None:
        """Guarda los pedidos, sus detalles y los cambios de preparación.

        Args:
            pedidos: Lista con la información de cada pedido de prueba.
            usuarios_trabajador: Cuentas que hicieron los pedidos.
            usuarios_cocina: Cuentas que realizan los cambios de estado.
            productos: Productos disponibles, organizados por nombre.
            fecha_base: Fecha desde la que se calculan los días de servicio.
        """
        for datos_pedido in pedidos:
            fecha_servicio = fecha_base + timedelta(days=datos_pedido["dias"])
            pedido = Pedido.objects.create(
                usuario=usuarios_trabajador[datos_pedido["trabajador"]],
                fecha_servicio=fecha_servicio,
                estado=datos_pedido["estado"],
                estado_preparacion="pendiente",
            )

            for nombre_producto, cantidad in datos_pedido["productos"]:
                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=productos[nombre_producto],
                    cantidad=cantidad,
                )

            # Los cambios pasan por el mismo servicio que se usa desde la pantalla.
            for nuevo_estado, username_cocina, motivo in datos_pedido["cambios"]:
                cambiar_estado_pedido(
                    pedido_id=pedido.id,
                    nuevo_estado=nuevo_estado,
                    usuario=usuarios_cocina[username_cocina],
                    justificacion=motivo,
                )
