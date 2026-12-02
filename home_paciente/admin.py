from django.contrib import admin
from .models import Agendamento, Clinica, Disponibilidade, Especialidade, Paciente, Profissional, Usuario

admin.site.register(Usuario)
admin.site.register(Paciente)
admin.site.register(Clinica)
admin.site.register(Especialidade)
admin.site.register(Profissional)
admin.site.register(Disponibilidade)
admin.site.register(Agendamento)
