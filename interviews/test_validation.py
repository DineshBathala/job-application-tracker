
from django.contrib.auth.models import User
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from applications.models import JobApplication
from interviews.models import Interview


class InterviewOwnershipValidationTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="interviewowner",
            password="StrongPass123"
        )

        self.other_user = User.objects.create_user(
            username="otherowner",
            password="StrongPass123"
        )

        self.application = JobApplication.objects.create(
            user=self.user,
            company_name="Google",
            job_title="Python Developer"
        )

        self.other_application = JobApplication.objects.create(
            user=self.other_user,
            company_name="Microsoft",
            job_title="AI Engineer"
        )

        self.client.force_authenticate(user=self.user)

    def test_user_can_create_interview_for_own_application(self):
        response = self.client.post(
            "/api/interviews/",
            {
                "application": self.application.id,
                "interview_type": "TECHNICAL",
                "status": "SCHEDULED",
                "scheduled_at": timezone.now().isoformat(),
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_user_cannot_select_another_users_application(self):
        response = self.client.post(
            "/api/interviews/",
            {
                "application": self.other_application.id,
                "interview_type": "TECHNICAL",
                "status": "SCHEDULED",
                "scheduled_at": timezone.now().isoformat(),
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_user_cannot_change_interview_to_another_users_application(self):
        interview = Interview.objects.create(
            application=self.application,
            interview_type="TECHNICAL",
            status="SCHEDULED",
            scheduled_at=timezone.now()
        )

        response = self.client.patch(
            f"/api/interviews/{interview.id}/",
            {
                "application": self.other_application.id
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
