import calendar
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.decorators import ajax_post_required
from core.utils import hours_from_minutes

from .forms import DailyGoalForm, StudySessionForm, SubjectForm, TaskForm
from .models import DailyGoal, StudySession, Subject, Task


@login_required
def planner_index(request):
    today = timezone.localdate()
    upcoming_tasks = Task.objects.filter(user=request.user, status=Task.STATUS_PENDING).order_by("due_date")[:5]
    recent_sessions = StudySession.objects.filter(user=request.user).select_related("subject")[:5]
    minutes_today = (
        StudySession.objects.filter(user=request.user, date=today, completed=True)
        .aggregate(total=Sum("duration_minutes"))
        .get("total")
        or 0
    )

    return render(
        request,
        "planner/index.html",
        {
            "upcoming_tasks": upcoming_tasks,
            "recent_sessions": recent_sessions,
            "hours_today": hours_from_minutes(minutes_today),
        },
    )


@login_required
def subject_list(request):
    q = request.GET.get("q", "").strip()
    subjects = Subject.objects.filter(user=request.user)
    if q:
        subjects = subjects.filter(Q(name__icontains=q) | Q(description__icontains=q))

    if request.method == "POST":
        form = SubjectForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            messages.success(request, "Subject created.")
            return redirect("planner:subjects")
    else:
        form = SubjectForm()

    paginator = Paginator(subjects, 8)
    page_obj = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    querystring = params.urlencode()
    return render(
        request,
        "planner/subject_list.html",
        {"page_obj": page_obj, "form": form, "q": q, "querystring": querystring},
    )


@login_required
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    if request.method == "POST":
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject updated.")
            return redirect("planner:subjects")
    else:
        form = SubjectForm(instance=subject)
    return render(request, "planner/subject_form.html", {"form": form, "mode": "Edit"})


@login_required
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk, user=request.user)
    if request.method == "POST":
        subject.delete()
        messages.success(request, "Subject deleted.")
        return redirect("planner:subjects")
    return render(request, "planner/confirm_delete.html", {"object": subject, "type": "subject"})


