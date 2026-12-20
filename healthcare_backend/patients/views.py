from rest_framework import permissions, status
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        patients = Patient.objects.filter(created_by=request.user)
        return Response(PatientSerializer(patients, many=True).data)

    def post(self, request):
        serializer = PatientSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PatientDetailView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self, patient_id, user):
        return get_object_or_404(Patient, id=patient_id, created_by=user)

    def get(self, request, patient_id):
        patient = self.get_object(patient_id, request.user)
        return Response(PatientSerializer(patient).data)

    def put(self, request, patient_id):
        patient = self.get_object(patient_id, request.user)
        serializer = PatientSerializer(patient, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, patient_id):
        patient = self.get_object(patient_id, request.user)
        serializer = PatientSerializer(patient, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, patient_id):
        patient = self.get_object(patient_id, request.user)
        patient.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
