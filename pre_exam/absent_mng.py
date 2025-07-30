import logging
import traceback
import json
from datetime import datetime
from django.utils import timezone
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse, JsonResponse
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from rest_framework.generics import ListAPIView
from rest_framework.exceptions import APIException
from django.contrib.auth.models import User
from django.db.models import Q
from .serializers import *
from iteration_utilities import unique_everseen

# Import other required models and constants
from util.models import *
from util.constants import *
from util.serializers import *
logger = logging.getLogger(__name__)






class absent_management(APIView):
        def get(self, request):
            try:
                print("kkkkkkkkkkkkkkk")
                # Return the template for re-admission
                return format_response(
                    success=True,
                    message="success",
                    status_code=status.HTTP_201_CREATED,
                    template_name="absent_mngmt_exm.html",
                )
            except Exception as e:
                logger.error("Error fetching absent management template",e)
                return format_response(
                    success=False,
                    message=BAD_GATEWAY,
                    code=BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
        def post(self,request):
            try:
                print("ooooooooooooooooooooooooooo------oooooooooooooooooooooooo------llllllllll+ololololololo+oooooooooooooooooo")
                date_of_exm=request.data.get("exam_dte")
                print("date_of_exmdate_of_exmdate_of_exmdate_of_exmdate_of_exm",date_of_exm)
                print("77777777",type(date_of_exm))
                exm_schdle_obj=ExaminationSchedule.objects.filter(start_date=date_of_exm).values_list('programme_semester_course').all()
                prog_corse_semster=ProgrammeCourseSemester.objects.filter(id__in=exm_schdle_obj).all()
                # print("88888888",prog_corse_semster)
                corse_exam_absentee_dtails= AbsenteeExmColgReportSerializer(prog_corse_semster,many=True).data
                print("corse_exam_absentee_dtailscorse_exam_absentee_dtails////////",corse_exam_absentee_dtails)
                return format_response(
                    True,
                    "Course Exam Absentee Details",
                    data={
                        'corse_details':corse_exam_absentee_dtails
                    },
                    status_code=status.HTTP_201_CREATED,
                    template_name="absent_mngmt_exm.html",
                )
            except Exception as e:
                logger.error("Error fetching absent management template",e)
                return format_response(
                    success=False,
                    message=BAD_GATEWAY,
                    code=BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
class Absent_College_Detail(APIView):
    def post(self,request):
        try:
            pro_corse_sem_id=request.data.get("course_id")
            print("pro_corse_sem_idpro_corse_sem_id",pro_corse_sem_id)
            prog_corse_semster=ProgrammeCourseSemester.objects.get(id=pro_corse_sem_id)
            print("prog_corse_semstervvvvprog_corse_semster",prog_corse_semster)
            stud_sem_corse_id=StudentSemesterCourse.objects.filter(prgm_sem_course=prog_corse_semster).values_list('id').all()
            exm_reg_corse_mpper = ExamRegistrationCourseMapper.objects.filter(
                Q(student_semester_course_id__in=stud_sem_corse_id) & ~Q(status_id__in=[24, 25])
            ).values_list('student_semester_course_id', flat=True)
            print("exm_reg_corse_mpper",exm_reg_corse_mpper)
            stud_sem_corse=StudentSemesterCourse.objects.filter(id__in=exm_reg_corse_mpper).values_list('student_semester_id').all()
            print("stud_sem_corsevstud_sem_corse",stud_sem_corse)
            stud_semstr_obj=StudentSemester.objects.filter(id__in=stud_sem_corse).values_list('colg_batch_prgm_sem_id').all()
            print("80080808009-09",stud_semstr_obj)
            colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(id__in=stud_semstr_obj).values_list('college_batch_prgm_id').all()
            colg_batch_prgm=CollegeBatchProgramme.objects.filter(id__in=colg_batch_prgm_sem).all()
            colg_detials=[]
            for colg_btch_prog  in  colg_batch_prgm:
                colg_detials.append({
                    "colge_name":colg_btch_prog.college_programm.college_department.college.name,
                    "colge_phne_nmber":colg_btch_prog.college_programm.college_department.college.phone_number
                })
            unique_colge_details=list(unique_everseen(colg_detials))
            print("colg_detialscolg_detialscolg_detials////////",colg_detials)
            print("-----------+------------iiiviiunique_colge_detailsunique_colge_details",unique_colge_details)
            return format_response(
                    True,
                    "college Details Fetched",
                    data={
                        'corse_details':unique_colge_details,
                    },
                    status_code=status.HTTP_201_CREATED,
                    template_name="absent_mngmt_exm.html",
                )        
        except Exception as e:
                logger.error("Error fetching absent management template",e)
                return format_response(
                    success=False,
                    message=BAD_GATEWAY,
                    code=BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_400_BAD_REQUEST,
                )




    
        
        






