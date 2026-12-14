"""
Django settings for nike_webstore_api project.

This file reads production values from environment variables (or a .env file when present).
It is intentionally explicit about defaults so local development "just works" while
production requires you to supply secrets via environment variables.
"""

import os
import sys
from pathlib import Path
from datetime import timedelta

# Use python-dotenv to load environment variables from .env into os.environ
# pip install python-dotenv
from dotenv import load_dotenv

# Load .env early
load_dotenv()

# ---- env helpers ----
def env_bool(key, default=False):
    val = os.getenv(key)
    if val is None:
        return bool(default)
    return val.strip().lower() in ("1", "true", "yes", "on")

def env_int(key, default=0):
    val = os.getenv(key)
    try:
        return int(val) if val is not None and val != "" else int(default)
    except (ValueError, TypeError):
        return int(default)

def env_list(key, default=None, sep=","):
    if default is None:
        default = []
    val = os.getenv(key)
    if val is None or val == "":
        return default
    return [item.strip() for item in val.split(sep) if item.strip()]

# ---- basic paths and python path ----
BASE_DIR = Path(__file__).resolve().parent.parent
# Make local apps importable as top-level (apps/<app>)
sys.path.insert(0, str(BASE_DIR / "apps"))

# ---- security & runtime flags ----
SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-development-placeholder-key")
DEBUG = env_bool("DEBUG", default=True)
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

# ---- installed apps ----
INSTALLED_APPS = [
    # django default
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # third-party
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",  # required for refresh token blacklisting
    "corsheaders",
    "django_filters",
    "drf_spectacular",
    "django_celery_beat",
    "django_celery_results",
    "django_redis",
    "channels",

    # local apps
    "accounts",
    "products",
    "reviews",
    "orders",
    "payments",
    "contact",
    "inventory",
]

# ---- middleware ----
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# ---- URL / WSGI / ASGI ----
ROOT_URLCONF = "nike_webstore_api.urls"
WSGI_APPLICATION = "nike_webstore_api.wsgi.application"
ASGI_APPLICATION = "nike_webstore_api.asgi.application"

# ---- templates ----
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Project-level templates dir (templates/)
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ---- database ----
DATABASES = {
    "default": {
        "ENGINE": os.getenv("DB_ENGINE", "django.db.backends.sqlite3"),
        "NAME": os.getenv("DB_NAME", str(BASE_DIR / "db.sqlite3")),
        "USER": os.getenv("DB_USER", ""),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", ""),
        "PORT": os.getenv("DB_PORT", ""),
    }
}

# ---- password validators ----
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",},
]

# ---- internationalization ----
LANGUAGE_CODE = "en-us"
TIME_ZONE = os.getenv("TIME_ZONE", "UTC")
USE_I18N = True
USE_TZ = True

# ---- static & media ----
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ---- default pk ----
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---- custom user model ----
AUTH_USER_MODEL = os.getenv("AUTH_USER_MODEL", "accounts.CustomUser")

DISABLE_SCHEMA_UI = env_bool("DISABLE_SCHEMA_UI", default=False)

# ---- REST framework ----
# REST_FRAMEWORK = {
#     "DEFAULT_AUTHENTICATION_CLASSES": (
#         "rest_framework_simplejwt.authentication.JWTAuthentication",
#         "rest_framework.authentication.SessionAuthentication",
#     ),
#     "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
#     "DEFAULT_FILTER_BACKENDS": (
#         "django_filters.rest_framework.DjangoFilterBackend",
#         "rest_framework.filters.SearchFilter",
#         "rest_framework.filters.OrderingFilter",
#     ),
#     "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
#     "PAGE_SIZE": env_int("PAGE_SIZE", default=20),
#     "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
# }
# REST Framework configuration
# Default to JSON-only rendering to disable DRF browsable API in production.
# Set ENABLE_BROWSABLE_API=true in your .env for local debugging to re-enable it.
ENABLE_BROWSABLE_API = env_bool("ENABLE_BROWSABLE_API", default=False)

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": env_int("PAGE_SIZE", default=20),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Renderers: prefer JSON only. Add the BrowsableAPIRenderer only when explicitly enabled.
    "DEFAULT_RENDERER_CLASSES": (
        # Basic JSON renderer
        "rest_framework.renderers.JSONRenderer",
        # Uncomment / enable the browsable renderer in dev via ENABLE_BROWSABLE_API
        *(
            ("rest_framework.renderers.BrowsableAPIRenderer",)
            if ENABLE_BROWSABLE_API
            else ()
        ),
    ),
}

# ---- Simple JWT ----
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=env_int("JWT_ACCESS_MINUTES", default=60)),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=env_int("JWT_REFRESH_DAYS", default=1)),
    "SIGNING_KEY": SECRET_KEY,
    "ROTATE_REFRESH_TOKENS": env_bool("JWT_ROTATE_REFRESH_TOKENS", default=True),
    "BLACKLIST_AFTER_ROTATION": env_bool("JWT_BLACKLIST_AFTER_ROTATION", default=True),
    "AUTH_TOKEN_CLASSES": ("rest_framework_simplejwt.tokens.AccessToken",),
    "UPDATE_LAST_LOGIN": env_bool("SIMPLE_JWT_UPDATE_LAST_LOGIN", default=True),
}

