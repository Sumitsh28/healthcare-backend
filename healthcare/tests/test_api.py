import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from .factories import UserFactory, DoctorFactory, PatientFactory
from healthcare.models import Doctor, Patient, PatientDoctorMapping

pytestmark = pytest.mark.django_db

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def authenticated_client(api_client):
    user = UserFactory()
    api_client.force_authenticate(user=user)
    return api_client, user

def test_create_doctor_authenticated(authenticated_client):
    client, user = authenticated_client
    url = reverse('doctor-list') 
    data = {'name': 'Gregory House', 'specialty': 'Diagnostics'}
    
    response = client.post(url, data)
    
    assert response.status_code == status.HTTP_201_CREATED
    assert Doctor.objects.count() == 1
    assert Doctor.objects.get().name == 'Gregory House'

def test_unauthenticated_user_cannot_create_doctor(api_client):
    url = reverse('doctor-list')
    data = {'name': 'Gregory House', 'specialty': 'Diagnostics'}
    
    response = api_client.post(url, data)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_patient_queryset_isolation(authenticated_client):
    client, user = authenticated_client
    
    PatientFactory(created_by=user)
    other_user = UserFactory()
    PatientFactory(created_by=other_user)
    
    url = reverse('patient-list')
    response = client.get(url)
    
    assert response.status_code == status.HTTP_200_OK
    assert response.data['count'] == 1 

def test_prevent_duplicate_mapping(authenticated_client):
    client, user = authenticated_client
    patient = PatientFactory(created_by=user)
    doctor = DoctorFactory()
    
    url = reverse('mapping-list')
    data = {'patient': patient.id, 'doctor': doctor.id}
    
    response1 = client.post(url, data)
    assert response1.status_code == status.HTTP_201_CREATED
    
    response2 = client.post(url, data)
    assert response2.status_code == status.HTTP_400_BAD_REQUEST
    assert 'This doctor is already assigned to this patient' in str(response2.data)