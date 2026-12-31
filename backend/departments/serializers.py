from rest_framework import serializers

from .models import Department


class DepartmentSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source="manager.get_full_name", read_only=True)

    class Meta:
        model = Department
        fields = (
            "id", "name", "code", "description", "manager",
            "manager_name", "is_active", "created_at", "updated_at",
        )
        read_only_fields = ("id", "manager_name", "created_at", "updated_at")

    def validate_manager(self, value):
        if value.role != value.Role.MANAGER:
            raise serializers.ValidationError("Department manager must have the Manager role.")
        return value

    def validate_code(self, value):
        return value.strip().upper()
