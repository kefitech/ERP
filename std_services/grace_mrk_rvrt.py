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

class SemRevertExamFetch(APIView):
    def post(self, request):
        try:
            candidate_code = request.data.get('candidate_code')
            print("fdjfhjdhf",candidate_code)
            semester_id=request.data.get('semester_id')
            print("semester_idsemester_id",semester_id)
            # Fetch student semester details
            student_semesters = StudentSemester.objects.filter(
                student_details__candidate_code=candidate_code,
                colg_batch_prgm_sem__prgm_semester__semester_id=semester_id

            ).order_by('id')
            print("student_semestersstudent_semestersstudent_semesters",student_semesters)
            if not student_semesters.exists():
                return format_response(
                    success=False,
                    message="No semester records found for this candidate.",
                    data={},
                    status_code=status.HTTP_404_NOT_FOUND
                )

            # If you want all related exams for all semesters
            exam_reg_obj = ExamRegistration.objects.filter(
                student_semester_id__in=student_semesters.values_list('id', flat=True)
            )

            exam_details = [
                {
                    'exam_details': f"{exam.exam.title} {exam.exam.code}",
                    'exam_id': exam.id
                }
                for exam in exam_reg_obj
            ]
            print("exam_detailsexam_detailsexam_details",exam_details)

            return format_response(
                success=True,
                message=FETCH_SUCCESS_MSG,
                data=exam_details,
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


class GraceMarkStudRevert(APIView):
    def get(self, request):
        try:
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name="grace_mrk_revoke.html",
            )
        except Exception as e:
            print("ooooooooooo",e)
            logger.error(e, exc_info=True)
            # Returning error response in case of exception
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        

class StudGraceStudRevert(APIView):

    @transaction.atomic
    def post(self, request):
        try:
            sem_id = request.data.get('sem_id')
            print("sem_d////",sem_id)
            candidate_code = request.data.get('candidate_code')
            print("candidate_codecandidate_code/////",candidate_code)
            exam_details = request.data.get('exam_details')
            print("exam_detailsexam_detailsexam_details",exam_details)


            # 1️⃣ Find the student's exam mapper
            student_exam = StudentExamMapper.objects.filter(
                student__user__username=candidate_code,
                exam_registration_id=exam_details
            ).last()

            if not student_exam:
                return JsonResponse({"data": 0, "message": "Student exam record not found"})

            # 2️⃣ Update examiner paper status = 5
            StudentExamMapper.objects.filter(
                student__user__username=candidate_code,
                exam_registration_id=exam_details
            ).update(status=5)

            # 3️⃣ Delete grace mark permanently
            StudentGraceMark.objects.filter(
                student_exam=student_exam
            ).delete()

            print("successs/////////////////////////////////////////////////////////////")

            return JsonResponse({"data": 1, "message": "Grace mark revoked successfully"})

        except Exception as e:
            return JsonResponse({"data": 0, "error": str(e)})
