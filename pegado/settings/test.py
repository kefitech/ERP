from .base import *
DEBUG = False

INSTALLED_APPS += []

ALLOWED_HOSTS = ['*']

MIDDLEWARE += [ ]





# DATABASES = {
#     "default": {
#         'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
#         "NAME": 'pegado_uok_yellow',  # Or path to database file if using sqlite3.
#         "USER":'postgres123devdb',
#         "PASSWORD": 'oTUPEKLgIbixnoThIk3t',
#         "HOST": 'postgresql-database.cy34fxnypth7.ap-south-1.rds.amazonaws.com' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
#         "PORT":  '5432',# Set to empty string for default.
#     }
# }


# DATABASES = {
#     "default": {
#         'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
#         "NAME": 'pegado_uok_prod',  # Or path to database file if using sqlite3.
#         "USER":'postgres123devdb',
#         "PASSWORD": 'oTUPEKLgIbixnoThIk3t',
#         "HOST": 'postgresql-database.cy34fxnypth7.ap-south-1.rds.amazonaws.com' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
#         "PORT":  '5432',# Set to empty string for default.
#     }
# }

DATABASES = {
    "default": {
        'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
        "NAME": 'pegado_uok_uat_newgen_ug',  # Or path to database file if using sqlite3.
        "USER":'postgres',
        "PASSWORD": 'y@w8xk282k7R?B-3',
        "HOST": '34.240.190.244',#'34.240.190.244',#  ,Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
        "PORT":  '5432',# Set to empty string for default.
    }
}
