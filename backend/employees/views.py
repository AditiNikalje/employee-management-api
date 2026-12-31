from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from backend.accounts.models import User
from backend.accounts.permissions import IsManagerOrAdmin
from .models import EmployeeProfile
from .permissions import EmployeeManagementPermission
from .serializers import EmployeeProfileSerializer


class EmployeeProfileViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeProfileSerializer
    permission_classes = (permissions.IsAuthenticated, EmployeeManagementPermission)
    queryset = EmployeeProfile.objects.select_related("user", "department", "department__manager")

    def get_permissions(self):
        if self.action == "create":
            return [permissions.IsAuthenticated(), IsManagerOrAdmin()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        queryset = self.queryset
        if user.role == User.Role.MANAGER:
            queryset = queryset.filter(department__manager=user)
        elif user.role == User.Role.EMPLOYEE:
            queryset = queryset.filter(user=user)
        else:
            queryset = queryset.all()

        department_id = self.request.query_params.get("department")
        status = self.request.query_params.get("status")
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        if status:
            queryset = queryset.filter(employment_status=status.upper())
        return queryset

    def perform_create(self, serializer):
        user = self.request.user
        if user.role not in (User.Role.ADMIN, User.Role.MANAGER):
            raise PermissionDenied("Only Admins and Managers can create employee profiles.")
        serializer.save()

    def perform_update(self, serializer):
        if self.request.user.role == User.Role.EMPLOYEE:
            raise PermissionDenied("Employees cannot update employee records.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role == User.Role.EMPLOYEE:
            raise PermissionDenied("Employees cannot delete employee records.")
        instance.delete()
