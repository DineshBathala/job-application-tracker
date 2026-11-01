from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import JobApplication
from .serializers import JobApplicationSerializer


class JobApplicationViewSet(viewsets.ModelViewSet):

    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated]

    filterset_fields = [
        "status",
        "employment_type",
        "work_mode",
    ]

    search_fields = [
        "company_name",
        "job_title",
        "location",
    ]

    ordering_fields = [
        "created_at",
        "updated_at",
        "applied_date",
        "company_name",
    ]

    def get_queryset(self):
        return JobApplication.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)