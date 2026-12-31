from rest_framework.permissions import BasePermission

from backend.accounts.models import User


class EmployeeManagementPermission(BasePermission):
    message = "You do not have permission to manage this employee."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == User.Role.ADMIN:
            return True
        if user.role == User.Role.MANAGER:
            return obj.department.manager_id == user.id
        return obj.user_id == user.id and request.method in ("GET", "HEAD", "OPTIONS")
