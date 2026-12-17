"""Rutas disponibles dentro del módulo de cocina."""

from django.urls import path

from . import views


urlpatterns = [
    path("", views.lista_pedidos, name="lista_pedidos"),
    path("consolidado/", views.consolidado_cocina, name="consolidado_cocina"),
    path("historial/", views.historial_operaciones, name="historial_operaciones"),
    path(
        "pedido/<int:pedido_id>/actualizar/",
        views.actualizar_pedido,
        name="actualizar_pedido",
    ),
    path(
        "pedido/<int:pedido_id>/historial/",
        views.historial_pedido,
        name="historial_pedido",
    ),
]
