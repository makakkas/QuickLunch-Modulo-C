"""Decoradores que protegen las páginas del módulo de cocina."""

from functools import wraps
from typing import Any, Callable

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def rol_requerido(rol: str) -> Callable:
    """Limita una vista a usuarios que pertenezcan al grupo indicado.

    Primero comprueba que la persona haya iniciado sesión. Después revisa
    si su cuenta pertenece al grupo, por ejemplo, Cocina.

    Args:
        rol: Nombre del grupo que puede entrar a la vista.

    Returns:
        Un decorador para aplicar sobre una vista de Django.
    """
    def decorador(vista: Callable) -> Callable:
        """Agrega la comprobación de grupo a la vista recibida.

        Args:
            vista: Función de Django que se debe proteger.

        Returns:
            La misma vista con la comprobación de acceso incorporada.
        """
        @login_required
        @wraps(vista)
        def revisar_usuario(
            request: HttpRequest,
            *args: Any,
            **kwargs: Any,
        ) -> HttpResponse:
            """Revisa el grupo antes de ejecutar la vista.

            Args:
                request: Solicitud recibida desde el navegador.
                *args: Argumentos que necesita la vista original.
                **kwargs: Parámetros enviados en la dirección web.

            Returns:
                La respuesta de la vista o una página con estado HTTP 403.
            """
            tiene_permiso = request.user.groups.filter(name=rol).exists()

            if not tiene_permiso:
                return render(
                    request,
                    "Cocinaapp/403.html",
                    {"rol_requerido": rol},
                    status=403,
                )

            return vista(request, *args, **kwargs)

        return revisar_usuario

    return decorador
