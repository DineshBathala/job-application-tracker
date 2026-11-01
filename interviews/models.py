
from django.db import models


class Interview(models.Model):

    class InterviewType(models.TextChoices):
        PHONE = "PHONE", "Phone"
        VIDEO = "VIDEO", "Video"
        TECHNICAL = "TECHNICAL", "Technical"
        HR = "HR", "HR"
        ONSITE = "ONSITE", "On-site"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        RESCHEDULED = "RESCHEDULED", "Rescheduled"

    application = models.ForeignKey(
        "applications.JobApplication",
        on_delete=models.CASCADE,
        related_name="interviews"
    )

    interview_type = models.CharField(
        max_length=20,
        choices=InterviewType.choices,
        default=InterviewType.TECHNICAL
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED
    )

    scheduled_at = models.DateTimeField()

    interviewer_name = models.CharField(max_length=200, blank=True)
    meeting_link = models.URLField(blank=True)
    location = models.CharField(max_length=200, blank=True)

    notes = models.TextField(blank=True)
    feedback = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["scheduled_at"]
        indexes = [
            models.Index(fields=["application", "scheduled_at"]),
        ]

    def __str__(self):
        return f"{self.get_interview_type_display()} - {self.application}"