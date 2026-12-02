from django.shortcuts import render
from django.contrib.auth.decorators import login_required


def rol_requerido(rol):
    def decorador(vista):
        @login_required
        def revisar_usuario(request, *args, **kwargs):
            tiene_permiso = request.user.groups.filter(name=rol).exists()

            if not tiene_permiso:
                return render(request,"Cocinaapp/403.html",{"rol_requerido": rol},status=403)

            return vista(request, *args, **kwargs)

        return revisar_usuario

    return decorador
