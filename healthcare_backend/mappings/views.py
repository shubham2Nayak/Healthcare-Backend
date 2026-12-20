from django.db import IntegrityError
from rest_framework import permissions, status
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from doctors.models import Doctor
from patients.models import Patient
from .models import PatientDoctorMapping
from .serializers import MappingSerializer


class MappingListCreateView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self, request):
        return PatientDoctorMapping.objects.filter(patient__created_by=request.user)

    def get(self, request):
        return Response(MappingSerializer(self.get_queryset(request), many=True).data)

    def post(self, request):
        patient_id = request.data.get('patient')
        doctor_id = request.data.get('doctor')
        if not patient_id or not doctor_id:
            return Response(
                {'detail': 'Both patient and doctor are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        patient = get_object_or_404(Patient, id=patient_id, created_by=request.user)
        doctor = get_object_or_404(Doctor, id=doctor_id)

        if PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
            return Response(
                {'detail': 'This doctor is already assigned to the patient.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            mapping = PatientDoctorMapping.objects.create(patient=patient, doctor=doctor)
        except IntegrityError:
            return Response(
                {'detail': 'This doctor is already assigned to the patient.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            MappingSerializer(mapping).data,
            status=status.HTTP_201_CREATED,
        )


class MappingResourceView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, resource_id):
        patient = get_object_or_404(
            Patient,
            id=resource_id,
            created_by=request.user,
        )
        mappings = PatientDoctorMapping.objects.filter(patient=patient)
        return Response(MappingSerializer(mappings, many=True).data)

    def delete(self, request, resource_id):
        mapping = get_object_or_404(
            PatientDoctorMapping,
            id=resource_id,
            patient__created_by=request.user,
        )
        mapping.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
