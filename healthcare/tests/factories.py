# pyright: reportPrivateImportUsage=false
import factory
from django.contrib.auth import get_user_model
from healthcare.models import Doctor, Patient

User = get_user_model()

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True 
    
    name = factory.Faker('name')
    email = factory.Sequence(lambda n: f'user{n}@example.com')
    password = factory.PostGenerationMethodCall('set_password', 'password123')

class DoctorFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Doctor
    
    name = factory.Faker('name')
    specialty = factory.Iterator(['Cardiology', 'Neurology', 'Diagnostics'])

class PatientFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Patient
    
    name = factory.Faker('name')
    age = factory.Faker('random_int', min=1, max=100)
    contact_number = factory.Sequence(lambda n: f"555-010{n:03d}")
    created_by = factory.SubFactory(UserFactory)