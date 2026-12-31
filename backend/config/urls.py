from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("backend.accounts.urls")),
    path("api/departments/", include("backend.departments.urls")),
    path("api/employees/", include("backend.employees.urls")),
]
