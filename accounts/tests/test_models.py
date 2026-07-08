from django.test import TestCase
from django.contrib.auth.models import User
from accounts.models import Profile

class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', 
            password='testpassword123'
        )
        self.profile = Profile.objects.create(
            user=self.user,
            curso='Sistemas de Informação',
            matricula='12345',
            bio='Estudante de SI'
        )

    def test_profile_str(self):
        """Testa se a representação em string do modelo Profile está correta."""
        self.assertEqual(str(self.profile), 'Perfil de testuser')

    def test_profile_fields(self):
        """Testa se os campos opcionais podem ser salvos corretamente."""
        self.assertEqual(self.profile.curso, 'Sistemas de Informação')
        self.assertEqual(self.profile.matricula, '12345')
        self.assertEqual(self.profile.bio, 'Estudante de SI')
