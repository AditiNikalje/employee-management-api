from django.conf import settings


def test_rest_framework_uses_jwt_authentication():
    authentication_classes = settings.REST_FRAMEWORK[
        "DEFAULT_AUTHENTICATION_CLASSES"
    ]
    assert "rest_framework_simplejwt.authentication.JWTAuthentication" in (
        authentication_classes
    )


def test_authenticated_access_is_the_default():
    permission_classes = settings.REST_FRAMEWORK["DEFAULT_PERMISSION_CLASSES"]
    assert "rest_framework.permissions.IsAuthenticated" in permission_classes
