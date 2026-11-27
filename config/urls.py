from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("admin/", admin.site.urls),

    # API authentication
    path("api/auth/token/", obtain_auth_token),
    path("api/auth/", include("accounts.urls")),

    # Application and interview APIs
    path("api/", include("applications.urls")),
    path("api/", include("interviews.urls")),

    # Dashboard API
    path("api/dashboard/", include("dashboard.urls")),

    # Browser frontend
    path("", include("frontend.urls")),
]