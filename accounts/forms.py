from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

from .models import Profile


class BootstrapMixin:
    def _apply_bootstrap(self):
        for _, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            if isinstance(field.widget, (forms.CheckboxInput, forms.RadioSelect)):
                field.widget.attrs["class"] = f"{css} form-check-input".strip()
            else:
                field.widget.attrs["class"] = f"{css} form-control".strip()


class RegisterForm(BootstrapMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    username = forms.CharField(
        min_length=3,
        max_length=150,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z0-9_]+$",
                message="Username can contain only letters, numbers, and underscores.",
            )
        ],
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
        self.fields["username"].help_text = "3-150 chars. Letters, numbers, underscore only."
        self.fields["email"].help_text = "Use a unique email address."

    def clean_username(self):
        username = (self.cleaned_data.get("username") or "").strip()
        if " " in username:
            raise forms.ValidationError("Username cannot contain spaces.")
        return username

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email


class UserUpdateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if not email:
            raise forms.ValidationError("Email is required.")
        exists = (
            get_user_model()
            .objects.filter(email__iexact=email)
            .exclude(pk=self.instance.pk)
            .exists()
        )
        if exists:
            raise forms.ValidationError("Another account already uses this email.")
        return email


class ProfileUpdateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("bio", "study_goal_hours_per_day", "profile_picture", "dark_mode_enabled")
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()

    def clean_study_goal_hours_per_day(self):
        value = self.cleaned_data.get("study_goal_hours_per_day")
        if value is None:
            raise forms.ValidationError("Daily study goal is required.")
        if value < 0.25 or value > 24:
            raise forms.ValidationError("Daily study goal must be between 0.25 and 24 hours.")
        return value


class LoginForm(BootstrapMixin, AuthenticationForm):
    username = forms.CharField(label="Username or Email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
        self.fields["username"].widget.attrs["autofocus"] = True
        self.fields["username"].widget.attrs["autocomplete"] = "username"
        self.fields["password"].widget.attrs["autocomplete"] = "current-password"

    def clean_username(self):
        raw = (self.cleaned_data.get("username") or "").strip()
        if "@" not in raw:
            return raw

        users = get_user_model().objects.filter(email__iexact=raw)
        if users.count() == 1:
            return users.first().get_username()
        return raw

    def clean(self):
        return super().clean()


class CustomPasswordChangeForm(BootstrapMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
