from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User


class AuthenticationApiTests(APITestCase):
    def test_api_root_returns_overview(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['name'], 'Healthcare Backend API')

    def test_register_and_login(self):
        register_response = self.client.post(
            reverse('register'),
            {
                'name': 'Test User',
                'email': 'test@example.com',
                'password': 'StrongPass123!',
            },
            format='json',
        )
        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='test@example.com').exists())

        login_response = self.client.post(
            reverse('login'),
            {
                'email': 'test@example.com',
                'password': 'StrongPass123!',
            },
            format='json',
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn('access', login_response.data)
        self.assertIn('refresh', login_response.data)

    def test_duplicate_registration_is_rejected(self):
        User.objects.create_user(
            name='Existing',
            email='existing@example.com',
            password='StrongPass123!',
        )
        response = self.client.post(
            reverse('register'),
            {
                'name': 'Duplicate',
                'email': 'existing@example.com',
                'password': 'StrongPass123!',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            reverse('login'),
            {
                'email': 'missing@example.com',
                'password': 'WrongPass123!',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
