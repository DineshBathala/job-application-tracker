from django.contrib import admin
from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = (
        "application",
        "interview_type",
        "status",
        "scheduled_at",
    )

    list_filter = ("interview_type", "status")
    search_fields = (
        "application__company_name",
        "application__job_title",
        "interviewer_name",
    )
    ordering = ("scheduled_at",)
