from django.test import TestCase
from django.contrib.auth.models import User
from accounts.forms import RegistroForm, UserUpdateForm, ProfileUpdateForm
from accounts.models import Profile

class RegistroFormTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='password123'
        )

    def test_registro_form_valid(self):
        """Testa se o formulário de registro é válido com dados corretos."""
        data = {
            'first_name': 'João',
            'username': 'joaonovo',
            'email': 'joao@example.com',
            'password1': 'Teste@12345',
            'password2': 'Teste@12345',
        }
        form = RegistroForm(data=data)
        self.assertTrue(form.is_valid())

    def test_registro_form_invalid_existing_email(self):
        """Testa se o formulário detecta e-mail já existente."""
        data = {
            'first_name': 'João',
            'username': 'joaonovo',
            'email': 'existing@example.com',
            'password1': 'Teste@12345',
            'password2': 'Teste@12345',
        }
        form = RegistroForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertEqual(form.errors['email'][0], 'Já existe um usuário com este e-mail.')


class UserUpdateFormTest(TestCase):
    def test_user_update_form_valid(self):
        data = {
            'first_name': 'Maria Editada',
            'email': 'maria_editada@example.com'
        }
        form = UserUpdateForm(data=data)
        self.assertTrue(form.is_valid())


class ProfileUpdateFormTest(TestCase):
    def test_profile_update_form_valid(self):
        data = {
            'curso': 'Ciência da Computação',
            'matricula': '987654',
            'bio': 'Nova biografia'
        }
        form = ProfileUpdateForm(data=data)
        self.assertTrue(form.is_valid())
