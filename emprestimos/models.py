from django.conf import settings
from django.db import models
from django.db.models import Sum


class Material(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    nome = models.CharField(max_length=120)
    descricao = models.TextField(blank=True)
    quantidade_total = models.PositiveIntegerField(default=1)
    # danificados, em manutenção ou calibração
    quantidade_indisponivel = models.PositiveIntegerField(default=0)
    exige_calibracao = models.BooleanField(default=False)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'material'
        verbose_name_plural = 'materiais'

    def disponivel_em(self, data_inicio, data_fim):
        """Quantidade livre para emprestar entre data_inicio e data_fim (RN02)."""
        reservado = ItemPedido.objects.filter(
            material=self,
            pedido__status__in=[Pedido.Status.APROVADO, Pedido.Status.RETIRADO],
            pedido__data_uso__lte=data_fim,
            pedido__data_devolucao_prevista__gte=data_inicio,
        ).aggregate(total=Sum('quantidade'))['total'] or 0
        livre = self.quantidade_total - self.quantidade_indisponivel - reservado
        return max(livre, 0)

    def __str__(self):
        return f'{self.codigo} - {self.nome}'


class Pedido(models.Model):
    class Status(models.TextChoices):
        PENDENTE = 'pendente', 'Pendente'
        APROVADO = 'aprovado', 'Aprovado'
        RECUSADO = 'recusado', 'Recusado'
        RETIRADO = 'retirado', 'Retirado'
        DEVOLVIDO = 'devolvido', 'Devolvido'

    # situação atual -> situações para as quais o pedido pode ir
    TRANSICOES = {
        'pendente': ('aprovado', 'recusado'),
        'aprovado': ('retirado',),
        'retirado': ('devolvido',),
    }

    solicitante = models.ForeignKey(settings.AUTH_USER_MODEL,
                                    on_delete=models.PROTECT,
                                    related_name='pedidos')
    disciplina = models.CharField(max_length=120)
    em_nome_da_turma = models.BooleanField(default=False)
    data_uso = models.DateField()
    data_devolucao_prevista = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices,
                              default=Status.PENDENTE)
    criado_em = models.DateTimeField(auto_now_add=True)

    # decisão do técnico (RF03)
    decidido_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                     blank=True, on_delete=models.PROTECT,
                                     related_name='pedidos_decididos')
    decidido_em = models.DateTimeField(null=True, blank=True)
    motivo_recusa = models.TextField(blank=True)

    # retirada (RF04)
    retirado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                     blank=True, on_delete=models.PROTECT,
                                     related_name='pedidos_retirados')
    retirado_em = models.DateTimeField(null=True, blank=True)

    # devolução e dano (RF05)
    devolvido_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                      blank=True, on_delete=models.PROTECT,
                                      related_name='pedidos_devolvidos')
    devolvido_em = models.DateTimeField(null=True, blank=True)
    quantidade_danificada = models.PositiveIntegerField(default=0)
    observacao_devolucao = models.TextField(blank=True)

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'pedido'
        verbose_name_plural = 'pedidos'

    def pode_ir_para(self, destino):
        destino = getattr(destino, 'value', destino)
        return destino in self.TRANSICOES.get(self.status, ())

    def __str__(self):
        return f'Pedido #{self.pk} - {self.solicitante} ({self.get_status_display()})'


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE,
                               related_name='itens')
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = 'item do pedido'
        verbose_name_plural = 'itens do pedido'

    def __str__(self):
        return f'{self.quantidade}x {self.material.nome}'
