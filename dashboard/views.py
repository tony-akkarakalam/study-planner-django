import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render

from core.utils import pdf_response

from .services import dashboard_context


@login_required
def dashboard_index(request):
    context = dashboard_context(request.user)
    context["weekly_labels_json"] = json.dumps(context["weekly_labels"])
    context["weekly_hours_json"] = json.dumps(context["weekly_hours"])
    context["monthly_labels_json"] = json.dumps(context["monthly_labels"])
    context["monthly_hours_json"] = json.dumps(context["monthly_hours"])
    context["subject_labels_json"] = json.dumps(context["subject_labels"])
    context["subject_hours_json"] = json.dumps(context["subject_hours"])
    return render(request, "dashboard/index.html", context)


@login_required
def detailed_analytics(request):
    context = dashboard_context(request.user)
    context["weekly_data"] = list(zip(context["weekly_labels"], context["weekly_hours"]))
    return render(request, "dashboard/analytics.html", context)


@login_required
def dashboard_api(request):
    return JsonResponse(dashboard_context(request.user))


@login_required
def export_report_pdf(request):
    context = dashboard_context(request.user)
    lines = [
        f"Total Study Hours: {context['total_study_hours']}",
        f"Productivity Score: {context['productivity_score']}",
        f"Completion Percentage: {context['completion_percentage']}%",
        f"Daily Goal: {context['daily_goal']['achieved']} / {context['daily_goal']['target']} hours",
        f"Current Streak: {context['streak']['current']}",
        f"Longest Streak: {context['streak']['longest']}",
        f"Pending Tasks: {context['pending_tasks']}",
        "",
        "Weekly Hours:",
    ]
    for label, value in zip(context["weekly_labels"], context["weekly_hours"]):
        lines.append(f"- {label}: {value} h")

    return pdf_response(lines, filename="study_report.pdf", title="Personal Study Planner Report")
