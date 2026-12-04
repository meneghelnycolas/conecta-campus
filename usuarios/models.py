from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    class Perfil(models.TextChoices):
        ALUNO = 'aluno', 'Aluno'
        PROFESSOR = 'professor', 'Professor'
        TECNICO = 'tecnico', 'Técnico de laboratório'
        GESTOR = 'gestor', 'Gestor'

    perfil = models.CharField(max_length=20, choices=Perfil.choices,
                              default=Perfil.ALUNO)
    suspenso_ate = models.DateField(null=True, blank=True)  # penalidade (RF07)

    @property
    def pode_solicitar(self):
        return self.perfil in (self.Perfil.ALUNO, self.Perfil.PROFESSOR)

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_perfil_display()})'