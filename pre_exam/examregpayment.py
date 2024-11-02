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




class ExamRegistrationPaymentSolution(APIView):
    def get(self, request):
        try:
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name="examregpaymntfailsolution.html",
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
    def post(self, request):
        try:
            exam_id = request.data.get('exam_id')
            candidate_code = request.data.get('candidate_code')
            exam_obj = Examination.objects.filter(id=exam_id).first()
            if not exam_obj:
                return format_response(
                    False,
                    "Examination not found.",
                    {},
                    status_code=status.HTTP_404_NOT_FOUND,
                )

            exam_reg = ExamRegistration.objects.filter(
                exam=exam_obj,
                student_semester__student_details__candidate_code=candidate_code
            ).first()
            if not exam_reg:
                return format_response(
                    False,
                    "Exam registration not found for the given candidate code.",
                    {},
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            stud_rev_data={
                    "candidate_name":f"{exam_reg.student_semester.student_details.student.user.first_name} {exam_reg.student_semester.student_details.student.user.last_name}",
                    "candidate_code":exam_reg.student_semester.student_details.candidate_code,
                    "examcode":exam_reg.exam.code
                }
            

            # Returning success response with fetched data
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=stud_rev_data,
                status_code=status.HTTP_200_OK,
                template_name="examregpaymntfailsolution.html",
            )

        except Exception as e:
            logger.error("An error occurred while processing the request: %s", e, exc_info=True)
            # Returning error response in case of exception
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
class  ExamRegistartionPaymentSolutionSemFetch(APIView):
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

class ExamRegPaymentExamDetailsFetch(APIView):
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
                exam_list=[]
                for exam in exam_id:
                    exam_date=(ExaminationDate.objects.filter(exam_id=exam).order_by('start_date')).all()
                    if exam_date.exists():
                        first_exam = exam_date.first()
                        last_exam = exam_date.last()
                    # Consolidate the start and end dates
                    consolidated_start_date = first_exam.start_date
                    consolidated_end_date = last_exam.end_date
                    if consolidated_start_date <= date.today() <= consolidated_end_date:
                        exam_list.append(first_exam.exam.id)
                exam_details=Examination.objects.filter(id__in=exam_list).first()
                exam_codes = (
                    {
                    "exam_title":f"{exam_details.title} ({exam_details.code})",
                    "exam_id":exam_details.id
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

class ExamRegPaymentFail(APIView):
    @transaction.atomic
    def post(self, request):
        try:
            # Logging the incoming request data
            # Extracting the necessary data from the request
            candidate_code = request.data.get('candidate_code')
            exam_id = request.data.get('exam_id')
            exam_obj = Examination.objects.filter(id=exam_id).first()
            exam_reg = ExamRegistration.objects.filter(
                exam=exam_obj,
                student_semester__student_details__candidate_code=candidate_code
            ).first()
            stud_user=User.objects.filter(username=candidate_code).first()
            pymnt_details=tbl_payment_details.objects.filter(exam_registration=exam_reg,status="PENDING",created_by=stud_user).all()
            if not pymnt_details:
                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data='No Fail Status',
                status_code=status.HTTP_201_CREATED,
                template_name="rev_revert.html",
            )
            for pymnt_details in pymnt_details:
                if pymnt_details.exam_registration is None:
                    pymnt_details.status="FAIL"
                    pymnt_details.save()

                else:
                    pymnt_details.status="FAIL"
                    pymnt_details.save()

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data='Successfully Completed',
                status_code=status.HTTP_201_CREATED,
                template_name="rev_revert.html",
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
