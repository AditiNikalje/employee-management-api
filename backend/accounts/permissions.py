from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """Allow access only to users with the application Admin role."""

    message = "Admin role is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == request.user.Role.ADMIN
        )


class IsManagerOrAdmin(BasePermission):
    """Allow access to Managers and Admins."""

    message = "Manager or Admin role is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in (
                request.user.Role.MANAGER,
                request.user.Role.ADMIN,
            )
        )


class IsOwnerOrAdmin(BasePermission):
    """Allow object access to its owner or an Admin."""

    def has_object_permission(self, request, view, obj):
        return bool(
            request.user
            and request.user.is_authenticated
            and (
                request.user.role == request.user.Role.ADMIN
                or getattr(obj, "user_id", None) == request.user.id
            )
        )
