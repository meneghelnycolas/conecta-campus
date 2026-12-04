from datetime import date

from django import forms

from usuarios.models import Usuario

from .models import Material
from .services import LIMITE_QUANTIDADE_POR_PEDIDO, PRAZO_MAXIMO_DIAS


class BootstrapMixin:
    """Aplica as classes do Bootstrap em todos os campos do formulário."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            classe = 'form-check-input' if isinstance(
                campo.widget, forms.CheckboxInput) else 'form-control'
            campo.widget.attrs['class'] = classe


class MaterialForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Material
        fields = ['codigo', 'nome', 'descricao', 'quantidade_total',
                  'quantidade_indisponivel', 'exige_calibracao']
        labels = {
            'codigo': 'Código',
            'nome': 'Nome',
            'descricao': 'Descrição',
            'quantidade_total': 'Quantidade total',
            'quantidade_indisponivel': 'Quantidade indisponível',
            'exige_calibracao': 'Exige calibração',
        }
        widgets = {'descricao': forms.Textarea(attrs={'rows': 3})}
        error_messages = {
            'codigo': {'unique': 'Já existe um material com este código.'},
        }

    def clean_codigo(self):
        return self.cleaned_data['codigo'].strip().upper()

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        if not nome:
            raise forms.ValidationError('Informe o nome do material.')
        return nome

    def clean(self):
        dados = super().clean()
        total = dados.get('quantidade_total')
        indisponivel = dados.get('quantidade_indisponivel')
        if total is not None and total < 1:
            self.add_error('quantidade_total',
                           'A quantidade total deve ser pelo menos 1.')
        elif total is not None and indisponivel is not None and indisponivel > total:
            self.add_error('quantidade_indisponivel',
                           'A quantidade indisponível não pode ser maior que a total.')
        return dados


def _campo_data(rotulo):
    return forms.DateField(
        label=rotulo,
        widget=forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
        error_messages={'required': f'Informe: {rotulo.lower()}.',
                        'invalid': 'Data inválida.'},
    )


class PedidoForm(BootstrapMixin, forms.Form):
    material = forms.ModelChoiceField(
        queryset=Material.objects.filter(ativo=True),
        label='Material',
        empty_label='Selecione...',
        error_messages={'required': 'Selecione um material.',
                        'invalid_choice': 'Material inexistente ou inativo.'},
    )
    quantidade = forms.IntegerField(
        label='Quantidade',
        min_value=1,
        error_messages={'required': 'Informe a quantidade.',
                        'invalid': 'Informe um número inteiro.',
                        'min_value': 'A quantidade deve ser pelo menos 1.'},
    )
    disciplina = forms.CharField(
        label='Disciplina',
        max_length=120,
        error_messages={'required': 'Informe a disciplina.'},
    )
    data_uso = _campo_data('Data de uso')
    data_devolucao_prevista = _campo_data('Devolução prevista')
    em_nome_da_turma = forms.BooleanField(
        label='Solicitar em nome da turma', required=False)

    def __init__(self, *args, solicitante, **kwargs):
        super().__init__(*args, **kwargs)
        self.solicitante = solicitante
        if solicitante.perfil != Usuario.Perfil.PROFESSOR:
            del self.fields['em_nome_da_turma']

    def clean(self):
        dados = super().clean()
        self._validar_suspensao()
        self._validar_datas(dados)
        self._validar_quantidade(dados)
        return dados

    def _validar_suspensao(self):
        suspenso_ate = self.solicitante.suspenso_ate
        if suspenso_ate and suspenso_ate >= date.today():
            raise forms.ValidationError(
                f'Você está suspenso de novos empréstimos até {suspenso_ate:%d/%m/%Y}.')

    def _validar_datas(self, dados):
        uso = dados.get('data_uso')
        devolucao = dados.get('data_devolucao_prevista')
        if uso and uso < date.today():
            self.add_error('data_uso', 'A data de uso não pode estar no passado.')
        if uso and devolucao:
            if devolucao < uso:
                self.add_error('data_devolucao_prevista',
                               'A devolução não pode ser anterior à data de uso.')
            elif (devolucao - uso).days > PRAZO_MAXIMO_DIAS:
                self.add_error('data_devolucao_prevista',
                               f'O prazo máximo de empréstimo é de {PRAZO_MAXIMO_DIAS} dias.')

    def _validar_quantidade(self, dados):
        material = dados.get('material')
        quantidade = dados.get('quantidade')
        uso = dados.get('data_uso')
        devolucao = dados.get('data_devolucao_prevista')
        if not all((material, quantidade, uso, devolucao)) or devolucao < uso:
            return
        if quantidade > LIMITE_QUANTIDADE_POR_PEDIDO:
            self.add_error('quantidade',
                           f'O limite é de {LIMITE_QUANTIDADE_POR_PEDIDO} unidades por pedido.')
            return
        disponivel = material.disponivel_em(uso, devolucao)
        if quantidade > disponivel:
            self.add_error('quantidade',
                           f'Só há {disponivel} unidade(s) disponível(is) neste período.')


class RecusaForm(BootstrapMixin, forms.Form):
    motivo = forms.CharField(
        label='Motivo da recusa',
        widget=forms.Textarea(attrs={'rows': 3}),
        error_messages={'required': 'Informe o motivo da recusa.'},
    )

    def clean_motivo(self):
        motivo = self.cleaned_data['motivo'].strip()
        if not motivo:
            raise forms.ValidationError('Informe o motivo da recusa.')
        return motivo


class DevolucaoForm(BootstrapMixin, forms.Form):
    quantidade_danificada = forms.IntegerField(
        label='Unidades danificadas', min_value=0, initial=0, required=False,
        error_messages={'invalid': 'Informe um número inteiro.',
                        'min_value': 'A quantidade não pode ser negativa.'},
    )
    observacao = forms.CharField(
        label='Observação sobre o estado do material', required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
    )

    def __init__(self, *args, pedido, **kwargs):
        super().__init__(*args, **kwargs)
        self.item = pedido.itens.first()

    def clean_quantidade_danificada(self):
        return self.cleaned_data.get('quantidade_danificada') or 0

    def clean(self):
        dados = super().clean()
        danificadas = dados.get('quantidade_danificada') or 0
        if danificadas > self.item.quantidade:
            self.add_error('quantidade_danificada',
                           f'O pedido tem só {self.item.quantidade} unidade(s).')
        elif danificadas > 0 and not (dados.get('observacao') or '').strip():
            self.add_error('observacao', 'Descreva o dano encontrado.')
        return dados
