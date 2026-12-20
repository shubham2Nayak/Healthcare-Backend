from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from .models import Patient


class PatientApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            name='Owner',
            email='owner@example.com',
            password='StrongPass123!',
        )
        self.other_user = User.objects.create_user(
            name='Other',
            email='other@example.com',
            password='StrongPass123!',
        )
        login = self.client.post(
            reverse('login'),
            {'email': 'owner@example.com', 'password': 'StrongPass123!'},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {login.data["access"]}'
        )

    def test_patient_crud_is_limited_to_owner(self):
        create = self.client.post(
            reverse('patient-list-create'),
            {
                'name': 'Patient One',
                'age': 35,
                'gender': 'female',
                'address': '123 Main Street',
                'phone_number': '555-0100',
            },
            format='json',
        )
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        patient_id = create.data['id']
        self.assertEqual(create.data['created_by'], self.user.id)

        detail = self.client.get(
            reverse('patient-detail', kwargs={'patient_id': patient_id})
        )
        self.assertEqual(detail.status_code, status.HTTP_200_OK)

        other_login = self.client.post(
            reverse('login'),
            {'email': 'other@example.com', 'password': 'StrongPass123!'},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {other_login.data["access"]}'
        )
        forbidden = self.client.get(
            reverse('patient-detail', kwargs={'patient_id': patient_id})
        )
        self.assertEqual(forbidden.status_code, status.HTTP_404_NOT_FOUND)

    def test_patient_list_requires_authentication(self):
        self.client.credentials()
        response = self.client.get(reverse('patient-list-create'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
