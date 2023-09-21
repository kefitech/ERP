#Api for University Management
from django.shortcuts import render
from util.models import *
from util.serializers import *
from prgm_mgmt.serializers import *
from camp_mgmt.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User,Group
import json
from util.constants import *
from datetime import datetime as dt
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework.parsers import MultiPartParser
from rest_framework import renderers,viewsets
from django.contrib import auth
from django.contrib.auth.models import User,Group
from iteration_utilities import unique_everseen
from django.http import HttpResponseRedirect
# from rest_framework.reverse import reverse
from river.utils.exceptions import RiverException

import pandas

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from django_filters import rest_framework as filters
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger = logging.getLogger(__name__)
states = [ACTIVE_STATE, PENDING_STATE]
#================================================================================#
#                     CAMP SCHEDULE Examiners Pool API START                                    #
#================================================================================#    


class ProgrammeByClassGroupTypeList(APIView):
    """API for Programme By Class, Group And Type."""
    def post(self, request):
        try:
            jsondata = request.data
            prggrp_id = jsondata['prggrp']
            prgclass_id = jsondata['prgclass']
            prg_type_id = jsondata['prg_typ_id']
            prgrms = Programme.objects.filter(
                programme_class_id = prgclass_id,
                programme_group_id = prggrp_id,
                programme_type_id = prg_type_id,
                status_id = ACTIVE_STATE
            ).distinct('code').order_by('code')
            programme_class_serializer = ProgrammeMasterSerializers(prgrms, many=True)
            return format_response(True, "success", {"prg":programme_class_serializer.data}, status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST,)    



class SemBySchemeListSyll(APIView):
    """API for Semester By Scheme, Group And Type."""

    def post(self, request):
        try:
            sem_list= []
            jsondata = request.data
            scheme_id = jsondata['scheme_id']
            # sylabus = SyllabusMaster.objects.get(pk=scheme_id).prgm_course_semester.all().values_list('programme_semester_id')
            # print('prgm_course_semester',sylabus)
            prgrm_sem = ProgrammeSemester.objects.filter(programme_id=jsondata['pgm_id']).values_list('semester_id')
            print('prgrm_sem', prgrm_sem)
            # for x in prgm_course_semester:
            #     prgrm_sem = ProgrammeSemester.objects.get(pk=x.programme_semester.id).semester_id
            #     sem = SemesterMaster.objects.get(pk=prgrm_sem)
            #     sem_list.append(sem)
            semester_serializer = SemesterMasterSerializer(unique_everseen(SemesterMaster.objects.filter(pk__in=prgrm_sem)), many=True)
            return format_response(True, "success", {"semester":semester_serializer.data}, status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST) 



class ExamByProgramSemList(APIView):
    """API for Exam By Scheme, Programme And Sem."""

    def post(self, request):
        try:
            jsondata = request.data
            pgm_id = jsondata['pgm_id']
            sem_id = jsondata['sem_id']
            scheme_id = jsondata['scheme_id']
            prpg_sem = ProgrammeSemester.objects.filter(
                programme_id=pgm_id,
                semester_id=sem_id
            ).distinct()
            exam_prgm = ExamProgrammeSemesterMapping.objects.filter(
                programme_semester__in=prpg_sem,
                scheme_id=scheme_id,
                status_id=ACTIVE_STATE
            ).all()
            
            serialize_data = ProgrammeSemesterExamSerializers(exam_prgm, many=True).data
            exam_list = []
            for exm in exam_prgm:
                exam_list.append(exm.exam.id)
            exam_obj = Examination.objects.select_related("exam_type","season","question_paper_delivery_type").prefetch_related('admission_yr','prgm_sem','prgm_details','purpose_list','schedule_list').filter(id__in=exam_list,status_id__in=states).all()
            serialize_data = ExamListSerializer(exam_obj, many=True).data
            return format_response(True, "success", {"exam":serialize_data}, status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST) 


