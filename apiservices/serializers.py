from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import * 
from util.models import *
from util.serializers import *
import base64
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import smart_str, force_str, smart_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.http import JsonResponse
from django.db.models import F,Q
from functools import reduce
from rest_framework.authtoken.models import Token
from django.conf import settings

import threading
from cryptography.fernet import Fernet

from simple_history.utils import bulk_create_with_history,bulk_update_with_history


class SemesterRegistrationScheduleListSerializer(serializers.ModelSerializer):
    programme_group=serializers.CharField(source='programme_semester.programme.programme_group.title')
    programme_type=serializers.CharField(source='programme_semester.programme.programme_type.title')
    programme_class=serializers.CharField(source='programme_semester.programme.programme_class.title')
    programme_code=serializers.CharField(source='programme_semester.programme.code')
    programme_title=serializers.CharField(source='programme_semester.programme.title')
    semester_title=serializers.CharField(source='programme_semester.semester.title')
    start_date=serializers.DateTimeField(format="%d-%m-%Y")
    end_date=serializers.DateTimeField(format="%d-%m-%Y")
    created_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    admission_year=serializers.CharField(source='admission_year.admission_year')
    class Meta:
        model = SemesterRegistration
        fields = ['id','admission_year','programme_group','programme_type','programme_class','programme_code','programme_title','semester_title','start_date','end_date','created_on']

class SemesterRegistrationSerializer(serializers.ModelSerializer):
    programme_group=serializers.CharField(source='programme_semester.programme.programme_group.title')
    programme_type=serializers.CharField(source='programme_semester.programme.programme_type.title')
    programme_class=serializers.CharField(source='programme_semester.programme.programme_class.title')
    programme_code=serializers.CharField(source='programme_semester.programme.code')
    programme_title=serializers.CharField(source='programme_semester.programme.title')
    semester_title=serializers.CharField(source='programme_semester.semester.title')
    start_date=serializers.DateTimeField(format="%d-%m-%Y")
    end_date=serializers.DateTimeField(format="%d-%m-%Y")
    created_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    admission_year=serializers.CharField(source='admission_year.admission_year')
    class Meta:
        model = SemesterRegistration
        fields = ['admission_year','programme_group','programme_type','programme_class','programme_code','programme_title','semester_title','start_date','end_date','created_on']


#===========================Programme Type Master Serializers=================================================
class ProgrammeTypeSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeTypeMaster

        fields=["id","code","title","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

#===========================Programme Group Master Serializers=======================================================
class ProgrammeGroupSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeGroupMaster

        fields=["id","title","code","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class ProgrammeClassSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeClassMaster

        fields=["id","title","code","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class ProgrammesSerializers(serializers.ModelSerializer):
    programme_class=serializers.CharField(source='programme_class.title')
    programme_type=serializers.CharField(source='programme_type.title')
    programme_group=serializers.CharField(source='programme_group.title')
    status=serializers.CharField(source='status.label')

    class Meta:
        model = Programme
        fields = ['id','title','code','programme_class','programme_type','programme_group','status']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }