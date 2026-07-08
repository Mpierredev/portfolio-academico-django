from django.test import TestCase
from django.contrib.auth.models import User
from portfolio.models import Tecnologia, Projeto

class PortfolioModelsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.tecnologia = Tecnologia.objects.create(nome='Python')
        self.projeto = Projeto.objects.create(
            autor=self.user,
            titulo='Projeto de Teste',
            descricao='Descrição do projeto de teste que tem mais de dez caracteres.',
            disciplina='Engenharia de Software',
            semestre='2024.1',
            status='em_andamento',
            integrantes='João, Maria'
        )
        self.projeto.tecnologias.add(self.tecnologia)

    def test_tecnologia_str(self):
        """Testa a representação em string do modelo Tecnologia."""
        self.assertEqual(str(self.tecnologia), 'Python')

    def test_projeto_str(self):
        """Testa a representação em string do modelo Projeto."""
        self.assertEqual(str(self.projeto), 'Projeto de Teste')

    def test_projeto_criacao(self):
        """Verifica se o projeto foi salvo corretamente no banco."""
        self.assertEqual(Projeto.objects.count(), 1)
        self.assertEqual(self.projeto.autor, self.user)
        self.assertIn(self.tecnologia, self.projeto.tecnologias.all())
