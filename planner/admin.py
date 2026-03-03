from django.contrib import admin

from .models import DailyGoal, StudySession, StudyStreak, Subject, Task


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "created_at")
    search_fields = ("name", "user__username")


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ("subject", "user", "date", "duration_minutes", "completed")
    list_filter = ("completed", "date")
    search_fields = ("subject__name", "user__username")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "priority", "due_date", "status")
    list_filter = ("status", "priority")
    search_fields = ("title", "user__username")


@admin.register(DailyGoal)
class DailyGoalAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "target_hours", "achieved_hours")
    list_filter = ("date",)


@admin.register(StudyStreak)
class StudyStreakAdmin(admin.ModelAdmin):
    list_display = ("user", "current_streak", "longest_streak", "updated_at")
