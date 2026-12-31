from django.contrib import admin

from .models import EmployeeProfile


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("employee_code", "user", "department", "job_title", "employment_status")
    list_filter = ("department", "employment_status")
    search_fields = ("employee_code", "user__username", "user__email", "job_title")
