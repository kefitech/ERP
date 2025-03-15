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
import numpy as np

def round_off(digit):
  res = digit
  if "." in digit:
    digi = digit.split(".")
    res = digi[0]+"."+digi[1][0]
    if res.split(".")[1] in ["1", "2", "3", "4"]:
      res = res.split(".")[0]+"."+"5"
    if res.split(".")[1] in ["6", "7", "8", "9"]:
      res = str(round(float(res)))
  if "." not in res:
    res = str(float(res))
  return res

def mark_encrpt(data):
  with open("pvt_key_me.pem", "r") as privatefile:
    private_key = privatefile.read()
  f = Fernet(private_key.encode())
  #encrypted_mark = f.encrypt(round_off(data).encode())
  encrypted_mark = f.encrypt((data).encode())
  return encrypted_mark


def mark_decrypt(data):
  with open("pvt_key_me.pem", "r") as privatefile:
    private_key=privatefile.read()
  f=Fernet(private_key.encode())
  decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()
  return decrypted_mark


            
def passmark_encrpt(data):
  with open("pvt_key_me.pem", "r") as privatefile:
    private_key = privatefile.read()
  f = Fernet(private_key.encode())
  encrypted_mark = f.encrypt(data.encode())
  return encrypted_mark


class MarkRegeneration(APIView):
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
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True).data
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type":prg_type_ser},status_code=status.HTTP_200_OK,template_name='mark_regenerate.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='mark_regenerate.html')

    def post(self,request):

        try:
            user=request.user
            exam_id=request.data.get("exam_id")
            course_id=request.data.get("course_id")
            moderation=ModerationDefinition.objects.filter(exam_id=exam_id).exists()
            if moderation:
              
              return format_response(False, MOD_EFFECT_ALREADY_MSG, {},  status_code=status.HTTP_200_OK)
            result_generation=ResultGenerationStatus.objects.filter(exam_id=exam_id).exists()
            if result_generation:
              
              return format_response(False, RESULT_ALREADY_GEN_SUCCESS_MSG, {},  status_code=status.HTTP_200_OK)
            digital_false_numbers=DigitalFalseNumber.objects.filter(exam_registration_course__exam_registration__exam_id=exam_id,exam_registration_course__student_semester_course__prgm_sem_course__course_id=course_id).exclude(status_id=5).values(fno=F('id')).all()
            # print(digital_false_numbers)
            # return ""
            # digital_false_numbers=ExaminerFalseNumberMark.objects.values(fno=F('examiner_false_number__digital_false_no_id')).all()
            for digital_false_number in digital_false_numbers:
                mlist=ExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no_id=digital_false_number.get('fno')).values_list('mark').all()
                marl_list = list(map(lambda url: mark_decrypt(url[0]), mlist))
                # print("length ",len(marl_list))
                if len(marl_list)==1:
                    # print(marl_list)
                        
                    prg_cors_sem=BundleCandidateMapper.objects.filter(status_id=ACTIVE_STATE, digital_false_no=digital_false_number.get('fno')).last().bundle
                    course=prg_cors_sem.programme_course_semester.course
                    prg_type=prg_cors_sem.programme_course_semester.programme_semester.programme.programme_type
                    maxMark=CourseParamsValue.objects.filter(course_parms_programme_type__programme_type=prg_type, status_id=ACTIVE_STATE,course=course, course_parms_programme_type__course_parms__code=ESA_PASS_MINIMUM_CODE).last().course_parmas_value

                    qp_code=prg_cors_sem.qp_code
                    #pass_min_diff=float(maxMark)-float(round_off(marl_list[0]))
                    pass_min_diff=float(maxMark)-float((marl_list[0]))

                    if pass_min_diff < 0:
                        pass_min_diff=0
                    if pass_min_diff == 0:
                        result_status=True
                    else:
                        result_status=False
                    pass_min_diff =   passmark_encrpt(str(float(pass_min_diff)))
                    exmfalsnumrfinal=FalseNumberMark.objects.filter(digital_false_no=digital_false_number.get("fno")).first()
                    if exmfalsnumrfinal:
                        exmfalsnumrfinal.result_status=result_status
                        exmfalsnumrfinal. pass_min_diff=pass_min_diff
                        exmfalsnumrfinal.mark=mark_encrpt(marl_list[0])
                        # exmfalsnumrfinal=FalseNumberMark.objects.create(qp_code=qp_code, result_status=result_status, pass_min_diff=pass_min_diff, digital_false_no_id=digital_false_number.get("fno"), mark=mark_encrpt(marl_list[0]), created_by=user, status_id=ACTIVE_STATE)
                        exmfalsnumrfinal.save()
                    # print(exmfalsnumrfinal)
                elif len(marl_list)>1:
                    marl_list=list(map(float,marl_list))
                    marl_list.sort()
                    mark_diff=np.diff(marl_list)
                    # print(mark_diff)
                    # mark_diff=[abs(float(marl_list[0])-float(marl_list[1])),abs(float(marl_list[1])-float(marl_list[2]))]if
                    if len(mark_diff)>1:

                      if mark_diff[0]>=mark_diff[1]:

                          marl_list=marl_list[-2:]
                          # print(marl_list)
                      else:
                          marl_list=marl_list[0:2]
                    # print(marl_list)
                    mark=str(sum(map(lambda x:float(x),marl_list))/2)
                    # print("final mark",mark)
                    prg_cors_sem=BundleCandidateMapper.objects.filter(status_id=ACTIVE_STATE, digital_false_no=digital_false_number.get('fno')).last().bundle
                    
                    course=prg_cors_sem.programme_course_semester.course
                    prg_type=prg_cors_sem.programme_course_semester.programme_semester.programme.programme_type
                    maxMark=CourseParamsValue.objects.filter(course_parms_programme_type__programme_type=prg_type, status_id=ACTIVE_STATE,course=course, course_parms_programme_type__course_parms__code=ESA_PASS_MINIMUM_CODE).last().course_parmas_value

                    qp_code=prg_cors_sem.qp_code
                    #pass_min_diff=float(maxMark)-float(round_off(mark))
                    pass_min_diff=float(maxMark)-float((mark))

                    if pass_min_diff < 0:
                        pass_min_diff=0
                    if pass_min_diff == 0:
                        result_status=True
                    else:
                        result_status=False
                    pass_min_diff =   passmark_encrpt(str(float(pass_min_diff)))
                    exmfalsnumrfinal=FalseNumberMark.objects.filter(digital_false_no=digital_false_number.get("fno")).first()
                    if exmfalsnumrfinal:
                        exmfalsnumrfinal.result_status=result_status
                        exmfalsnumrfinal. pass_min_diff=pass_min_diff
                        exmfalsnumrfinal.mark=mark_encrpt(mark)
                        exmfalsnumrfinal.save()
                chief_mlist=ExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no_id=digital_false_number.get('fno'),examiner_false_number__camp_rol_allo__camp_group__group__name=CHIEF_EXAMINER).first()
                if chief_mlist:
                  chief_mark= mark_decrypt(chief_mlist.mark)
                  #pass_min_diff=float(maxMark)-float(round_off(chief_mark))
                  pass_min_diff=float(maxMark)-float((chief_mark))

                  if pass_min_diff < 0:
                      pass_min_diff=0
                  if pass_min_diff == 0:
                      result_status=True
                  else:
                      result_status=False
                  pass_min_diff =   passmark_encrpt(str(float(pass_min_diff)))
                  exmfalsnumrfinal=FalseNumberMark.objects.filter(digital_false_no=digital_false_number.get("fno")).first()
                  if exmfalsnumrfinal:
                    exmfalsnumrfinal.result_status=result_status
                    exmfalsnumrfinal. pass_min_diff=pass_min_diff
                    exmfalsnumrfinal.mark=mark_encrpt(chief_mark)
                    exmfalsnumrfinal.save()
        
            return format_response(True, "Mark updated successfully", data={}, status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, INTERNAL_SERVER_ERROR, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




class Examlist(ListAPIView):
    def get(self, request):
        try:
            # month = request.GET.get('month_id')
            # year = request.GET.get('year_id')
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            examobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prg,programme_semester__semester=sem)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='mark_regenerate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='mark_regenerate.html') 




 