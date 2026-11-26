
from datetime import timedelta

from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from applications.models import JobApplication
from interviews.models import Interview


class DashboardStatsTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="dinesh",
            password="TestPassword123!"
        )

        self.other_user = User.objects.create_user(
            username="anotheruser",
            password="TestPassword123!"
        )

        self.client.force_authenticate(user=self.user)

        self.url = reverse("dashboard-stats")

    def create_application(self, company, application_status, user=None):
        return JobApplication.objects.create(
            user=user or self.user,
            company_name=company,
            job_title="Python Developer",
            status=application_status,
        )

    def test_dashboard_returns_application_statistics(self):
        self.create_application("Company A", JobApplication.Status.APPLIED)
        self.create_application("Company B", JobApplication.Status.INTERVIEW)
        self.create_application("Company C", JobApplication.Status.OFFER)
        self.create_application("Company D", JobApplication.Status.REJECTED)
        self.create_application("Company E", JobApplication.Status.SAVED)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        applications = response.data["applications"]

        self.assertEqual(applications["total"], 5)
        self.assertEqual(applications["offers"], 1)
        self.assertEqual(applications["rejections"], 1)

        self.assertEqual(applications["by_status"]["APPLIED"], 1)
        self.assertEqual(applications["by_status"]["SAVED"], 1)

    def test_dashboard_calculates_response_rate(self):
        self.create_application("Company A", JobApplication.Status.APPLIED)
        self.create_application("Company B", JobApplication.Status.INTERVIEW)
        self.create_application("Company C", JobApplication.Status.OFFER)
        self.create_application("Company D", JobApplication.Status.REJECTED)
        self.create_application("Company E", JobApplication.Status.SAVED)

        response = self.client.get(self.url)

        response_rate = response.data["response_rate"]

        self.assertEqual(response_rate["eligible_applications"], 4)
        self.assertEqual(response_rate["responded_applications"], 3)
        self.assertEqual(response_rate["percentage"], 75.0)

    def test_dashboard_returns_interview_statistics(self):
        application = self.create_application(
            "Company A",
            JobApplication.Status.INTERVIEW
        )

        Interview.objects.create(
            application=application,
            interview_type=Interview.InterviewType.TECHNICAL,
            status=Interview.Status.SCHEDULED,
            scheduled_at=timezone.now() + timedelta(days=2),
        )

        Interview.objects.create(
            application=application,
            interview_type=Interview.InterviewType.HR,
            status=Interview.Status.COMPLETED,
            scheduled_at=timezone.now() - timedelta(days=2),
        )

        response = self.client.get(self.url)

        interviews = response.data["interviews"]

        self.assertEqual(interviews["total"], 2)
        self.assertEqual(interviews["upcoming"], 1)
        self.assertEqual(interviews["completed"], 1)

    def test_dashboard_only_counts_current_users_data(self):
        self.create_application(
            "My Company",
            JobApplication.Status.APPLIED
        )

        self.create_application(
            "Other Company",
            JobApplication.Status.OFFER,
            user=self.other_user
        )

        response = self.client.get(self.url)

        applications = response.data["applications"]

        self.assertEqual(applications["total"], 1)
        self.assertEqual(applications["offers"], 0)

    def test_dashboard_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_dashboard_handles_empty_data(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["applications"]["total"], 0)
        self.assertEqual(response.data["interviews"]["total"], 0)
        self.assertEqual(
            response.data["response_rate"]["percentage"],
            0.0
        )
