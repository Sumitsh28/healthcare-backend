# 🏥 Healthcare Backend API

A robust, production ready backend system for a healthcare application, built with Django, Django REST Framework (DRF), and PostgreSQL. This system allows users to securely register, log in via JWT, and manage patient and doctor records with strict role-based access control.

## ✨ Key Features & Architectural Highlights

- **Service Layer Architecture:** Business logic (like preventing duplicate patient-doctor mappings) is extracted from views/serializers into a dedicated `services.py` file, ensuring high testability and keeping views "thin".
- **Query Optimization:** Solved the N+1 query problem using `.select_related()` and `.prefetch_related()` within DRF ViewSets to minimize database hits.
- **Soft Deletes & Audit Trails:** Implemented an abstract `TimeStampedModel` (for `created_at`/`updated_at` tracking) and a `SoftDeleteModel`. Deleting a patient or doctor safely archives the record instead of destroying data permanently.
- **Automated Testing:** Comprehensive test suite built with `pytest` and `factory_boy` for dynamic data generation, bypassing the need for brittle JSON fixtures.
- **Interactive API Docs:** Auto-generated OpenAPI (Swagger) documentation via `drf-spectacular`.
- **DevOps Ready:** Fully containerized with Docker and `docker-compose` for instantaneous setup without local virtual environment pollution.

Here is the exact Markdown you can copy and paste directly into your `README.md` file.

I recommend pasting this section right below the **"✨ Key Features & Architectural Highlights"** section and above the **"🛠️ Tech Stack"** section.

### Database Entity-Relationship Diagram (ERD)

This illustrates the PostgreSQL schema, including foreign key relations and soft-delete capabilities across the domain models.

```mermaid
erDiagram
    USER {
        int id PK
        string name
        string email UK "Unique"
        string password "Hashed"
    }

    PATIENT {
        int id PK
        int created_by_id FK "Refs User"
        string name
        int age
        string contact_number
        boolean is_deleted "Soft Delete"
        datetime created_at
    }

    DOCTOR {
        int id PK
        string name
        string specialty
        boolean is_deleted "Soft Delete"
        datetime created_at
    }

    PATIENT_DOCTOR_MAPPING {
        int id PK
        int patient_id FK "Refs Patient"
        int doctor_id FK "Refs Doctor"
        int assigned_by_id FK "Refs User"
        boolean is_deleted "Soft Delete"
        datetime created_at
    }

    USER ||--o{ PATIENT : "creates"
    USER ||--o{ PATIENT_DOCTOR_MAPPING : "assigns"
    PATIENT ||--o{ PATIENT_DOCTOR_MAPPING : "mapped via"
    DOCTOR ||--o{ PATIENT_DOCTOR_MAPPING : "mapped via"
```

### Service Layer Request Flow

```mermaid
sequenceDiagram
    actor Client
    participant API as DRF ViewSet
    participant Serializer as DRF Serializer
    participant Service as services.py
    participant DB as PostgreSQL

    Client->>API: POST /api/mappings/ {patient: 1, doctor: 1}
    Note over Client,API: Includes JWT Bearer Token

    API->>Serializer: Validate Input Data
    alt Invalid Data
        Serializer-->>Client: 400 Bad Request
    else Valid Data
        Serializer->>API: Validated Data
        API->>Service: assign_doctor_to_patient()

        Service->>DB: Check for existing mapping
        DB-->>Service: Exists / Does Not Exist

        alt Mapping Already Exists
            Service-->>API: Raises ValidationError
            API-->>Client: 400 "Doctor already assigned"
        else Is Unique
            Service->>DB: Create PatientDoctorMapping
            DB-->>Service: Returned Instance
            Service-->>API: Mapping Object
            API-->>Client: 201 Created (JSON Response)
        end
    end
```

---

## 🛠️ Tech Stack

- **Framework:** Django 5.0+, Django REST Framework (DRF)
- **Database:** PostgreSQL 15
- **Authentication:** JSON Web Tokens (JWT) via `djangorestframework-simplejwt`
- **Testing:** Pytest, pytest-django, factory_boy
- **Documentation:** Swagger UI (drf-spectacular)
- **Environment Management:** django-environ

---

## 🚀 Quick Start (Docker)

The easiest way to run this application is using Docker. You do not need to install Python or PostgreSQL locally.

### 1. Clone & Configure

```bash
git clone <your-repository-url>
cd healthcare-backend
cp .env.example .env
```

_(Note: You can leave the default values in `.env` for local testing)._

### 2. Build and Start the Containers

```bash
docker-compose up -d --build
```

### 3. Run Database Migrations

```bash
docker-compose exec web python manage.py migrate
```

The API is now running locally at: **http://localhost:8000**

---

## 📖 API Documentation (Swagger UI)

Once the application is running, you can interact with all endpoints directly through your web browser via the auto-generated Swagger interface:

- **Swagger UI:** [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)
- **OpenAPI Schema:** [http://localhost:8000/api/schema/](http://localhost:8000/api/schema/)

---

## 🧪 Testing

This project includes a robust automated test suite, as well as an end-to-end Bash script for manual endpoint verification.

### Option A: Run the Pytest Suite

To run the automated unit and integration tests (which utilize `factory_boy` for mock data):

```bash
docker-compose exec web pytest
```

### Option B: Run the End-to-End Bash Script

We have included a `test_api.sh` script that automatically registers a user, logs in, creates records, assigns a doctor to a patient, queries them, and finally deletes them.

```bash
chmod +x test_api.sh
./test_api.sh
```

---

## 🗺️ API Endpoints Summary

### Authentication APIs

- `POST /api/auth/register/` - Register a new user.
- `POST /api/auth/login/` - Log in and receive access/refresh JWTs.

### Patient Management APIs (Requires JWT)

- `POST /api/patients/` - Add a new patient.
- `GET /api/patients/` - Retrieve all patients _created by the authenticated user_.
- `GET /api/patients/<id>/` - Get details of a specific patient.
- `PUT /api/patients/<id>/` - Update patient details.
- `DELETE /api/patients/<id>/` - Soft-delete a patient.

### Doctor Management APIs (Requires JWT)

- `POST /api/doctors/` - Add a new doctor.
- `GET /api/doctors/` - Retrieve all doctors.
- `GET /api/doctors/<id>/` - Get details of a specific doctor.
- `PUT /api/doctors/<id>/` - Update doctor details.
- `DELETE /api/doctors/<id>/` - Soft-delete a doctor.

### Patient-Doctor Mapping APIs (Requires JWT)

- `POST /api/mappings/` - Assign a doctor to a patient (prevents duplicates).
- `GET /api/mappings/` - Retrieve all mappings.
- `GET /api/mappings/<patient_id>/` - Get all doctors assigned to a specific patient.
- `DELETE /api/mappings/<id>/` - Remove a doctor from a patient.

---

## 📂 Project Structure

```text
.
├── accounts/               # Custom User model and Authentication endpoints
├── core/                   # Main Django settings and URL routing
├── healthcare/             # Domain logic (Patients, Doctors, Mappings)
│   ├── models.py           # Database schema (includes TimeStamped/SoftDelete base models)
│   ├── services.py         # Business logic layer (Thin views, Fat services)
│   ├── views.py            # DRF ViewSets
│   └── tests/              # Pytest suite and Factory Boy generators
├── test_api.sh             # E2E Bash testing script
├── docker-compose.yml      # Container orchestration
└── Dockerfile              # Python environment setup
```
