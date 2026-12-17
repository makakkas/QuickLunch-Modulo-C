from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User, Group
from django.db import transaction
from django.db.models import Count
from django.utils import timezone

from Cocinaapp.models import Producto, Pedido, DetallePedido
from Cocinaapp.services import cambiar_estado_pedido


# Comando para poblar la base de datos con usuarios, productos y pedidos ficticios de prueba
class Command(BaseCommand):
    help = "Carga datos ficticios para demostrar el funcionamiento del Módulo C de Cocina"

    def handle(self, *args, **kwargs):
        # 4 fechas de servicio: así cada trabajador tiene como máximo 1 pedido activo por fecha (RN01)
        fecha_hoy = timezone.localdate()
        fecha_manana = fecha_hoy + timedelta(days=1)
        fecha_pasado = fecha_hoy + timedelta(days=2)
        fecha_en_3_dias = fecha_hoy + timedelta(days=3)
        fechas_demo = [fecha_hoy, fecha_manana, fecha_pasado, fecha_en_3_dias]

        clave_cocina = "DemoCocina2026!"
        clave_trabajador = "DemoTrabajador2026!"

        with transaction.atomic():
            # Creamos los dos grupos de roles si todavía no existen
            grupo_cocina, _ = Group.objects.get_or_create(name="Cocina")
            grupo_trabajador, _ = Group.objects.get_or_create(name="Trabajador")

            # 2 usuarios para el personal de Cocina
            datos_cocina = [
                ("cocina_demo1", "Camila", "Soto"),
                ("cocina_demo2", "Diego", "Rojas"),
            ]
            usuarios_cocina = {}
            for username, nombre, apellido in datos_cocina:
                usuario, creado = User.objects.get_or_create(
                    username=username,
                    defaults={"first_name": nombre, "last_name": apellido}
                )
                if creado or not usuario.has_usable_password():
                    usuario.set_password(clave_cocina)
                    usuario.save()
                usuario.groups.add(grupo_cocina)
                usuarios_cocina[username] = usuario

            # 3 usuarios con rol Trabajador
            datos_trabajadores = [
                ("trabajador_demo1", "Valentina", "Muñoz"),
                ("trabajador_demo2", "Matías", "Contreras"),
                ("trabajador_demo3", "Fernanda", "Silva"),
            ]
            usuarios_trabajador = {}
            for username, nombre, apellido in datos_trabajadores:
                usuario, creado = User.objects.get_or_create(
                    username=username,
                    defaults={"first_name": nombre, "last_name": apellido}
                )
                if creado or not usuario.has_usable_password():
                    usuario.set_password(clave_trabajador)
                    usuario.save()
                usuario.groups.add(grupo_trabajador)
                usuarios_trabajador[username] = usuario

            # 5 productos base del menú
            lista_productos = [
                ("Pollo con arroz", Decimal("4500.00")),
                ("Carne con puré", Decimal("4800.00")),
                ("Ensalada César", Decimal("3500.00")),
                ("Tallarines boloñesa", Decimal("4200.00")),
                ("Lentejas", Decimal("3200.00")),
            ]
            productos = {}
            for nombre_prod, precio_prod in lista_productos:
                prod, _ = Producto.objects.get_or_create(
                    nombre=nombre_prod,
                    defaults={"precio": precio_prod, "activo": True}
                )
                productos[nombre_prod] = prod

            # Si ya existen pedidos de los trabajadores demo en estas fechas, no se vuelve a cargar nada
            # (así repetir el comando no duplica registros)
            ya_cargados = Pedido.objects.filter(
                usuario__in=usuarios_trabajador.values(),
                fecha_servicio__in=fechas_demo
            ).count()

            if ya_cargados > 0:
                self.stdout.write(
                    f"Los datos demo para {fecha_hoy} y las 3 fechas siguientes ya estaban cargados "
                    f"({ya_cargados} pedidos). No se creó nada nuevo."
                )
                return

            # 15 pedidos repartidos en 4 fechas (incluyendo 4 cancelados y un retroceso con motivo).
            # Regla RN01: cada trabajador tiene como máximo UN pedido activo (no cancelado) por fecha.
            pedidos_demo = [
                # ---- Fecha: hoy ----
                ("trabajador_demo1", fecha_hoy, "confirmado", [("Pollo con arroz", 2), ("Ensalada César", 1)], []),
                ("trabajador_demo2", fecha_hoy, "confirmado", [("Carne con puré", 1), ("Lentejas", 1)], []),
                ("trabajador_demo3", fecha_hoy, "confirmado", [("Tallarines boloñesa", 2)], []),
                ("trabajador_demo3", fecha_hoy, "cancelado", [("Pollo con arroz", 4), ("Ensalada César", 3)], []),
                ("trabajador_demo1", fecha_hoy, "cancelado", [("Carne con puré", 3)], []),

                # ---- Fecha: mañana ----
                ("trabajador_demo1", fecha_manana, "confirmado", [("Carne con puré", 2), ("Ensalada César", 1)], [
                    ("en_preparacion", "cocina_demo1", "")
                ]),
                ("trabajador_demo2", fecha_manana, "confirmado", [("Pollo con arroz", 1), ("Tallarines boloñesa", 1)], [
                    ("en_preparacion", "cocina_demo1", ""),
                    ("preparado", "cocina_demo1", ""),
                    ("en_preparacion", "cocina_demo2", "Se detectó falta de guarnición caliente antes de emplatar."),
                ]),
                ("trabajador_demo3", fecha_manana, "confirmado", [("Lentejas", 2), ("Ensalada César", 1)], [
                    ("en_preparacion", "cocina_demo2", "")
                ]),
                ("trabajador_demo2", fecha_manana, "cancelado", [("Tallarines boloñesa", 5)], []),
                ("trabajador_demo3", fecha_manana, "cancelado", [("Lentejas", 4)], []),

                # ---- Fecha: pasado mañana ----
                ("trabajador_demo1", fecha_pasado, "confirmado", [("Pollo con arroz", 1), ("Lentejas", 1)], [
                    ("en_preparacion", "cocina_demo1", ""),
                    ("preparado", "cocina_demo1", ""),
                ]),
                ("trabajador_demo2", fecha_pasado, "confirmado", [("Carne con puré", 1), ("Tallarines boloñesa", 2)], [
                    ("en_preparacion", "cocina_demo2", ""),
                    ("preparado", "cocina_demo2", ""),
                ]),
                ("trabajador_demo3", fecha_pasado, "confirmado", [("Tallarines boloñesa", 3)], [
                    ("en_preparacion", "cocina_demo2", ""),
                    ("preparado", "cocina_demo2", ""),
                ]),

                # ---- Fecha: en 3 días ----
                ("trabajador_demo1", fecha_en_3_dias, "confirmado", [("Lentejas", 2), ("Ensalada César", 1)], []),
                ("trabajador_demo2", fecha_en_3_dias, "confirmado", [("Pollo con arroz", 2), ("Carne con puré", 1)], [
                    ("en_preparacion", "cocina_demo1", "")
                ]),
            ]

            for user_key, fecha_serv, estado_ped, items, cambios in pedidos_demo:
                pedido = Pedido.objects.create(
                    usuario=usuarios_trabajador[user_key],
                    fecha_servicio=fecha_serv,
                    estado=estado_ped,
                    estado_preparacion="pendiente"
                )
                for nombre_plato, cant in items:
                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=productos[nombre_plato],
                        cantidad=cant
                    )
                for nuevo_est, user_cocina, motivo in cambios:
                    cambiar_estado_pedido(
                        pedido_id=pedido.id,
                        nuevo_estado=nuevo_est,
                        usuario=usuarios_cocina[user_cocina],
                        justificacion=motivo
                    )

            # Validación de unicidad (RN01 / AT02): se agrupa por trabajador y fecha y se cuentan los
            # pedidos activos (no cancelados). Si algún grupo tiene más de 1, se lanza un error y,
            # como todo está dentro de transaction.atomic(), NO se guarda nada de la carga.
            repetidos = (
                Pedido.objects
                .filter(usuario__in=usuarios_trabajador.values(), fecha_servicio__in=fechas_demo)
                .exclude(estado="cancelado")
                .values("usuario__username", "fecha_servicio")
                .annotate(total=Count("id"))
                .filter(total__gt=1)
            )
            if repetidos.exists():
                detalle = ", ".join(
                    f"{r['usuario__username']} el {r['fecha_servicio']} ({r['total']} pedidos activos)"
                    for r in repetidos
                )
                raise CommandError(
                    "Carga cancelada: hay más de un pedido activo por trabajador y fecha -> " + detalle
                )

        self.stdout.write("Datos demo creados correctamente (15 pedidos en 4 fechas, 1 pedido activo por trabajador y fecha).")
        self.stdout.write(f"Usuarios Cocina: cocina_demo1 / cocina_demo2 | Clave: {clave_cocina}")
        self.stdout.write(f"Usuarios Trabajador: trabajador_demo1..3 | Clave: {clave_trabajador}")
