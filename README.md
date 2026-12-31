# Employee Management API

A Django REST Framework portfolio project demonstrating employee and department management, JWT authentication, and role-based access control.

## Implemented

### Authentication
- Public user registration with username, email, name, and password.
- Password validation using Django's configured password validators.
- New registrations are always assigned the Employee role; clients cannot self-assign Admin or Manager.
- JWT login, refresh, and token verification endpoints using Simple JWT.
- Authenticated current-user profile endpoint.
- Users can update their own first and last names; username, email, and role are read-only through the profile API.
- Starter role permission classes for Admin-only, Manager-or-Admin, and owner-or-Admin access.

### Roles
- `ADMIN`
- `MANAGER`
- `EMPLOYEE`

## API endpoints

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register/` | Public | Register an Employee account |
| POST | `/api/auth/token/` | Public | Obtain access and refresh JWTs |
| POST | `/api/auth/token/refresh/` | Public | Refresh an access token |
| POST | `/api/auth/token/verify/` | Public | Verify a token |
| GET | `/api/auth/me/` | Authenticated | View current user profile |
| PATCH | `/api/auth/me/` | Authenticated | Update first and last name |

### Register

```http
POST /api/auth/register/
Content-Type: application/json

{
  "username": "jane",
  "email": "jane@example.com",
  "first_name": "Jane",
  "last_name": "Doe",
  "password": "A-Strong-Passphrase-2026!"
}
```

### Login

```http
POST /api/auth/token/
Content-Type: application/json

{
  "username": "jane",
  "password": "A-Strong-Passphrase-2026!"
}
```

Use the returned access token on protected requests:

```http
Authorization: Bearer <access-token>
```

## Technology

- Python
- Django 5.2
- Django REST Framework
- Simple JWT
- PostgreSQL / SQLite
- Pytest

## Local setup

```bash
python -m venv venv
# Windows:
venv\\Scripts\\activate
# macOS/Linux:
source venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations accounts
python manage.py migrate
python manage.py check
pytest -v
python manage.py runserver
```

The default local database is SQLite. Set the `DATABASE_URL` environment variable to use PostgreSQL. Configure `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` through environment variables outside local development.

## Security notes

- Registration does not accept a role from the client.
- Role changes should be performed by trusted administrators, not through the self-service profile endpoint.
- Use HTTPS and a strong environment-provided secret key in production.
- This project is an independent portfolio implementation and contains no employer-owned code or data.

## Project status

Authentication foundation implemented. Employee and department management endpoints, expanded role enforcement, and further integration tests are next.
