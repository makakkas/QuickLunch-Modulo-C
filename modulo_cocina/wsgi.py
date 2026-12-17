"""Punto de entrada WSGI para ejecutar QuickLunch en un servidor web."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "modulo_cocina.settings")

application = get_wsgi_application()
