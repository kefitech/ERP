# from traceback import print_tb
import ast
import itertools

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





from django.db.models import Q, Prefetch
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
    ScrutinyApplicationPrintMinSerializer,
    ScrutinyDFMSerializer,
    CollegewiseScrutinyCourseSerializer,
    ProgramCourseListSerializersNew,
    CourseNumberSerializer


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

def level_mark(data):
   markobj = ScannedAnswersheetMark.objexts.filter(exr_as = data)



class CampWiseScrutinyOnscreenApplication(ListAPIView):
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
            program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data

            data={
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='onscreen_scrutiny_application_list_camp_wise.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='onscreen_scrutiny_application_list_camp_wise.html')
        




class CampWiseOnscreenScrutinyAnswersheet(ListAPIView):


    def post(self, request):
        try:
            cadidatecode=request.data['modeid']
            prg=request.data.get('prg')
            sem=request.data.get('sem')
            exam=request.data.get('exam')
            rev_course_id = request.data['rev_course_id']
            studentdet=StudentDetail.objects.get(candidate_code=cadidatecode)
            user=studentdet.student.user

            examreg = ExamRegistration.objects.filter(student_semester__student_details__student__user=user,exam=exam)
 
            scrutinycourseobj = RevaluationCourse.objects.filter(id =rev_course_id).first()
            dfm_id = scrutinycourseobj.digital_false_no.id
            digfalsenumobj = DigitalFalseNumber.objects.filter(id = dfm_id).first()
            course = digfalsenumobj.exam_registration_course.student_semester_course.prgm_sem_course.course.id
            course_code = digfalsenumobj.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            course_name = digfalsenumobj.exam_registration_course.student_semester_course.prgm_sem_course.course.name     


            programmeobj = Programme.objects.filter(id = prg).first()
            programme_type =programmeobj.programme_type.id

            corsparamtypobj = CourseParametersProgrammeType.objects.filter(course_parms__code = MAX_ESA_COURSE_PARAM_CODE,programme_type__id = programme_type).first()
            corsparamvalobj = CourseParamsValue.objects.filter(course= course,course_parms_programme_type= corsparamtypobj.id).first()
            course_param_value = corsparamvalobj.course_parmas_value

            finalmarkobj = FalseNumberMark.objects.filter(digital_false_no=dfm_id).first()
            finalmark = finalmarkobj.mark
            final_mark_awarded = mark_decryption(finalmark)

            first_level_mark = "NA"
            second_level_mark = "NA"
            third_level_mark = "NA"
          

            answersheetobj = ScannedAnswersheet.objects.filter(dfm = dfm_id).first()

            file = f"{settings.BASE_FILE_PATH}{answersheetobj.answersheet_url.url}"
                   
            examinerscnobj = ExaminerScannedAnswersheet.objects.filter(answersheet__dfm= dfm_id,).all()

            bundcandobj = BundleCandidateMapper.objects.filter(digital_false_no= dfm_id).all()
            bundle_list = []
            for bnd in bundcandobj:
                bundle_list.append(bnd.bundle.id)

                bundcampobj = BundleCamp.objects.filter(bundle__id__in = bundle_list).exclude(status_id=DELIVERED_TO_CAMP).all()
                bund_camp_list = [bndl.id for bndl in bundcampobj]
                   

            for exr in examinerscnobj:
                camp_roll_allo = [] 
                camp_roll_allo.append(exr.examiner.id)

                   
                bundexaminerobj = BundleExaminer.objects.filter(camp_rol_allo__id__in=camp_roll_allo, bundle_camp__id__in=bund_camp_list).first()

                if bundexaminerobj.evaluation_type.id == FIRST_LEVEL:
                      markobj = ScannedAnswersheetMark.objects.filter(exr_as = exr.id).first()
                      mark = markobj.response
                      first_level_mark = mark_decryption(mark)

                elif bundexaminerobj.evaluation_type.id == SECOND_LEVEL:
                      markobj = ScannedAnswersheetMark.objects.filter(exr_as = exr.id).first()
                      mark = markobj.response
                      second_level_mark = mark_decryption(mark)


                elif bundexaminerobj.evaluation_type.id == THIRD_LEVEL:
                      markobj = ScannedAnswersheetMark.objects.filter(exr_as = exr.id).first()
                      mark = markobj.response
                      third_level_mark = mark_decryption(mark)
                      

                
            cs = {
                "ansurl": file,
                "first_level_mark":first_level_mark,
                "second_level_mark":second_level_mark,
                "third_level_mark":third_level_mark,
                "final_mark_awarded":final_mark_awarded,
                "course_param_value":course_param_value,
                "cadidatecode":cadidatecode,
                "course_code":course_code,
                "course_name":course_name,


            }
            
            
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=cs,
                status_code=status.HTTP_201_CREATED,
                template_name="onscreen_scrutiny_application_list_camp_wise.html",
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return pagination_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

