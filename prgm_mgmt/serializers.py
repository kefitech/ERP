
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
class ProgrammeGroupSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeGroupMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
        

class ProgrammeTypeMasterSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeTypeMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

class ProgrammeMasterSerializer(serializers.ModelSerializer):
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

