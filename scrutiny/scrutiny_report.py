# from traceback import print_tb
import ast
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
import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone



from django.db.models import Q
from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
logger=logging.getLogger(__name__)
from django.contrib import messages
cache=TTLCache(1024,86400)
from .serializers import (

    EmailOTPSerializer,
    ExamScheduleNewSerializer,
    CampExmPrgmSemSerializer,
    ExaminationScheduleCourseSerializer,
    ExaminationScheduleCampSerializer,
    ScrutinyApplicationSerializer,
    CollegewiseScrutinyApplicationSerializer,
    PaymentStatusSerializerNew,
    StuedSectionSerializer,
    QpCodeSerializer,
    ScrutinyApplicationPrintSerializer,
    CollegewiseScrutinyCourseSerializer,
    ProgramCourseListSerializersNew,
    CourseNumberSerializer,
    ScrutinyReportListSerializer,
    ScruitinyCourseDataSerializer


    )
logger=logging.getLogger(__name__)

from river.models import State
import base64
from django.db.models import Count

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
  encrypted_mark = f.encrypt(round_off(data).encode())
  return encrypted_mark

def passmark_encrpt(data):
  with open("private_key.pem", "r") as privatefile:
    private_key = privatefile.read()
  f = Fernet(private_key.encode())
  encrypted_mark = f.encrypt(data.encode())
  return encrypted_mark




class ScrutinyReport(ListAPIView):
    def get(self,request):
       
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
           

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
           
            subsectionprg1=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgm_type)
            
            prgm_grp=[]
           
            
            for subsectprg in subsectionprg1:
                   
              prgm_grp.append(subsectprg.programme)
           
            program_group_data =  ProgrammeTypeGroupMasterSerializers(prgm_grp,many=True).data
           
            program_group_data  = list(unique_everseen(program_group_data))
            
            data={
                "pgm_groups":program_group_data,

                 }
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_report.html'
            )


        except Exception as e:
            
            logger.error(e,exc_info=True)

            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_report.html')



