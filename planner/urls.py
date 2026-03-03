from django.urls import path

from . import views

app_name = "planner"

urlpatterns = [
    path("", views.planner_index, name="index"),
    path("subjects/", views.subject_list, name="subjects"),
    path("subjects/<int:pk>/edit/", views.subject_edit, name="subject_edit"),
    path("subjects/<int:pk>/delete/", views.subject_delete, name="subject_delete"),
    path("sessions/", views.session_list, name="sessions"),
    path("sessions/create/", views.session_create, name="session_create"),
    path("sessions/<int:pk>/edit/", views.session_edit, name="session_edit"),
    path("sessions/<int:pk>/delete/", views.session_delete, name="session_delete"),
    path("sessions/<int:pk>/toggle/", views.session_toggle_complete, name="session_toggle"),
    path("tasks/", views.task_list, name="tasks"),
    path("tasks/create/", views.task_create, name="task_create"),
    path("tasks/<int:pk>/edit/", views.task_edit, name="task_edit"),
    path("tasks/<int:pk>/delete/", views.task_delete, name="task_delete"),
    path("tasks/<int:pk>/toggle/", views.task_toggle_status, name="task_toggle"),
    path("daily-goal/", views.daily_goal, name="daily_goal"),
    path("calendar/", views.calendar_view, name="calendar"),
]
