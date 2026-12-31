# Employee Management API

A portfolio-grade REST API built with Django REST Framework. It demonstrates JWT authentication, employee and department management, and role-based access control (RBAC).

## Features

### Authentication and accounts
- User registration with Django password validation.
- Public registration always creates an Employee account; clients cannot self-assign Admin or Manager.
- JWT access and refresh tokens, refresh rotation with blacklist, logout, and token verification.
- Role and username claims included in JWTs.
- Authenticated current-user profile endpoint.
- Django Admin support for trusted account and role administration.

### Employee management
- Create, read, update, and delete employee profiles.
- Employee code, department, job title, phone, joining date, and employment status.
- Employee list can be filtered by department and employment status.
- Registration creates the user account; an Admin or eligible Manager creates the employee profile.

### Department management
- Create, read, update, and delete departments.
- Unique department name and code.
- Every department has a Manager account.
- Department manager must have the Manager role.

### Role-based access control

| Action | Admin | Manager | Employee |
|---|---|---|---|
| View all departments | Yes | No | No |
| View own managed department | Yes | Yes | No |
| Create/update/delete departments | Yes | No | No |
| View all employee profiles | Yes | No | No |
| View employees in managed department | Yes | Yes | No |
| View own employee profile | Yes | Yes | Yes |
| Create employee profiles | Yes | Yes, in own department | No |
| Update/delete employee profiles | Yes | Yes, in own department | No |
| Register an account | Public | Public | Public |

Managers are restricted at the queryset and object-permission layers to departments they manage. Employees can only see their own profile. Role changes are not exposed through self-service APIs.

## API endpoints

### Authentication

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | /api/auth/register/ | Public | Register an Employee account |
| POST | /api/auth/token/ | Public | Obtain JWT access and refresh tokens |
| POST | /api/auth/token/refresh/ | Public | Refresh access token |
| POST | /api/auth/token/verify/ | Public | Verify a token |
| POST | /api/auth/logout/ | Authenticated | Blacklist the supplied refresh token |
| GET | /api/auth/me/ | Authenticated | Get current account |
| PATCH | /api/auth/me/ | Authenticated | Update first and last name |

### Departments

| Method | Endpoint | Access |
|---|---|---|
| GET | /api/departments/ | Admin / Manager (own department only) |
| POST | /api/departments/ | Admin |
| GET | /api/departments/{id}/ | Admin / Manager (own department only) |
| PUT/PATCH | /api/departments/{id}/ | Admin |
| DELETE | /api/departments/{id}/ | Admin (409 if employees are assigned) |

### Employees

| Method | Endpoint | Access |
|---|---|---|
| GET | /api/employees/ | Admin / Manager (own department) / Employee (own profile) |
| POST | /api/employees/ | Admin / Manager (own department) |
| GET | /api/employees/{id}/ | Based on role scope |
| PUT/PATCH | /api/employees/{id}/ | Admin / Manager (own department) |
| DELETE | /api/employees/{id}/ | Admin / Manager (own department) |

Employee list filters:
- GET /api/employees/?department=1
- GET /api/employees/?status=ACTIVE

List endpoints use page-number pagination (20 records per page).

## Example requests

### Register

POST /api/auth/register/ with JSON body:

    {
      "username": "jane",
      "email": "jane@example.com",
      "first_name": "Jane",
      "last_name": "Doe",
      "password": "A-Strong-Passphrase-2026!"
    }

### Login

POST /api/auth/token/ with username and password. Use the returned access token in the Authorization header:

    Authorization: Bearer <access-token>

### Create a department (Admin)

POST /api/departments/:

    {
      "name": "Engineering",
      "code": "ENG",
      "description": "Product engineering team",
      "manager": 2,
      "is_active": true
    }

The manager ID must belong to an account with the Manager role.

### Create an employee profile (Admin or department Manager)

POST /api/employees/:

    {
      "user": 3,
      "employee_code": "EMP-001",
      "department": 1,
      "job_title": "Backend Developer",
      "phone": "+91-9000000000",
      "date_joined": "2026-01-15",
      "employment_status": "ACTIVE"
    }

The user must already have registered and must have the Employee role. A Manager can assign the profile only to the Manager's own department.

## Data model

- User: Django custom user with application role (ADMIN, MANAGER, EMPLOYEE).
- Department: unique name and code, managed by one Manager account.
- EmployeeProfile: one-to-one relation to a User and foreign key to a Department.

## Local setup

Requirements: Python 3.11+.

    git clone https://github.com/AditiNikalje/employee-management-api.git
    cd employee-management-api

    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # macOS/Linux:
    source venv/bin/activate

    python -m pip install --upgrade pip
    pip install -r requirements.txt

    python manage.py migrate
    python manage.py check
    pytest -v
    python manage.py runserver

API base URL: http://127.0.0.1:8000/

### Create the first Admin

    python manage.py createsuperuser

The custom user manager assigns the Admin role to superusers. Use Django Admin at /admin/ to create Manager accounts, then create departments and assign their managers.

### PostgreSQL

SQLite is the default for local development. To use PostgreSQL, set DATABASE_URL in the environment, for example:

    DATABASE_URL=postgresql://db_user:db_password@localhost:5432/employee_management

Also set a strong SECRET_KEY, DEBUG=False, and an appropriate comma-separated ALLOWED_HOSTS value for non-local environments. The application reads environment variables directly; .env.example is a reference template, not an automatically loaded file.

## Postman collection

Import docs/postman/employee-management-api.postman_collection.json into Postman. Set the collection variables for manager_user_id and employee_user_id after creating those accounts through Django Admin or registration. Run the Admin login before using department and employee write requests. The collection saves access and refresh tokens after login and refresh.

## Testing

The test suite covers:
- Registration, password validation, JWT login and refresh.
- Authenticated profile access and prevention of self-role escalation.
- Department visibility and Admin-only department writes.
- Employee visibility by role and department.
- Employee profile creation and cross-department access restrictions.

GitHub Actions runs migration consistency checks, Django system checks, migrations, and pytest on pushes and pull requests to main.

## Security and project scope

- Public registration cannot assign privileged roles.
- Profile self-service cannot change role, username, or email.
- Manager querysets are scoped to their own department.
- Access tokens are short-lived; refresh tokens rotate and are blacklisted on logout or after rotation.
- Use HTTPS, a production secret key, secure database credentials, and an appropriately configured host allowlist in production.

This is an independent portfolio project and contains no employer-owned code or data. It is not deployed; local and CI test results should be checked before describing it as production-ready.
