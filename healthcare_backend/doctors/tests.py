from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class DoctorApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            name='Doctor Admin',
            email='admin@example.com',
            password='StrongPass123!',
        )
        login = self.client.post(
            reverse('login'),
            {'email': 'admin@example.com', 'password': 'StrongPass123!'},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {login.data["access"]}'
        )

    def test_doctor_crud(self):
        create = self.client.post(
            reverse('doctor-list-create'),
            {
                'name': 'Dr. Smith',
                'specialization': 'Cardiology',
                'contact_number': '555-0111',
                'email': 'smith@example.com',
                'address': 'Health Center',
            },
            format='json',
        )
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        doctor_id = create.data['id']

        list_response = self.client.get(reverse('doctor-list-create'))
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_response.data), 1)

        detail = self.client.get(
            reverse('doctor-detail', kwargs={'doctor_id': doctor_id})
        )
        self.assertEqual(detail.status_code, status.HTTP_200_OK)

        delete = self.client.delete(
            reverse('doctor-detail', kwargs={'doctor_id': doctor_id})
        )
        self.assertEqual(delete.status_code, status.HTTP_204_NO_CONTENT)
