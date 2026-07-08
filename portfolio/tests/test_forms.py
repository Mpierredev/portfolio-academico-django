from django.test import TestCase
from portfolio.forms import ProjetoForm

class ProjetoFormTest(TestCase):
    def test_projeto_form_valid(self):
        """Testa se o form é válido com dados corretos."""
        data = {
            'titulo': 'Meu Projeto Válido',
            'descricao': 'Descrição longa o suficiente para passar na validação do django.',
            'disciplina': 'Testes',
            'semestre': '2024.1',
            'status': 'em_andamento',
            'integrantes': 'João, Maria',
            'tecnologias': 'Python, Django'
        }
        form = ProjetoForm(data=data)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['tecnologias'], ['Python', 'Django'])
        
    def test_projeto_form_invalid_titulo_curto(self):
        """Testa se rejeita título com menos de 5 caracteres."""
        data = {
            'titulo': 'Proj',
            'descricao': 'Descrição longa o suficiente.',
            'disciplina': 'Testes',
            'semestre': '2024.1',
            'status': 'em_andamento',
            'integrantes': 'João',
            'tecnologias': 'Python'
        }
        form = ProjetoForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('titulo', form.errors)
        self.assertEqual(form.errors['titulo'][0], 'O título deve ter pelo menos 5 caracteres.')

    def test_projeto_form_invalid_integrantes_vazio(self):
        """Testa se rejeita lista de integrantes vazia (apenas espaços/vírgulas)."""
        data = {
            'titulo': 'Meu Projeto',
            'descricao': 'Descrição longa o suficiente.',
            'disciplina': 'Testes',
            'semestre': '2024.1',
            'status': 'em_andamento',
            'integrantes': ' , ',
            'tecnologias': 'Python'
        }
        form = ProjetoForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('integrantes', form.errors)
        self.assertEqual(form.errors['integrantes'][0], 'Informe pelo menos um integrante.')

    def test_projeto_form_invalid_tecnologias_vazias(self):
        """Testa se rejeita lista de tecnologias vazia (apenas espaços/vírgulas)."""
        data = {
            'titulo': 'Meu Projeto',
            'descricao': 'Descrição longa o suficiente.',
            'disciplina': 'Testes',
            'semestre': '2024.1',
            'status': 'em_andamento',
            'integrantes': 'João',
            'tecnologias': ' , '
        }
        form = ProjetoForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('tecnologias', form.errors)
        self.assertEqual(form.errors['tecnologias'][0], 'Informe pelo menos uma tecnologia.')
