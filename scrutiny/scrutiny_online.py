from dataclasses import dataclass
from django.db.models import Count
import base64
from river.models import State
from .serializers import (
    CampExamProgramSemSerializer,
    CollegeScrutinyCourseSerializer,
    PgmCourseSer,
    ProgramClassMasterSerializers,
    ProgramGroupMasterSerializers,
    ProgramSemesterSerializer,
    ProgramSerializers,
    ProgramtypemasterSerializers,
    StudentSectionSerializer

)
import ast
from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import *
import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
from cryptography.fernet import Fernet


from django.db.models import Q
from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
logger = logging.getLogger(__name__)
cache = TTLCache(1024, 86400)
logger = logging.getLogger(__name__)


class CollegeWiseScrutiny(ListAPIView):
    def get(self, request):
        try:

            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)

            subsection = []
            for subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            programmetypes = ProgramtypemasterSerializers(
                prgm_type, many=True).data
            data = {

                "pgm_types": programmetypes,


            }
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class Programmesgrp(ListAPIView):
    def post(self, request):
        try:
            pgm_type = request.data.get('programme_type_id')

            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = []
            for subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection, programme__programme_type_id=pgm_type).order_by('-programme__title')
            prgm_grp = []
            for subsectprg in subsectionprg:

                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            program_group_data = ProgramGroupMasterSerializers(
                prgm_grp, many=True).data

            data = {
                "pgm_groups": program_group_data,
            }
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class Programmescls(ListAPIView):
    def post(self, request):
        try:
            pgm_grp_id = request.data.get('programme_group_id')
            pgm_typ_id = request.data.get('programme_type_id')
            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = []
            for subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection, programme__programme_type_id=pgm_typ_id, programme__programme_group_id=pgm_grp_id).order_by('-programme__title')
            prgm_class = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer = ProgramClassMasterSerializers(
                prgm_class, many=True).data

            data = {
                "pgm_classes": programme_class_serializer,
            }
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class Programmes(ListAPIView):
    def post(self, request):
        try:
            pgm_grp_id = request.data.get('programme_group_id')
            pgm_typ_id = request.data.get('programme_type_id')
            pgm_class_id = request.data.get('programme_class_id')
            programme_obj = Programme.objects.filter(
                programme_class_id=pgm_class_id, programme_type_id=pgm_typ_id, programme_group_id=pgm_grp_id).all()
            programmes = ProgramSerializers(programme_obj, many=True).data

            data = {
                "programmes": programmes
            }

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class Schemes(ListAPIView):
    def post(self, request):
        try:
            pgm_id = request.data.get('programme_id')
            scheme_obj = UniversityRegulationSchemeProgramme.objects.filter(
                programme_id=pgm_id).all()
            schemes = UniversityRegulationSchemeProgrammeNewSerializer(
                scheme_obj, many=True).data
            programme_semester_obj = ProgrammeSemester.objects.filter(
                programme_id=pgm_id).all()
            semesters = ProgramSemesterSerializer(
                programme_semester_obj, many=True).data
            data = {
                "schemes": schemes,
                "semesters": semesters
            }
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class Examinations(ListAPIView):
    def post(self, request):
        try:
            pgm_id = request.data.get('programme_id')
            scheme_id = request.data.get('scheme_id')
            sem_id = request.data.get('semester_id')

            exam_programme_semester_mapping_obj = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id, programme_semester__semester_id=sem_id, scheme_id=scheme_id).all()
            exams = CampExamProgramSemSerializer(exam_programme_semester_mapping_obj, many=True).data
            data = {
                "exams": exams
            }
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class Courseonline(ListAPIView):
    def post(self, request):
        try:
            pgm_id = request.data.get('programme_id')
            scheme_id = request.data.get('scheme_id')
            sem_id = request.data.get('semester_id')
            exam_id = request.data.get('exam_id')
            pgmsemid=ProgrammeSemester.objects.filter(programme=pgm_id,semester=sem_id)
           
            courselist=ProgrammeCourseSemester.objects.filter(programme_semester__in=pgmsemid).all()
            coursel=PgmCourseSer(courselist,many=True).data


            data = {
                'coursel':coursel

            }
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_application_list_online_eva.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='scrutiny_application_list_online_eva.html')


