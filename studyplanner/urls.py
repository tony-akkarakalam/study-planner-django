from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import render
from django.urls import include, path

from core import views as core_views


def custom_404(request, exception):
    return render(request, "404.html", status=404)


def custom_500(request):
    return render(request, "500.html", status=500)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", core_views.home, name="home"),
    path("about/", core_views.about, name="about"),
    path("features/", core_views.features, name="features"),
    path("accounts/", include("accounts.urls")),
    path("planner/", include("planner.urls")),
    path("dashboard/", include("dashboard.urls")),
]

handler404 = "studyplanner.urls.custom_404"
handler500 = "studyplanner.urls.custom_500"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
