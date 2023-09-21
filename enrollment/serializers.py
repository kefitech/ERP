from rest_framework import serializers
from util.models import *
from util.constants import *
from.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import *
import base64
import json
from django.db.models import Count,Q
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
from django.db.models import F
from functools import reduce
from rest_framework.authtoken.models import Token

import threading
from cryptography.fernet import Fernet

from simple_history.utils import bulk_create_with_history,bulk_update_with_history


class ProgrammeClassSerializers(serializers.ModelSerializer):
    pclass=serializers.CharField(source='programme_class.title')

    class Meta:
        model=Programme
        fields=["id","code","title","pclass"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

#=================Caste Master Serializer======================

class CasteSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserCasteMaster

        fields = ["id","name"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}


        }




class SemesterRegistrationProgrammeSerializer(serializers.ModelSerializer):
    prg_id=serializers.CharField(source='programme_semester.programme.id')
    programme_code=serializers.CharField(source='programme_semester.programme.code')
    programme_title=serializers.CharField(source='programme_semester.programme.title')
    programme_class=serializers.CharField(source='programme_semester.programme.programme_class_id')

    class Meta:
        model = SemesterRegistration
        fields = ['prg_id','programme_code','programme_title','programme_class']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

class UniversityRegulationSchemeProgrammeTypeSerializer(serializers.ModelSerializer):
    prg_type_id=serializers.CharField(source='programme.programme_type.id')
    prg_type_name=serializers.CharField(source='programme.programme_type.title')
    class Meta:
        model = SemesterRegistration
        fields = ['prg_type_id','prg_type_name']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
class EnrollmentSerializer(serializers.ModelSerializer):
    prg_id=serializers.CharField(source='clg_batch_prgm.college_programm.programme.id')
    programme_title=serializers.CharField(source='clg_batch_prgm.college_programm.programme.title')
    colg=serializers.CharField(source='clg_batch_prgm.college_programm.college_department.college.name')
    class Meta:
        model = EnrollmentScheduleDate
        fields = ['id','start_date','end_date','clg_batch_prgm','prg_id','programme_title','colg']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}


        }


        


class ProgrammeTypeSerializer(serializers.ModelSerializer):

    class Meta :
      model = ProgrammeTypeMaster
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},
          }

class CCGenProgrammeClassSerializer(serializers.ModelSerializer):

    class Meta :
      model = ProgrammeClassMaster
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},
          }

class CCGenAdmissionYear(serializers.ModelSerializer):

    class Meta :
      model = AdmissionYearMaster
      fields = ["id","academic_year","admission_year"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},
          }
