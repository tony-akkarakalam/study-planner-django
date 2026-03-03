from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.dashboard_index, name="index"),
    path("analytics/", views.detailed_analytics, name="analytics"),
    path("api/summary/", views.dashboard_api, name="api_summary"),
    path("export/pdf/", views.export_report_pdf, name="export_pdf"),
]
