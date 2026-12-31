from django.urls import path
from rest_framework_simplejwt.views import TokenVerifyView

from .views import CurrentUserView, LoginView, LogoutView, RefreshTokenView, RegisterView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("token/", LoginView.as_view(), name="token-obtain-pair"),
    path("token/refresh/", RefreshTokenView.as_view(), name="token-refresh"),
    path("token/verify/", TokenVerifyView.as_view(), name="token-verify"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
]
