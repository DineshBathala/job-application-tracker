from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase

from applications.models import JobApplication


class JobApplicationAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="user1",
            password="StrongPass123"
        )

        self.other_user = User.objects.create_user(
            username="user2",
            password="StrongPass123"
        )

        self.client.force_authenticate(user=self.user)

        self.application_data = {
            "company_name": "Google",
            "job_title": "Python Developer",
            "location": "Bangalore",
            "status": "APPLIED",
            "employment_type": "FULL_TIME",
            "work_mode": "HYBRID"
        }

    def create_application(self, **kwargs):
        data = {
            "user": self.user,
            "company_name": "Google",
            "job_title": "Python Developer",
            "location": "Bangalore",
            "status": "APPLIED",
            "employment_type": "FULL_TIME",
            "work_mode": "HYBRID",
            "salary_min": Decimal("800000"),
            "salary_max": Decimal("1200000"),
            "applied_date": date(2026, 11, 10),
        }

        data.update(kwargs)

        return JobApplication.objects.create(**data)

    # --------------------------------------------------
    # CREATE
    # --------------------------------------------------

    def test_authenticated_user_can_create_application(self):
        response = self.client.post(
            "/api/applications/",
            self.application_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    # --------------------------------------------------
    # USER DATA ISOLATION
    # --------------------------------------------------

    def test_user_can_only_see_own_applications(self):
        self.create_application()

        JobApplication.objects.create(
            user=self.other_user,
            company_name="Microsoft",
            job_title="AI Engineer"
        )

        response = self.client.get("/api/applications/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["company_name"],
            "Google"
        )

    def test_user_cannot_access_another_users_application(self):
        other_application = JobApplication.objects.create(
            user=self.other_user,
            company_name="Microsoft",
            job_title="AI Engineer"
        )

        response = self.client.get(
            f"/api/applications/{other_application.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # --------------------------------------------------
    # UPDATE AND DELETE
    # --------------------------------------------------

    def test_user_can_update_own_application(self):
        application = self.create_application()

        response = self.client.patch(
            f"/api/applications/{application.id}/",
            {"status": "INTERVIEW"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_user_can_delete_own_application(self):
        application = self.create_application()

        response = self.client.delete(
            f"/api/applications/{application.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

    def test_unauthenticated_user_cannot_access_applications(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/applications/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # --------------------------------------------------
    # FILTERING
    # --------------------------------------------------

    def test_filter_by_status(self):
        self.create_application(status="APPLIED")
        self.create_application(
            company_name="Microsoft",
            status="INTERVIEW"
        )

        response = self.client.get(
            "/api/applications/?status=INTERVIEW"
        )

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["status"],
            "INTERVIEW"
        )

    def test_filter_by_company(self):
        self.create_application(company_name="Google")
        self.create_application(company_name="Microsoft")

        response = self.client.get(
            "/api/applications/?company=goog"
        )

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["company_name"],
            "Google"
        )

    def test_filter_by_location(self):
        self.create_application(location="Bangalore")
        self.create_application(
            company_name="Microsoft",
            location="Hyderabad"
        )

        response = self.client.get(
            "/api/applications/?location=bang"
        )

        self.assertEqual(response.data["count"], 1)

    def test_filter_by_date_range(self):
        # Application outside the requested date range
        self.create_application(
            company_name="Google",
            applied_date=date(2026, 11, 10)
        )

        # Application inside the requested date range
        self.create_application(
            company_name="Microsoft",
            applied_date=date(2026, 11, 20)
        )

        response = self.client.get(
            "/api/applications/"
            "?date_from=2026-11-15"
            "&date_to=2026-11-25"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["company_name"],
            "Microsoft"
        )
    def test_filter_by_minimum_salary(self):
        self.create_application(
            salary_min=Decimal("800000"),
            salary_max=Decimal("1200000")
        )

        self.create_application(
            company_name="Startup",
            salary_min=Decimal("400000"),
            salary_max=Decimal("700000")
        )

        response = self.client.get(
            "/api/applications/?min_salary=1000000"
        )

        self.assertEqual(response.data["count"], 1)

    def test_filter_by_maximum_salary(self):
        self.create_application(
            salary_min=Decimal("800000"),
            salary_max=Decimal("1200000")
        )

        self.create_application(
            company_name="Startup",
            salary_min=Decimal("400000"),
            salary_max=Decimal("700000")
        )

        response = self.client.get(
            "/api/applications/?max_salary=750000"
        )

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["company_name"],
            "Startup"
        )

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    def test_search_by_job_title(self):
        self.create_application(
            job_title="Python Developer"
        )

        self.create_application(
            company_name="Microsoft",
            job_title="Data Scientist"
        )

        response = self.client.get(
            "/api/applications/?search=Python"
        )

        self.assertEqual(response.data["count"], 1)

    # --------------------------------------------------
    # ORDERING
    # --------------------------------------------------

    def test_ordering_by_company_name(self):
        self.create_application(company_name="Google")

        self.create_application(
            company_name="Amazon"
        )

        response = self.client.get(
            "/api/applications/?ordering=company_name"
        )

        companies = [
            item["company_name"]
            for item in response.data["results"]
        ]

        self.assertEqual(
            companies,
            ["Amazon", "Google"]
        )

    # --------------------------------------------------
    # PAGINATION
    # --------------------------------------------------

    def test_pagination_is_enabled(self):
        for index in range(12):
            self.create_application(
                company_name=f"Company {index}"
            )

        response = self.client.get("/api/applications/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 12)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])