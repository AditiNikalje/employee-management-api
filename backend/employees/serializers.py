from rest_framework import serializers

from backend.accounts.models import User
from .models import EmployeeProfile


class EmployeeProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    first_name = serializers.CharField(write_only=True, required=False)
    last_name = serializers.CharField(write_only=True, required=False)
    email_address = serializers.EmailField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = EmployeeProfile
        fields = (
            "id", "user", "username", "email", "full_name",
            "first_name", "last_name", "email_address",
            "employee_code", "department", "job_title", "phone",
            "date_joined", "employment_status", "created_at", "updated_at",
        )
        read_only_fields = ("id", "username", "email", "full_name", "created_at", "updated_at")

    def validate_user(self, value):
        if value.role != User.Role.EMPLOYEE:
            raise serializers.ValidationError("Only Employee accounts can have an employee profile.")
        if self.instance and value.pk != self.instance.user_id:
            raise serializers.ValidationError("An employee profile cannot be reassigned to another user.")
        if hasattr(value, "employee_profile") and (
            not self.instance or value.employee_profile.pk != self.instance.pk
        ):
            raise serializers.ValidationError("This user already has an employee profile.")
        return value

    def validate_department(self, value):
        if not value.is_active:
            raise serializers.ValidationError("Employees cannot be assigned to an inactive department.")
        request = self.context.get("request")
        if request and request.user.role == User.Role.MANAGER and value.manager_id != request.user.id:
            raise serializers.ValidationError("Managers can assign employees only to their own department.")
        return value

    def validate(self, attrs):
        request = self.context.get("request")
        if request and request.user.role == User.Role.MANAGER:
            department = attrs.get("department", getattr(self.instance, "department", None))
            if department and department.manager_id != request.user.id:
                raise serializers.ValidationError({"department": "You cannot manage this department."})
        return attrs

    def validate_employee_code(self, value):
        return value.strip().upper()

    def create(self, validated_data):
        user = validated_data["user"]
        first_name = validated_data.pop("first_name", user.first_name)
        last_name = validated_data.pop("last_name", user.last_name)
        email = validated_data.pop("email_address", user.email)
        user.first_name = first_name
        user.last_name = last_name
        if email:
            user.email = email
        user.save(update_fields=("first_name", "last_name", "email"))
        return super().create(validated_data)

    def update(self, instance, validated_data):
        first_name = validated_data.pop("first_name", None)
        last_name = validated_data.pop("last_name", None)
        email = validated_data.pop("email_address", None)
        user = instance.user
        changed = []
        for field, value in (("first_name", first_name), ("last_name", last_name), ("email", email)):
            if value is not None:
                setattr(user, field, value)
                changed.append(field)
        if changed:
            user.save(update_fields=changed)
        return super().update(instance, validated_data)
