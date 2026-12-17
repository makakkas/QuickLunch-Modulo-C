"""Configuración de la aplicación Cocinaapp."""

from django.apps import AppConfig


class CocinaappConfig(AppConfig):
    """Registra la aplicación de cocina dentro del proyecto Django."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "Cocinaapp"
