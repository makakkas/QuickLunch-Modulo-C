"""Configuración de las tablas que se pueden revisar desde Django Admin."""

from typing import Any

from django.contrib import admin
from django.http import HttpRequest

from .models import DetallePedido, EstadoPreparacion, Historial, Pedido, Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    """Muestra los productos y permite buscar por nombre."""

    list_display = ("nombre", "precio", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    """Facilita la revisión de pedidos por fecha, estado y trabajador."""

    list_display = ("id", "usuario", "fecha_servicio", "estado", "estado_preparacion")
    list_filter = ("fecha_servicio", "estado", "estado_preparacion")
    search_fields = ("usuario__username",)


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    """Muestra los productos y las cantidades guardadas en cada pedido."""

    list_display = ("pedido", "producto", "cantidad")
    search_fields = ("producto__nombre", "pedido__usuario__username")


class RegistroSoloLecturaAdmin(admin.ModelAdmin):
    """Permite consultar los registros, pero no agregarlos ni modificarlos."""

    def has_add_permission(self, request: HttpRequest) -> bool:
        """No permite crear registros manualmente desde el administrador.

        Args:
            request: Solicitud que hizo la persona administradora.

        Returns:
            False para dejar desactivada la opción de agregar.
        """
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: Any = None
    ) -> bool:
        """Deja los registros existentes en modo de consulta.

        Args:
            request: Solicitud que hizo la persona administradora.
            obj: Registro que se intenta modificar, si corresponde.

        Returns:
            False porque el historial no se puede editar.
        """
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: Any = None
    ) -> bool:
        """Evita borrar información que forma parte del historial.

        Args:
            request: Solicitud que hizo la persona administradora.
            obj: Registro que se intenta borrar, si corresponde.

        Returns:
            False porque el historial se debe conservar.
        """
        return False


admin.site.register(EstadoPreparacion, RegistroSoloLecturaAdmin)
admin.site.register(Historial, RegistroSoloLecturaAdmin)
