from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import JobApplication
from .serializers import JobApplicationSerializer
from .filters import JobApplicationFilter


class JobApplicationViewSet(viewsets.ModelViewSet):

    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated]

    # Advanced filtering
    filterset_class = JobApplicationFilter

    # Search across these fields
    search_fields = [
        "company_name",
        "job_title",
        "location",
        "job_description",
    ]

    # Fields users can sort by
    ordering_fields = [
        "created_at",
        "updated_at",
        "applied_date",
        "company_name",
        "job_title",
        "salary_min",
        "salary_max",
        "status",
    ]

    # Default sorting
    ordering = ["-created_at"]

    def get_queryset(self):
        """
        Return only applications belonging to
        the currently authenticated user.
        """
        return JobApplication.objects.filter(
            user=self.request.user
        )

    def perform_create(self, serializer):
        """
        Automatically associate a new application
        with the currently authenticated user.
        """
        serializer.save(user=self.request.user)