class CollegeWiseScrutinyApplicationList(ListAPIView):
    def post(self,request):
        try:
            exam_id=request.data.get('exam_id')
            prg=request.data.get('prg')
            sem=request.data.get('sem')
            cour=request.data.get('cour')
            scrobj=RevaluationCourse.objects.select_related('revaluation_application','digital_false_no').filter(digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__programme_semester__programme=prg,digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__programme_semester__semester=sem,revaluation_application__revaluation_application_type__code='03',digital_false_no__exam_registration_course__exam_registration__exam=exam_id,digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course=cour,revaluation_application__status_id=1)
           
            scrutiny_applications=CollegeScrutinyCourseSerializer(scrobj,many=True).data
            lab=State.objects.get(id=1)
            
            data={
                "scrutiny_applications":scrutiny_applications,
                "status":str(lab),
                 }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_online_eva.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_online_eva.html')


 
def mark_decrypt(data):



    with open("pvt_key_me.pem", "r") as privatefile:

        private_key=privatefile.read()

    f=Fernet(private_key.encode())

    decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()

    return decrypted_mark

class ScrutinyAnswersheetview(ListAPIView):
     def post(self,request):
        try:
            cadidatecode=request.data['modeid']
            prg=request.data.get('prg')
            sem=request.data.get('sem')
            studentdet=StudentDetail.objects.get(candidate_code=cadidatecode)
            user=studentdet.student.user
            studdetails=StudentSemester.objects.filter(student_details=studentdet.id,colg_batch_prgm_sem__prgm_semester__semester=sem,colg_batch_prgm_sem__prgm_semester__programme=prg).last()

            examrege=ExamRegistration.objects.filter(student_semester=studdetails.id).last()
            examreg = ExamRegistration.objects.filter(student_semester__student_details__student__user=user,exam=examrege.exam.id)
            candidate_details=[]
            qusdata=[]
            data=StudentSectionSerializer(studdetails)
            qusdata.append(data.data)
            for qus in qusdata:
              candidate_details.append({"candidate_code":qus["candidate_code"],"student_full_name":qus["student_full_name"],"photo_url":qus["photo_url"]})


            examregcousr= ExamRegistrationCourseMapper.objects.filter(exam_registration__in = examreg,student_semester_course__student_semester__student_details__student__user=user).order_by('student_semester_course__prgm_sem_course__course_order')

            digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr).values_list('id',flat=True)
            digilist=list(digitfalsenum)
            scrutinycourse=RevaluationCourse.objects.select_related('digital_false_no','digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course').filter(digital_false_no_id__in=digilist).filter(digital_false_no_id__in=digilist,revaluation_application__revaluation_application_type__code='03')
            




            data = []

            if scrutinycourse:
                ans_link=ScannedAnswersheet.objects.filter(dfm_id__in=digilist).values_list('answersheet_url',flat=True)
                ans_id=ScannedAnswersheet.objects.filter(dfm_id__in=digilist).values_list('id',flat=True)
                exans_id=ExaminerScannedAnswersheet.objects.filter(answersheet__in=ans_id).values_list('id',flat=True)
                mark=ScannedAnswersheetMark.objects.filter(exr_as__in=exans_id).first()
                encmark=mark_decrypt(mark.mark)
                
                                
                response=ScannedAnswersheetMark.objects.filter(exr_as__in=exans_id).first()
                encresponse=json.loads(mark_decrypt(response.response))

                data.append(encresponse)

               
            return format_response(
            True,
            
            FETCH_SUCCESS_MSG,
            status_code=status.HTTP_200_OK,
            data={'ansurl':ans_link,'encmark':encmark,'encresponse':encresponse, "data1":data,"candidate_details":candidate_details},
            template_name='scrutiny_application_list_online_eva.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_online_eva.html')





        

