from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from portfolio.models import Projeto, Tecnologia
from portfolio.views import usuario_pode_gerenciar_projeto, get_user_projects

class PortfolioViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='autor', password='123')
        self.other_user = User.objects.create_user(username='outro', password='123')
        self.admin_user = User.objects.create_superuser(username='admin', password='123')
        
        self.projeto = Projeto.objects.create(
            autor=self.user,
            titulo='Projeto Original',
            descricao='Uma descrição adequada.',
            disciplina='Web',
            semestre='2024.1',
            status='em_andamento',
            integrantes='Autor'
        )
        self.lista_url = reverse('portfolio:lista_projetos')
        self.detalhe_url = reverse('portfolio:detalhe_projeto', kwargs={'pk': self.projeto.pk})
        self.criar_url = reverse('portfolio:criar_projeto')
        self.editar_url = reverse('portfolio:editar_projeto', kwargs={'pk': self.projeto.pk})
        self.excluir_url = reverse('portfolio:excluir_projeto', kwargs={'pk': self.projeto.pk})

    def test_utils(self):
        """Testa as funções utilitárias do portfolio."""
        self.assertTrue(usuario_pode_gerenciar_projeto(self.user, self.projeto))
        self.assertFalse(usuario_pode_gerenciar_projeto(self.other_user, self.projeto))
        self.assertTrue(usuario_pode_gerenciar_projeto(self.admin_user, self.projeto))
        
        projetos_user = get_user_projects(self.user)
        self.assertEqual(list(projetos_user), [self.projeto])
        self.assertEqual(list(get_user_projects(self.other_user)), [])

    def test_lista_projetos_view_busca(self):
        """Testa se a lista renderiza corretamente e o filtro de busca funciona."""
        self.client.login(username='autor', password='123')
        
        # Sem busca
        response = self.client.get(self.lista_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.projeto, response.context['projetos'])
        
        # Com busca que encontra
        response = self.client.get(self.lista_url, {'busca': 'Original'})
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.projeto, response.context['projetos'])
        
        # Com busca que não encontra
        response = self.client.get(self.lista_url, {'busca': 'Inexistente'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(self.projeto, response.context['projetos'])

    def test_detalhe_projeto_view(self):
        """Testa se o detalhe do projeto é exibido corretamente."""
        self.client.login(username='autor', password='123')
        response = self.client.get(self.detalhe_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['projeto'], self.projeto)

    def test_criar_projeto_view_post(self):
        """Testa se a criação de um novo projeto funciona (salvando autor e tecnologias)."""
        self.client.login(username='autor', password='123')
        data = {
            'titulo': 'Novo Projeto de Teste',
            'descricao': 'Uma longa descrição de teste.',
            'disciplina': 'Engenharia',
            'semestre': '2024.2',
            'status': 'planejamento',
            'integrantes': 'João, Maria',
            'tecnologias': 'Python, Vue'
        }
        response = self.client.post(self.criar_url, data)
        self.assertRedirects(response, self.lista_url)
        
        novo_projeto = Projeto.objects.get(titulo='Novo Projeto de Teste')
        self.assertEqual(novo_projeto.autor, self.user)
        tecnologias = novo_projeto.tecnologias.values_list('nome', flat=True)
        self.assertIn('Python', tecnologias)
        self.assertIn('Vue', tecnologias)

    def test_editar_projeto_view_sem_permissao(self):
        """Testa se um usuário comum não pode editar projeto alheio."""
        self.client.login(username='outro', password='123')
        response = self.client.get(self.editar_url)
        self.assertRedirects(response, self.lista_url)

    def test_editar_projeto_view_com_permissao(self):
        """Testa se o autor pode editar seu projeto e se as tecnologias atualizam."""
        self.client.login(username='autor', password='123')
        data = {
            'titulo': 'Projeto Editado',
            'descricao': 'Uma nova descrição atualizada.',
            'disciplina': 'Web',
            'semestre': '2024.1',
            'status': 'concluido',
            'integrantes': 'Autor',
            'tecnologias': 'Django, HTML'
        }
        response = self.client.post(self.editar_url, data)
        self.assertRedirects(response, self.detalhe_url)
        
        self.projeto.refresh_from_db()
        self.assertEqual(self.projeto.titulo, 'Projeto Editado')
        self.assertEqual(self.projeto.status, 'concluido')
        tecs = list(self.projeto.tecnologias.values_list('nome', flat=True))
        self.assertEqual(sorted(tecs), sorted(['Django', 'HTML']))

    def test_excluir_projeto_view_post(self):
        """Testa se o autor pode excluir o projeto via POST."""
        self.client.login(username='autor', password='123')
        response = self.client.post(self.excluir_url)
        self.assertRedirects(response, self.lista_url)
        self.assertEqual(Projeto.objects.count(), 0)

    def test_excluir_projeto_view_get(self):
        """Testa se GET exibe a página de confirmação."""
        self.client.login(username='autor', password='123')
        response = self.client.get(self.excluir_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'portfolio/confirmar_exclusao.html')
