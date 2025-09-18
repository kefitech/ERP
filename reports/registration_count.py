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
from itertools import groupby
from collections import defaultdict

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
                        print("\nyyyyyy")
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
                    
                    print("\nresult_data",result_data)
            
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

class ExamRegStudentCount(APIView):
    def get(self,request):
        return format_response(True,"success",{},status_code=status.HTTP_200_OK,template_name='student_exam_reg_report.html')
    
    def post(self,request):
        try:
            exam_code = request.data.get('exam_code')
            
            exam = Examination.objects.filter(code = exam_code).first()
            if not exam:
                return format_response(False,INVALID_EXAMCODE,{},INVALID_EXAMCODE,status_code=status.HTTP_404_NOT_FOUND)
            exam_name = exam.title

            exam_pyt = ExamRegistrationPaymentType.objects.filter(exam_registration__exam = exam,status_id__in = [SUCCESS_STATE]).all()

            exam_reg = [exm.exam_registration.id for exm in exam_pyt]

            reg = unique_everseen(exam_reg)

            total_reg = ExamRegistration.objects.filter(id__in = reg).all()
            total = total_reg.count()
            supp_reg = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = total_reg, exam_type_id__in = [2,3]).values_list("exam_registration",flat = True).distinct()
            imp_sup = supp_reg.count()
            regular_reg = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = total_reg, exam_type_id = 1).values_list("exam_registration",flat = True).distinct()
            reg_count = regular_reg.count()

            return format_response(True,"success",data = {"exam_name":exam_name, "exam_code":exam_code, "total":total, "sup_imp_count":imp_sup, "reg_count":reg_count},status_code=status.HTTP_200_OK,template_name='student_exam_reg_report.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamRegCollegeStudentCount(APIView):
    def post(self,request):
        try:
            exam_code = request.data.get('exam_code')

            exam = Examination.objects.filter(code = exam_code).first()
            exam_pyt = ExamRegistrationPaymentType.objects.filter(exam_registration__exam = exam,status_id__in = [SUCCESS_STATE]).all()

            exam_reg = [exm.exam_registration.id for exm in exam_pyt]
           

            mappings = ExamRegistrationCentreMapper.objects.filter(exam_registration_id__in = exam_reg).select_related("exam_center__College").values("exam_center__College__id","exam_center__College__name","exam_center__College__code","exam_registration")

            examtypes = defaultdict(set)
            for er_id, etype in ExamRegistrationCourseMapper.objects.filter(exam_registration_id__in=exam_reg).values_list("exam_registration_id", "exam_type_id"):
                examtypes[er_id].add(etype)


            college_data = []
            for college_id, group in groupby(sorted(mappings, key=lambda x: x["exam_center__College__id"]), key=lambda x: x["exam_center__College__id"]):
                group = list(group)
                regs = {g["exam_registration"] for g in group}
                total = len(regs)
                regular = sum(1 for r in regs if 1 in examtypes[r])
                sup_imp = sum(1 for r in regs if examtypes[r] & {2, 3})
            
                college_data.append({
                    "college_name": group[0]["exam_center__College__name"],
                    "college_code": group[0]["exam_center__College__code"],
                    "total_count": total,
                    "regular_count": regular,
                    "sup_imp_count": sup_imp
                })
            
            return format_response(True,"success",data = {"college_data":college_data},status_code=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamRegCourseStudentCount(APIView):
    def post(self,request):
        try:
            exam_code = request.data.get('exam_code')
            exam = Examination.objects.filter(code = exam_code).first()
            exam_pyt = ExamRegistrationPaymentType.objects.filter(exam_registration__exam = exam,status_id__in = [SUCCESS_STATE]).all()
            exam_sch_crs = ExaminationSchedule.objects.filter(exam = exam).all()
            exam_reg = [pyt.exam_registration for pyt in exam_pyt]
            course_list = []
            for crs in exam_sch_crs:
                stud_cors = StudentSemesterCourse.objects.filter(prgm_sem_course = crs.programme_semester_course).values_list("id")
                exam_reg_crs = ExamRegistrationCourseMapper.objects.filter(student_semester_course__id__in = stud_cors, exam_registration__in = exam_reg).values_list("id")
                overall_count = exam_reg_crs.count()
                reg_crs = ExamRegistrationCourseMapper.objects.filter(id__in = exam_reg_crs, exam_type__id = 1).values_list("id")
                regular_count = reg_crs.count()
                sup_imp = ExamRegistrationCourseMapper.objects.filter(id__in = exam_reg_crs, exam_type__id__in = [2,3]).values_list("id")
                supimp_count = sup_imp.count()
                crs_name = crs.programme_semester_course.course.name
                crs_code = crs.programme_semester_course.course.code
                course_list.append({"course_name":crs_name, "course_code":crs_code, "reg_count":regular_count, "supimp_count":supimp_count, "overall_count":overall_count})

            coursewise_list = unique_everseen(course_list)
            return format_response(True,"success",data = {"course_data":coursewise_list},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)