from django.db import transaction
from django.db.models import Sum
from django.core.exceptions import PermissionDenied

from .models import Pedido, DetallePedido, EstadoPreparacion, Historial


def verificar_rol(usuario, rol):
    if not usuario or not usuario.is_authenticated:
        raise PermissionDenied("Debes iniciar sesión.")

    if not usuario.groups.filter(name=rol).exists():
        raise PermissionDenied("No tienes permiso para realizar esta acción.")


def obtener_pedidos_confirmados(fecha, estado=""):
    pedidos = Pedido.objects.filter(fecha_servicio=fecha,estado="confirmado").select_related("usuario").prefetch_related("detalles__producto","historial_estados").order_by("fecha_hora_creacion", "id")

    if estado in ["pendiente", "en_preparacion", "preparado"]:
        pedidos = pedidos.filter(estado_preparacion=estado)

    return pedidos


def obtener_consolidado(fecha):
    return DetallePedido.objects.filter(pedido__fecha_servicio=fecha,pedido__estado="confirmado").values("producto_id","producto__nombre").annotate(total=Sum("cantidad")).order_by("producto__nombre")


@transaction.atomic
def cambiar_estado_pedido(pedido_id, nuevo_estado, usuario, justificacion=""):
    verificar_rol(usuario, "Cocina")

    pedido = Pedido.objects.get(id=pedido_id)

    if pedido.estado != "confirmado":
        raise ValueError("No se puede cambiar un pedido cancelado.")

    estado_actual = pedido.estado_preparacion
    motivo = justificacion.strip()

    avance = (estado_actual == "pendiente" and nuevo_estado == "en_preparacion") or (estado_actual == "en_preparacion" and nuevo_estado == "preparado")

    retroceso = (
        estado_actual == "preparado" and nuevo_estado == "en_preparacion"
    ) or (
        estado_actual == "en_preparacion" and nuevo_estado == "pendiente"
    )

    if not avance and not retroceso:
        raise ValueError("El cambio de estado no está permitido.")

    if retroceso and not motivo:
        raise ValueError("Debes escribir una justificación para retroceder el estado.")

    EstadoPreparacion.objects.create(
        pedido=pedido,
        estado_anterior=estado_actual,
        estado_nuevo=nuevo_estado,
        usuario=usuario,
        justificacion=motivo
    )

    pedido.estado_preparacion = nuevo_estado
    pedido.save(update_fields=["estado_preparacion"])

    Historial.objects.create(
        usuario=usuario,
        entidad=f"Pedido {pedido.id}",
        accion=f"Estado cambiado de {estado_actual} a {nuevo_estado}"
    )

    return pedido
