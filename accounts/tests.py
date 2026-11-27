
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase


class UserRegistrationTests(APITestCase):

    def test_user_registration(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "StrongPass123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

        user = User.objects.get(username="newuser")
        self.assertTrue(user.check_password("StrongPass123"))

    def test_duplicate_username_rejected(self):
        User.objects.create_user(
            username="existinguser",
            password="StrongPass123"
        )

        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "existinguser",
                "email": "another@example.com",
                "password": "AnotherPass123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_short_password_rejected(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "shortpassuser",
                "email": "short@example.com",
                "password": "123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registered_user_can_obtain_token(self):
        User.objects.create_user(
            username="tokenuser",
            password="StrongPass123"
        )

        response = self.client.post(
            "/api/auth/token/",
            {
                "username": "tokenuser",
                "password": "StrongPass123"
            },
            format="json"
        )
    

    def test_common_password_rejected(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "commonpassuser",
                "email": "common@example.com",
                "password": "password123"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_numeric_only_password_rejected(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "numericpassuser",
                "email": "numeric@example.com",
                "password": "12345678"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        



