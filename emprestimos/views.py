from datetime import date

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from usuarios.models import Usuario
from usuarios.permissions import perfil_requerido

from .forms import DevolucaoForm, MaterialForm, PedidoForm, RecusaForm
from .models import Material, Pedido
from .services import (LIMITE_QUANTIDADE_POR_PEDIDO, PRAZO_MAXIMO_DIAS,
                       RegraDeNegocioError, aprovar_pedido, criar_pedido,
                       recusar_pedido, registrar_devolucao,
                       registrar_retirada, validar_transicao)

Perfil = Usuario.Perfil
PERFIS_SOLICITANTES = (Perfil.ALUNO, Perfil.PROFESSOR)
PERFIS_ATENDIMENTO = (Perfil.TECNICO, Perfil.GESTOR)
TODOS_OS_PERFIS = PERFIS_SOLICITANTES + PERFIS_ATENDIMENTO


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


@perfil_requerido(*PERFIS_ATENDIMENTO)
def material_novo(request):
    form = MaterialForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            material = form.save()
            messages.success(
                request, f'Material "{material.nome}" cadastrado com sucesso.')
            return redirect('catalogo')
        messages.error(
            request, 'Não foi possível cadastrar. Corrija os campos indicados.')
    return render(request, 'emprestimos/material_form.html', {'form': form})


@perfil_requerido(*PERFIS_SOLICITANTES)
def pedido_novo(request):
    form = PedidoForm(request.POST or None, solicitante=request.user)
    if request.method == 'POST':
        if form.is_valid():
            pedido = criar_pedido(request.user, form.cleaned_data)
            messages.success(
                request,
                f'Pedido #{pedido.pk} registrado. Situação: {pedido.get_status_display()}.')
            return redirect('pedido_detalhe', pk=pedido.pk)
        messages.error(
            request, 'Não foi possível registrar o pedido. Corrija os campos indicados.')
    return render(request, 'emprestimos/pedido_form.html', {
        'form': form,
        'limite': LIMITE_QUANTIDADE_POR_PEDIDO,
        'prazo_maximo': PRAZO_MAXIMO_DIAS,
    })


@perfil_requerido(*TODOS_OS_PERFIS)
def pedido_lista(request):
    pedidos = Pedido.objects.select_related('solicitante').prefetch_related(
        'itens__material')
    pode_filtrar_solicitante = request.user.perfil in PERFIS_ATENDIMENTO
    if not pode_filtrar_solicitante:
        pedidos = pedidos.filter(solicitante=request.user)

    status = request.GET.get('status', '')
    material_id = request.GET.get('material', '')
    solicitante = request.GET.get('solicitante', '').strip()

    if status in Pedido.Status.values:
        pedidos = pedidos.filter(status=status)
    if material_id.isdigit():
        pedidos = pedidos.filter(itens__material_id=int(material_id))
    if solicitante and pode_filtrar_solicitante:
        pedidos = pedidos.filter(
            Q(solicitante__username__icontains=solicitante)
            | Q(solicitante__first_name__icontains=solicitante)
            | Q(solicitante__last_name__icontains=solicitante))

    return render(request, 'emprestimos/pedido_lista.html', {
        'pedidos': pedidos.distinct(),
        'status_opcoes': Pedido.Status.choices,
        'materiais': Material.objects.all(),
        'filtros': {'status': status, 'material': material_id,
                    'solicitante': solicitante},
        'pode_filtrar_solicitante': pode_filtrar_solicitante,
    })


@perfil_requerido(*TODOS_OS_PERFIS)
def pedido_detalhe(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'solicitante', 'decidido_por', 'retirado_por', 'devolvido_por')
        .prefetch_related('itens__material'),
        pk=pk)
    dono = pedido.solicitante_id == request.user.pk
    if request.user.perfil in PERFIS_SOLICITANTES and not dono:
        raise PermissionDenied
    return render(request, 'emprestimos/pedido_detalhe.html', {'pedido': pedido})


def _executar_acao(request, pedido, acao, sucesso, *args):
    """Roda uma regra de negócio e converte o resultado em mensagem ao usuário."""
    try:
        acao(pedido, request.user, *args)
    except RegraDeNegocioError as erro:
        messages.error(request, str(erro))
        return False
    messages.success(request, sucesso)
    return True


@perfil_requerido(Perfil.TECNICO)
@require_POST
def pedido_aprovar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    _executar_acao(request, pedido, aprovar_pedido,
                   f'Pedido #{pedido.pk} aprovado.')
    return redirect('pedido_detalhe', pk=pk)


@perfil_requerido(Perfil.TECNICO)
@require_POST
def pedido_retirar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    _executar_acao(request, pedido, registrar_retirada,
                   f'Retirada do pedido #{pedido.pk} registrada.')
    return redirect('pedido_detalhe', pk=pk)


@perfil_requerido(Perfil.TECNICO)
def pedido_recusar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    try:
        validar_transicao(pedido, Pedido.Status.RECUSADO)
    except RegraDeNegocioError as erro:
        messages.error(request, str(erro))
        return redirect('pedido_detalhe', pk=pk)

    form = RecusaForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid() and _executar_acao(
                request, pedido, recusar_pedido,
                f'Pedido #{pedido.pk} recusado.', form.cleaned_data['motivo']):
            return redirect('pedido_detalhe', pk=pk)
        if not form.is_valid():
            messages.error(request, 'Informe o motivo da recusa.')
    return render(request, 'emprestimos/pedido_acao_form.html', {
        'pedido': pedido, 'form': form,
        'titulo': 'Recusar pedido', 'botao': 'Confirmar recusa',
    })


@perfil_requerido(Perfil.TECNICO)
def pedido_devolver(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    try:
        validar_transicao(pedido, Pedido.Status.DEVOLVIDO)
    except RegraDeNegocioError as erro:
        messages.error(request, str(erro))
        return redirect('pedido_detalhe', pk=pk)

    form = DevolucaoForm(request.POST or None, pedido=pedido)
    if request.method == 'POST':
        if form.is_valid():
            dados = form.cleaned_data
            if _executar_acao(request, pedido, registrar_devolucao,
                              f'Devolução do pedido #{pedido.pk} registrada.',
                              dados['quantidade_danificada'], dados['observacao']):
                return redirect('pedido_detalhe', pk=pk)
        else:
            messages.error(request, 'Corrija os campos indicados.')
    return render(request, 'emprestimos/pedido_acao_form.html', {
        'pedido': pedido, 'form': form,
        'titulo': 'Registrar devolução', 'botao': 'Confirmar devolução',
    })
