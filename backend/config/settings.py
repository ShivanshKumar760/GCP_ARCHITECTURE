# import os
# from pathlib import Path

# import dj_database_url

# from django.core.exceptions import ImproperlyConfigured

# BASE_DIR = Path(__file__).resolve().parent.parent

# def env_list(name,default=""):
#     return [v.strip() for v in os.environ.get(name,default).split(",") if v.strip()]

# def required_secret(name,dev_default):
#     """A secret from the environment.Only DEBUG mode may fall back to a dav value"""
#     value = os.environ.get(name)
#     if value:
#         return value 
#     if DEBUG:
#         return dev_default
#     raise ImproperlyConfigured(f"Set the {name} environment variable")

# DEBUG = os.environ.get("DEBUG","0") == "1"

# SECRET_KEY = required_secret("SECRET_KEY","dev-only-django-secret-key-do-not-use-in-production-0123456789")
# JWT_SECRET = required_secret("JWT_SECRET_KEY","dev-only-jwt-secret-key-do-not-use-in-production-0123456789")
# JWT_ACCESS_MINUTES=int(os.environ.get("JWT_ACCESS_MINUTES","60"))

# ALLOWED_HOSTS = env_list("ALLOWED_HOSTS","localhost,127.0.0.1")

# INSTALLED_APPS=[
#     "django.contrib.contenttypes",
#     "django.contrib.auth", #user model + password hashing; no sessions or admin needed 
#     "corsheaders",
#     "rest_framework",
#     "api",
# ]

# MIDDLEWARE = [
#     "corsheaders.middleware.CorsMiddleware",
#     "django.middleware.security.SecurityMiddleware",
#     "django.middleware.common.CommonMiddleware",
# ]

# ROOT_URLCONF = "config.urls"
# WSGI_APPLICATION = "config.wsgi.application"

# DATABASES = {
#     "default" : dj_database_url.config(
#         default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
#         conn_max_age=0,
#     )
# }

# AUTH_PASSWORD_VALIDATORS = [
#     {"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator","OPTIONS":{"min_length":8}},
#     {"NAME":"django.contrib.auth.password_validation.CommonPasswordValidator"},
#     {"NAME":"django.contrib.auth.password_validation.NumericPasswordValidator"}
# ]

# DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
# USE_TZ=True 
# TIME_ZONE = "UTC"

# CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS","http://localhost:5173")

# REST_FRAMEWORK = {
#     "DEFAULT_RENDERER_CLASSES":["rest_framework.renderers.JSONRenderer"],
#     "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
#     #We do authentication ourselves with the @jwt_required decorator (api/auth/py),
#     #so DRF's own authentication is switched off . 
#     "DEFAULT_AUTHENTICATION_CLASSES":[],
#     "DEFAULT_PERMISSION_CLASSES":["rest_framework.permissions.AllowAny"],
#     "UNAUTHENTICATED_USER": None
# }



import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from backend/.env if the file exists
load_dotenv(BASE_DIR / ".env")


def env_list(name, default=""):
    return [v.strip() for v in os.environ.get(name, default).split(",") if v.strip()]


def env_int(name, default):
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


DEBUG = os.environ.get("DEBUG", "0") == "1"


def required_secret(name, dev_default):
    """Read a secret from the environment; only DEBUG may use a dev default."""
    value = os.environ.get(name)
    if value:
        return value
    if DEBUG:
        return dev_default
    raise ImproperlyConfigured(f"Set the {name} environment variable")


SECRET_KEY = required_secret(
    "SECRET_KEY",
    "dev-only-django-secret-key-do-not-use-in-production-0123456789",
)
JWT_SECRET = required_secret(
    "JWT_SECRET_KEY",
    "dev-only-jwt-secret-key-change-me-in-env-0123456789abcdef",
)
JWT_ACCESS_MINUTES = env_int("JWT_ACCESS_MINUTES", 60)

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "corsheaders",
    "rest_framework",
    "api",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=0,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "UTC"

cors_origins = env_list("CORS_ALLOWED_ORIGINS", "http://localhost:5173")
CORS_ALLOW_ALL_ORIGINS = "*" in cors_origins
CORS_ALLOWED_ORIGINS = [o for o in cors_origins if o != "*"]
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
}
