
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase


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

    def test_authenticated_user_can_create_application(self):
        response = self.client.post(
            "/api/applications/",
            self.application_data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_can_only_see_own_applications(self):
        from applications.models import JobApplication

        JobApplication.objects.create(
            user=self.user,
            company_name="Google",
            job_title="Python Developer"
        )

        JobApplication.objects.create(
            user=self.other_user,
            company_name="Microsoft",
            job_title="AI Engineer"
        )

        response = self.client.get("/api/applications/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["company_name"],
            "Google"
        )

    def test_user_cannot_access_another_users_application(self):
        from applications.models import JobApplication

        other_application = JobApplication.objects.create(
            user=self.other_user,
            company_name="Microsoft",
            job_title="AI Engineer"
        )

        response = self.client.get(
            f"/api/applications/{other_application.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_update_own_application(self):
        from applications.models import JobApplication

        application = JobApplication.objects.create(
            user=self.user,
            company_name="Google",
            job_title="Python Developer"
        )

        response = self.client.patch(
            f"/api/applications/{application.id}/",
            {"status": "INTERVIEW"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_can_delete_own_application(self):
        from applications.models import JobApplication

        application = JobApplication.objects.create(
            user=self.user,
            company_name="Google",
            job_title="Python Developer"
        )

        response = self.client.delete(
            f"/api/applications/{application.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_unauthenticated_user_cannot_access_applications(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/applications/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
