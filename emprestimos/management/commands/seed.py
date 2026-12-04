from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from emprestimos.models import ItemPedido, Material, Pedido
from usuarios.models import Usuario

SENHA_PADRAO = 'Teste12345'

USUARIOS = [
    ('aluno1', Usuario.Perfil.ALUNO),
    ('professor1', Usuario.Perfil.PROFESSOR),
    ('tecnico1', Usuario.Perfil.TECNICO),
    ('gestor1', Usuario.Perfil.GESTOR),
]

# código, nome, quantidade total, quantidade indisponível, exige calibração
MATERIAIS = [
    ('MM01', 'Multímetro', 5, 0, True),
    ('MC01', 'Microscópio', 3, 1, False),
    ('PQ01', 'Paquímetro', 2, 0, True),
]


class Command(BaseCommand):
    help = 'Cria usuários, materiais e um pedido de exemplo (pode rodar mais de uma vez).'

    def handle(self, *args, **options):
        self._criar_usuarios()
        self._criar_materiais()
        self._criar_pedido_exemplo()
        self.stdout.write(self.style.SUCCESS('Dados de exemplo prontos.'))

    def _criar_usuarios(self):
        for username, perfil in USUARIOS:
            usuario, criado = Usuario.objects.get_or_create(
                username=username, defaults={'perfil': perfil})
            if criado:
                usuario.set_password(SENHA_PADRAO)
                usuario.save()
                self.stdout.write(f'Usuário criado: {username} ({perfil})')

    def _criar_materiais(self):
        for codigo, nome, total, indisponivel, calibracao in MATERIAIS:
            Material.objects.get_or_create(codigo=codigo, defaults={
                'nome': nome,
                'quantidade_total': total,
                'quantidade_indisponivel': indisponivel,
                'exige_calibracao': calibracao,
            })

    def _criar_pedido_exemplo(self):
        aluno = Usuario.objects.get(username='aluno1')
        tecnico = Usuario.objects.get(username='tecnico1')
        multimetro = Material.objects.get(codigo='MM01')
        if Pedido.objects.filter(solicitante=aluno,
                                 disciplina='Física Experimental').exists():
            return
        uso = date.today() + timedelta(days=7)
        pedido = Pedido.objects.create(
            solicitante=aluno,
            disciplina='Física Experimental',
            data_uso=uso,
            data_devolucao_prevista=uso + timedelta(days=4),
            status=Pedido.Status.APROVADO,
            decidido_por=tecnico,
            decidido_em=timezone.now(),
        )
        ItemPedido.objects.create(pedido=pedido, material=multimetro, quantidade=2)
        self.stdout.write(
            f'Pedido de exemplo aprovado: 2 multímetros de {uso} a '
            f'{pedido.data_devolucao_prevista}')
