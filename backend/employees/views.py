from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from backend.accounts.models import User
from .models import EmployeeProfile
from .permissions import EmployeeManagementPermission
from .serializers import EmployeeProfileSerializer


class EmployeeProfileViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeProfileSerializer
    permission_classes = (permissions.IsAuthenticated, EmployeeManagementPermission)
    queryset = EmployeeProfile.objects.select_related("user", "department", "department__manager")

    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return self.queryset
        if user.role == User.Role.MANAGER:
            return self.queryset.filter(department__manager=user)
        return self.queryset.filter(user=user)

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
