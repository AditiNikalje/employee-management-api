from datetime import date

import pytest
from rest_framework.test import APIClient

from backend.accounts.models import User
from backend.departments.models import Department
from backend.employees.models import EmployeeProfile


@pytest.fixture
def users_and_department(db):
    admin = User.objects.create_user(
        username="adminuser", password="Admin-passphrase-2026!",
        role=User.Role.ADMIN, is_staff=True,
    )
    manager = User.objects.create_user(
        username="manageruser", password="Manager-passphrase-2026!",
        role=User.Role.MANAGER,
    )
    other_manager = User.objects.create_user(
        username="othermanager", password="Manager-passphrase-2026!",
        role=User.Role.MANAGER,
    )
    employee = User.objects.create_user(
        username="employeeuser", password="Employee-passphrase-2026!",
        role=User.Role.EMPLOYEE, first_name="Eve",
    )
    department = Department.objects.create(
        name="Engineering", code="ENG", manager=manager,
    )
    other_department = Department.objects.create(
        name="Operations", code="OPS", manager=other_manager,
    )
    profile = EmployeeProfile.objects.create(
        user=employee, employee_code="EMP-001", department=department,
        job_title="Developer", date_joined=date(2025, 1, 1),
    )
    return {
        "admin": admin, "manager": manager, "other_manager": other_manager,
        "employee": employee, "department": department,
        "other_department": other_department, "profile": profile,
    }


@pytest.mark.django_db
def test_admin_can_list_all_departments(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["admin"])
    response = client.get("/api/departments/")
    assert response.status_code == 200
    assert response.data["count"] == 2


@pytest.mark.django_db
def test_manager_only_sees_managed_department(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["manager"])
    response = client.get("/api/departments/")
    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["code"] == "ENG"


@pytest.mark.django_db
def test_employee_cannot_view_departments(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["employee"])
    response = client.get("/api/departments/")
    assert response.status_code == 200
    assert response.data["count"] == 0


@pytest.mark.django_db
def test_admin_can_create_department(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["admin"])
    response = client.post(
        "/api/departments/",
        {"name": "Finance", "code": "fin", "manager": users_and_department["other_manager"].id},
        format="json",
    )
    assert response.status_code == 201
    assert response.data["code"] == "FIN"


@pytest.mark.django_db
def test_manager_cannot_create_department(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["manager"])
    response = client.post(
        "/api/departments/",
        {"name": "New team", "code": "NEW", "manager": users_and_department["manager"].id},
        format="json",
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_manager_only_sees_employees_in_managed_department(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["manager"])
    response = client.get("/api/employees/")
    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["employee_code"] == "EMP-001"


@pytest.mark.django_db
def test_employee_only_sees_own_profile(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["employee"])
    response = client.get("/api/employees/")
    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["username"] == "employeeuser"


@pytest.mark.django_db
def test_employee_cannot_create_employee_profile(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["employee"])
    response = client.post("/api/employees/", {}, format="json")
    assert response.status_code == 403


@pytest.mark.django_db
def test_manager_cannot_access_another_department_employee(users_and_department):
    other_employee = User.objects.create_user(
        username="otheremployee", password="Employee-passphrase-2026!",
    )
    EmployeeProfile.objects.create(
        user=other_employee, employee_code="EMP-002",
        department=users_and_department["other_department"],
        job_title="Analyst", date_joined=date(2025, 2, 1),
    )
    client = APIClient()
    client.force_authenticate(users_and_department["manager"])
    response = client.get("/api/employees/")
    assert response.data["count"] == 1
    assert [item["employee_code"] for item in response.data["results"]] == ["EMP-001"]


@pytest.mark.django_db
def test_admin_can_create_employee_profile(users_and_department):
    new_user = User.objects.create_user(
        username="newhire", password="Employee-passphrase-2026!",
    )
    client = APIClient()
    client.force_authenticate(users_and_department["admin"])
    response = client.post(
        "/api/employees/",
        {
            "user": new_user.id,
            "employee_code": "EMP-003",
            "department": users_and_department["department"].id,
            "job_title": "QA Engineer",
            "date_joined": "2026-12-01",
        },
        format="json",
    )
    assert response.status_code == 201
    assert EmployeeProfile.objects.filter(employee_code="EMP-003").exists()


@pytest.mark.django_db
def test_manager_cannot_assign_employee_to_other_department(users_and_department):
    new_user = User.objects.create_user(
        username="newhire2", password="Employee-passphrase-2026!",
    )
    client = APIClient()
    client.force_authenticate(users_and_department["manager"])
    response = client.post(
        "/api/employees/",
        {
            "user": new_user.id,
            "employee_code": "EMP-004",
            "department": users_and_department["other_department"].id,
            "job_title": "QA Engineer",
            "date_joined": "2026-12-01",
        },
        format="json",
    )
    assert response.status_code == 400


@pytest.mark.django_db
def test_department_with_employees_cannot_be_deleted(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["admin"])
    response = client.delete(
        f"/api/departments/{users_and_department['department'].id}/"
    )
    assert response.status_code == 409
    assert Department.objects.filter(pk=users_and_department["department"].id).exists()


@pytest.mark.django_db
def test_admin_can_delete_empty_department(users_and_department):
    client = APIClient()
    client.force_authenticate(users_and_department["admin"])
    department = users_and_department["other_department"]
    response = client.delete(f"/api/departments/{department.id}/")
    assert response.status_code == 204
    assert not Department.objects.filter(pk=department.id).exists()


@pytest.mark.django_db
def test_manager_can_create_employee_in_managed_department(users_and_department):
    new_user = User.objects.create_user(
        username="managedhire", password="Employee-passphrase-2026!",
    )
    client = APIClient()
    client.force_authenticate(users_and_department["manager"])
    response = client.post(
        "/api/employees/",
        {
            "user": new_user.id,
            "employee_code": "emp-005",
            "department": users_and_department["department"].id,
            "job_title": "Developer",
            "date_joined": "2026-12-15",
        },
        format="json",
    )
    assert response.status_code == 201
    assert response.data["employee_code"] == "EMP-005"
