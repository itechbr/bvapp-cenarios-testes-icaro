"""Roteamento principal do projeto Django BVapp - Turbinas Eólicas."""

from django.urls import include, path

urlpatterns = [
    path("", include("turbinas.urls")),
]