class ScrutinyReportPrgm(ListAPIView):
    def post(self,request):
        try:
            
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_grp_id=request.data.get('programme_group_id')
           

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=pgm_typ_id,programme__programme_group_id=pgm_grp_id).order_by('-programme__title')
          
            prgm_class=[]
            for subsectprg in subsectionprg:
                 if subsectprg.programme.programme_class not in prgm_class:
                     prgm_class.append(subsectprg.programme.programme_class)
            # programme_class_serializer=ProgrammeClassMasterSerializers(prgm_class,many=True).data
            programme_obj=Programme.objects.filter(programme_class_id__in=prgm_class,programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).order_by('code').all()
          
            programmes=ProgrammeScritinySerializers(programme_obj,many=True).data

            data={
                "pgm_classes":programmes,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_report.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_report.html')


class ScrutinyReportSchemes(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
           
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data
            programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
            semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data
          
            data={
                "schemes":schemes,
                "semesters":semesters
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_report.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_report.html')

class ScrutinyReportExaminations(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('prg_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')

            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).all()
            exams=CampExmPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data

            data={
                "exams":exams
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_report.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_report')
        

class ScrutinyReportMarkList(ListAPIView):
    def post(self,request):
        try:
            exam_id=request.data.get('exam_id') 
           
            prg=request.data.get('prg')
           
            sem=request.data.get('sem')
            
            exam=Examination.objects.filter(id=exam_id).first()

            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=prg,programme_semester_course__programme_semester__semester_id=sem).distinct("programme_semester_course__course__id")


            courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data
            coursecodelist = []
            for i in examination_schedule_obj:
                    coursecodelist.append(i.programme_semester_course.course.id)
            scrutiny_obj=RevaluationApplication.objects.select_related('exam_registration','exam_registration__exam').prefetch_related('exam_registration__exam',
            'revaluationcourse_set','revaluationcourse_set__digital_false_no','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle__bundlecamp_set','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle__bundlecamp_set__camp').filter(exam_registration__exam=exam,status_id=1,revaluation_application_type__code='03',revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=coursecodelist).distinct('revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')

            scrutiny_applications=ScrutinyApplicationSerializer(scrutiny_obj,many=True).data
           

            # scrutiny_applications=ScrutinyReportListSerializer(scrobj,many=True).data
            # scrutiny_newmark=ScruitinyCourseDataSerializer(scrutiny_obj,many=True).data
            
            

            scrutiny_data = []

            for scrt in scrutiny_applications:
                    for crs_data in scrt["course_data"]:
                        
                            scrutiny_data.append({"rev_cors_id":crs_data["rev_course_id"],
                                                "candidate_code":scrt["candidate_code"],
                                                "candidate_name":scrt["candidate_name"],
                                                "course_name":crs_data["course_name"],
                                                "rev_appln_status":crs_data["rev_status"],
                                                "actualmark":crs_data["actual_mark"],
                                                "newmark":crs_data["new_mark"],
                                                "result":crs_data["result"],
                                                "maxMrk":scrt["maxMark"],
                                            }) 
           
            
            data={
                "scrutiny_applications":scrutiny_data,
               

                 }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_report.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_report.html')
        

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

def mark_decryption(encryp_mark):
    """
    Returns decrypted mark
    """

    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()

    f = Fernet(private_key.encode())
    lenth=len(encryp_mark) - 1
    mymark=encryp_mark[2:lenth]
    decrypted_message = f.decrypt((str(mymark).encode()))
    decry_mark = decrypted_message.decode()

    return decry_mark


class ScrutinyReportPublish(ListAPIView):
    def post(self,request):
        try:
           
            exam_id=request.data.get('exam_id')
           
            user=request.user
            programid=request.data.get('prg_id')
           
            digitalfalsenobj=RevaluationCourse.objects.filter(digital_false_no__exam_registration_course__exam_registration__exam=exam_id).first()
           
            digitalfalsenumber=digitalfalsenobj.digital_false_no.id
           
            

            scrutinymarkobj=ScrutinyMark.objects.filter(digital_false_no__id=digitalfalsenumber).first()
            if(scrutinymarkobj.status_id==RESULT_PUBLISHED):
                return format_response(True,RES_ALREADY_PUBLISH_MSG,
                    status_code=status.HTTP_200_OK,template_name='scrutiny_report.html')
                
            scrutinymarkobj.comments="Result published"
            scrutinymarkobj.status_id=RESULT_PUBLISHED
            scrutinymarkobj.updated_by=user
            scrutinymarkobj.save()
            
            dfm_obj=DigitalFalseNumber.objects.filter(id=digitalfalsenumber).first()
            course = dfm_obj.exam_registration_course.student_semester_course.prgm_sem_course.course.id

           
            programtypeobj=Programme.objects.filter(id=programid).first()
            programtype=programtypeobj.programme_type.id
            coursparam=CourseParameters.objects.filter(code=MAX_ESA_COURSE_PARAM_CODE).first()
            coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=programtype).first()
            maxMark=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course_id=course,status_id=ACTIVE_STATE).last().course_parmas_value

            newmarkobj=RevaluationCourse.objects.filter(digital_false_no__id=digitalfalsenumber).first()
            

            newmarks=newmarkobj.new_mark
            decrypt_newmark=mark_decryption(newmarks)
           
            pass_min_diff=float(maxMark)-float(decrypt_newmark)
            if pass_min_diff < 0:
                pass_min_diff=0
            if pass_min_diff == 0:
                result_status=True
            else:
                result_status=False
            with open ("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            encrypted_mark = f.encrypt(decrypt_newmark.encode())

            decrypted_message = f.decrypt(encrypted_mark)
                       
            pass_min_diff =   f.encrypt(str(pass_min_diff).encode())
            
           
            dfmmarkobj=FalseNumberMark.objects.filter(digital_false_no__id=digitalfalsenumber).first()
           
            dfmmarkobj.mark=newmarks
            dfmmarkobj.pass_min_diff=pass_min_diff
            dfmmarkobj.updated_by=user
            dfmmarkobj.save()
            
            return format_response(
            True,
            RES_PUBLISH_SUCCESS_MSG,
           
            status_code=status.HTTP_200_OK,template_name='scrutiny_report.html')
           
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_report.html')