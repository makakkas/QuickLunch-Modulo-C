"""Punto de entrada ASGI para servidores compatibles con Django."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "modulo_cocina.settings")

application = get_asgi_application()
