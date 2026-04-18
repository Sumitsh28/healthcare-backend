from django.shortcuts import render

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError as DRFValidationError
from django.core.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from .models import Doctor, Patient, PatientDoctorMapping
from .serializers import DoctorSerializer, PatientSerializer, PatientDoctorMappingSerializer
from . import services

class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['specialty']
    search_fields = ['name']

class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    filter_backends = [SearchFilter]
    search_fields = ['name']

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class MappingViewSet(viewsets.ModelViewSet):
  
    queryset = PatientDoctorMapping.objects.select_related('patient', 'doctor', 'assigned_by')
    serializer_class = PatientDoctorMappingSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            mapping = services.assign_doctor_to_patient(
                patient=serializer.validated_data['patient'],
                doctor=serializer.validated_data['doctor'],
                assigned_by=request.user
            )
        except ValidationError as e:
            raise DRFValidationError({"detail": str(e.message)})
        
        response_serializer = self.get_serializer(mapping)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, pk=None, *args, **kwargs):
        
        mappings = self.get_queryset().filter(patient_id=pk)
        serializer = self.get_serializer(mappings, many=True)
        return Response(serializer.data)