class ExamTeachersCourseList(APIView):
    """Exam, programme, semester fetches teacher details."""

    def get(self, request):
        try:
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(
                True, 
                'success', 
                data = {
                    'pgm_type': pgm_type
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/teacher_course_list.html'
            )
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST, 
                template_name='camp_management/examiners_pool/teacher_course_list.html'
            )

    def post(self, request):
        try:
            states = [ACTIVE_STATE, PENDING_STATE]
            exam_schedule = ExaminationSchedule.objects.filter(
                ~Q(programme_semester_course__course__course_type_id=PRACTICAL),
                exam_id=request.data['exam'],
                status_id__in=states
            ).distinct().order_by('programme_semester_course__course__code')
            colg_tchrs = CollegeTeacherCourseByExamSerializers(exam_schedule, many=True)
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(
                True, 
                'success', 
                data = {
                    'table_data': colg_tchrs.data,
                    'pgm_type': pgm_type,
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/teacher_course_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                INTERNAL_SERVER_ERROR, 
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                template_name='camp_management/examiners_pool/teacher_course_list.html'
            )


class ExamTeachersCourseListPrint(APIView):
    """Exam, programme, semester fetches teacher details for print."""

    def get(self, request, pk):
        try:
            states = [ACTIVE_STATE, PENDING_STATE]
            exam_schedule = ExaminationSchedule.objects.filter(
                ~Q(programme_semester_course__course__course_type_id=PRACTICAL),
                exam_id=pk,
                status_id__in=states
            ).distinct().order_by('programme_semester_course__course__code')
            colg_tchrs = CollegeTeacherCourseByExamSerializers(exam_schedule, many=True)
            return format_response(
                True, 
                'success', 
                data = {
                    'table_data': colg_tchrs.data,
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/print/teacher_course_list_print.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                INTERNAL_SERVER_ERROR, 
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                template_name='camp_management/examiners_pool/print/teacher_course_list_print.html'
            )


class ExamTeachersList(APIView):

    def get(self, request):
        try:
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(
                True, 
                'success', 
                data = {
                    'pgm_type': pgm_type
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/teacher_student_course_list.html'
            )
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST, 
                template_name='camp_management/examiners_pool/teacher_student_course_list.html'
            )

    def post(self, request):
        try:
            teacher = []
            grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]

            exam_id=request.data['exam']
            exam_center_id=request.data['college']
            sem_id=request.data['semester']
            # scheme_id=request.data['scheme']
            programme_id=request.data['programm']
            programme_sem = ProgrammeSemester.objects.filter(
                programme=programme_id,
                semester=sem_id
            )

            colg_prgm_course = CollegeProgrammeCourseTeacher.objects.filter(
                ~Q(colg_batch_cors__prgm_cors_sem__course_id=PRACTICAL),
                colg_batch_cors__prgm_cors_sem__programme_semester__in=programme_sem,
                status_id__in=states,
                teacher_prgm__college_teacher__teacher__user__groups__in = grp_list
            ).distinct('colg_batch_cors__prgm_cors_sem__course__code').order_by('colg_batch_cors__prgm_cors_sem__course__code').values_list('colg_batch_cors__prgm_cors_sem__course_id')

            exam_col = ExaminationCenter.objects.filter(
                id=exam_center_id
            ).first()

            exam_col_obj = exam_col.College_id

            exam_reg = ExamRegistration.objects.filter(
                exam_id=exam_id,
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id = exam_col_obj
            ).distinct()
            # exam_val = ExaminationSchedule.objects.filter(
            #     exam_id=exam_id
            # ).first().programme_semester_course_id
            # stu_course =  StudentSemesterCourse.objects.filter(
            #     prgm_sem_course_id = exam_val
            # ).distinct()  

            for exam in colg_prgm_course:
                tchr_data = {}
                pgm_course = CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__prgm_cors_sem__course_id=exam)
                tchr_data['course_name'] = CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__prgm_cors_sem__course_id=exam).first().colg_batch_cors.prgm_cors_sem.course.title
                tchr_data['teachers'] = []
                for y in pgm_course:
                    try:
                        full_name = UserProfiles.objects.filter(user=y.teacher_prgm.college_teacher.teacher.user).first().full_name.title()
                    except:    
                        full_name = object.user.username.title()
                    teacher_camp = TeacherCampPreference.objects.filter(college_teacher=y.teacher_prgm.college_teacher).last()
                    if teacher_camp:
                        tchr_data['teachers'].append({'full_name':full_name, 'camp_teacher':teacher_camp.camp.camp_disp_name})

                total_exam_reg_count = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in = exam_reg, 
                    student_semester_course__prgm_sem_course__course_id = exam
                ).count()         
                appeared_exam_reg_count = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in = exam_reg, 
                    student_semester_course__prgm_sem_course__course_id = exam,
                    status_id=PRESENT_STATE
                ).count() 

                tchr_data['total_exam_reg_count'] = total_exam_reg_count
                tchr_data['appeared_exam_reg_count'] = appeared_exam_reg_count
                teacher.append(tchr_data)

            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(
                True, 
                'success', 
                data = {
                    'pgm_type': pgm_type, 
                    'tchr_data': teacher
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/teacher_student_course_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                INTERNAL_SERVER_ERROR, 
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                template_name='camp_management/examiners_pool/teacher_student_course_list.html'
            )


class ExamTeachersListPrintView(APIView):
    
    def get(self, request, pk1, pk2, pk3, pk4):
        try:
            teacher = []
            grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]

            exam_id=pk1
            exam_center_id=pk2
            sem_id=pk3
            # scheme_id=request.data['scheme']
            programme_id=pk4
            programme_sem = ProgrammeSemester.objects.filter(
                programme=programme_id,
                semester=sem_id
            )
            colg_prgm_course = CollegeProgrammeCourseTeacher.objects.filter(
                ~Q(colg_batch_cors__prgm_cors_sem__course_id=PRACTICAL),
                colg_batch_cors__prgm_cors_sem__programme_semester__in=programme_sem,
                status_id__in=states,
                teacher_prgm__college_teacher__teacher__user__groups__in = grp_list
            ).distinct('colg_batch_cors__prgm_cors_sem__course__code').order_by('colg_batch_cors__prgm_cors_sem__course__code').values_list('colg_batch_cors__prgm_cors_sem__course_id')

            exam_col = ExaminationCenter.objects.filter(
                id=exam_center_id
            ).first()

            exam_col_obj = exam_col.College_id

            exam_reg = ExamRegistration.objects.filter(
                exam_id=exam_id,
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id = exam_col_obj
            ).distinct()
            # exam_val = ExaminationSchedule.objects.filter(
            #     exam_id=exam_id
            # ).first().programme_semester_course_id
            # stu_course =  StudentSemesterCourse.objects.filter(
            #     prgm_sem_course_id = exam_val
            # ).distinct()  

            for exam in colg_prgm_course:
                tchr_data = {}
                pgm_course = CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__prgm_cors_sem__course_id=exam)
                tchr_data['course_name'] = CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__prgm_cors_sem__course_id=exam).first().colg_batch_cors.prgm_cors_sem.course.title
                tchr_data['teachers'] = []
                for y in pgm_course:
                    try:
                        full_name = UserProfiles.objects.filter(user=y.teacher_prgm.college_teacher.teacher.user).first().full_name.title()
                    except:    
                        full_name = object.user.username.title()
                    teacher_camp = TeacherCampPreference.objects.filter(college_teacher=y.teacher_prgm.college_teacher).last()
                    if teacher_camp:
                        tchr_data['teachers'].append({'full_name':full_name, 'camp_teacher':teacher_camp.camp.camp_disp_name})

                total_exam_reg_count = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in = exam_reg, 
                    student_semester_course__prgm_sem_course__course_id = exam
                ).count()         
                appeared_exam_reg_count = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in = exam_reg, 
                    student_semester_course__prgm_sem_course__course_id = exam,
                    status_id=PRESENT_STATE
                ).count() 

                tchr_data['total_exam_reg_count'] = total_exam_reg_count
                tchr_data['appeared_exam_reg_count'] = appeared_exam_reg_count
                teacher.append(tchr_data)

            exam = Examination.objects.get(pk=pk1)
            college = AffiliatedCollege.objects.get(pk=pk2)
            progrm = Programme.objects.get(pk=pk4)

            return format_response(
                True, 
                'success', 
                data = {
                    'tchr_data': teacher,
                    'semester': SemesterMaster.objects.get(pk=pk3).title,
                    'exam': exam.title + "(" + exam.code + ")",
                    "college": college.name + "(" + college.code + ")",
                    "programme": progrm.programme_class.title + " " + progrm.name + "(" + progrm.code + ")"
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/print/teacher_student_course_list_print.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                INTERNAL_SERVER_ERROR, 
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                template_name='camp_management/examiners_pool/print/teacher_student_course_list_print.html'
            )

class ExamProgramCollegeList(APIView):
    def post(self, request):
        try:
            jsondata = request.data
            exam_id = jsondata['exam_id']
            exm_clg = ProgrammeSemesterExamCenterSerializers(ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).all(), many= True).data
            return format_response(True, "success", {"exam_clg":exm_clg}, status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST)


