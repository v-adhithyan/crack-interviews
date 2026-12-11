from pathlib import Path
import os

from dotenv import load_dotenv

from config.compat import patch_django_context_copy_for_python_314

patch_django_context_copy_for_python_314()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

_dotenv_override = os.getenv("DJANGO_DOTENV_OVERRIDE")
if _dotenv_override is None:
    _dotenv_override = str(os.getenv("DJANGO_SETTINGS_MODULE", "").endswith(".dev"))

load_dotenv(BASE_DIR / ".env", override=_dotenv_override.lower() in {"1", "true", "yes", "on"})

QUESTION_DRAFT_TOKEN_SHA256 = os.getenv("QUESTION_DRAFT_TOKEN_SHA256", "").strip()

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-secret-key-change-me")
ALLOWED_HOSTS = [host.strip() for host in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "django_q",
    "rest_framework",
    "apps.core",
    "apps.website",
    "apps.product",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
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

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "product_dashboard"
LOGOUT_REDIRECT_URL = "home_page"

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("DJANGO_CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:3001").split(",")
    if origin.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "http://localhost:8000").split(",")
    if origin.strip()
]

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
}

PYTHON_EXECUTABLE = os.getenv("PYTHON_EXECUTABLE", "python3")
JAVA_EXECUTABLE = os.getenv("JAVA_EXECUTABLE", "java")
JAVAC_EXECUTABLE = os.getenv("JAVAC_EXECUTABLE", "javac")
JAVA_RELEASE = int(os.getenv("JAVA_RELEASE", "17"))
COMPILE_TIMEOUT_SECONDS = float(os.getenv("COMPILE_TIMEOUT_SECONDS", "8"))
CODE_TIMEOUT_SECONDS = float(os.getenv("CODE_TIMEOUT_SECONDS", "2"))
CODE_RUNNER_IMAGE = os.getenv("CODE_RUNNER_IMAGE", "crack-interviews-code-runner:local")
CODE_RUNNER_MODE = os.getenv("CODE_RUNNER_MODE", "docker").strip().lower()
CODE_MEMORY_LIMIT = os.getenv("CODE_MEMORY_LIMIT", "128m")
CODE_CPU_LIMIT = float(os.getenv("CODE_CPU_LIMIT", "0.5"))
CODE_PROCESS_LIMIT = int(os.getenv("CODE_PROCESS_LIMIT", "32"))

HACKERLEAP_AI_MODE = os.getenv("HACKERLEAP_AI_MODE", "manual").strip().lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_REALTIME_MODEL = os.getenv("OPENAI_REALTIME_MODEL", "gpt-realtime-2")
OPENAI_REALTIME_VOICE = os.getenv("OPENAI_REALTIME_VOICE", "marin")
OPENAI_REALTIME_TRANSCRIPTION_MODEL = os.getenv("OPENAI_REALTIME_TRANSCRIPTION_MODEL", "gpt-4o-mini-transcribe")
OPENAI_FEEDBACK_MODEL = os.getenv("OPENAI_FEEDBACK_MODEL", OPENAI_MODEL)
HACKERLEAP_CODE = os.getenv("HACKERLEAP_CODE", "http://localhost:3000")

Q_CLUSTER = {
    "name": "HackerLeap",
    "workers": int(os.getenv("DJANGO_Q_WORKERS", "1")),
    "timeout": int(os.getenv("DJANGO_Q_TIMEOUT", "600")),
    "retry": int(os.getenv("DJANGO_Q_RETRY", "900")),
    "queue_limit": int(os.getenv("DJANGO_Q_QUEUE_LIMIT", "50")),
    "bulk": int(os.getenv("DJANGO_Q_BULK", "5")),
    "orm": os.getenv("DJANGO_Q_ORM", "default"),
}

# Explicit override for PDF subprocesses under embedded servers such as uWSGI.
RESUME_PDF_PYTHON = os.getenv("RESUME_PDF_PYTHON", "")

# PDF work runs in qcluster: send diagnostics to the worker's stderr/task log.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "pdf": {"format": "{asctime} {levelname} {name} pid={process} {message}", "style": "{"},
    },
    "handlers": {
        "pdf_console": {"class": "logging.StreamHandler", "stream": "ext://sys.stderr", "formatter": "pdf"},
    },
    "loggers": {
        name: {"handlers": ["pdf_console"], "level": "INFO", "propagate": False}
        for name in (
            "apps.product.resume_builder", "apps.product.resume_pdf_jobs", "apps.product.resume_pdf_views",
            "apps.product.public_resume_views",
        )
    },
}

# Never map this directory to a public static/media URL.
PUBLIC_RESUME_PDF_ROOT = Path(os.getenv('PUBLIC_RESUME_PDF_ROOT', str(BASE_DIR / 'private_exports')))
PUBLIC_RESUME_QUEUE_LIMIT = int(os.getenv('PUBLIC_RESUME_QUEUE_LIMIT', '10'))
PUBLIC_RESUME_GLOBAL_QUEUE_LIMIT = int(os.getenv('PUBLIC_RESUME_GLOBAL_QUEUE_LIMIT', '50'))
PUBLIC_RESUME_IP_EXPORTS_PER_HOUR = int(os.getenv('PUBLIC_RESUME_IP_EXPORTS_PER_HOUR', '10'))
# Only set when the reverse proxy REPLACES this header with the verified client IP.
PUBLIC_RESUME_CLIENT_IP_HEADER = os.getenv('PUBLIC_RESUME_CLIENT_IP_HEADER', '')
PUBLIC_SITE_URL = os.getenv('PUBLIC_SITE_URL', 'https://www.hackerleap.com').rstrip('/')
MIDDLEWARE.insert(0, 'apps.product.public_resume_middleware.PublicResumePrivacyMiddleware')

AI_USE_SHARED_KEY_FOR_LOCAL_DEV = False
