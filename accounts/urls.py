from django.contrib.auth import views as auth_views
from django.urls import path

from .views import CustomLoginView, CustomPasswordChangeView, profile_view, register_view, toggle_theme

app_name = "accounts"

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", CustomLoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", profile_view, name="profile"),
    path("toggle-theme/", toggle_theme, name="toggle_theme"),
    path("password-change/", CustomPasswordChangeView.as_view(), name="password_change"),
    path(
        "password-change/done/",
        auth_views.PasswordChangeDoneView.as_view(template_name="accounts/password_change_done.html"),
        name="password_change_done",
    ),
]
