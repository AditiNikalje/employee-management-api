from rest_framework import permissions, viewsets
from rest_framework.exceptions import APIException, PermissionDenied

from backend.accounts.models import User
from backend.accounts.permissions import IsAdminRole
from .models import Department
from .serializers import DepartmentSerializer


class DepartmentHasEmployees(APIException):
    status_code = 409
    default_detail = "Cannot delete a department while employee profiles are assigned to it."
    default_code = "department_has_employees"


class DepartmentViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentSerializer
    queryset = Department.objects.select_related("manager").all()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsAdminRole()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return self.queryset
        if user.role == User.Role.MANAGER:
            return self.queryset.filter(manager=user)
        return self.queryset.none()

    def perform_destroy(self, instance):
        if instance.employees.exists():
            raise DepartmentHasEmployees()
        instance.delete()

    def perform_create(self, serializer):
        if self.request.user.role != User.Role.ADMIN:
            raise PermissionDenied("Only Admins can create departments.")
        serializer.save()
