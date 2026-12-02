from django.urls import path
from . import views

app_name = "home_paciente"

urlpatterns = [
    path("", views.inicio_view, name="inicio"),
    path("inicio/", views.inicio_view, name="inicio_alias"),
    path("buscar/", views.buscar_view, name="buscar"),
    path("especialidade/", views.marcar_consulta_view, name="marcar_consulta"),
    path("exames/", views.marcar_exame_view, name="marcar_exame"),
    path("triagem-ia/", views.triagem_ia_view, name="triagem_ia"),
    path("consultas/", views.consultas_view, name="consultas"),
    path("perfil/", views.perfil_view, name="perfil"),
]
