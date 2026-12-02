from datetime import date

from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import DatabaseError

from .decorators import rol_requerido
from .models import Pedido, EstadoPreparacion, Historial
from .services import (
    obtener_pedidos_confirmados,
    obtener_consolidado,
    cambiar_estado_pedido,
)


def obtener_fecha(request, mensaje):
    fecha_texto = request.GET.get("fecha", "").strip()

    if not fecha_texto:
        return timezone.localdate()

    try:
        return date.fromisoformat(fecha_texto)
    except ValueError:
        messages.warning(request, mensaje)
        return timezone.localdate()


@rol_requerido("Cocina")
def lista_pedidos(request):
    fecha = obtener_fecha(request, "La fecha no es válida. Se mostrarán los pedidos de hoy.")
    estado = request.GET.get("estado", "").strip()

    estados_validos = ["pendiente", "en_preparacion", "preparado"]
    if estado not in estados_validos:
        estado = ""

    pedidos = obtener_pedidos_confirmados(fecha, estado)
    pedidos_del_dia = Pedido.objects.filter(fecha_servicio=fecha, estado="confirmado")

    datos = {
        "pedidos": pedidos,
        "fecha": fecha,
        "estado": estado,
        "total_confirmados": pedidos_del_dia.count(),
        "total_pendientes": pedidos_del_dia.filter(estado_preparacion="pendiente").count(),
        "total_en_preparacion": pedidos_del_dia.filter(estado_preparacion="en_preparacion").count(),
        "total_preparados": pedidos_del_dia.filter(estado_preparacion="preparado").count(),
    }

    return render(request, "Cocinaapp/pedidos.html", datos)


@rol_requerido("Cocina")
def consolidado_cocina(request):
    fecha = obtener_fecha(request, "La fecha no es válida. Se mostrará el consolidado de hoy.")
    productos = obtener_consolidado(fecha)
    total_porciones = sum(producto["total"] for producto in productos)

    return render(request, "Cocinaapp/consolidado.html", {
        "productos": productos,
        "fecha": fecha,
        "total_porciones": total_porciones,
    })


@rol_requerido("Cocina")
def actualizar_pedido(request, pedido_id):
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
            date.fromisoformat(fecha)
            return redirect(f"/cocina/?fecha={fecha}")
        except ValueError:
            pass

    return redirect("lista_pedidos")


@rol_requerido("Cocina")
def historial_pedido(request, pedido_id):
    try:
        pedido = Pedido.objects.select_related("usuario").prefetch_related(
            "detalles__producto"
        ).get(id=pedido_id)
    except Pedido.DoesNotExist:
        messages.error(request, "El pedido no existe.")
        return redirect("lista_pedidos")

    cambios = EstadoPreparacion.objects.filter(
        pedido=pedido
    ).select_related("usuario").order_by("-fecha_hora", "-id")

    return render(request, "Cocinaapp/historial_pedido.html", {
        "pedido": pedido,
        "cambios": cambios,
    })


@rol_requerido("Cocina")
def historial_operaciones(request):
    fecha_texto = request.GET.get("fecha", "").strip()
    fecha = None

    if fecha_texto:
        try:
            fecha = date.fromisoformat(fecha_texto)
        except ValueError:
            messages.warning(request, "La fecha no es válida.")

    cambios = EstadoPreparacion.objects.select_related(
        "pedido", "pedido__usuario", "usuario"
    ).order_by("-fecha_hora", "-id")

    if fecha:
        cambios = cambios.filter(pedido__fecha_servicio=fecha)

    registros = Historial.objects.select_related("usuario").order_by(
        "-fecha_hora", "-id"
    )[:50]

    return render(request, "Cocinaapp/historial.html", {
        "cambios": cambios[:50],
        "registros_generales": registros,
        "fecha": fecha,
    })


class LoginRegistrado(LoginView):
    template_name = "Cocinaapp/login.html"

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        Historial.objects.create(
            usuario=self.request.user,
            entidad="Sesion",
            accion="Inicio de sesion"
        )
        return respuesta