class SemExamTeachersCourseList(APIView):
    """Exam, programme, semester fetches teacher details."""

    def get(self, request):
        try:
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(
                True, 
                'success', 
                data = {
                    'pgm_type': pgm_type
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/teacher_student_course_list.html'
            )
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST, 
                template_name='camp_management/examiners_pool/teacher_student_course_list.html'
            )

class ExaminationPoolCreationList(APIView):
    def get(self, request):
        try:
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            districts = DistrictSerializers(
                District.objects.filter(status_id=ACTIVE_STATE).distinct(),
                many = True
            ).data
            return format_response(
                True, 
                "success", 
                data= {
                    'pgm_type': pgm_type,
                    'districts': districts,
                }, 
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/examiners_pool_creation.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )


class CourseListByExam(APIView):

    def post(self, request):
        try:
            jsondata = request.data
            pgm_id = jsondata['pgm_id']
            sem_id = jsondata['sem_id']
            exam_id = jsondata['exam_id']
            prpg_sem = ProgrammeSemester.objects.filter(
                programme_id=pgm_id,
                semester_id=sem_id
            ).distinct()
            exam_course = CourseListByExamSerializers(
                prpg_sem,
                many=True
            )
            return format_response(
                True, 
                "success", 
                data= {
                    'course_data': exam_course.data
                }, 
                status_code=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )


