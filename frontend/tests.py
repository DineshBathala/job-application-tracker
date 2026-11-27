from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class FrontendAuthenticationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="Strong-Blue-River-92!"
        )

    def test_home_redirects_anonymous_user(self):
        response = self.client.get(reverse("home"))

        self.assertRedirects(
            response,
            reverse("login")
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "frontend/login.html"
        )

    def test_register_page_loads(self):
        response = self.client.get(reverse("register"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "frontend/register.html"
        )

    def test_user_can_login(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuser",
                "password": "Strong-Blue-River-92!"
            }
        )

        self.assertRedirects(
            response,
            reverse("home")
        )

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Welcome, testuser!")

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuser",
                "password": "WrongPassword123!"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Invalid username or password."
        )

    def test_user_can_register(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "Strong-Green-Mountain-83!"
            }
        )

        self.assertTrue(
            User.objects.filter(username="newuser").exists()
        )

        self.assertRedirects(
            response,
            reverse("home")
        )

    def test_duplicate_username_is_rejected(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "testuser",
                "email": "another@example.com",
                "password": "Strong-Green-Mountain-83!"
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            User.objects.filter(username="testuser").count(),
            1
        )

    def test_user_can_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertRedirects(
            response,
            reverse("login")
        )

        response = self.client.get(reverse("home"))

        self.assertRedirects(
            response,
            reverse("login")
        )

    def test_logout_rejects_get_request(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("logout"))

        self.assertEqual(response.status_code, 405)