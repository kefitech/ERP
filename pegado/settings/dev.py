from .base import *

DEBUG = True

INSTALLED_APPS += []

ALLOWED_HOSTS = ["*"]

MIDDLEWARE += []


# cloud

DATABASES = {
    "default": {
        "ENGINE": "django_tenants.postgresql_backend",  # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
        "NAME": "pegado_uok_uat2",  # Or path to database file if using sqlite3.
        "USER": "postgres",
        "PASSWORD": "y@w8xk282k7R?B-3",
        # "HOST": "127.0.0.1",  # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
        "HOST": '15.206.0.90', # for local running use this host
        "PORT": "5432",  # Set to empty string for default.
    }
}