class CollegeListByDistrict(APIView):

    def post(self, request):
        try:
            jsondata = request.data
            district_id = jsondata['district_id']
            colg = AffiliatedCollege.objects.filter(
                district__id = district_id,
                status_id = ACTIVE_STATE
            ).distinct().order_by('code')
            college_data = CollegeSerializer(colg, many=True).data
            return format_response(
                True, 
                "success", 
                data = {
                    'college_data': college_data
                }, 
                status_code=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )

class CollegeListByBeneficiary_Id(APIView):

    def post(self, request):
        try:
            grp_list1 = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]

            beneficiary_id = request.data['beneficiary_id']
            teacher_data = TeacherBase.objects.filter(
                user__groups__in = grp_list1,
                beneficiary_id=beneficiary_id,
                status_id__in=states
            ).distinct()
            colg_tchrs = CourseByBeneficiaryIdSerializers(
                teacher_data,
                many=True
            ).data
            return format_response(
                True, 
                "success", 
                data= {
                    'teacher_data':colg_tchrs 
                }, 
                status_code=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )


class TeacherListByDistrictCollege(APIView):

    def post(self, request):
        try:
            grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]
            # grp_list1 = [ADDITIONAL_EXAMINER_ID, CHIEF_SUPERENTENDANT_ID]
            district_id = request.data['district_id']
            college_id = request.data['college_id']
            dis_colg = CollegeTeacher.objects.filter(
                teacher__user__groups__in = grp_list,
                college_id = college_id,
                college__district__id = district_id,
                status_id=  ACTIVE_STATE
                
            ).distinct()
            teacher_list = []
            for d in dis_colg:
                teacher_list.append(CourseByBeneficiaryIdSerializers(d.teacher).data)
            return format_response(
                True, 
                "success", 
                data= {
                    'teacher_data':teacher_list 
                }, 
                status_code=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )

