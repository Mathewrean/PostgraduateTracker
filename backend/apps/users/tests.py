# Tests for users app
from django.test import TestCase
from rest_framework.test import APITestCase
from .models import User

class UserModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            admission_number='ADM001',
            phone='+254712345678',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )

    def test_user_creation(self):
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.admission_number, 'ADM001')
        self.assertTrue(self.user.is_active)

    def test_user_full_name(self):
        self.assertEqual(self.user.get_full_name(), 'Test User')

    def test_user_password_hashing(self):
        self.assertNotEqual(self.user.password, 'testpass123')
        self.assertTrue(self.user.check_password('testpass123'))


class LogoutTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='logout@example.test',
            admission_number='LOGOUT01',
            phone='+254700000001',
            password='local-test-only-password',
            first_name='Logout',
            last_name='Test',
        )
        response = self.client.post('/api/auth/token/', {
            'email': self.user.email,
            'password': 'local-test-only-password',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.refresh = response.data['refresh']
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_logout_revokes_refresh_token(self):
        response = self.client.post('/api/users/logout/', {'refresh': self.refresh}, format='json')
        self.assertEqual(response.status_code, 205)
        self.client.credentials()
        response = self.client.post('/api/auth/token/refresh/', {'refresh': self.refresh}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_logout_requires_a_refresh_token(self):
        response = self.client.post('/api/users/logout/', {}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_logout_rejects_refresh_token_for_a_different_user(self):
        from rest_framework_simplejwt.tokens import RefreshToken

        other = User.objects.create_user(
            email='other@example.test',
            admission_number='LOGOUT02',
            phone='+254700000002',
            password='local-test-only-password',
            first_name='Other',
            last_name='Test',
        )
        other_refresh = str(RefreshToken.for_user(other))
        result = self.client.post('/api/users/logout/', {'refresh': other_refresh}, format='json')
        self.assertEqual(result.status_code, 400)
        self.client.credentials()
        result = self.client.post('/api/auth/token/refresh/', {'refresh': other_refresh}, format='json')
        self.assertEqual(result.status_code, 200)
