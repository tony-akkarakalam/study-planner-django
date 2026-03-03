from datetime import datetime


def ui_preferences(request):
    dark_mode_enabled = False
    if request.user.is_authenticated and hasattr(request.user, "profile"):
        dark_mode_enabled = bool(request.user.profile.dark_mode_enabled)

    return {
        "dark_mode_enabled": dark_mode_enabled,
        "project_author": "Antony Joe",
        "current_year": datetime.now().year,
    }