class ExaminersPoolCreationView(APIView):

    def post(self, request):
        try:
            for course_id in request.data['course_id']:
                exam_schedule = ExaminationSchedule.objects.filter(
                    exam_id = request.data['exam_id'],
                    programme_semester_course__course__id = course_id,
                    status_id = ACTIVE_STATE
                ).last()
                for teacher in request.data['teachers']:
                    exam_pool = ExaminersPool.objects.filter(
                        teacher_id = teacher,
                        exam_schedule_id = exam_schedule.id
                    ).first()
                
                if not exam_pool:
                    prefered_camp = TeacherCampPreference.objects.filter(
                        college_teacher = CollegeTeacher.objects.get(teacher_id=teacher),
                        status_id = ACTIVE_STATE
                    ).last()
                    if prefered_camp:
                        exam_pool = ExaminersPool()
                        exam_pool.teacher_id = teacher
                        exam_pool.exam_schedule_id = exam_schedule.id
                        exam_pool.teacher_type = INTERNAL_TEACHER
                        exam_pool.created_by_id = request.user.id
                        exam_pool.created_on = timezone.now()
                        exam_pool.status_id = PENDING_STATE
                        exam_pool.prefered_camp_id = prefered_camp.camp.id
                        exam_pool.save()
                    else:
                        return format_response(
                            False, 
                            EXAMINER_POOL_CREATION_PREFFERED_CAMP_ERROR_MSG, 
                            {}, 
                            EXAMINER_POOL_CREATION_PREFFERED_CAMP_ERROR_MSG, 
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
                        )
            return format_response(
                True, 
                EXAMINER_POOL_CREATION_SUCCESS_MSG,
                status_code=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )


