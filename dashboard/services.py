from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone

from planner.models import DailyGoal, StudySession, StudyStreak, Task


def calculate_weekly_hours(user):
    today = timezone.localdate()
    start = today - timedelta(days=6)
    sessions = (
        StudySession.objects.filter(user=user, completed=True, date__range=[start, today])
        .values("date")
        .annotate(total=Sum("duration_minutes"))
    )
    lookup = {item["date"]: round((item["total"] or 0) / 60, 2) for item in sessions}

    labels = []
    values = []
    for i in range(7):
        day = start + timedelta(days=i)
        labels.append(day.strftime("%a"))
        values.append(lookup.get(day, 0))
    return labels, values


def calculate_monthly_hours(user, months=6):
    today = timezone.localdate().replace(day=1)
    months_list = []
    cursor = today
    for _ in range(months):
        months_list.append(cursor)
        cursor = (cursor - timedelta(days=1)).replace(day=1)
    months_list.reverse()

    labels = []
    values = []
    for month_start in months_list:
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1) - timedelta(days=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1) - timedelta(days=1)

        total = (
            StudySession.objects.filter(user=user, completed=True, date__range=[month_start, month_end])
            .aggregate(total=Sum("duration_minutes"))
            .get("total")
            or 0
        )
        labels.append(month_start.strftime("%b"))
        values.append(round(total / 60, 2))
    return labels, values


def calculate_subject_distribution(user):
    rows = (
        StudySession.objects.filter(user=user, completed=True)
        .values("subject__name")
        .annotate(total=Sum("duration_minutes"))
        .order_by("-total")
    )
    labels = [r["subject__name"] for r in rows]
    values = [round((r["total"] or 0) / 60, 2) for r in rows]
    return labels, values


def calculate_completion_percentage(user):
    total_items = Task.objects.filter(user=user).count() + StudySession.objects.filter(user=user).count()
    if total_items == 0:
        return 0

    done_items = Task.objects.filter(user=user, status=Task.STATUS_COMPLETED).count() + StudySession.objects.filter(
        user=user,
        completed=True,
    ).count()
    return round((done_items / total_items) * 100, 1)


def calculate_goal_progress(user):
    today = timezone.localdate()
    goal = DailyGoal.objects.filter(user=user, date=today).first()
    if not goal or float(goal.target_hours) == 0:
        return {"target": 0, "achieved": 0, "percentage": 0}

    target = float(goal.target_hours)
    achieved = float(goal.achieved_hours)
    percentage = min(round((achieved / target) * 100, 1), 100.0)
    return {"target": target, "achieved": achieved, "percentage": percentage}


def calculate_streak(user):
    streak = StudyStreak.objects.filter(user=user).first()
    if not streak:
        return {"current": 0, "longest": 0}
    return {"current": streak.current_streak, "longest": streak.longest_streak}


def calculate_productivity_score(user):
    completion = calculate_completion_percentage(user)
    goal_pct = calculate_goal_progress(user)["percentage"]
    streak_current = calculate_streak(user)["current"]
    streak_points = min(streak_current * 4, 20)
    score = round((completion * 0.5) + (goal_pct * 0.3) + streak_points, 1)
    return min(score, 100.0)


def dashboard_context(user):
    weekly_labels, weekly_hours = calculate_weekly_hours(user)
    monthly_labels, monthly_hours = calculate_monthly_hours(user)
    subject_labels, subject_hours = calculate_subject_distribution(user)
    completion = calculate_completion_percentage(user)
    goal = calculate_goal_progress(user)
    streak = calculate_streak(user)

    total_minutes = StudySession.objects.filter(user=user, completed=True).aggregate(total=Sum("duration_minutes")).get("total") or 0

    return {
        "total_study_hours": round(total_minutes / 60, 2),
        "weekly_labels": weekly_labels,
        "weekly_hours": weekly_hours,
        "monthly_labels": monthly_labels,
        "monthly_hours": monthly_hours,
        "subject_labels": subject_labels,
        "subject_hours": subject_hours,
        "completion_percentage": completion,
        "daily_goal": goal,
        "streak": streak,
        "pending_tasks": Task.objects.filter(user=user, status=Task.STATUS_PENDING).count(),
        "productivity_score": calculate_productivity_score(user),
    }
