from datetime import timedelta

from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.db.models import Q
from django.utils import timezone

from planner.models import Task


class Command(BaseCommand):
    help = "Send email reminders for pending tasks due today or tomorrow."

    def handle(self, *args, **options):
        today = timezone.localdate()
        tomorrow = today + timedelta(days=1)

        pending = Task.objects.filter(
            status=Task.STATUS_PENDING,
            due_date__isnull=False,
        ).filter(Q(due_date=today) | Q(due_date=tomorrow)).select_related("user")

        grouped = {}
        for task in pending:
            if not task.user.email:
                continue
            grouped.setdefault(task.user, []).append(task)

        sent_count = 0
        for user, tasks in grouped.items():
            lines = ["Pending task reminders:", ""]
            for task in tasks:
                lines.append(f"- {task.title} (due {task.due_date})")

            send_mail(
                subject="StudyPlanner Task Reminder",
                message="\n".join(lines),
                from_email=None,
                recipient_list=[user.email],
                fail_silently=True,
            )
            sent_count += 1

        self.stdout.write(self.style.SUCCESS(f"Reminder emails processed for {sent_count} user(s)."))
