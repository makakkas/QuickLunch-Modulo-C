from django.contrib import admin
from .models import Producto, Pedido, DetallePedido, EstadoPreparacion, Historial


class HistorialSoloLectura(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(Producto)
admin.site.register(Pedido)
admin.site.register(DetallePedido)
admin.site.register(EstadoPreparacion, HistorialSoloLectura)
admin.site.register(Historial, HistorialSoloLectura)
