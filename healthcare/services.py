from django.core.exceptions import ValidationError
from .models import PatientDoctorMapping

def assign_doctor_to_patient(patient, doctor, assigned_by):
    """
    Business logic to assign a doctor to a patient.
    Prevents duplicate assignments.
    """
    if PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
        raise ValidationError("This doctor is already assigned to this patient.")
    
    mapping = PatientDoctorMapping.objects.create(
        patient=patient,
        doctor=doctor,
        assigned_by=assigned_by
    )
    return mapping