# ---- CORS ----
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", default=["http://localhost:3000", "http://127.0.0.1:3000"])
CORS_ALLOW_CREDENTIALS = env_bool("CORS_ALLOW_CREDENTIALS", default=True)

# ---- drf spectacular ----
# SPECTACULAR_SETTINGS = {
#     "TITLE": "Nike Webstore API",
#     "DESCRIPTION": "API for Nike Webstore e-commerce platform",
#     "VERSION": "1.0.0",
#     "SERVE_INCLUDE_SCHEMA": False,
# }
SPECTACULAR_SETTINGS = {
    "TITLE": "Nike Webstore API",
    "DESCRIPTION": "API for Nike Webstore e-commerce platform",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,

    # --- fix enum collision warnings ---
    "ENUM_NAME_OVERRIDES": {
        # Map model.field_name → your preferred enum name
        "accounts.CustomUser.gender": "UserGenderEnum",
        "profiles.Profile.gender": "ProfileGenderEnum",  # adjust if you have this model
    },
}

# ---- Celery ----
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0"))
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", CELERY_BROKER_URL)
CELERY_TIMEZONE = os.getenv("CELERY_TIMEZONE", "UTC")
CELERY_TASK_TRACK_STARTED = env_bool("CELERY_TASK_TRACK_STARTED", default=True)
CELERY_TASK_TIME_LIMIT = env_int("CELERY_TASK_TIME_LIMIT", default=30 * 60)

# recommended: celery result backend settings for django-celery-results
CELERY_RESULT_EXTENDED = True

# ---- cache (redis) ----
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.getenv("REDIS_URL", "redis://127.0.0.1:6379/1"),
        "OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"},
    }
}

# ---- channels (redis backend) ----
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {"hosts": [os.getenv("REDIS_URL", "redis://127.0.0.1:6379/2")]},
    }
}

# ---- external services ----
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY", "")
PAYSTACK_PUBLIC_KEY = os.getenv("PAYSTACK_PUBLIC_KEY", "")
CLIENT_URL = os.getenv("CLIENT_URL", "http://localhost:3000")

# ---- email ----
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", None)
if not EMAIL_BACKEND:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend"

EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = env_int("EMAIL_PORT", default=25)
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", default=False)
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "no-reply@nikewebstore.local")

# ---- accounts / email verification ----
ACCOUNTS_SIGNER_SALT = os.getenv("ACCOUNTS_SIGNER_SALT", "nikewebstore:accounts:email-verification")
ACCOUNTS_VERIFICATION_TOKEN_EXPIRY = env_int("ACCOUNTS_VERIFICATION_TOKEN_EXPIRY", default=(60 * 60 * 24))

# ---- S3 / storage (optional) ----
USE_S3 = env_bool("USE_S3", default=False)
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME", "")
AWS_S3_REGION_NAME = os.getenv("AWS_S3_REGION_NAME", "")
AWS_S3_CUSTOM_DOMAIN = os.getenv("AWS_S3_CUSTOM_DOMAIN", "")

if USE_S3 and AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY and AWS_STORAGE_BUCKET_NAME:
    # leave actual django-storages config to your preference; example:
    DEFAULT_FILE_STORAGE = "storages.backends.s3boto3.S3Boto3Storage"
    STATICFILES_STORAGE = "storages.backends.s3boto3.S3Boto3Storage"

# ---- logging ----
# Import your project logger configuration if present (apps/logger.py or similar)
try:
    from . import logger as _logger_mod
    LOGGING = getattr(_logger_mod, "LOGGING", None) or {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {"console": {"class": "logging.StreamHandler"}},
        "root": {"handlers": ["console"], "level": "INFO"},
    }
except Exception:
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {"console": {"class": "logging.StreamHandler"}},
        "root": {"handlers": ["console"], "level": "INFO"},
    }

# ---- additional helpful defaults ----
KAFKA_BOOTSTRAP_SERVERS = env_list("KAFKA_BOOTSTRAP_SERVERS", default=["localhost:9092"])
KAFKA_CONSUMER_GROUP = os.getenv("KAFKA_CONSUMER_GROUP", "nike_api_gateway")
RECOMMENDATION_SERVICE_URL = os.getenv("RECOMMENDATION_SERVICE_URL", "http://localhost:8001/rerank")
FRAUD_DETECTION_SERVICE_URL = os.getenv("FRAUD_DETECTION_SERVICE_URL", "http://localhost:8002/score")

# ---- final notes printed in logs at startup (optional) ----
if DEBUG:
    import logging as _logging
    _logging.getLogger("django").info("Starting Nike Webstore API in DEBUG mode.")
