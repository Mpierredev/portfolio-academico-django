from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from accounts.models import Profile

class AccountsViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.registro_url = reverse('accounts:registro')
        self.perfil_url = reverse('accounts:perfil')
        self.editar_perfil_url = reverse('accounts:editar_perfil')
        
        # Cria um usuário de teste e perfil
        self.user = User.objects.create_user(
            username='user1', 
            email='user1@example.com', 
            password='testpassword123',
            first_name='User'
        )
        self.profile = Profile.objects.create(
            user=self.user,
            curso='Sistemas de Informação'
        )

        # Cria outro usuário para testes de perfil público
        self.user2 = User.objects.create_user(
            username='user2', 
            email='user2@example.com', 
            password='testpassword123'
        )
        self.perfil_publico_url = reverse('accounts:perfil_publico', kwargs={'username': 'user2'})

    def test_registro_view_get(self):
        """Testa o acesso à página de registro não autenticado."""
        response = self.client.get(self.registro_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/registro.html')

    def test_registro_view_redirect_authenticated(self):
        """Testa se usuário já logado é redirecionado ao tentar acessar o registro."""
        self.client.login(username='user1', password='testpassword123')
        response = self.client.get(self.registro_url)
        self.assertRedirects(response, reverse('portfolio:lista_projetos'))

    def test_perfil_view_unauthenticated(self):
        """Testa se usuário não logado é redirecionado ao login."""
        response = self.client.get(self.perfil_url)
        self.assertRedirects(response, f"/accounts/login/?next={self.perfil_url}")

    def test_perfil_view_authenticated(self):
        """Testa se o perfil do usuário logado carrega corretamente."""
        self.client.login(username='user1', password='testpassword123')
        response = self.client.get(self.perfil_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/perfil.html')
        self.assertEqual(response.context['perfil_usuario'], self.user)
        self.assertTrue(response.context['is_meu_perfil'])

    def test_perfil_publico_view(self):
        """Testa o acesso ao perfil público de outro usuário."""
        self.client.login(username='user1', password='testpassword123')
        response = self.client.get(self.perfil_publico_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/perfil.html')
        self.assertEqual(response.context['perfil_usuario'], self.user2)
        self.assertFalse(response.context['is_meu_perfil'])

    def test_perfil_publico_view_self_redirect(self):
        """Testa se acessar seu próprio perfil público redireciona para a view de perfil."""
        self.client.login(username='user1', password='testpassword123')
        url = reverse('accounts:perfil_publico', kwargs={'username': 'user1'})
        response = self.client.get(url)
        self.assertRedirects(response, self.perfil_url)

    def test_editar_perfil_view_post_valid(self):
        """Testa se a edição de perfil com dados válidos funciona e atualiza o banco."""
        self.client.login(username='user1', password='testpassword123')
        data = {
            'first_name': 'Nome Alterado',
            'email': 'novoemail@example.com',
            'curso': 'Engenharia de Software',
            'matricula': '111',
            'bio': 'Nova bio'
        }
        response = self.client.post(self.editar_perfil_url, data)
        self.assertRedirects(response, self.perfil_url)
        
        # Recarrega do banco e verifica
        self.user.refresh_from_db()
        self.profile.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Nome Alterado')
        self.assertEqual(self.user.email, 'novoemail@example.com')
        self.assertEqual(self.profile.curso, 'Engenharia de Software')
