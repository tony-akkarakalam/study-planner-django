from decimal import Decimal

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import DailyGoal, StudySession, StudyStreak


def _default_goal_hours(user):
    if hasattr(user, "profile"):
        return user.profile.study_goal_hours_per_day
    return Decimal("2.00")


def refresh_daily_goal_for_date(user, day):
    goal, _ = DailyGoal.objects.get_or_create(
        user=user,
        date=day,
        defaults={"target_hours": _default_goal_hours(user), "achieved_hours": Decimal("0.00")},
    )

    total_minutes = list(
        StudySession.objects.filter(user=user, date=day, completed=True).values_list("duration_minutes", flat=True)
    )
    total_hours = sum(total_minutes) / 60 if total_minutes else 0
    goal.achieved_hours = Decimal(str(round(total_hours, 2)))
    goal.save(update_fields=["achieved_hours"])


def refresh_streak(user):
    goals = list(DailyGoal.objects.filter(user=user).order_by("date"))
    met_goals = [g for g in goals if g.achieved_hours >= g.target_hours and g.target_hours > 0]
    streak = 0
    longest = 0
    previous_date = None

    for goal in met_goals:
        if previous_date and (goal.date - previous_date).days == 1:
            streak += 1
        else:
            streak = 1
        longest = max(longest, streak)
        previous_date = goal.date

    current = 0
    previous_date = None
    for goal in reversed(met_goals):
        if previous_date is None:
            current += 1
            previous_date = goal.date
            continue

        if (previous_date - goal.date).days == 1:
            current += 1
            previous_date = goal.date
        else:
            break

    streak_obj, _ = StudyStreak.objects.get_or_create(user=user)
    streak_obj.current_streak = current
    streak_obj.longest_streak = max(streak_obj.longest_streak, longest)
    streak_obj.save(update_fields=["current_streak", "longest_streak", "updated_at"])


@receiver(post_save, sender=StudySession)
def sync_goal_on_session_save(sender, instance, **kwargs):
    refresh_daily_goal_for_date(instance.user, instance.date)
    refresh_streak(instance.user)


@receiver(post_delete, sender=StudySession)
def sync_goal_on_session_delete(sender, instance, **kwargs):
    refresh_daily_goal_for_date(instance.user, instance.date)
    refresh_streak(instance.user)
