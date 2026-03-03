from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from planner.models import DailyGoal, StudySession, Subject, Task


class PlannerModelAndViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="planneruser", password="StrongPass123!", email="p@example.com")
        self.client = Client()
        self.client.login(username="planneruser", password="StrongPass123!")
        self.subject = Subject.objects.create(user=self.user, name="Physics", color_tag="#14b8a6")

    def test_study_session_duration_cross_midnight(self):
        session = StudySession.objects.create(
            user=self.user,
            subject=self.subject,
            date=date.today(),
            start_time=time(23, 30),
            end_time=time(0, 30),
            completed=True,
        )
        self.assertEqual(session.duration_minutes, 60)

    def test_session_create_view(self):
        response = self.client.post(
            reverse("planner:session_create"),
            {
                "subject": self.subject.id,
                "date": date.today().isoformat(),
                "start_time": "10:00",
                "end_time": "11:00",
                "notes": "Revision",
                "completed": "on",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(StudySession.objects.filter(user=self.user, subject=self.subject).exists())

    def test_task_toggle_ajax(self):
        task = Task.objects.create(user=self.user, title="Task A", status=Task.STATUS_PENDING)
        response = self.client.post(
            reverse("planner:task_toggle", kwargs={"pk": task.pk}),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.status, Task.STATUS_COMPLETED)

    def test_daily_goal_updates_from_completed_session(self):
        today = date.today()
        StudySession.objects.create(
            user=self.user,
            subject=self.subject,
            date=today,
            start_time=time(9, 0),
            end_time=time(11, 0),
            completed=True,
        )
        goal = DailyGoal.objects.get(user=self.user, date=today)
        self.assertGreaterEqual(float(goal.achieved_hours), 2.0)

    def test_calendar_view_loads(self):
        response = self.client.get(reverse("planner:calendar"))
        self.assertEqual(response.status_code, 200)

    def test_login_required_on_planner_index(self):
        other_client = Client()
        response = other_client.get(reverse("planner:index"))
        self.assertEqual(response.status_code, 302)

    def test_streak_consecutive_days_logic(self):
        base_day = date.today() - timedelta(days=2)
        for offset in range(3):
            StudySession.objects.create(
                user=self.user,
                subject=self.subject,
                date=base_day + timedelta(days=offset),
                start_time=time(8, 0),
                end_time=time(10, 0),
                completed=True,
            )

        self.user.refresh_from_db()
        self.assertTrue(hasattr(self.user, "study_streak"))
        self.assertGreaterEqual(self.user.study_streak.current_streak, 3)
