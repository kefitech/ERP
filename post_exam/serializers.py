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

class ExamProgrammeTypeSerializer(serializers.ModelSerializer):     

    class Meta :
      model = ProgrammeTypeMaster
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
class ExamProgrammeClassSerializer(serializers.ModelSerializer):     

    class Meta :
      model = ProgrammeClassMaster
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class ProgrammeListSerializers(serializers.ModelSerializer):
    
    class Meta:
        model=Programme
        fields=["id","code","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class ProgrammeWiseCollegeSerializer(serializers.ModelSerializer):
    college_name = serializers.CharField(source ='college_department.college.name')
    college_code = serializers.CharField(source ='college_department.college.code')
    college_id = serializers.CharField(source ='college_department.college.id')
    
    class Meta:
        model=CollegeProgramme
        fields=["college_id","college_name","college_code"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

######################open-course-mark-list-view###################

class ProgrammeTypeGroupMasterSerializers(serializers.ModelSerializer):
    type_id=serializers.CharField(source="programme_type.id")
    group_id=serializers.CharField(source="programme_group.id")
    title=serializers.SerializerMethodField()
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
            # print(prgm_type + "(" + prgm_grp + ")")
            return prgm_type + "(" + prgm_grp + ")"
        except:
            return "NA"
        
class ProgrammeandclassMasterSerializer(serializers.ModelSerializer):
    programme_classs = serializers.CharField(source="programme_class.title",default="NA")
    class Meta:   
        model = Programme
        fields = ["id", "title", "code","programme_duration_count","programme_classs"]
        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class ExaminationCenterDateSerializer(serializers.ModelSerializer): 
    collegeid=serializers.CharField(source='College.id',read_only=True)
    collegename=serializers.CharField(source='College.name',read_only=True)
    class Meta :
      model = ExaminationCenter
      fields = ["id","name","code","collegeid","collegename"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
 

