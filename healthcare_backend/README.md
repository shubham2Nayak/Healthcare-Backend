# Healthcare Backend API

A REST API built with Django, Django REST Framework, PostgreSQL, and JWT authentication.

## Features

- Email-based registration and login
- JWT access and refresh tokens
- Authenticated patient CRUD operations
- Patient ownership restrictions
- Authenticated doctor CRUD operations
- Patient-to-doctor mapping with duplicate prevention
- Mapping ownership restrictions

## Setup

1. Create and activate the virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Configure PostgreSQL and update `.env`:

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True

DB_NAME=healthcare_db
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

4. Apply migrations:

```powershell
python manage.py migrate
```

5. Start the server:

```powershell
python manage.py runserver
```

## API Endpoints

The server root `/` returns a JSON overview of available API areas.

All endpoints except registration and login require:

```text
Authorization: Bearer <access_token>
```

### Authentication

- `POST /api/auth/register/`
- `POST /api/auth/login/`

### Patients

- `POST /api/patients/`
- `GET /api/patients/`
- `GET /api/patients/<id>/`
- `PUT /api/patients/<id>/`
- `PATCH /api/patients/<id>/`
- `DELETE /api/patients/<id>/`

### Doctors

- `POST /api/doctors/`
- `GET /api/doctors/`
- `GET /api/doctors/<id>/`
- `PUT /api/doctors/<id>/`
- `PATCH /api/doctors/<id>/`
- `DELETE /api/doctors/<id>/`

### Mappings

- `POST /api/mappings/`
- `GET /api/mappings/`
- `GET /api/mappings/<patient_id>/`
- `DELETE /api/mappings/<mapping_id>/`

## Verification

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test accounts patients doctors mappings
```
