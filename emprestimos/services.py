from django.db import transaction
from django.utils import timezone

from .models import ItemPedido, Pedido

LIMITE_QUANTIDADE_POR_PEDIDO = 10
PRAZO_MAXIMO_DIAS = 7


class RegraDeNegocioError(Exception):
    """Violação de regra de negócio, com mensagem pronta para o usuário."""


@transaction.atomic
def criar_pedido(solicitante, dados):
    """Registra o pedido e seu item com a situação inicial 'pendente'."""
    pedido = Pedido.objects.create(
        solicitante=solicitante,
        disciplina=dados['disciplina'],
        em_nome_da_turma=dados.get('em_nome_da_turma', False),
        data_uso=dados['data_uso'],
        data_devolucao_prevista=dados['data_devolucao_prevista'],
    )
    ItemPedido.objects.create(
        pedido=pedido, material=dados['material'], quantidade=dados['quantidade'])
    return pedido


def validar_transicao(pedido, destino):
    if not pedido.pode_ir_para(destino):
        rotulo = Pedido.Status(getattr(destino, 'value', destino)).label.lower()
        raise RegraDeNegocioError(
            f'Ação não permitida: um pedido {pedido.get_status_display().lower()} '
            f'não pode passar para "{rotulo}".')


def _registrar_decisao(pedido, tecnico, novo_status):
    pedido.status = novo_status
    pedido.decidido_por = tecnico
    pedido.decidido_em = timezone.now()


@transaction.atomic
def aprovar_pedido(pedido, tecnico):
    validar_transicao(pedido, Pedido.Status.APROVADO)
    for item in pedido.itens.select_related('material'):
        disponivel = item.material.disponivel_em(
            pedido.data_uso, pedido.data_devolucao_prevista)
        if item.quantidade > disponivel:
            raise RegraDeNegocioError(
                f'Não é possível aprovar: {item.material.nome} tem só {disponivel} '
                f'unidade(s) disponível(is) no período e o pedido pede {item.quantidade}.')
    _registrar_decisao(pedido, tecnico, Pedido.Status.APROVADO)
    pedido.save()


@transaction.atomic
def recusar_pedido(pedido, tecnico, motivo):
    validar_transicao(pedido, Pedido.Status.RECUSADO)
    motivo = (motivo or '').strip()
    if not motivo:
        raise RegraDeNegocioError('Informe o motivo da recusa.')
    _registrar_decisao(pedido, tecnico, Pedido.Status.RECUSADO)
    pedido.motivo_recusa = motivo
    pedido.save()


@transaction.atomic
def registrar_retirada(pedido, tecnico):
    validar_transicao(pedido, Pedido.Status.RETIRADO)
    pedido.status = Pedido.Status.RETIRADO
    pedido.retirado_por = tecnico
    pedido.retirado_em = timezone.now()
    pedido.save()


@transaction.atomic
def registrar_devolucao(pedido, tecnico, quantidade_danificada=0, observacao=''):
    """Registra a devolução; unidades danificadas ficam indisponíveis (RF05, RN02)."""
    validar_transicao(pedido, Pedido.Status.DEVOLVIDO)
    if quantidade_danificada > 0:
        material = pedido.itens.select_related('material').first().material
        material.quantidade_indisponivel = min(
            material.quantidade_indisponivel + quantidade_danificada,
            material.quantidade_total)
        material.save(update_fields=['quantidade_indisponivel'])
    pedido.status = Pedido.Status.DEVOLVIDO
    pedido.devolvido_por = tecnico
    pedido.devolvido_em = timezone.now()
    pedido.quantidade_danificada = quantidade_danificada
    pedido.observacao_devolucao = (observacao or '').strip()
    pedido.save()
