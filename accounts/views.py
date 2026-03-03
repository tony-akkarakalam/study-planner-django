from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from core.decorators import ajax_post_required

from .forms import CustomPasswordChangeForm, LoginForm, ProfileUpdateForm, RegisterForm, UserUpdateForm
from .models import Profile


class CustomLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_SECONDS = 300

    def _count_key(self, username_input):
        ip = self.request.META.get("REMOTE_ADDR", "unknown")
        return f"auth:count:{ip}:{username_input}"

    def _lock_key(self, username_input):
        ip = self.request.META.get("REMOTE_ADDR", "unknown")
        return f"auth:lock:{ip}:{username_input}"

    def _minutes(self):
        return max(self.LOCKOUT_SECONDS // 60, 1)

    def _clear_attempts(self, username_input):
        if not username_input:
            return
        cache.delete(self._count_key(username_input))
        cache.delete(self._lock_key(username_input))

    def dispatch(self, request, *args, **kwargs):
        self._skip_increment = False
        if request.method == "POST":
            username_input = (request.POST.get("username") or "").strip().lower()
            if username_input and cache.get(self._lock_key(username_input)):
                form = self.get_form(self.get_form_class())
                form.add_error(None, f"Too many failed attempts. Try again in {self._minutes()} minutes.")
                self._skip_increment = True
                return self.form_invalid(form)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        username_input = (self.request.POST.get("username") or "").strip().lower()
        self._clear_attempts(username_input)
        resolved_username = (form.get_user().get_username() or "").strip().lower()
        self._clear_attempts(resolved_username)
        messages.success(self.request, "Login successful.")
        return super().form_valid(form)

    def form_invalid(self, form):
        if self._skip_increment:
            return super().form_invalid(form)

        username_input = (self.request.POST.get("username") or "").strip().lower()
        if username_input:
            count_key = self._count_key(username_input)
            attempts = (cache.get(count_key) or 0) + 1
            cache.set(count_key, attempts, timeout=self.LOCKOUT_SECONDS)

            if attempts >= self.MAX_FAILED_ATTEMPTS:
                cache.set(self._lock_key(username_input), True, timeout=self.LOCKOUT_SECONDS)
                form.add_error(None, f"Too many failed attempts. Try again in {self._minutes()} minutes.")
            else:
                remaining = self.MAX_FAILED_ATTEMPTS - attempts
                form.add_error(None, f"Invalid credentials. {remaining} attempt(s) left before temporary lock.")

        return super().form_invalid(form)


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created. You can now sign in.")
            return redirect("accounts:login")
        messages.error(request, "Please fix the highlighted registration errors.")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
        messages.error(request, "Please fix the highlighted profile errors.")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(
        request,
        "accounts/profile.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
        },
    )


@login_required
@ajax_post_required
def toggle_theme(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    profile.dark_mode_enabled = not profile.dark_mode_enabled
    profile.save(update_fields=["dark_mode_enabled"])
    return JsonResponse({"ok": True, "dark_mode_enabled": profile.dark_mode_enabled})


class CustomPasswordChangeView(PasswordChangeView):
    template_name = "accounts/password_change.html"
    form_class = CustomPasswordChangeForm
    success_url = reverse_lazy("accounts:password_change_done")

    def form_valid(self, form):
        messages.success(self.request, "Password changed successfully.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please fix the highlighted password errors.")
        return super().form_invalid(form)
