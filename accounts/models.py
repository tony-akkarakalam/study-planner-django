from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    study_goal_hours_per_day = models.DecimalField(max_digits=4, decimal_places=2, default=2.0)
    profile_picture = models.ImageField(upload_to="profile_pics/", blank=True, null=True)
    dark_mode_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Profile"
