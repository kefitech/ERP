from re import template
from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth       
from django.shortcuts import render,redirect
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
from iteration_utilities import unique_everseen #for remove dict
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth
from datetime import datetime
from river.utils.exceptions import RiverException  
from rest_framework.generics import ListAPIView
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.pagination import *
from .serializers import *
from datetime import date
from django.db.models import F
logger=logging.getLogger(__name__)
from configparser import ConfigParser
import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser
from django.db.models import Q
from iteration_utilities import unique_everseen
from cryptography.fernet import Fernet
from .moderation import config_uat2

class ResultGeneration(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='result_generation.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_generation.html')
class ExamList(ListAPIView):
    def post(self,request):
        try:
            prg_id=request.data['prg_id']
            examid=request.data['exam']
            exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=prg_id,exam__id = examid).values_list('exam_id',flat=True)
            examinationobj=Examination.objects.filter(id__in=exam_prg_sem)
            examinationser=ExaminationResultGenerationSerializer(examinationobj,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"examinationser":examinationser.data},status_code=status.HTTP_200_OK,template_name='result_generation.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_generation.html')
class ResultGenerationView(ListAPIView):
    def post(self,request):
        try:
            examid=request.POST.get('examid')
            examinationobj=Examination.objects.filter(id=examid).first()
            examinationser=ExaminationResultGenerationSerializer(examinationobj)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"examinationser":examinationser.data},status_code=status.HTTP_200_OK,template_name='result_generation.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_generation.html')
class ResultGenerationAdd(ListAPIView):
    def post(self,request):
        try:
            examid=request.data['examid']
            status_fetch=State.objects.filter(label="IN PROGRESS").first()
            res_gen_status=ResultGenerationStatus(exam_id=examid,description="Result Generated",code="01",created_by=request.user,created_on=timezone.now(),status=status_fetch)
            res_gen_status.save()
            exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(exam_id=examid).first()
            res_gen_status_array=[]
            programme_type_array=[]
            programme_group_array=[]
            programme_class_array=[]
            programme_array=[]
            res_gen_status_array.append(res_gen_status.id)
            programme_type_array.append(exam_prg_sem.programme_semester.programme.programme_type.id)
            programme_group_array.append(exam_prg_sem.programme_semester.programme.programme_group.id)
            programme_class_array.append(exam_prg_sem.programme_semester.programme.programme_class.id)
            programme_array.append(exam_prg_sem.programme_semester.programme.id)
            input_data={"programme_type":programme_type_array,"programme_group":programme_group_array,"programme_class":programme_class_array,"programme":programme_array,"res_gen_status":res_gen_status_array}
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur=conn.cursor()
            cur.execute("call uok.result_generate_proc(%s,%s)",(Json(input_data),'res'))
            conn.commit()
            result = cur.fetchone()
            conn.close()

            return format_response(True,result[0],status_code=status.HTTP_200_OK,template_name='result_generation.html')
        except Exception as e:   
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_generation.html')
