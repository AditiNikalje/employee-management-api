from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class EmployeeUserManager(UserManager):
    """Ensure Django superusers also receive the application admin role."""

    use_in_migrations = False

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", User.Role.ADMIN)
        return super().create_superuser(
            username=username,
            email=email,
            password=password,
            **extra_fields,
        )


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Manager"
        EMPLOYEE = "EMPLOYEE", "Employee"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE,
        db_index=True,
    )

    objects = EmployeeUserManager()

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
