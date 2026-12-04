"""URLs do módulo de gestão de turbinas eólicas."""

from django.urls import path

from turbinas import views

app_name = "turbinas"

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("reset/", views.reset, name="reset"),
    path("ativos/turbinas-eolicas/", views.listagem, name="listagem"),
    path("ativos/turbinas-eolicas/nova/", views.formulario, name="nova"),
    path("ativos/turbinas-eolicas/exportar/csv/", views.exportar_csv, name="exportar_csv"),
    path("ativos/turbinas-eolicas/exportar/pdf/", views.exportar_pdf, name="exportar_pdf"),
    path("ativos/turbinas-eolicas/<str:serie>/", views.detalhes, name="detalhes"),
    path("ativos/turbinas-eolicas/<str:serie>/editar/", views.formulario, name="editar"),
    path("ativos/turbinas-eolicas/<str:serie>/excluir/", views.excluir, name="excluir"),
    path("ativos/turbinas-eolicas/<str:serie>/status/", views.alterar_status, name="status"),
    path("ativos/turbinas-eolicas/<str:serie>/exportar/pdf/", views.exportar_ficha_individual_pdf, name="ficha_pdf"),
]
