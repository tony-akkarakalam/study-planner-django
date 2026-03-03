from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse


class AccountsTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()

    def test_profile_auto_created_on_user_create(self):
        user = User.objects.create_user(username="auto_profile_user", password="StrongPass123!")
        self.assertTrue(hasattr(user, "profile"))

    def test_register_view_creates_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_register_rejects_duplicate_email(self):
        User.objects.create_user(username="existing", email="same@example.com", password="StrongPass123!")
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "otheruser",
                "email": "same@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already registered")
        self.assertFalse(User.objects.filter(username="otheruser").exists())

    def test_register_rejects_invalid_username(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "bad user",
                "email": "baduser@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "letters, numbers, and underscores")

    def test_login_with_email(self):
        user = User.objects.create_user(username="mailuser", email="mail@example.com", password="StrongPass123!")
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "mail@example.com",
                "password": "StrongPass123!",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertEqual(response.wsgi_request.user.pk, user.pk)

    def test_login_lockout_after_repeated_failures(self):
        User.objects.create_user(username="lockuser", password="StrongPass123!")
        login_url = reverse("accounts:login")

        for _ in range(5):
            response = self.client.post(login_url, {"username": "lockuser", "password": "wrong-pass"})
            self.assertEqual(response.status_code, 200)

        locked_response = self.client.post(
            login_url,
            {"username": "lockuser", "password": "StrongPass123!"},
        )
        self.assertEqual(locked_response.status_code, 200)
        self.assertContains(locked_response, "Too many failed attempts")

    def test_toggle_theme_requires_login(self):
        response = self.client.post(
            reverse("accounts:toggle_theme"),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 302)

    def test_toggle_theme_ajax(self):
        user = User.objects.create_user(username="themeuser", password="StrongPass123!")
        self.client.login(username="themeuser", password="StrongPass123!")

        before = user.profile.dark_mode_enabled
        response = self.client.post(
            reverse("accounts:toggle_theme"),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)

        user.refresh_from_db()
        self.assertNotEqual(before, user.profile.dark_mode_enabled)