class ExaminersPoolListView(APIView):

    def get(self, request):
        try:
            pgm = ProgrammeMasterSerializers(
                Programme.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            districts = DistrictSerializers(
                District.objects.filter(status_id=ACTIVE_STATE).distinct(),
                many = True
            ).data
            return format_response(
                True, 
                "success", 
                data= {
                    'pgm': pgm,
                    
                }, 
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/examiners_pool_list.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )
    def post(self, request):
        try:
            exam_id = request.data['exam_id']
            cors_id = request.data['course']
            p_data =[]
            tchrs_data=[]
            user_grp = []
            for cors_id in request.data['course']:
                for g in request.user.groups.all():
                    user_grp.append(g.name)
                if ("Section Officer" in str(user_grp)):
                    pool_data = ExaminersPool.objects.filter(exam_schedule__exam_id = exam_id,exam_schedule__programme_semester_course__course__id=cors_id,status_id=PENDING_STATE).all()
                    for i in pool_data:
                        p_data.append(i)
                elif ("Controller of Examination" in str(user_grp)):
                    pool_data = ExaminersPool.objects.filter(exam_schedule__exam_id = exam_id,exam_schedule__programme_semester_course__course__id=cors_id,status__label=SO_APPROVED).all()
                    for i in pool_data:
                        p_data.append(i)
                elif ("Pro Vice Chancelor" in str(user_grp)):
                    pool_data = ExaminersPool.objects.filter(exam_schedule__exam_id = exam_id,exam_schedule__programme_semester_course__course__id=cors_id,status__label=CE_APPROVED).all()
                    for i in pool_data:
                        p_data.append(i)             
                else:
                    pool_data=[]
                
            for tchr in p_data:
                tchrs = CourseExamIdSerializers(
                    tchr,
                ).data
                tchrs_data.append(tchrs)
            return format_response(
                    True, 
                    "success", 
                    data= {
                        'data':tchrs_data
                    }, 
                    status_code=status.HTTP_200_OK,
                    template_name='camp_management/examiners_pool/examiners_pool_list.html'
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )


class TeacherByExam(APIView):
    def post(self, request):
        try:
            tchr_id = request.data['teacher_id']
            teacher_data = TeacherBase.objects.filter(id=tchr_id).first()
            teacher_user =teacher_data.user.id
            prfle=UserProfiles.objects.filter(user=teacher_user).first()
            tchr_det = CourseByBeneficiaryIdSerializers(
                teacher_data
                )
            profile_data = TeacherDetailsSerializers(
                prfle
                )
            return format_response(
                True, 
                "success", 
                data= {
                   'tchr_det':tchr_det.data,
                    'profile_data':profile_data.data
                }, 
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/examiners_pool_list.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )

class ExaminersPoolApprovalView(APIView):
    def post(self, request, **hints):
        try:
            user = request.user
            updated_on = timezone.now()
            exam_id = request.data['exam_id']
            teacher = request.data['teachers']
            user_grp = []
            for g in request.user.groups.all():
                user_grp.append(g.name)
            if ("Section Officer" in str(user_grp)):
                for i in teacher:
                    pool_data = ExaminersPool.objects.filter(exam_schedule__exam_id = exam_id,teacher__id = i,status_id=PENDING_STATE).all()
                next_status = State.objects.get(label=SO_APPROVED)
                comment="SO Approved"
                for exam_pool in pool_data:
                    exam_pool.status_id=next_status.id
                    exam_pool.comments=comment
                    exam_pool.updated_by_id=request.user.id 
                    exam_pool.updated_on=updated_on
                    exam_pool.save()
            elif ("Controller of Examination" in str(user_grp)):
                for i in teacher:
                    pool_data = ExaminersPool.objects.filter(exam_schedule__exam_id = exam_id,teacher__id = i,status__label=SO_APPROVED).all()
                next_status = State.objects.get(label=CE_APPROVED)
                comment="CE Approved"
                for exam_pool in pool_data:
                    exam_pool.status_id=next_status.id
                    exam_pool.comments=comment
                    exam_pool.updated_by_id=request.user.id
                    exam_pool.updated_on=updated_on
                    exam_pool.save()

            elif ("Pro Vice Chancelor" in str(user_grp)):
                for i in teacher:
                    pool_data = ExaminersPool.objects.filter(exam_schedule__exam_id = exam_id,teacher__id = i,status__label=CE_APPROVED).all()
                next_status = State.objects.get(id=ACTIVE_STATE)
                comment="PVC Approved"
                for exam_pool in pool_data:
                    exam_pool.status_id=next_status.id
                    exam_pool.comments=comment
                    exam_pool.updated_by_id=request.user.id 
                    exam_pool.updated_on=updated_on
                    exam_pool.save()
                comment="ACTIVE"
            else:
                comment="Pending"
            
            return format_response(True,APPROVAL_SUCCESS_MSG,{'user_grp':user_grp},status_code=status.HTTP_201_CREATED, template_name='camp_management/examiners_pool/examiners_pool_list.html'
            )
        
        except Exception as e:
            logger.error(e,exc_info=True)
            
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

        

class ExaminationPoolCreation(APIView):
    def post(self,request):
        try:
            exam_data = []
            exam_list = []
            pgm_id = int(request.data['programm'])
            sem_id = int(request.data['semester'])
            exam_id = int(request.data['exam'])
            for cors_id in request.data['course']:
                exam_schedule = ExaminationSchedule.objects.filter(
                    exam_id=exam_id,
                    programme_semester_course__course__id=cors_id,
                    status_id__in=states
                ).distinct()
                for ex_data in exam_schedule:
                    exam_list.append(ex_data)
            for colg_tchr in exam_list:
                colg_tchrs = CourseByExaminerSerializers(
                    colg_tchr
                ).data
                exam_data.append(colg_tchrs)
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            districts = DistrictSerializers(
                District.objects.filter(status_id=ACTIVE_STATE).distinct(),
                many = True
            ).data
            return format_response(
                True, 
                "success", 
                data= {
                    'districts': districts,
                    'pgm_type': pgm_type,
                    'course_data': exam_data,
                    'exam_id': exam_id
                }, 
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/examiners_pool_creation.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )


class ExaminersPoolBulkUpload(APIView):

    def post(self, request):
        try:
            excel_data_df = pandas.read_excel(request.FILES['sheet'])
            teacher_usernames=[]
            try:
                teacher_usernames = excel_data_df['Username'].tolist()
            except:
                teacher_usernames = excel_data_df['username'].tolist()

            exam_schedule = ExaminationSchedule.objects.filter(
                exam_id = request.data['exam_id'],
                status_id = ACTIVE_STATE
            ).last()
            for teacher in teacher_usernames:
                try:
                    teacher_id = TeacherBase.objects.filter(user__username=teacher).first()
                    exam_pool = ExaminersPool.objects.filter(
                        teacher_id = teacher_id,
                        exam_schedule_id = exam_schedule.id
                    ).first()
                    if not exam_pool:
                        prefered_camp = TeacherCampPreference.objects.filter(
                            college_teacher = CollegeTeacher.objects.get(teacher_id=teacher_id),
                            status_id = ACTIVE_STATE
                        ).last().camp
                        exam_pool = ExaminersPool()
                        exam_pool.teacher_id = teacher_id
                        exam_pool.exam_schedule_id = exam_schedule.id
                        exam_pool.teacher_type = INTERNAL_TEACHER
                        exam_pool.created_by_id = request.user.id
                        exam_pool.created_on = timezone.now()
                        exam_pool.status_id = PENDING_STATE
                        if prefered_camp:
                            exam_pool.prefered_camp_id = prefered_camp.id
                        exam_pool.save()
                except:
                    continue
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            districts = DistrictSerializers(
                District.objects.filter(status_id=ACTIVE_STATE).distinct(),
                many = True
            ).data
            return format_response(
                True, 
                "success", 
                data= {}, 
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/examiners_pool_creation.html'
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )
class ExaminersPoolListPrintView(APIView):
    def get(self, request, pk1, pk2, pk3):
        try:
            exam_id=pk1
            course_id=pk2.split(',')
            programme_id=pk3
            pgm = Programme.objects.get(id=programme_id)
            course=[]
            course = CourseMaster.objects.filter(id__in=course_id)
            course_names=course.values_list('name',flat=True)
            exam = Examination.objects.get(id=exam_id)
            
            reg_count = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__exam__id=exam_id,
                    student_semester_course__prgm_sem_course__course_id__in=course_id,
                    student_semester_course__prgm_sem_course__programme_semester__programme__id=programme_id
                    )
            pool_data = ExaminersPool.objects.filter(
                    exam_schedule__exam_id = exam_id,
                    exam_schedule__programme_semester_course__course_id__in=course_id,
                    exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                    status_id=ACTIVE_STATE
                    )
            exam_data = CourseExamIdSerializers(
                    pool_data,
                    many=True
                   ).data
            data=[]
            for i in course:
                data.append({
                    'pgm':pgm.name+"("+pgm.code+")",
                    'course':i.name+"("+i.code+")",
                    'exam':exam.code,
                    'reg_count':reg_count.filter(student_semester_course__prgm_sem_course__course_id=i.id).count(),
                    'pool_data':exam_data
                })
            return format_response(
                True, 
                "success", 
                data= data, 
                status_code=status.HTTP_200_OK,
                template_name='camp_management/examiners_pool/print/examiners_pool_approved_list_print.html'
            )
        except Exception as e:
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )
