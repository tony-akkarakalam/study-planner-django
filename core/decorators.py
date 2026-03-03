from functools import wraps

from django.http import JsonResponse


def ajax_post_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if request.method != "POST":
            return JsonResponse({"ok": False, "error": "POST required"}, status=405)
        if request.headers.get("X-Requested-With") != "XMLHttpRequest":
            return JsonResponse({"ok": False, "error": "AJAX required"}, status=400)
        return view_func(request, *args, **kwargs)

    return _wrapped
