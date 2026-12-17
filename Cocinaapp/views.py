"""Vistas que muestran los pedidos, el consolidado y los historiales."""

from datetime import date

from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import DatabaseError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from .decorators import rol_requerido
from .models import EstadoPreparacion, Historial, Pedido
from .services import (
    cambiar_estado_pedido,
    obtener_consolidado,
    obtener_pedidos_confirmados,
)


ESTADOS_VALIDOS = ("pendiente", "en_preparacion", "preparado")


def obtener_fecha(request: HttpRequest, mensaje: str) -> date:
    """Lee la fecha del filtro o usa la fecha de hoy si no es válida.

    Args:
        request: Solicitud que contiene el filtro de fecha.
        mensaje: Texto que se muestra cuando la fecha viene mal escrita.

    Returns:
        La fecha enviada o la fecha local actual.
    """
    fecha_texto = request.GET.get("fecha", "").strip()

    if not fecha_texto:
        return timezone.localdate()

    try:
        return date.fromisoformat(fecha_texto)
    except ValueError:
        messages.warning(request, mensaje)
        return timezone.localdate()


@rol_requerido("Cocina")
def lista_pedidos(request: HttpRequest) -> HttpResponse:
    """Muestra los pedidos confirmados y sus cantidades por estado.

    Args:
        request: Solicitud del navegador con los filtros de fecha y estado.

    Returns:
        Página con la lista de pedidos y sus totales.
    """
    fecha = obtener_fecha(
        request,
        "La fecha no es válida. Se mostrarán los pedidos de hoy.",
    )
    estado = request.GET.get("estado", "").strip()

    if estado not in ESTADOS_VALIDOS:
        estado = ""

    pedidos = obtener_pedidos_confirmados(fecha, estado)
    pedidos_del_dia = Pedido.objects.filter(
        fecha_servicio=fecha,
        estado="confirmado",
    )

    datos = {
        "pedidos": pedidos,
        "fecha": fecha,
        "estado": estado,
        "total_confirmados": pedidos_del_dia.count(),
        "total_pendientes": pedidos_del_dia.filter(
            estado_preparacion="pendiente"
        ).count(),
        "total_en_preparacion": pedidos_del_dia.filter(
            estado_preparacion="en_preparacion"
        ).count(),
        "total_preparados": pedidos_del_dia.filter(
            estado_preparacion="preparado"
        ).count(),
    }

    return render(request, "Cocinaapp/pedidos.html", datos)


@rol_requerido("Cocina")
def consolidado_cocina(request: HttpRequest) -> HttpResponse:
    """Presenta el total de porciones que necesita preparar la cocina.

    Args:
        request: Solicitud del navegador con la fecha que se quiere consultar.

    Returns:
        Página con el consolidado de productos y porciones.
    """
    fecha = obtener_fecha(
        request,
        "La fecha no es válida. Se mostrará el consolidado de hoy.",
    )
    productos = obtener_consolidado(fecha)
    total_porciones = sum(producto["total"] for producto in productos)

    datos = {
        "productos": productos,
        "fecha": fecha,
        "total_porciones": total_porciones,
    }
    return render(request, "Cocinaapp/consolidado.html", datos)


@rol_requerido("Cocina")
def actualizar_pedido(request: HttpRequest, pedido_id: int) -> HttpResponse:
    """Recibe el cambio de estado enviado desde la pantalla de pedidos.

    Args:
        request: Solicitud POST con el nuevo estado y su justificación.
        pedido_id: Identificador del pedido que se quiere actualizar.

    Returns:
        Redirección a la lista de pedidos.
    """
    if request.method != "POST":
        return redirect("lista_pedidos")

    estado = request.POST.get("estado", "").strip()
    justificacion = request.POST.get("justificacion", "")
    fecha = request.POST.get("fecha_retorno", "").strip()

    try:
        cambiar_estado_pedido(pedido_id, estado, request.user, justificacion)
        messages.success(request, "El estado del pedido se actualizó correctamente.")
    except (ValueError, PermissionDenied) as error:
        messages.error(request, str(error))
    except Pedido.DoesNotExist:
        messages.error(request, "El pedido no existe.")
    except DatabaseError:
        messages.error(request, "No se pudo guardar el cambio en la base de datos.")

    if fecha:
        try:
            fecha_valida = date.fromisoformat(fecha)
            url_pedidos = reverse("lista_pedidos")
            return redirect(f"{url_pedidos}?fecha={fecha_valida.isoformat()}")
        except ValueError:
            messages.warning(request, "La fecha de retorno no es válida.")

    return redirect("lista_pedidos")


@rol_requerido("Cocina")
def historial_pedido(request: HttpRequest, pedido_id: int) -> HttpResponse:
    """Muestra los datos de un pedido y todos sus cambios de preparación.

    Args:
        request: Solicitud del navegador.
        pedido_id: Identificador del pedido que se quiere revisar.

    Returns:
        Página con el pedido y su historial, o redirección si no existe.
    """
    try:
        pedido = (
            Pedido.objects
            .select_related("usuario")
            .prefetch_related("detalles__producto")
            .get(pk=pedido_id)
        )
    except Pedido.DoesNotExist:
        messages.error(request, "El pedido no existe.")
        return redirect("lista_pedidos")

    cambios = (
        EstadoPreparacion.objects
        .filter(pedido=pedido)
        .select_related("usuario")
        .order_by("-fecha_hora", "-id")
    )

    datos = {"pedido": pedido, "cambios": cambios}
    return render(request, "Cocinaapp/historial_pedido.html", datos)


@rol_requerido("Cocina")
def historial_operaciones(request: HttpRequest) -> HttpResponse:
    """Muestra los últimos movimientos y permite filtrar por fecha.

    Args:
        request: Solicitud del navegador con una fecha opcional.

    Returns:
        Página con los cambios de preparación y el historial general.
    """
    fecha_texto = request.GET.get("fecha", "").strip()
    fecha = None

    if fecha_texto:
        try:
            fecha = date.fromisoformat(fecha_texto)
        except ValueError:
            messages.warning(request, "La fecha no es válida.")

    cambios = (
        EstadoPreparacion.objects
        .select_related("pedido", "pedido__usuario", "usuario")
        .order_by("-fecha_hora", "-id")
    )

    if fecha is not None:
        cambios = cambios.filter(pedido__fecha_servicio=fecha)

    registros = (
        Historial.objects
        .select_related("usuario")
        .order_by("-fecha_hora", "-id")[:50]
    )

    datos = {
        "cambios": cambios[:50],
        "registros_generales": registros,
        "fecha": fecha,
    }
    return render(request, "Cocinaapp/historial.html", datos)


class LoginRegistrado(LoginView):
    """Usa el formulario habitual de Django y guarda el inicio de sesión."""

    template_name = "Cocinaapp/login.html"

    def form_valid(self, form: AuthenticationForm) -> HttpResponse:
        """Deja constancia del acceso después de validar las credenciales.

        Args:
            form: Formulario de inicio de sesión validado por Django.

        Returns:
            Respuesta de redirección generada por LoginView.
        """
        respuesta = super().form_valid(form)

        Historial.objects.create(
            usuario=self.request.user,
            entidad="Sesion",
            accion="Inicio de sesión",
        )

        return respuesta
