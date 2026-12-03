from datetime import date

from django.db.models import Q
from django.shortcuts import render
from django.utils.dateparse import parse_date

from usuarios.models import Usuario
from usuarios.permissions import perfil_requerido

from .models import Material

TODOS_OS_PERFIS = (Usuario.Perfil.ALUNO, Usuario.Perfil.PROFESSOR,
                   Usuario.Perfil.TECNICO, Usuario.Perfil.GESTOR)


@perfil_requerido(*TODOS_OS_PERFIS)
def catalogo(request):
    inicio = parse_date(request.GET.get('inicio') or '')
    fim = parse_date(request.GET.get('fim') or '')
    busca = request.GET.get('q', '').strip()
    erro = None

    if inicio and fim and fim < inicio:
        erro = 'A data de devolução não pode ser anterior à data de uso.'
        inicio = fim = None

    periodo_informado = bool(inicio and fim)
    if not periodo_informado:
        inicio = fim = date.today()

    materiais = Material.objects.filter(ativo=True)
    if busca:
        materiais = materiais.filter(
            Q(nome__icontains=busca) | Q(codigo__icontains=busca))

    itens = [{'material': m, 'disponivel': m.disponivel_em(inicio, fim)}
             for m in materiais]

    return render(request, 'emprestimos/catalogo.html', {
        'itens': itens,
        'inicio': inicio if periodo_informado else '',
        'fim': fim if periodo_informado else '',
        'busca': busca,
        'erro': erro,
        'periodo_informado': periodo_informado,
    })