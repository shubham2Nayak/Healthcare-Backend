from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from doctors.models import Doctor
from patients.models import Patient
from .models import PatientDoctorMapping


class MappingApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            name='Owner',
            email='mapping-owner@example.com',
            password='StrongPass123!',
        )
        self.other = User.objects.create_user(
            name='Other',
            email='mapping-other@example.com',
            password='StrongPass123!',
        )
        self.patient = Patient.objects.create(
            name='Mapped Patient',
            age=40,
            gender='male',
            address='Test Address',
            phone_number='555-0122',
            created_by=self.owner,
        )
        self.doctor = Doctor.objects.create(
            name='Dr. Jones',
            specialization='Neurology',
            contact_number='555-0133',
            email='jones@example.com',
            address='Clinic',
        )
        login = self.client.post(
            reverse('login'),
            {'email': 'mapping-owner@example.com', 'password': 'StrongPass123!'},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {login.data["access"]}'
        )

    def test_create_list_patient_and_delete_mapping(self):
        create = self.client.post(
            reverse('mapping-list-create'),
            {'patient': self.patient.id, 'doctor': self.doctor.id},
            format='json',
        )
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        mapping_id = create.data['id']

        duplicate = self.client.post(
            reverse('mapping-list-create'),
            {'patient': self.patient.id, 'doctor': self.doctor.id},
            format='json',
        )
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)

        patient_list = self.client.get(
            reverse('mapping-resource', kwargs={'resource_id': self.patient.id})
        )
        self.assertEqual(patient_list.status_code, status.HTTP_200_OK)
        self.assertEqual(len(patient_list.data), 1)

        delete = self.client.delete(
            reverse('mapping-resource', kwargs={'resource_id': mapping_id})
        )
        self.assertEqual(delete.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PatientDoctorMapping.objects.filter(id=mapping_id).exists())

    def test_other_user_cannot_create_or_delete_mapping(self):
        mapping = PatientDoctorMapping.objects.create(
            patient=self.patient,
            doctor=self.doctor,
        )
        other_login = self.client.post(
            reverse('login'),
            {'email': 'mapping-other@example.com', 'password': 'StrongPass123!'},
            format='json',
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {other_login.data["access"]}'
        )

        create = self.client.post(
            reverse('mapping-list-create'),
            {'patient': self.patient.id, 'doctor': self.doctor.id},
            format='json',
        )
        self.assertIn(
            create.status_code,
            (status.HTTP_400_BAD_REQUEST, status.HTTP_404_NOT_FOUND),
        )

        delete = self.client.delete(
            reverse('mapping-resource', kwargs={'resource_id': mapping.id})
        )
        self.assertEqual(delete.status_code, status.HTTP_404_NOT_FOUND)
