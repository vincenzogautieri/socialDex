import os
import re
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR/'.env')
SECRET_KEY=os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY: raise RuntimeError('Run python setup_demo.py first.')
DEBUG=os.environ.get('DJANGO_DEBUG','False')=='True'
ALLOWED_HOSTS=['localhost','127.0.0.1','[::1]']
CSRF_TRUSTED_ORIGINS=[]
CSRF_USE_SESSIONS=True
# Narrow, development-only exception for the Codespaces private reverse proxy.
if DEBUG and os.environ.get('CODESPACES')=='true':
    name=os.environ.get('CODESPACE_NAME',''); domain=os.environ.get('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','app.github.dev')
    if re.fullmatch(r'[a-z0-9-]+',name) and domain=='app.github.dev':
        host=f'{name}-8000.{domain}'
        ALLOWED_HOSTS.append(host)
        CSRF_TRUSTED_ORIGINS.extend(['https://'+host,'https://localhost:8000'])
INSTALLED_APPS=['API.apps.ApiConfig','accounts.apps.AccountsConfig','django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='socialDex.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION='socialDex.wsgi.application'
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'socialdex-v2.sqlite3'}}
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.'+n} for n in ('UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator')]
LANGUAGE_CODE='en-us'; TIME_ZONE='UTC'; USE_I18N=True; USE_TZ=True
STATIC_URL='/static/'
DEFAULT_AUTO_FIELD='django.db.models.AutoField'
LOGIN_URL='login'; LOGIN_REDIRECT_URL='home'; LOGOUT_REDIRECT_URL='login'
SESSION_COOKIE_NAME='socialdex_v2_session'; SESSION_COOKIE_HTTPONLY=True; SESSION_COOKIE_SAMESITE='Lax'
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF=True
X_FRAME_OPTIONS='DENY'
SEPOLIA_RPC_URL=os.environ.get('SEPOLIA_RPC_URL','')
