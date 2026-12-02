from datetime import datetime
from django.shortcuts import render
from django.utils import timezone
from .models import Agendamento, Clinica, Especialidade, Paciente

MESES_PT = {
    1: "JAN", 2: "FEV", 3: "MAR", 4: "ABR",
    5: "MAI", 6: "JUN", 7: "JUL", 8: "AGO",
    9: "SET", 10: "OUT", 11: "NOV", 12: "DEZ",
}


def _dois_primeiros_nomes(nome: str) -> str:
    partes = [p for p in (nome or "").strip().split() if p]
    return " ".join(partes[:2]) if partes else "Paciente"


def _iniciais(nome: str) -> str:
    partes = [p for p in (nome or "").strip().split() if p]
    if not partes:
        return "LG"
    primeira = partes[0][0]
    segunda = partes[1][0] if len(partes) > 1 else ""
    return (primeira + segunda).upper()


def _obter_paciente_atual(request):
    paciente_id = request.session.get("paciente_id")
    if paciente_id:
        paciente = (
            Paciente.objects.select_related("usuario")
            .filter(id_paciente=paciente_id)
            .first()
        )
        if paciente:
            return paciente

    return (
        Paciente.objects.select_related("usuario")
        .filter(usuario__ativo=True)
        .order_by("id_paciente")
        .first()
    )


def _contexto_base(request, item_ativo="inicio"):
    paciente = _obter_paciente_atual(request)
    nome_completo = (
        paciente.usuario.nome
        if paciente and paciente.usuario and paciente.usuario.nome
        else "Luiz Gabriel"
    )
    return paciente, {
        "item_ativo": item_ativo,
        "iniciais": _iniciais(nome_completo),
        "nome_exibicao": _dois_primeiros_nomes(nome_completo),
        "tem_notificacao": True,
    }


def inicio_view(request):
    paciente, contexto = _contexto_base(request, item_ativo="inicio")
    proxima_consulta = None
    erro_consulta = ""

    try:
        agora = timezone.localtime(timezone.now())
        qs = Agendamento.objects.select_related(
            "disponibilidade",
            "disponibilidade__profissional",
            "disponibilidade__profissional__usuario",
            "disponibilidade__clinica",
            "disponibilidade__especialidade",
        ).filter(status="CONFIRMADO")

        if paciente:
            qs = qs.filter(paciente=paciente)

        candidatos = []
        for ag in qs:
            disp = ag.disponibilidade
            if not disp or not disp.data or not disp.hora_inicio:
                continue
            dt_naive = datetime.combine(disp.data, disp.hora_inicio)
            dt_aware = timezone.make_aware(dt_naive, timezone.get_current_timezone())
            if dt_aware > agora:
                candidatos.append((dt_aware, ag))

        candidatos.sort(key=lambda item: item[0])
        if candidatos:
            dt_consulta, ag_escolhido = candidatos[0]
            disp = ag_escolhido.disponibilidade
            prof = disp.profissional
            prof_usuario = prof.usuario if prof else None
            clinica = disp.clinica
            especialidade = disp.especialidade

            proxima_consulta = {
                "status": ag_escolhido.status,
                "mes": MESES_PT.get(dt_consulta.month, ""),
                "dia": f"{dt_consulta.day:02d}",
                "hora": dt_consulta.strftime("%H:%M"),
                "medico_nome": (
                    prof_usuario.nome
                    if prof_usuario and prof_usuario.nome
                    else "Profissional não informado"
                ),
                "especialidade_nome": (
                    especialidade.nome
                    if especialidade and especialidade.nome
                    else "Especialidade não informada"
                ),
                "clinica_nome": (
                    clinica.nome if clinica and clinica.nome else "Unidade não informada"
                ),
                "clinica_endereco": (
                    clinica.endereco_formatado
                    if clinica and clinica.endereco_formatado
                    else "Endereço não informado"
                ),
            }
    except Exception as exc:
        erro_consulta = str(exc) or "Não foi possível carregar sua próxima consulta."

    contexto.update(
        {
            "proxima_consulta": proxima_consulta,
            "erro_consulta": erro_consulta,
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)


def buscar_view(request):
    _, contexto = _contexto_base(request, item_ativo="inicio")
    termo = (request.GET.get("q") or "").strip()
    clinicas = Clinica.objects.filter(ativo=True).order_by("nome")
    especialidades = Especialidade.objects.filter(ativo=True).order_by("nome")
    if termo:
        clinicas = clinicas.filter(nome__icontains=termo)
        especialidades = especialidades.filter(nome__icontains=termo)

    contexto.update(
        {
            "modo_tela": "buscar",
            "termo_busca": termo,
            "clinicas_encontradas": clinicas[:10],
            "especialidades_encontradas": especialidades[:10],
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)


def marcar_consulta_view(request):
    _, contexto = _contexto_base(request, item_ativo="inicio")
    contexto.update(
        {
            "modo_tela": "marcar_consulta",
            "especialidades_encontradas": Especialidade.objects.filter(ativo=True).order_by("nome"),
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)


def marcar_exame_view(request):
    _, contexto = _contexto_base(request, item_ativo="inicio")
    contexto.update(
        {
            "modo_tela": "marcar_exame",
            "clinicas_encontradas": Clinica.objects.filter(ativo=True).order_by("nome"),
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)


def triagem_ia_view(request):
    _, contexto = _contexto_base(request, item_ativo="inicio")
    sintomas = (request.POST.get("sintomas") or "").strip() if request.method == "POST" else ""
    orientacao = ""
    if sintomas:
        orientacao = (
            "Triagem inicial registrada. Recomendamos agendar uma avaliação em Clínica Médica "
            "ou na especialidade relacionada aos sintomas informados."
        )
    contexto.update(
        {
            "modo_tela": "triagem_ia",
            "sintomas": sintomas,
            "orientacao_triagem": orientacao,
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)


def consultas_view(request):
    paciente, contexto = _contexto_base(request, item_ativo="consultas")
    qs = Agendamento.objects.select_related(
        "disponibilidade",
        "disponibilidade__profissional__usuario",
        "disponibilidade__clinica",
        "disponibilidade__especialidade",
    ).order_by("-id_agendamento")
    if paciente:
        qs = qs.filter(paciente=paciente)

    contexto.update(
        {
            "modo_tela": "consultas",
            "agendamentos": qs[:20],
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)


def perfil_view(request):
    paciente, contexto = _contexto_base(request, item_ativo="perfil")
    contexto.update(
        {
            "modo_tela": "perfil",
            "paciente": paciente,
        }
    )
    return render(request, "home_paciente/inicio.html", contexto)
