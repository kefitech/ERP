from django.utils import timezone
from datetime import datetime, date, timedelta
from django.shortcuts import render
from util.models import *
from django.shortcuts import redirect, render
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from rest_framework import generics
from .serializers import *
import datetime
from iteration_utilities import unique_everseen
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
from river.utils.exceptions import RiverException  
from rest_framework import permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)

import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser

from django.db.models import Count
from django.views.generic import ListView
from iteration_utilities import unique_everseen

# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
import csv, io

class ExamRegCountPrgmType(ListAPIView):
    def get(self,request):
        try:
           
            pgm_type=ExamRegCountPrgmTypeSerializers(Programme.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            pgm_type  = list(unique_everseen(pgm_type))
            return format_response(
                True, 
                'success', 
                data = {
                    'pgm_type': pgm_type
                },
                status_code=status.HTTP_200_OK,
                template_name='exam_reg_report.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_reg_report.html')    


class ExamRegCountPrgmGroup(ListAPIView):
    def post(self,request):
        try:
            
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_grp_id=request.data.get('programme_group_id')

            programme_obj=Programme.objects.filter(programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).order_by('code').all()
          
            programmes=ExamRegCountPrgmGroupSerializer(programme_obj,many=True).data
            

            data={
                "pgm_classes":programmes,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='exam_reg_report.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_reg_report.html')


class ExamRegCountPrgmSchemes(ListAPIView):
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
            template_name='exam_reg_report.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_reg_report.html')


class ExamRegCountExaminations(ListAPIView):
    def post(self,request):
        try:
            
            pgm_id=request.data.get('prg_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')

            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).all()
            exams=CampExmExamRegCountPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data

            data={
                "exams":exams
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='exam_reg_report.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_reg_report.html')
        




class ExamRegCountView(APIView):
    def post(self, request):
        try:
            
            jsondata = request.data
            pgm_id = jsondata['prg']
            sem_id = jsondata['sem']
            pgm_typ_id = jsondata['programme_type_id']
            pgm_grp_id = jsondata['programme_group_id']
            scheme_id = jsondata['scheme_id']
            exam_id = jsondata['exam']
            pgm_id_obj=Programme.objects.filter(id=pgm_id).first()
            pgm_typ_id_name = pgm_id_obj.programme_type.title
            pgm_typ_id_name=pgm_id_obj.programme_type.title

            pgm_typ_id_obj=Programme.objects.filter(programme_type_id=pgm_typ_id).first()
            
            
            pgm_grp_id_obj=Programme.objects.filter(programme_group=pgm_grp_id).first()
            pgm_grp_id_name=pgm_grp_id_obj.programme_group.title
            
            pgm_id_obj=Programme.objects.filter(id=pgm_id).first()
            pgm_cls_name=pgm_id_obj.programme_class.title

            pgm_id_name=pgm_id_obj.name
            pgm_id_code=pgm_id_obj.code
            
            sem_scheme_id_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).first()
            scheme_id_name=sem_scheme_id_obj.scheme.title
            sem_id_name=sem_scheme_id_obj.programme_semester.semester.name
            
            # pgm_typ_id=request.data.get("programme_type_id")
            # pgm_grp_id=request.data.get('programme_group_id')
            # scheme_id=request.data.get('scheme_id')

            # pgm_id=request.data.get('programme_id')
            # pgm_typ_id=request.data.get("programme_type_id")     
            # pgm_grp_id=request.data.get('programme_group_id')
            # scheme_id=request.data.get('scheme_id')
            # sem_id=request.data.get('semester_id')
            # exam_id=request.data.get('exam')


            examcntrmap = ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).all()
            # collegelist = [name.exam_center.College.name for name in examcntrmap]
            collegecode = [name.exam_center.College.code for name in examcntrmap]
            
            exam_reg1 = ExamRegistration.objects.filter(exam_id=exam_id, status_id=HALLTICKET_PUBLISH_STATE).all()
            exam_reg2 = ExamRegistration.objects.filter(exam_id=exam_id, status_id__in=[ACTIVE_STATE,HALLTICKET_PUBLISH_STATE]).all()
                        
            today = date.today()
            examreg_end_date= ExaminationDate.objects.filter(exam_id= exam_id, status__label=ACTIVE, purpose__name=EXAM_DATE_WITH_SUPER_FINE_PURPOSE).first()
            exmend_date=examreg_end_date.end_date
            
            endDate=exmend_date+timedelta(days=20)
            
            if today >=exmend_date and today<=endDate:
                exam_reg=exam_reg2
            elif today>endDate:
                exam_reg=exam_reg1
            else:
                return format_response(False, BAD_GATEWAY, {}, STUDENTS_NOT_REGISTERED, status_code=status.HTTP_400_BAD_REQUEST, template_name='exam_reg_report.html')
           
            
            if not exam_reg:
                return format_response(False, BAD_GATEWAY, {}, STUDENTS_NOT_REGISTERED, status_code=status.HTTP_400_BAD_REQUEST, template_name='exam_reg_report.html')

            stat_list=[]
            for i in exam_reg:
                stat_list.append(i.status.id)
            
            print('LLLList',stat_list)


            exam_reg_list = list(exam_reg)
            courses = []
            courseobj = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_list).all()
            for i in courseobj:
                course_name = i.student_semester_course.prgm_sem_course.course.id
                courses.append(course_name)
            courses = list(unique_everseen(courses))
            
            
            
            result_data = []
            for clg_code in collegecode:
                for course in courses:
                    examregg = ExamRegistrationCourseMapper.objects.filter(
                                exam_registration__exam__id=exam_id,
                                exam_registration__status_id__in=stat_list,
                                student_semester_course__prgm_sem_course__course__id=course,
                                student_semester_course__prgm_sem_course__programme_semester__programme__id=pgm_id,
                                student_semester_course__prgm_sem_course__programme_semester__semester__id=sem_id,
                                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code=clg_code
                            ).values('student_semester_course__prgm_sem_course__course__name',
                                     'exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code',
                                     'exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name',
                                     'student_semester_course__prgm_sem_course__course__code').order_by('student_semester_course__prgm_sem_course__course__code', 'student_semester_course__prgm_sem_course__course__name','exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code').annotate(reg_count=Count('exam_registration__id')).first()
                   
                    
           
               
                    if examregg:
                        data = {
                            'collegelist': examregg["exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name"].replace(',',''),
                            'exam_reg_count': examregg['reg_count'],
                            'course_name': examregg['student_semester_course__prgm_sem_course__course__name'].replace(',',''),
                            'course_code': examregg['student_semester_course__prgm_sem_course__course__code'],
                            'collegecode': examregg['exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code'],
                            "pgm_typ_id_name":pgm_typ_id_name,
                            "pgm_grp_id_name":pgm_grp_id_name,
                            "pgm_cls_name":pgm_cls_name,
                            "pgm_id_name":pgm_id_name,
                            "pgm_id_code":pgm_id_code,
                            "scheme_id_name":scheme_id_name,
                            "sem_id_name":sem_id_name,
                        }
                        
                        result_data.append(data)
            
            return format_response(True, "success", data=result_data, status_code=status.HTTP_200_OK, template_name='exam_reg_report.html')

        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            # Handle exceptions or errors here
           
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='exam_reg_report.html')

