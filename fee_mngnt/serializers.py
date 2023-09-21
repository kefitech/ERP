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

# class ExamRegistrationCollegeSerializer(serializers.ModelSerializer):
#     exam_id=serializers.CharField(source='exam.id',default='NA')
#     #exam_title=serializers.CharField(source='exam.title',default='NA')
#     #college_name=serializers.CharField(source='student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name',default='NA')
#     class Meta:
#         model = ExamProgrammeSemesterMapping

#         fields = ["id","exam_id"]

#         extra_kwargs ={
#             'created_on': {'write_only': True},
#             'updated_on': {'write_only': True},
#             'created_by': {'write_only': True},
#             'updated_by': {'write_only': True}
            
#             }

class ExamRegistrationCollegeSerializer(serializers.ModelSerializer):
    
    
    college_id=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.id',default='NA')
    code=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code',default='NA')
    college_name=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name',default='NA')
    
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["college_id","code","college_name",]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }

class RegistrationCollegeSerializer(serializers.ModelSerializer):

    college_id=serializers.CharField(source='student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.id',default='NA')
    code=serializers.CharField(source='student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code',default='NA')
    college_name=serializers.CharField(source='student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name',default='NA')
    
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["college_id","code","college_name",]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }

class ExamTypeCollegeStudentSerializer(serializers.ModelSerializer):
    student_first_name = serializers.CharField(source='exam_registration.student_semester.student_details.student.user.first_name')
    student_last_name = serializers.CharField(source='exam_registration.student_semester.student_details.student.user.last_name')
    candidate_code = serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    amount=serializers.CharField(source='amount_to_paid')
    payment_type = models.ForeignKey(PaymentTypeMaster,on_delete=models.CASCADE)
    exam_registration=serializers.CharField(source='exam_registration.id')
    exam_type=serializers.CharField(source='exam_registration.exam.exam_type.name')
   
   
    class Meta:
        model=ExamRegistrationPaymentType
        fields=["student_first_name","student_last_name","candidate_code","amount","payment_type","exam_registration","exam_type"]

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 
    


class ExamRegistrationPaymentSerializer(serializers.ModelSerializer):

    amount_to_paid=serializers.CharField()
    
    class Meta:
        model = ExamRegistrationPaymentType

        fields = ["amount_to_paid"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }




class ExaminationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Examination
        fields=["id","title","code","exam_type","question_paper_delivery_type","season","month","year"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class PaymentHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model=tbl_payment_details
        fields=["txn_date"]
        # ,"amount","exam_registration"
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

