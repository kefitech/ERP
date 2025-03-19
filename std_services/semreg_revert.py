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
from django.db import transaction  
from river.models import Transition,TransitionApproval


# Import other required models and constants
from util.models import *
from util.constants import *
from util.serializers import *
logger = logging.getLogger(__name__)

class SemRevertSemFetch(APIView):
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


class SemesterRegStudRevert(APIView):
    def get(self, request):
        try:
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name="stud_sem_reg_revert.html",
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
class StudSemesterRegStudRevert(APIView):
    @transaction.atomic
    def post(self, request):
        try:
            msg=0
            stud_sem=request.data.get('sem_id')
            candiadate_code=request.data.get('candidate_code')
            stud_sem_detal_fetch=(StudentSemester.objects.filter(student_details__candidate_code=candiadate_code,
                colg_batch_prgm_sem__prgm_semester__semester_id=stud_sem).first()
            )
            if stud_sem_detal_fetch:
                stud_sem_detal_fetch.status_id=PENDING_STATE
                stud_sem_detal_fetch.save()
                sem_reg_status=SemesterRegistrationStatus.objects.filter(student_semester=stud_sem_detal_fetch).first()
                if sem_reg_status:
                    transitions = Transition.objects.filter(object_id=str(sem_reg_status.id))
                    trans_approvl=TransitionApproval.objects.filter(transition__in=transitions).all()
                    if trans_approvl:
                        trans_approvl.delete()
                    sem_reg_status.delete()
                stud_sem_corcs=StudentSemesterCourse.objects.filter(student_semester=stud_sem_detal_fetch).all()
                if stud_sem_corcs:
                    stud_sem_corcs.delete()
                    msg=1
            else:
                msg=2
            return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data=msg,
                    status_code=status.HTTP_201_CREATED,
                    template_name="stud_sem_reg_revert.html",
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