from rest_framework import serializers #importing restfrmaework
from util.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import *  
import base64
import json
import datetime
from datetime import datetime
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
from cryptography.fernet import Fernet
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from django.db.models import Q


class ExamRegCountPrgmTypeSerializers(serializers.ModelSerializer):
    type_id=serializers.CharField(source="programme_type.id")
    group_id=serializers.CharField(source="programme_group.id")
    title=serializers.SerializerMethodField()
    # code=serializers.CharField()
    # description=serializers.CharField()

    class Meta:
        model=Programme

        fields=["type_id","group_id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
    def get_title(self, obj):
        try:
           
            prgm_type=obj.programme_type.title
            prgm_grp=obj.programme_group.title
           
            return prgm_type + "(" + prgm_grp + ")"
        except:
            return "NA"


class ExamRegCountPrgmGroupSerializer(serializers.ModelSerializer):
    programme_id=serializers.CharField(source="id")
    title=serializers.SerializerMethodField()
   
    class Meta:
        
        model=Programme
        fields=["programme_id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_title(self, obj):
        try:
           
            prgm_type=obj.programme_class.title
            prgm_grp=obj.name
            prgm_code=obj.code

            
            return prgm_type + "(" + prgm_grp + ")"+"(" + prgm_code + ")"
        except:
            return "NA"


class CampExmExamRegCountPrgmSemSerializer(serializers.ModelSerializer):
    exam_id=serializers.CharField(source='exam.id',default='NA')
    exam_title=serializers.CharField(source='exam.title',default='NA')
    exam_code=serializers.CharField(source='exam.code',default='NA')
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["id","exam_id","exam_title","exam_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
class  ProgrammeSemesterExamSerializers(serializers.ModelSerializer):

    exam_title =serializers.CharField(source='exam.title')
    exam_id =serializers.CharField(source='exam.id')
    
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields=["exam_id","exam_title",]

    extra_kwargs = {
    'created_on': {'write_only': True},
    'updated_on': {'write_only': True},
    'created_by': {'write_only': True},
    'updated_by': {'write_only': True},

    }
class ExamineWebCampScheduleSerializer(serializers.ModelSerializer):
    camp_schedule_id = serializers.IntegerField()
    camp_name = serializers.CharField(
        source="camp_schedule.camp_display_name", default="NA"
    )

    class Meta:
        model = CampRoleAllocation
        fields = ["camp_schedule_id", "camp_name"]
        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class ProgrammeClassSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeClassMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

class ProgrammeFetchSerializer(serializers.ModelSerializer):

    class Meta:
        
        model = Programme

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
