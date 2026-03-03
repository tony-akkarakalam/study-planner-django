from datetime import date, time

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from planner.models import StudySession, Subject, Task


class DashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="dashuser",
            password="StrongPass123!",
            email="dash@example.com",
        )
        self.client = Client()
        self.client.login(username="dashuser", password="StrongPass123!")
        self.subject = Subject.objects.create(user=self.user, name="Math", color_tag="#0f766e")

        StudySession.objects.create(
            user=self.user,
            subject=self.subject,
            date=date.today(),
            start_time=time(9, 0),
            end_time=time(10, 30),
            completed=True,
        )
        Task.objects.create(user=self.user, title="Worksheet", due_date=date.today(), status=Task.STATUS_PENDING)

    def test_dashboard_index(self):
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_api_summary(self):
        response = self.client.get(reverse("dashboard:api_summary"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("total_study_hours", data)
        self.assertIn("productivity_score", data)

    def test_export_pdf(self):
        response = self.client.get(reverse("dashboard:export_pdf"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")

    def test_send_reminders_command(self):
        call_command("send_reminders")
        self.assertGreaterEqual(len(mail.outbox), 1)
