"""Environment-driven settings for the Salsa Rush Django application."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ImproperlyConfigured(
        f"{name} must be an explicit boolean value (true/false, yes/no, on/off, or 1/0)."
    )



def env_nonnegative_int(name: str, default: int = 0) -> int:
    """Parse a non-negative integer setting and fail closed on invalid input."""
    value = os.environ.get(name)
    if value is None:
        return default

    try:
        parsed = int(value.strip())
    except ValueError as exc:
        raise ImproperlyConfigured(
            f"{name} must be a non-negative integer."
        ) from exc

    if parsed < 0:
        raise ImproperlyConfigured(
            f"{name} must be a non-negative integer."
        )
    return parsed


DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY or not SECRET_KEY.strip():
    raise ImproperlyConfigured(
        "Set DJANGO_SECRET_KEY to a unique, private value before starting."
    )
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be at least 50 characters and contain at least 5 distinct characters."
    )

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver"
    ).split(",")
    if host.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]

INSTALLED_APPS = [
    "website.apps.WebsiteConfig",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "salsaRush.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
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
WSGI_APPLICATION = "salsaRush.wsgi.application"
ASGI_APPLICATION = "salsaRush.asgi.application"

DB_ENGINE = os.environ.get("DJANGO_DB_ENGINE", "sqlite").strip().lower()
if DB_ENGINE == "sqlite":
    if not DEBUG:
        raise ImproperlyConfigured(
            "DJANGO_DB_ENGINE=postgresql (or postgres) is required when DJANGO_DEBUG is false."
        )
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.environ.get("DJANGO_DB_NAME") or str(BASE_DIR / "db.sqlite3"),
            "OPTIONS": {"timeout": 20},
        }
    }
elif DB_ENGINE in {"postgres", "postgresql"}:
    required_db_values = (
        "DJANGO_DB_NAME",
        "DJANGO_DB_USER",
        "DJANGO_DB_PASSWORD",
        "DJANGO_DB_HOST",
    )
    missing_db_values = [
        name for name in required_db_values if not os.environ.get(name, "").strip()
    ]
    if missing_db_values:
        raise ImproperlyConfigured(
            "PostgreSQL requires these environment variables: "
            + ", ".join(missing_db_values)
        )

    raw_db_port = os.environ.get("DJANGO_DB_PORT", "5432").strip() or "5432"
    try:
        db_port = int(raw_db_port)
    except ValueError as exc:
        raise ImproperlyConfigured(
            "DJANGO_DB_PORT must be an integer between 1 and 65535."
        ) from exc
    if not 1 <= db_port <= 65_535:
        raise ImproperlyConfigured(
            "DJANGO_DB_PORT must be an integer between 1 and 65535."
        )

    db_sslmode = (
        os.environ.get("DJANGO_DB_SSLMODE", "verify-full").strip().lower()
        or "verify-full"
    )
    if db_sslmode not in {"verify-ca", "verify-full"}:
        raise ImproperlyConfigured(
            "DJANGO_DB_SSLMODE must verify the server certificate "
            "(verify-ca or verify-full)."
        )

    raw_conn_max_age = (
        os.environ.get("DJANGO_DB_CONN_MAX_AGE", "60").strip() or "60"
    )
    try:
        conn_max_age = int(raw_conn_max_age)
    except ValueError as exc:
        raise ImproperlyConfigured(
            "DJANGO_DB_CONN_MAX_AGE must be an integer between 0 and 3600."
        ) from exc
    if not 0 <= conn_max_age <= 3_600:
        raise ImproperlyConfigured(
            "DJANGO_DB_CONN_MAX_AGE must be an integer between 0 and 3600."
        )

    db_options = {"sslmode": db_sslmode}
    db_sslrootcert = os.environ.get("DJANGO_DB_SSLROOTCERT", "").strip()
    if db_sslrootcert:
        db_options["sslrootcert"] = db_sslrootcert

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["DJANGO_DB_NAME"].strip(),
            "USER": os.environ["DJANGO_DB_USER"].strip(),
            "PASSWORD": os.environ["DJANGO_DB_PASSWORD"],
            "HOST": os.environ["DJANGO_DB_HOST"].strip(),
            "PORT": str(db_port),
            "CONN_MAX_AGE": conn_max_age,
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": db_options,
        }
    }
else:
    raise ImproperlyConfigured("DJANGO_DB_ENGINE must be sqlite or postgresql.")

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "America/Kentucky/Louisville"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "/admin/login/"

SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", not DEBUG)
SESSION_COOKIE_SECURE = env_bool("DJANGO_SESSION_COOKIE_SECURE", not DEBUG)
CSRF_COOKIE_SECURE = env_bool("DJANGO_CSRF_COOKIE_SECURE", not DEBUG)
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
SECURE_HSTS_SECONDS = env_nonnegative_int(
    "DJANGO_HSTS_SECONDS", 31_536_000 if not DEBUG else 0
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool("DJANGO_HSTS_INCLUDE_SUBDOMAINS", False)
SECURE_HSTS_PRELOAD = env_bool("DJANGO_HSTS_PRELOAD", False)

if env_bool("DJANGO_TRUST_PROXY", False):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
