from .base import *

DEBUG = True

INSTALLED_APPS += []

ALLOWED_HOSTS = ['*']

MIDDLEWARE += [ ]




#cloud

# DATABASES = {
#     "default": {
#         'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
#         "NAME": 'pegado_uok_qa_new',  # Or path to database file if using sqlite3.
#         "USER":'postgres123devdb',
#         "PASSWORD": 'oTUPEKLgIbixnoThIk3t',
#         "HOST": 'postgresql-database.cy34fxnypth7.ap-south-1.rds.amazonaws.com' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
#         "PORT":  '5432',# Set to empty string for default.
#     }
# }


DATABASES = {
    "default": {
        'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
        "NAME": 'pegado_uok_prod_latest',  # Or path to database file if using sqlite3.
        "USER":'postgres123devdb',
        "PASSWORD": 'oTUPEKLgIbixnoThIk3t',
        "HOST": 'postgresql-database.cy34fxnypth7.ap-south-1.rds.amazonaws.com' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
        "PORT":  '5432',# Set to empty string for default.
    }
}



# DATABASES = {
#     "default": {
#         'ENGINE': 'django_tenants.postgresql_backend', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
#         "NAME": 'pegado_uok_uat_31_08', # Or path to database file if using sqlite3.
#         "USER":'postgres',
#         "PASSWORD": 'root',
#         "HOST": 'localhost' , # Empty for localhost through domain sockets or '127.0.0.1' for localhost through TCP.
#         "PORT": '5432',# Set to empty string for default.
#     }
# }
