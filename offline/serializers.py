from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import *
import base64
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

from rest_framework import serializers #importing restfrmaework
from util.models import * # importing modeles we created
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


class CampExmPrgmSemSerializer(serializers.ModelSerializer):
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

