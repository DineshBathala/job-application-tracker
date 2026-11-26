
from django.db.models import Count
from django.utils import timezone

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from applications.models import JobApplication
from interviews.models import Interview


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        applications = JobApplication.objects.filter(user=user)

        interviews = Interview.objects.filter(
            application__user=user
        )

        # Application counts by status
        status_counts = {
            status: 0
            for status, label in JobApplication.Status.choices
        }

        actual_status_counts = (
            applications
            .values("status")
            .annotate(total=Count("id"))
        )

        for item in actual_status_counts:
            status_counts[item["status"]] = item["total"]

        total_applications = applications.count()

        # Response rate calculation
        responded_statuses = [
            JobApplication.Status.ASSESSMENT,
            JobApplication.Status.INTERVIEW,
            JobApplication.Status.OFFER,
            JobApplication.Status.REJECTED,
        ]

        response_eligible_statuses = [
            JobApplication.Status.APPLIED,
            *responded_statuses,
        ]

        eligible_applications = applications.filter(
            status__in=response_eligible_statuses
        ).count()

        responded_applications = applications.filter(
            status__in=responded_statuses
        ).count()

        response_rate = (
            round(
                responded_applications / eligible_applications * 100,
                2
            )
            if eligible_applications
            else 0.0
        )

        # Interview counts by status
        interview_status_counts = {
            status: 0
            for status, label in Interview.Status.choices
        }

        actual_interview_counts = (
            interviews
            .values("status")
            .annotate(total=Count("id"))
        )

        for item in actual_interview_counts:
            interview_status_counts[item["status"]] = item["total"]

        # Upcoming interviews
        upcoming_interviews = interviews.filter(
            scheduled_at__gte=timezone.now(),
            status__in=[
                Interview.Status.SCHEDULED,
                Interview.Status.RESCHEDULED,
            ],
        ).count()

        # Final dashboard response
        data = {
            "applications": {
                "total": total_applications,
                "by_status": status_counts,
                "offers": status_counts[
                    JobApplication.Status.OFFER
                ],
                "rejections": status_counts[
                    JobApplication.Status.REJECTED
                ],
            },
            "interviews": {
                "total": interviews.count(),
                "upcoming": upcoming_interviews,
                "completed": interview_status_counts[
                    Interview.Status.COMPLETED
                ],
                "by_status": interview_status_counts,
            },
            "response_rate": {
                "percentage": response_rate,
                "eligible_applications": eligible_applications,
                "responded_applications": responded_applications,
            },
        }

        return Response(data)
