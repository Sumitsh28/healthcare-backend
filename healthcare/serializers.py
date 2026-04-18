from rest_framework import serializers
from .models import Doctor, Patient, PatientDoctorMapping

class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ['id', 'name', 'specialty', 'created_at']

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ['id', 'name', 'age', 'contact_number', 'created_by', 'created_at']
        read_only_fields = ['created_by'] 

class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    doctor_details = DoctorSerializer(source='doctor', read_only=True)
    patient_name = serializers.CharField(source='patient.name', read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = ['id', 'patient', 'doctor', 'patient_name', 'doctor_details', 'assigned_by', 'created_at']
        read_only_fields = ['assigned_by']
        validators = []