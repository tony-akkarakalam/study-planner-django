from .base import *  # noqa

DEBUG = True
ALLOWED_HOSTS = [h.strip() for h in "127.0.0.1,localhost".split(",") if h.strip()]

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
