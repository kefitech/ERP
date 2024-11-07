from util.models import *
from util.models import *
from util.serializers import *
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from util.constants import *
from util.pagination import *
from .serializers import *
from django.db.models import Subquery
from django.db.models import Sum
from django.core.exceptions import ValidationError
import logging
from django.db import transaction
import psycopg2
from psycopg2.extras import Json
import datetime
from django.utils import timezone
import pytz
from datetime import date
from django.db.models import Min, Max
from datetime import datetime, timedelta


logger=logging.getLogger(__name__)




class ExamRegistrationCancellationSolution(APIView):
    def get(self, request):
        try:
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name="exam_reg_cancl.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            # Returning error response in case of exception
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
class  ExamRegistartionCancellationSolutionSemFetch(APIView):
    def post(self, request):
        try:
            candidate_code = request.data.get('candidate_code')
            # Fetch the student semester details using the candidate code
            student_semesters = StudentSemester.objects.filter(
                student_details__candidate_code=candidate_code
            ).order_by('id')

            # Extracting semester codes
            semester_codes = [
                sem.colg_batch_prgm_sem.prgm_semester.semester.code
                for sem in student_semesters
            ]

            return format_response(
                success=True,
                message=FETCH_SUCCESS_MSG,
                data=semester_codes,
                status_code=status.HTTP_200_OK,
                template_name="examregpaymntfailsolution.html",
            )
        except Exception as e:
            logger.error(f"Unexpected error occurred: {e}", exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                data={},
                error_code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class ExamRegCancellationExamDetailsFetch(APIView):
    def post(self, request):
        try:
            candidate_code = request.data.get('candidate_code')
            semester_code = request.data.get('semester_code')
            # Fetch the relevant student semester record with related exam details
            student_semester = StudentSemester.objects.select_related(
                'colg_batch_prgm_sem__prgm_semester__semester'
            ).filter(
                student_details__candidate_code=candidate_code,
                colg_batch_prgm_sem__prgm_semester__semester__code=semester_code
            ).first()
            # Check if a student semester record exists
            if student_semester:
                exam_id = [exam.exam.id for exam in student_semester.exam_details.all() ]
                # exam_list=[]
                # for exam in exam_id:
                #     exam_date=(ExaminationDate.objects.filter(exam_id=exam).order_by('start_date')).all()
                #     if exam_date.exists():
                #         first_exam = exam_date.first()
                #         last_exam = exam_date.last()
                #     # Consolidate the start and end dates
                #     consolidated_start_date = first_exam.start_date
                #     consolidated_end_date = last_exam.end_date
                #     if consolidated_start_date <= date.today() <= consolidated_end_date:
                #         exam_list.append(first_exam.exam.id)
                exam_details=Examination.objects.filter(id__in=exam_id)
                # exam_codes = (
                #     {
                #     "exam_title":f"{exam_details.title} ({exam_details.code})",
                #     "exam_id":exam_details.id
                #     })
                exam_codes = []

                for exam in exam_details:
                    exam_codes.append({
                        "exam_title": f"{exam.title} ({exam.code})",
                        "exam_id": exam.id
                    })
            return format_response(
                success=True,
                message=FETCH_SUCCESS_MSG,
                data=exam_codes,
                status_code=status.HTTP_200_OK,
                template_name="rev_revert.html",
            )
        except Exception as e:
            logger.error(f"Unexpected error occurred: {e}", exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                data={},
                error_code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
class ExamRegcncll(APIView):
    @transaction.atomic
    def post(self, request):
        try:
            # Logging the incoming request data
            # Extracting the necessary data from the request
            candidate_code = request.data.get('candidate_code')
            exam_id = request.data.get('exam_id')
            semester_code = request.data.get('semester_code')
            stud_user=User.objects.filter(username=candidate_code).first()
            del_status = State.objects.get(id=5)


            student_semester = StudentSemester.objects.select_related(
                'colg_batch_prgm_sem__prgm_semester__semester'
            ).filter(
                student_details__candidate_code=candidate_code,
                colg_batch_prgm_sem__prgm_semester__semester__code=semester_code
            ).first()

            exam_obj = Examination.objects.filter(id=exam_id).first()
            exam_reg = ExamRegistration.objects.filter(
                exam=exam_obj,
                student_semester=student_semester
            ).first()

            if exam_reg:
                exam_reg_cors_mapper=ExamRegistrationCourseMapper.objects.filter(exam_registration=exam_reg).all()
                if exam_reg_cors_mapper:
                    dfm_objects=DigitalFalseNumber.objects.filter(exam_registration_course__in=exam_reg_cors_mapper)
                    dfm_objects.delete()
                    exam_reg_cors_mapper.delete()
                paymnt_details=tbl_payment_details.objects.filter(exam_registration=exam_reg).all()
                if paymnt_details:
                    paymnt_details.delete()
                exm_reg_paymnt_type=ExamRegistrationPaymentType.objects.filter(exam_registration=exam_reg).all()
                if exm_reg_paymnt_type:
                    exm_reg_paymnt_type.delete()
                exam_reg_cnter_mapping=ExamRegistrationCentreMapper.objects.filter(exam_registration=exam_reg).all()
                if exam_reg_cnter_mapping:
                    exam_reg_cnter_mapping.delete()
                exam_reg.status=del_status
                exam_reg.save()
                return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data='Successfully Completed',
                    status_code=status.HTTP_201_CREATED,
                    template_name="exam_reg_cancl.html",
                )
        except Exception as e:
            # Log the error and return a failed response
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
