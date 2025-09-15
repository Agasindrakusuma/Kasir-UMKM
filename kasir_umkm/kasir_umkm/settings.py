from kasir_umkm.settings_original import *
import os, datetime
from datetime import timedelta


#untuk memuncul kan dubugin ketika error
DEBUG = 1

ALLOWED_HOSTS = ['*']


#untuk konfigurasi templates 
TEMPLATES[0]['DIRS'].append(os.path.join(BASE_DIR, 'templates'))
TEMPLATES[0]['OPTIONS']['context_processors'].append('django.template.context_processors.media')

#untuk konfigurasi file static
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'kasir_umkm_admin/static'),
    os.path.join(BASE_DIR, 'kasir_umkm_app/static'),
]
STATIC_ROOT= os.path.join(BASE_DIR, 'assets_root')

#untuk kofigurasi media upload
MEDIA_URL = '/media/'
MEDIA_ROOT =  os.path.join(BASE_DIR, 'media')

# Konfigurasi DATABASE
DATABASES['default']['ENGINE'] = 'django.db.backends.postgresql'
DATABASES['default']['NAME'] = 'umkm_kasir'
DATABASES['default']['USER'] = 'postgres'
#pastikan password ini benar sesuai dengan pasword postgres kita
DATABASES['default']['PASSWORD'] = '123'
DATABASES['default']['HOST'] = 'localhost'
DATABASES['default']['PORT'] = 5432

LANGUAGE_CODE = 'id'
USE_L10N = True
