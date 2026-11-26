
from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("admin/", admin.site.urls),

    # Authentication endpoints
    path("api/auth/token/", obtain_auth_token),
    path("api/auth/", include("accounts.urls")),

    # Application and interview endpoints
    path("api/", include("applications.urls")),
    path("api/", include("interviews.urls")),

    # Dashboard endpoint
    path("api/dashboard/", include("dashboard.urls")),
]

