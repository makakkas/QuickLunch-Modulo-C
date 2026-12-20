"""Operaciones del módulo de cocina y reglas para los pedidos."""

from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import QuerySet, Sum

from .models import DetallePedido, EstadoPreparacion, Historial, Pedido


# Cada estado solo puede avanzar o retroceder a la etapa que sigue o precede.
AVANCES_PERMITIDOS = {"pendiente": "en_preparacion", "en_preparacion": "preparado"}

RETROCESOS_PERMITIDOS = {"en_preparacion": "pendiente", "preparado": "en_preparacion"}


ESTADOS_PREPARACION = ("pendiente", "en_preparacion", "preparado")


def verificar_rol(usuario: User | None, rol: str) -> None:
    """Comprueba que el usuario haya iniciado sesión y tenga el grupo indicado.

    Args:
        usuario: Cuenta que intenta realizar la operación.
        rol: Nombre del grupo que necesita tener la cuenta.

    Raises:
        PermissionDenied: Si no inició sesión o no pertenece al grupo.
    """
    if usuario is None or not usuario.is_authenticated:
        raise PermissionDenied("Debes iniciar sesión.")

    if not usuario.groups.filter(name=rol).exists():
        raise PermissionDenied("No tienes permiso para realizar esta acción.")


def obtener_pedidos_confirmados(fecha: date, estado: str = "") -> QuerySet[Pedido]:
    """Busca los pedidos confirmados de una fecha y, si se indica, de un estado.

    Args:
        fecha: Día de servicio que se quiere consultar.
        estado: Estado de preparación para filtrar. Puede quedar vacío.

    Returns:
        Pedidos ordenados por fecha de creación e identificador.
    """
    pedidos = (
        Pedido.objects.filter(fecha_servicio=fecha, estado="confirmado")
        .select_related("usuario")
        .prefetch_related("detalles__producto", "historial_estados")
        .order_by("fecha_hora_creacion", "id")
    )

    if estado in ESTADOS_PREPARACION:
        pedidos = pedidos.filter(estado_preparacion=estado)

    return pedidos


def obtener_consolidado(fecha: date) -> QuerySet:
    """Suma las porciones de cada producto para una fecha.

    Solo considera pedidos confirmados. Los pedidos cancelados quedan fuera
    del cálculo, aunque todavía tengan detalles guardados.

    Args:
        fecha: Día de servicio que se va a resumir.

    Returns:
        Filas con el identificador, nombre y cantidad total de cada producto.
    """
    return (
        DetallePedido.objects.filter(pedido__fecha_servicio=fecha, pedido__estado="confirmado")
        .values("producto_id", "producto__nombre")
        .annotate(total=Sum("cantidad"))
        .order_by("producto__nombre")
    )


def validar_transicion(estado_actual: str, nuevo_estado: str, justificacion: str = "") -> str:
    """Comprueba si un cambio de preparación está permitido.

    Es una función pura: no consulta ni modifica la base de datos, por lo que
    se puede probar de forma unitaria. Solo acepta un paso hacia adelante o un
    paso hacia atrás; el retroceso necesita un motivo con texto.

    Args:
        estado_actual: Etapa en la que está el pedido.
        nuevo_estado: Etapa a la que se quiere pasar.
        justificacion: Motivo escrito por el usuario. Puede venir vacío.

    Returns:
        La justificación sin espacios al inicio ni al final.

    Raises:
        ValueError: Si el cambio salta una etapa, repite el estado actual o
            retrocede sin justificación.
    """
    motivo = (justificacion or "").strip()
    es_avance = AVANCES_PERMITIDOS.get(estado_actual) == nuevo_estado
    es_retroceso = RETROCESOS_PERMITIDOS.get(estado_actual) == nuevo_estado

    if not es_avance and not es_retroceso:
        raise ValueError("El cambio de estado no está permitido.")

    if es_retroceso and not motivo:
        raise ValueError("Debes escribir una justificación para retroceder el estado.")

    return motivo


@transaction.atomic
def cambiar_estado_pedido(
    pedido_id: int, nuevo_estado: str, usuario: User, justificacion: str = ""
) -> Pedido:
    """Actualiza la preparación y registra el cambio en la misma transacción.

    Args:
        pedido_id: Identificador del pedido que se quiere actualizar.
        nuevo_estado: Estado al que se quiere pasar.
        usuario: Usuario del grupo Cocina que realiza el cambio.
        justificacion: Motivo obligatorio cuando se retrocede una etapa.

    Returns:
        El pedido después de guardar el nuevo estado.

    Raises:
        PermissionDenied: Si el usuario no pertenece al grupo Cocina.
        Pedido.DoesNotExist: Si el identificador no corresponde a un pedido.
        ValueError: Si el pedido está cancelado o el cambio no está permitido.
    """
    verificar_rol(usuario, "Cocina")

    # El bloqueo hace que una segunda solicitud espere a que termine la primera.
    pedido = Pedido.objects.select_for_update().get(pk=pedido_id)

    if pedido.estado != "confirmado":
        raise ValueError("No se puede cambiar un pedido cancelado.")

    estado_actual = pedido.estado_preparacion
    motivo = validar_transicion(estado_actual, nuevo_estado, justificacion)

    # Si falla el historial o la actualización, Django revierte todo el bloque.
    EstadoPreparacion.objects.create(
        pedido=pedido,
        estado_anterior=estado_actual,
        estado_nuevo=nuevo_estado,
        usuario=usuario,
        justificacion=motivo,
    )

    pedido.estado_preparacion = nuevo_estado
    pedido.save(update_fields=["estado_preparacion"])

    Historial.objects.create(
        usuario=usuario,
        entidad=f"Pedido {pedido.id}",
        accion=f"Estado cambiado de {estado_actual} a {nuevo_estado}",
    )

    return pedido
