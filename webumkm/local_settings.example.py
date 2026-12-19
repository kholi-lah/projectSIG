# Salin file ini menjadi "local_settings.py" (di folder yang sama), lalu isi
# password PostgreSQL milikmu sendiri. File local_settings.py tidak ikut
# ke GitHub (lihat .gitignore), jadi password tidak akan bocor.

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'webgis_db',
        'USER': 'postgres',
        'PASSWORD': 'ISI_PASSWORD_POSTGRES_KAMU',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