class ExamRegCountPrint(APIView):
    def post(self,request):
        try:

           
            pgm_typ_id=request.data.get("programme_type_id")         
            pgm_typ_id_obj=Programme.objects.filter(programme_type_id=pgm_typ_id).first()
            pgm_typ_id_name=pgm_typ_id_obj.programme_type.title
            pgm_grp_id=request.data.get('programme_group_id')
            pgm_grp_id_obj=Programme.objects.filter(programme_group=pgm_grp_id).first()
            pgm_grp_id_name=pgm_grp_id_obj.programme_group.title
            pgm_id=request.data.get('programme_id')
            pgm_id_obj=Programme.objects.filter(id=pgm_id).first()
            pgm_cls_name=pgm_id_obj.programme_class.title
            pgm_id_name=pgm_id_obj.name
            pgm_id_code=pgm_id_obj.code
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')
            sem_scheme_id_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).first()
            scheme_id_name=sem_scheme_id_obj.scheme.title
            sem_id_name=sem_scheme_id_obj.programme_semester.semester.name
            exam_id=request.data.get('exam')
            exam_id_obj = ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).first()
            exam_id_name=exam_id_obj.exam.title
            examcntrmap = ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).all()
            collegelist = [name.exam_center.College.name for name in examcntrmap]
            exam_reg = ExamRegistration.objects.filter(exam_id=exam_id, status_id=HALLTICKET_PUBLISH_STATE).all()
            if not exam_reg:
                return format_response(False, BAD_GATEWAY, {}, STUDENTS_NOT_REGISTERED, status_code=status.HTTP_400_BAD_REQUEST, template_name='exam_reg_report.html')
           
            exam_reg_list = list(exam_reg)

            courses = []
            courseobj = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_list).all()
            for i in courseobj:
                course_name = i.student_semester_course.prgm_sem_course.course.id
                courses.append(course_name)
            courses = list(unique_everseen(courses))
            result_data = []
            for college_name in collegelist:
                for course in courses:

                    examregg = ExamRegistrationCourseMapper.objects.filter(
                        exam_registration__exam__id=exam_id,
                        exam_registration__status_id=13,
                        student_semester_course__prgm_sem_course__course__id=course,
                        student_semester_course__prgm_sem_course__programme_semester__programme__id=pgm_id,
                        student_semester_course__prgm_sem_course__programme_semester__semester__id=sem_id,
                        exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name=college_name
                    ).values('student_semester_course__prgm_sem_course__course__name',
                    'student_semester_course__prgm_sem_course__course__code',
                    'exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name',
                    'exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code'
                    ).order_by('student_semester_course__prgm_sem_course__course__code', 'student_semester_course__prgm_sem_course__course__name','exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name',
                    'exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code').annotate(reg_count=Count('exam_registration__id'))
               
                    
                    if examregg:
                        data = {
                            'collegelist': college_name,
                            'exam_reg_count': examregg[0]['reg_count'],
                            'course_name': examregg[0]['student_semester_course__prgm_sem_course__course__name'],
                            'course_code':examregg[0]['student_semester_course__prgm_sem_course__course__code'],
                            'collegecode': examregg[0]['exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code'],
                            
                            # "pgm_typ_id_name":pgm_typ_id_name,
                            # "pgm_grp_id_name":pgm_grp_id_name,
                            # # "pgm_cls_name":pgm_cls_name,
                            # "pgm_id_name":pgm_id_name,
                            # "pgm_id_code":pgm_id_code,
                            # "scheme_id_name":scheme_id_name,
                            # "sem_id_name":sem_id_name,


                        }
                        result_data.append(data)

            data={"pgm_typ_id_name":pgm_typ_id_name,"pgm_grp_id_name":pgm_grp_id_name,"pgm_cls_name":pgm_cls_name,"pgm_id_name":pgm_id_name,"pgm_id_code":pgm_id_code,"scheme_id_name":scheme_id_name,"sem_id_name":sem_id_name,"exam_id_name":exam_id_name,"result_data":result_data}
            print("data",data)
            return format_response(True, "success", data=data,status_code=status.HTTP_200_OK, template_name='exam_reg_report_print.html')
        except Exception as e:
                # Handle exceptions or errors here
                return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST)

