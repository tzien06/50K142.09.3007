import os
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env', override=False)


def env(name, default=None, legacy=None):
    return os.environ.get(name, os.environ.get(legacy, default) if legacy else default)


def env_bool(name, default=False, legacy=None):
    value = str(env(name, str(default), legacy)).strip().lower()
    if value not in {'true', 'false', '1', '0', 'yes', 'no', 'on', 'off'}:
        raise ImproperlyConfigured(f'{name} must be true/false or 1/0.')
    return value in {'true', '1', 'yes', 'on'}


def env_list(name, default='', legacy=None):
    return [part.strip() for part in env(name, default, legacy).split(',') if part.strip()]


DEBUG = env_bool('DEBUG', True, legacy='DJANGO_DEBUG')
SECRET_KEY = env('SECRET_KEY', 'development-only-nt-dried-seafood-change-before-deploy', legacy='DJANGO_SECRET_KEY')
ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', 'localhost,127.0.0.1,[::1]' if DEBUG else '', legacy='DJANGO_ALLOWED_HOSTS')
CSRF_TRUSTED_ORIGINS = env_list('CSRF_TRUSTED_ORIGINS', legacy='DJANGO_CSRF_TRUSTED_ORIGINS')
if not DEBUG:
    if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith(('development-only', 'django-insecure-', 'replace-')):
        raise ImproperlyConfigured('Set a unique random SECRET_KEY (at least 50 characters) for deployment.')
    if not ALLOWED_HOSTS or any('*' in host for host in ALLOWED_HOSTS):
        raise ImproperlyConfigured('Set explicit ALLOWED_HOSTS; wildcard hosts are not allowed in production.')
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "catalog",
    "customers",
    "inventory",
    "orders",
    "reports",
    "core",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {
    "default": dj_database_url.parse(
        os.environ.get('DATABASE_URL') or f'sqlite:///{(BASE_DIR / "db.sqlite3").as_posix()}', conn_max_age=0
    )
}
if DATABASES['default']['ENGINE'] != 'django.db.backends.sqlite3':
    raise ImproperlyConfigured('This project deployment uses SQLite; DATABASE_URL must be a sqlite URL.')
DATABASES['default'].setdefault('OPTIONS', {})['timeout'] = 20
AUTH_USER_MODEL = "accounts.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name}
    for name in [
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    ]
]
LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = Path(env('STATIC_ROOT', str(BASE_DIR / 'staticfiles')))
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
CSRF_FAILURE_VIEW = "core.views.csrf_failure"
SESSION_COOKIE_HTTPONLY = True
HTTPS_ENABLED = not DEBUG and env_bool('HTTPS_ENABLED', False)
SESSION_COOKIE_SECURE = HTTPS_ENABLED
CSRF_COOKIE_SECURE = HTTPS_ENABLED
SECURE_SSL_REDIRECT = not DEBUG and env_bool('SECURE_SSL_REDIRECT', HTTPS_ENABLED)
if SECURE_SSL_REDIRECT and not HTTPS_ENABLED:
    raise ImproperlyConfigured('Configure HTTPS_ENABLED before enabling SECURE_SSL_REDIRECT.')
SECURE_HSTS_SECONDS = int(env('SECURE_HSTS_SECONDS', '3600')) if HTTPS_ENABLED else 0
if SECURE_HSTS_SECONDS < 0:
    raise ImproperlyConfigured('SECURE_HSTS_SECONDS must be non-negative.')
SECURE_HSTS_INCLUDE_SUBDOMAINS = HTTPS_ENABLED and env_bool('SECURE_HSTS_INCLUDE_SUBDOMAINS', False)
SECURE_HSTS_PRELOAD = HTTPS_ENABLED and env_bool('SECURE_HSTS_PRELOAD', False)
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https') if not DEBUG and env_bool('TRUST_PROXY_SSL_HEADER', False) else None
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
