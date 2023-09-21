import ast
import string
from venv import create
from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings 
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import  *
from datetime import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
import json
import pandas
from rest_framework.parsers import MultiPartParser
import csv, io
from django.shortcuts import render
from django import forms
from django.contrib.auth.models import User,Group
from .serializers import *
from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
from .serializers import (
    ProgrammeClassSerializers,
    CasteSerializers )
logger=logging.getLogger(__name__)
from django.contrib import messages

cache=TTLCache(1024,86400)

class EmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)
    def run(self):
        self.email.send()

class Util:
    @staticmethod
    def send_email(data):
        email = EmailMessage(
            subject=data['email_subject'], body=data['email_body'], to=[data['to_email']])
        EmailThread(email).start()


#=========================================================================#
#          Candidate Code Generation Programme Type  API Start            #
#=========================================================================#

class CCodeGenScheduleProgrammeTypeList(ListAPIView):  
    def get(self, request):
        try:
            jsondata=request.data
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                # print(subsectprg)
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                    
            programme_type_serializer=ProgrammeTypeSerializer(prgm_type,many=True)
            
            return format_response(True,"success",{"prgtype":programme_type_serializer.data},status_code=status.HTTP_200_OK,template_name="c_code_gen_schedule.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="c_code_gen_schedule.html")  

#=========================================================================#
#          Candidate Code Generation Programme Type  API End              #
#=========================================================================#

#=========================================================================#
#          Candidate Code Generation Programme Group API Start            #
#=========================================================================#

class CCodeGenScheduleProgrammeGroupList(ListAPIView):  
    def post(self, request):
        try:
            jsondata=request.data
            prgm_type=request.data.get('prgm_type[]')
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="c_code_gen_schedule.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='c_code_gen_schedule.html"') 


#=========================================================================#
#          Candidate Code Generation Programme Group  API End             #
#=========================================================================#

#=========================================================================#
#          Candidate Code Generation Programme Group API Start            #
#=========================================================================#

class CCodeGenScheduleProgrammeClassList(ListAPIView):  
    def post(self, request):
        try:
            jsondata=request.data
            
            prgm_type=request.data.get('prgm_type[]')
            prgm_group=request.data.get('prgm_group[]')
            
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id__in=prgm_group,programme__programme_type_id__in=prgm_type).order_by('-programme__title')
            
            prgm_cls=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_cls:
                    prgm_cls.append(subsectprg.programme.programme_class)
            programme_class_serializer=CCGenProgrammeClassSerializer(prgm_cls,many=True)
            
            return format_response(True,"success",{"prgcls":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="c_code_gen_schedule.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='c_code_gen_schedule.html"') 


#=========================================================================#
#          Candidate Code Generation Programme Group  API End             #
#=========================================================================#

#=========================================================================#
#          Candidate Code Generation Admission Year  API Start            #
#=========================================================================#

class CCodeGenScheduleAdmissionYear(ListAPIView):  
    def post(self, request):
        try:
            jsondata=request.data
            prgm_type=request.data.get('prgm_type[]')
            prgm_group=request.data.get('prgm_group[]')
            prgm_class=request.data.get('prgm_class[]')
            adm_year=request.data.get('adm_year[]')

            
            adm_year=AdmissionYearMaster.objects.filter().all()
            adm_year=CCGenAdmissionYear(adm_year,many=True)
            print(adm_year)
            
            return format_response(True,"success",{"admyear":adm_year.data},status_code=status.HTTP_200_OK,template_name="c_code_gen_schedule.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='c_code_gen_schedule.html"') 


#=========================================================================#
#          Candidate Code Generation Admission Year  API End             #
#=========================================================================#

#=========================================================================#
#          Candidate Code Generation Admission Year  API Start            #
#=========================================================================#

class CCodeGenScheduleCollegeList(APIView):  
    def post(self, request):
        try:
            jsondata=request.data

            adm_year=AdmissionYearMaster.objects.filter().all()
            adm_year=CCGenAdmissionYear(adm_year,many=True)
            print(adm_year)
            
            return format_response(True,"success",{"admyear":adm_year.data},status_code=status.HTTP_200_OK,template_name="c_code_gen_schedule.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='c_code_gen_schedule.html"') 


#=========================================================================#
#          Candidate Code Generation Admission Year  API End             #
#=========================================================================#