"""Direcciones principales del proyecto."""

from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path
from django.views.generic import RedirectView

from Cocinaapp.views import LoginRegistrado


urlpatterns = [
    path("", RedirectView.as_view(pattern_name="lista_pedidos")),
    path("admin/", admin.site.urls),
    path("cocina/", include("Cocinaapp.urls")),
    path("login/", LoginRegistrado.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
