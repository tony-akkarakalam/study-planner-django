from datetime import date as date_cls
from datetime import datetime, time as time_cls, timedelta

from django.contrib.auth.models import User
from django.db import models


class Subject(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="subjects")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    color_tag = models.CharField(max_length=7, default="#14b8a6")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["user", "name"], name="unique_subject_per_user"),
        ]

    def __str__(self):
        return self.name


class StudySession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="study_sessions")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="sessions")
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(default=0, editable=False)
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-start_time"]

    @staticmethod
    def _coerce_date(value):
        if isinstance(value, str):
            return date_cls.fromisoformat(value)
        return value

    @staticmethod
    def _coerce_time(value):
        if isinstance(value, str):
            return time_cls.fromisoformat(value)
        return value

    def save(self, *args, **kwargs):
        self.date = self._coerce_date(self.date)
        self.start_time = self._coerce_time(self.start_time)
        self.end_time = self._coerce_time(self.end_time)

        start_dt = datetime.combine(self.date, self.start_time)
        end_dt = datetime.combine(self.date, self.end_time)
        if end_dt <= start_dt:
            end_dt += timedelta(days=1)
        delta = end_dt - start_dt
        self.duration_minutes = max(int(delta.total_seconds() // 60), 0)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.subject.name} - {self.date}"


class Task(models.Model):
    PRIORITY_LOW = "low"
    PRIORITY_MEDIUM = "medium"
    PRIORITY_HIGH = "high"
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, "Low"),
        (PRIORITY_MEDIUM, "Medium"),
        (PRIORITY_HIGH, "High"),
    ]

    STATUS_PENDING = "pending"
    STATUS_COMPLETED = "completed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_COMPLETED, "Completed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    due_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["status", "due_date", "-created_at"]

    def __str__(self):
        return self.title


class DailyGoal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="daily_goals")
    date = models.DateField()
    target_hours = models.DecimalField(max_digits=4, decimal_places=2, default=2.0)
    achieved_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)

    class Meta:
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="unique_daily_goal_per_user"),
        ]

    def __str__(self):
        return f"{self.user.username} {self.date}"


class StudyStreak(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="study_streak")
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} streak"
