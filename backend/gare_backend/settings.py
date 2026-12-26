"""
Django settings for GARE FCE Archives Backend project.
"""
from pathlib import Path
import importlib.util
import os
from urllib.parse import parse_qs, urlparse
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / '.env')
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = (
    os.environ.get('DJANGO_SECRET_KEY')
    or os.environ.get('SECRET_KEY')
    or 'django-insecure-gare-fce-pki-secret-key-change-in-production-2026'
)

DEBUG = os.environ.get('DEBUG', 'True').strip().lower() in ('1', 'true', 'yes', 'oui', 'on')

_raw_hosts = os.environ.get('ALLOWED_HOSTS', '*')
ALLOWED_HOSTS = [h.strip() for h in _raw_hosts.split(',') if h.strip()] or ['*']

_raw_csrf = os.environ.get('CSRF_TRUSTED_ORIGINS', '')
CSRF_TRUSTED_ORIGINS = [o.strip() for o in _raw_csrf.split(',') if o.strip()]

for _env_domain in ('RENDER_EXTERNAL_HOSTNAME', 'RAILWAY_PUBLIC_DOMAIN'):
    _dom = os.environ.get(_env_domain, '').strip()
    if _dom:
        if '*' not in ALLOWED_HOSTS and _dom not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(_dom)
        _origin = f"https://{_dom}"
        if _origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(_origin)

_fly_app = os.environ.get('FLY_APP_NAME', '').strip()
if _fly_app:
    _fly_host = f"{_fly_app}.fly.dev"
    if '*' not in ALLOWED_HOSTS and _fly_host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_fly_host)
    if f"https://{_fly_host}" not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(f"https://{_fly_host}")

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    if os.environ.get('FORCE_HTTPS', 'False').strip().lower() in ('1', 'true', 'yes', 'oui'):
        SECURE_SSL_REDIRECT = True
        SESSION_COOKIE_SECURE = True
        CSRF_COOKIE_SECURE = True

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'archives.apps.ArchivesConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

if importlib.util.find_spec('whitenoise') is not None:
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')

ROOT_URLCONF = 'gare_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'archives.context_processors.chronos_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'gare_backend.wsgi.application'

# Database Configuration (PostgreSQL via DATABASE_URL ou variables DB_*)
DATABASE_URL = os.environ.get('DATABASE_URL', '').strip()
DB_ENGINE = os.environ.get('DB_ENGINE', 'postgresql')

if DATABASE_URL:
    _db_url = urlparse(DATABASE_URL)
    _db_query = parse_qs(_db_url.query)
    _db_options = {}
    if 'sslmode' in _db_query and _db_query['sslmode']:
        _db_options['sslmode'] = _db_query['sslmode'][0]
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': _db_url.path.lstrip('/'),
            'USER': _db_url.username or '',
            'PASSWORD': _db_url.password or '',
            'HOST': _db_url.hostname or 'localhost',
            'PORT': str(_db_url.port or 5432),
            **({'OPTIONS': _db_options} if _db_options else {}),
        }
    }
elif DB_ENGINE == 'postgresql':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ.get('DB_NAME', 'gare_fce_db'),
            'USER': os.environ.get('DB_USER', 'postgres'),
            'PASSWORD': os.environ.get('DB_PASSWORD', 'laneMiche11'),
            'HOST': os.environ.get('DB_HOST', 'localhost'),
            'PORT': os.environ.get('DB_PORT', '5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Indian/Antananarivo' # Fuseau horaire Madagascar UTC+3
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATIC_DIR = BASE_DIR / 'static'
STATIC_DIR.mkdir(exist_ok=True)
STATICFILES_DIRS = [STATIC_DIR]
if (BASE_DIR.parent / 'static').is_dir():
    STATICFILES_DIRS.append(BASE_DIR.parent / 'static')

MEDIA_URL = '/media/'
MEDIA_ROOT = Path(os.environ.get('MEDIA_ROOT', BASE_DIR / 'media'))
MEDIA_ROOT.mkdir(parents=True, exist_ok=True)

# Autoriser l'affichage des documents PDF scannés dans les iframes de la même application
X_FRAME_OPTIONS = 'SAMEORIGIN'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = 'connexion'
LOGIN_REDIRECT_URL = 'tableau_de_bord'
LOGOUT_REDIRECT_URL = 'connexion'


# Notifications email Brevo HTTP API 
BREVO_API_KEY = os.environ.get('BREVO_API_KEY', '').strip()
EMAIL_EXPEDITEUR = os.environ.get('EMAIL_EXPEDITEUR', '').strip()
EMAIL_NOM_EXPEDITEUR = os.environ.get('EMAIL_NOM_EXPEDITEUR', 'GARE FCE — Archives').strip()
_raw_admin_emails = os.environ.get('EMAIL_ADMIN_NOTIFICATION', '')
EMAIL_ADMIN_NOTIFICATION = [e.strip() for e in _raw_admin_emails.split(',') if e.strip()]

_render_host = os.environ.get('RENDER_EXTERNAL_HOSTNAME', '').strip()
SITE_URL = os.environ.get('SITE_URL', '').strip() or (f"https://{_render_host}" if _render_host else '')


EMAIL_HOST = os.environ.get('EMAIL_HOST', '').strip()
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True').strip().lower() in ('1', 'true', 'yes', 'oui')
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '').strip()
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '').strip()
DEFAULT_FROM_EMAIL = EMAIL_EXPEDITEUR or EMAIL_HOST_USER or 'noreply@fce.mg'