import ast
import json
from rest_framework import status
from rest_framework.response import Response
from collections import defaultdict, Counter
# from util.constants import *
import logging
import random
import traceback
from datetime import datetime
from functools import reduce
from itertools import zip_longest, groupby
from operator import add
from re import T, template
from configparser import ConfigParser
from cryptography.fernet import Fernet
from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import connection
# import datetime
from django.db.models import F, FloatField, Prefetch, Q, Sum
from django.db.models.functions import Cast
from django.conf import settings

# from util.models import *
# from util.models import *
# from .serializers import *
from django.http import Http404, HttpResponse  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from django.shortcuts import redirect, render
from django.utils import timezone
from iteration_utilities import unique_everseen  # for remove dict
from rest_framework import status  # basically sent back status
from rest_framework import generics, permissions
from rest_framework.exceptions import APIException
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import (
    Response,
)  # get a perticular response every thing is okey then give 200 response
from rest_framework.serializers import Serializer
from rest_framework.views import APIView  # normal view can written API data
import psycopg2
from psycopg2.extras import Json
from util.constants import *
from river.models import State
from river.utils.exceptions import RiverException
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
)
import result
from camp_mgmt.assignexaminer import ExminersApproval
from certificates.serializers import (
    AllSemSGPASerializer,
    MarkGradeSerializers,
    CollegeSerializer,
    GradeCardSerializer,
    ProgrammeSemesterListSerializers,
    SGPASerializer,
    SubsectionProgramGroupSerializer,
    SubsectionProgramSerializer,
    SubsectionProgramTypeSerializer,
    ConsolidatedMarkSerializer
)
from certificates.serializers import (
    AllSemSGPASerializer,
    MarkGradeSerializers,
    SubsectionProgramTypeSerializer,
    ConsolidatedMarkSerializer
)

from util.constants import (
    ACTIVE,
    UGCONSOLIDATED_ORIGINAL,
    ACTIVE_STATE,
    BAD_GATEWAY,
    BAD_GATEWAY_ERROR_CODE,
    DELETE,
    FETCH_SUCCESS_MSG,
    MRK_GENERATE_MSG,
    MRK_PUBLISH_MSG,
    PENDING,
    PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
    SCHEME_FETCH_MSG,
    SEMESTER_FETCH_SUCCESS_MSG,
    CONSOLIDATED_ORIGINAL,
    format_response,
    logger,
)
from util.models import (
    SGPA,
    CollegeProgramme,
    AttendanceUpload,
    AttendanceStudents,
    AttendanceCollegeWorkingDays,
    CourseMaster,
    StudentSemesterCourse,
    CourseParamsValue,
    DigitalFalseNumber,
    Examination,
    ExamProgrammeSemesterMapping,
    ExamRegistration,
    ExamRegistrationCourseMapper,
    FalseNumberMark,
    GradeCard,
    MarkListTypeMaster,
    PLVFMarkEntry,
    Programme,
    ProgrammeCourseSemester,
    ProgrammeGroupMaster,
    ProgrammeSemester,
    ResultPublish,
    ProgrammeSemesterCourseType,
    StudentCertificate,
    StudentCertificateApproval,
    StudentCertificateApprovalDetails,
    StudentCertificateApprovalHeirarchy,
    StudentCertificateTypeMaster,
    StudentGraceMark,
    StudentMarkList,
    StudentModerationMark,
    StudentSemester,
    StudentSemesterCourseInternalMark,
    SubsectionCollege,
    SubsectionProgramme,
    UniversityRegulationSchemeProgramme,
    UniversityRegulationSchemeProgrammeParams,
    UserProfiles,
    WithHeldStudentsCourse,
    WithHeldStudents,
    ResultGenerationStatus,
    SyllabusMaster,SchemeMaster,
    RevaluationCourse,StudentDetail,
    AdmissionYearMaster,
    GradeCardExtention
)
from util.serializers import (
    CollegeProgrammeSerializer,
    ExaminationSerializer,
    UniversityRegulationSchemeProgrammeNewSerializer,
)

from certificates.certificate_utilities import *

class studenthistory(APIView):
    def get(self, request):
        try:
            user = request.user

            # prg_type = request.data.get("prg_type")

            sub_user = request.user

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_type",
                )
                .all()
            )

            prg_type = SubsectionProgramTypeSerializer(
                sub_section_objs, many=True
            ).data
            prg_type = unique_everseen(prg_type)
            
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"prg_types": prg_type},
                status_code=status.HTTP_200_OK,
                template_name="studenthistory.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    def post(self, request):
        try:

            candid=request.data.get('candid')
            
            #Taking semester details examcode etc for comparing            
            sgpa=SGPA.objects.filter(
                student_semester__student_details__candidate_code=candid,  #47421551014
            ).order_by('student_semester')
            sem_exam_details=AllSemSGPASerializer(sgpa,many=True).data

            #--------------->Academic Details <---------------

            #To take data of the entire courses to display in student exam details
            gce=GradeCardExtention.objects.filter(
                student_semester_course__student_semester__student_details__candidate_code=candid
            ).order_by('student_semester_course__prgm_sem_course__course__code','student_semester_course__student_semester') 
            markdetails=MarkGradeSerializers(gce,many=True).data
            con_mark_det=[]


            #--------------->Consolidated List <---------------
            
            #Taking data for the consolidated list 
            #Using distinct because we dont want the courses to repeat again since we need a consolidated list.
            ssc=StudentSemesterCourse.objects.filter(student_semester__student_details__candidate_code=candid).order_by('prgm_sem_course__course__code','student_semester')

            for i in ssc:
                gc=GradeCardExtention.objects.filter(student_semester_course=i).distinct(
                    'student_semester_course__prgm_sem_course__course__code').order_by(
                    'student_semester_course__prgm_sem_course__course__code') 
                conmrk=ConsolidatedMarkSerializer(gc,many=True).data
                con_mark_det.extend(conmrk)
            #--------------->Final Grade & Mark <---------------

            #To take data of highest mark and grade of semesters for pass condition.
            sgpadup=SGPA.objects.filter(
                student_semester__student_details__candidate_code=candid,  #47421551014
                status_id=48
            ).order_by('student_semester')
            semexamdetails=AllSemSGPASerializer(sgpadup,many=True).data
            
            #This function returns each semester with highest mark and avoids duplication of semesters by comapring totalmarks with same semester.
            def sgpa_mark_filter(sgpa_mark):
                """
                Returns SGPA list with highest mark.
                """
                max_totals = defaultdict(float)
                for item in sgpa_mark:
                    semester_id = item['semester']
                    total = float(item['total'])
                    if total > max_totals[semester_id]:
                        max_totals[semester_id] = total
                sgpa_mark=[item for item in sgpa_mark if float(item['total']) == max_totals[item['semester']]]
                seen_semester_ids=set ()
                new_sgpa_mark = []
                for item in sgpa_mark:
                    semester_id = item['semester']
                    if semester_id not in seen_semester_ids:
                        seen_semester_ids.add(semester_id)
                        new_sgpa_mark.append(item)
                return new_sgpa_mark
            sgpamark=sgpa_mark_filter(semexamdetails)
            
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'semdetails':sem_exam_details,'markdetails':markdetails,'conmarkdet':con_mark_det,'totalmark':sgpamark}, 
                status_code=status.HTTP_200_OK,
                template_name="academic.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

