from django import forms

from .models import DailyGoal, StudySession, Subject, Task


class BootstrapMixin:
    def _apply_bootstrap(self):
        for _, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = f"{css} form-check-input".strip()
            else:
                field.widget.attrs["class"] = f"{css} form-control".strip()


class SubjectForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "description", "color_tag"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "color_tag": forms.TextInput(attrs={"type": "color", "class": "form-control form-control-color"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()


class StudySessionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = StudySession
        fields = ["subject", "date", "start_time", "end_time", "notes", "completed"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["subject"].queryset = Subject.objects.filter(user=user)
        self._apply_bootstrap()


class TaskForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "priority", "due_date", "status"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()


class DailyGoalForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = DailyGoal
        fields = ["target_hours"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
