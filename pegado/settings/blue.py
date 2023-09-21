from .base import *
DEBUG = False
INSTALLED_APPS += []
ALLOWED_HOSTS = ['*']
MIDDLEWARE += [ ]


#cloud
# DATABASES = {
#     "default": {
#         'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
#         "NAME": 'pegado_uok_blue',  # Or path to database file if using sqlite3.
#         "USER":'postgres123devdb',
#         "PASSWORD": 'oTUPEKLgIbixnoThIk3t',
#         "HOST": 'postgresql-database.cy34fxnypth7.ap-south-1.rds.amazonaws.com' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
#         "PORT":  '5432',# Set to empty string for default.
#     }
# }

# DATABASES = {
#     "default": {
#         'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
#         "NAME": 'pegado_uok_qa',  # Or path to database file if using sqlite3.
#         "USER":'postgres',
#         "PASSWORD": 'zPmPymr&kMp8J22r',
#         "HOST": 'localhost' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
#         "PORT":  '5432',# Set to empty string for default.
#     }
# }

DATABASES = {
    "default": {
        'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
        "NAME": 'pegado_uok_blue', # Or path to database file if using sqlite3.
        "USER":'postgres',
        "PASSWORD": 'zPmPymr&kMp8J22r',
        "HOST": 'localhost' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
        "PORT": '5432',# Set to empty string for default.
    }
}