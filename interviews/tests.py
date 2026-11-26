
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from applications.models import JobApplication
from interviews.models import Interview


class InterviewAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="interviewuser",
            password="StrongPass123"
        )

        self.other_user = User.objects.create_user(
            username="otherinterviewuser",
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

    def test_authenticated_user_can_create_interview(self):
        response = self.client.post(
            "/api/interviews/",
            {
                "application": self.application.id,
                "interview_type": "TECHNICAL",
                "status": "SCHEDULED",
                "scheduled_at": timezone.now().isoformat(),
                "interviewer_name": "Technical Interviewer"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_can_only_see_own_interviews(self):
        Interview.objects.create(
            application=self.application,
            interview_type="TECHNICAL",
            status="SCHEDULED",
            scheduled_at=timezone.now()
        )

        Interview.objects.create(
            application=self.other_application,
            interview_type="HR",
            status="SCHEDULED",
            scheduled_at=timezone.now()
        )

        response = self.client.get("/api/interviews/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_user_cannot_create_interview_for_another_users_application(self):
        response = self.client.post(
            "/api/interviews/",
            {
                "application": self.other_application.id,
                "interview_type": "TECHNICAL",
                "status": "SCHEDULED",
                "scheduled_at": timezone.now().isoformat()
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_access_another_users_interview(self):
        other_interview = Interview.objects.create(
            application=self.other_application,
            interview_type="TECHNICAL",
            status="SCHEDULED",
            scheduled_at=timezone.now()
        )

        response = self.client.get(
            f"/api/interviews/{other_interview.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthenticated_user_cannot_access_interviews(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/interviews/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
