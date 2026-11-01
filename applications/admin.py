from django.contrib import admin
from .models import JobApplication


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "company_name",
        "job_title",
        "status",
        "employment_type",
        "user",
        "created_at",
    )

    list_filter = ("status", "employment_type", "work_mode")
    search_fields = ("company_name", "job_title", "user__username")
    ordering = ("-created_at",)