@login_required
def session_list(request):
    q = request.GET.get("q", "").strip()
    subject_id = request.GET.get("subject")
    completion = request.GET.get("completed", "")

    sessions = StudySession.objects.filter(user=request.user).select_related("subject")
    if q:
        sessions = sessions.filter(Q(notes__icontains=q) | Q(subject__name__icontains=q))
    if subject_id:
        sessions = sessions.filter(subject_id=subject_id)
    if completion in {"true", "false"}:
        sessions = sessions.filter(completed=(completion == "true"))

    paginator = Paginator(sessions, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    querystring = params.urlencode()

    return render(
        request,
        "planner/session_list.html",
        {
            "page_obj": page_obj,
            "subjects": Subject.objects.filter(user=request.user),
            "q": q,
            "subject_id": subject_id,
            "completed": completion,
            "querystring": querystring,
        },
    )


@login_required
def session_create(request):
    if request.method == "POST":
        form = StudySessionForm(request.POST, user=request.user)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            messages.success(request, "Study session saved.")
            return redirect("planner:sessions")
    else:
        form = StudySessionForm(user=request.user, initial={"date": timezone.localdate()})
    return render(request, "planner/session_form.html", {"form": form, "mode": "Create"})


@login_required
def session_edit(request, pk):
    session = get_object_or_404(StudySession, pk=pk, user=request.user)
    if request.method == "POST":
        form = StudySessionForm(request.POST, user=request.user, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, "Session updated.")
            return redirect("planner:sessions")
    else:
        form = StudySessionForm(user=request.user, instance=session)
    return render(request, "planner/session_form.html", {"form": form, "mode": "Edit"})


@login_required
def session_delete(request, pk):
    session = get_object_or_404(StudySession, pk=pk, user=request.user)
    if request.method == "POST":
        session.delete()
        messages.success(request, "Session deleted.")
        return redirect("planner:sessions")
    return render(request, "planner/confirm_delete.html", {"object": session, "type": "session"})


@login_required
@ajax_post_required
def session_toggle_complete(request, pk):
    session = get_object_or_404(StudySession, pk=pk, user=request.user)
    session.completed = not session.completed
    session.save(update_fields=["completed", "duration_minutes"])
    return JsonResponse({"ok": True, "completed": session.completed})


@login_required
def task_list(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    priority = request.GET.get("priority", "")

    tasks = Task.objects.filter(user=request.user)
    if q:
        tasks = tasks.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if status in {Task.STATUS_PENDING, Task.STATUS_COMPLETED}:
        tasks = tasks.filter(status=status)
    if priority in {Task.PRIORITY_LOW, Task.PRIORITY_MEDIUM, Task.PRIORITY_HIGH}:
        tasks = tasks.filter(priority=priority)

    paginator = Paginator(tasks, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    querystring = params.urlencode()

    return render(
        request,
        "planner/task_list.html",
        {
            "page_obj": page_obj,
            "q": q,
            "status": status,
            "priority": priority,
            "task_status_choices": Task.STATUS_CHOICES,
            "task_priority_choices": Task.PRIORITY_CHOICES,
            "querystring": querystring,
        },
    )


@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            messages.success(request, "Task created.")
            return redirect("planner:tasks")
    else:
        form = TaskForm(initial={"status": Task.STATUS_PENDING})
    return render(request, "planner/task_form.html", {"form": form, "mode": "Create"})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated.")
            return redirect("planner:tasks")
    else:
        form = TaskForm(instance=task)
    return render(request, "planner/task_form.html", {"form": form, "mode": "Edit"})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("planner:tasks")
    return render(request, "planner/confirm_delete.html", {"object": task, "type": "task"})


@login_required
@ajax_post_required
def task_toggle_status(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.status = Task.STATUS_COMPLETED if task.status == Task.STATUS_PENDING else Task.STATUS_PENDING
    task.save(update_fields=["status"])
    return JsonResponse({"ok": True, "status": task.status})


@login_required
def daily_goal(request):
    today = timezone.localdate()
    default_hours = request.user.profile.study_goal_hours_per_day if hasattr(request.user, "profile") else 2
    goal, _ = DailyGoal.objects.get_or_create(user=request.user, date=today, defaults={"target_hours": default_hours})

    if request.method == "POST":
        form = DailyGoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            messages.success(request, "Daily goal updated.")
            return redirect("planner:daily_goal")
    else:
        form = DailyGoalForm(instance=goal)

    progress = 0
    if goal.target_hours and float(goal.target_hours) > 0:
        progress = min(round(float(goal.achieved_hours) / float(goal.target_hours) * 100, 1), 100.0)

    return render(request, "planner/daily_goal.html", {"form": form, "goal": goal, "progress": progress})


@login_required
def calendar_view(request):
    today = timezone.localdate()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))

    month_days = calendar.monthcalendar(year, month)
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])

    sessions = StudySession.objects.filter(user=request.user, date__range=[first_day, last_day]).select_related("subject")
    session_map = {}
    for s in sessions:
        session_map.setdefault(s.date.day, []).append(s)

    grid = []
    for week in month_days:
        cells = []
        for day in week:
            if day == 0:
                cells.append(None)
            else:
                day_sessions = session_map.get(day, [])
                cells.append(
                    {
                        "day": day,
                        "sessions": day_sessions,
                        "minutes": sum(x.duration_minutes for x in day_sessions),
                    }
                )
        grid.append(cells)

    prev_month = month - 1
    prev_year = year
    if prev_month == 0:
        prev_month = 12
        prev_year -= 1

    next_month = month + 1
    next_year = year
    if next_month == 13:
        next_month = 1
        next_year += 1

    return render(
        request,
        "planner/calendar.html",
        {
            "grid": grid,
            "year": year,
            "month": month,
            "month_name": calendar.month_name[month],
            "prev_year": prev_year,
            "prev_month": prev_month,
            "next_year": next_year,
            "next_month": next_month,
        },
    )
