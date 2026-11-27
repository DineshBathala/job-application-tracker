
from decimal import Decimal

from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase

from applications.models import JobApplication


class JobApplicationValidationTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="validationuser",
            password="StrongPass123"
        )

        self.client.force_authenticate(user=self.user)

        self.application_data = {
            "company_name": "Google",
            "job_title": "Python Developer",
            "location": "Bangalore",
            "status": "APPLIED",
            "employment_type": "FULL_TIME",
            "work_mode": "HYBRID",
            "salary_min": "800000",
            "salary_max": "1200000",
        }

    def create_application(self):
        return JobApplication.objects.create(
            user=self.user,
            company_name="Google",
            job_title="Python Developer",
            salary_min=Decimal("800000"),
            salary_max=Decimal("1200000"),
        )

    def test_negative_minimum_salary_rejected(self):
        data = self.application_data.copy()
        data["salary_min"] = "-1000"

        response = self.client.post(
            "/api/applications/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_negative_maximum_salary_rejected(self):
        data = self.application_data.copy()
        data["salary_max"] = "-1000"

        response = self.client.post(
            "/api/applications/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_maximum_salary_less_than_minimum_rejected(self):
        data = self.application_data.copy()
        data["salary_min"] = "1200000"
        data["salary_max"] = "800000"

        response = self.client.post(
            "/api/applications/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_partial_update_cannot_set_maximum_below_minimum(self):
        application = self.create_application()

        response = self.client.patch(
            f"/api/applications/{application.id}/",
            {
                "salary_max": "700000"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_partial_update_cannot_set_minimum_above_maximum(self):
        application = self.create_application()

        response = self.client.patch(
            f"/api/applications/{application.id}/",
            {
                "salary_min": "1500000"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_valid_salary_range_accepted(self):
        response = self.client.post(
            "/api/applications/",
            self.application_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
