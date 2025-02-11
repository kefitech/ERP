import ast
import json
import math
from certificates.serializers import *
from academic.serializers import *
from iteration_utilities import unique_everseen 
from rest_framework import status
from rest_framework.response import Response
from django.http import Http404, HttpResponse, JsonResponse 
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from collections import defaultdict, Counter
from django.db.models import QuerySet, Sum, Value, FloatField, Case, When
from django.db.models import OuterRef, Subquery
from django.db.models import Count, Q
from django.contrib.postgres.aggregates import ArrayAgg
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
from django.db import models
from django.db.models import Case, When, Value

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
    CollegeSerializer,
    GradeCardSerializer,
    ProgrammeSemesterListSerializers,
    SGPASerializer,
    
    SubsectionProgramGroupSerializer,
    SubsectionProgramSerializer,
    SubsectionProgramTypeSerializer,StudentSerializer,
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
    ProgrammeSemester,
    DegreeCertificateCopy
)
from util.serializers import (
    CollegeProgrammeSerializer,
    ExaminationSerializer,
    UniversityRegulationSchemeProgrammeNewSerializer,
)

from certificates.certificate_utilities import *
from django.http import Http404, HttpResponse, JsonResponse 
import pandas as pd
from django.http import HttpResponse
import io




class FetchExamsRecords(ListAPIView):
    def post(self, request):
        user = request.user
        
        prgm_sem_id = request.data.get("prgm_sem")
        print('prgm_sem_id',prgm_sem_id)

        if isinstance(prgm_sem_id, list):
            exam_obj = Examination.objects.filter(prgm_sem__id__in=prgm_sem_id)
            exams = ExaminationSerializer(exam_obj, many=True).data
            
            

        else:

            exam_obj = Examination.objects.filter(prgm_sem__id=prgm_sem_id)
        
            exams = ExaminationSerializer(exam_obj, many=True).data

        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={"examinations": exams},
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
        )


class FetchProgramClass(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prg_grp']
            prgtype=jsondata['prg_type']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prgtype)
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    


class FetchProgrammes(ListAPIView):
    def post(self, request):
        try:
            user = request.user

            prg_type = request.data.get("prg_type")
            prg_grp = request.data.get("prg_grp")
            prg_cls = request.data.get("prg_cls")

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_type",
                    "programme__programme_group",
                )
                .filter(
                    programme__programme_type=prg_type,
                    programme__programme_group=prg_grp,
                    programme__programme_class=prg_cls
                )
                .all()
            )

            prgms = SubsectionProgramSerializer(
                sub_section_objs, many=True
            ).data
            prgms = unique_everseen(prgms)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programmes": prgms},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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




class FetchCourses(ListAPIView):
    def post(self, request):
        try:
            
            selectedSemValues = request.data.get("selected_sem_values")
            print('selectedSemValues',selectedSemValues)

            StudentSemesterCourse_obj=ProgrammeCourseSemester.objects.filter(
                programme_semester_id__in=selectedSemValues
            )
            prgCourse=ProgrammeCourseSerializer(StudentSemesterCourse_obj,many=True).data
            

            prgCourse = unique_everseen(prgCourse)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"prgCourse": prgCourse},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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




class FetchDistrict(ListAPIView):
    def post(self, request):
        try:
            
            prgm_id=request.data.get('prgm_id')
            

            district_obj=CollegeProgramme.objects.filter(
                programme_id=prgm_id
            )

            districtObj=DistrictSerializer(district_obj,many=True).data


            districtObj = unique_everseen(districtObj)

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"districtObj": districtObj},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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





class FetchCollege(ListAPIView):
    def post(self, request):
        try:
            raw_data = list(request.data.keys())[0]
            
            parsed_data = json.loads(raw_data)
            
            prgm_id = parsed_data.get('prgm')
            selectedDistrict = parsed_data.get('selected_district')
            

            college_obj=CollegeProgramme.objects.filter(
                programme_id=prgm_id,
                college_department__college__district_id__in=selectedDistrict
            )

            collegeObj=CollegeProgramSerializer(college_obj,many=True).data


            collegeObj = unique_everseen(collegeObj)
            

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"collegeObj": collegeObj},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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





class FetchGender(ListAPIView):
    def post(self, request):
        try:
            
            prgm_id = request.data.get('prgm')
            
            gender_obj=UserGenderMaster.objects.all()
            

            genderObj=GenderSerializer(gender_obj,many=True).data


            genderObj = unique_everseen(genderObj)
            

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"genderObj": genderObj},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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






class FetchReligion(ListAPIView):
    def post(self, request):
        try:
            
            
            
            religion_obj=UserReligionMaster.objects.all()
            

            religionObj=ReligionSerializer(religion_obj,many=True).data


            religionObj = unique_everseen(religionObj)
            

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"religionObj": religionObj},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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





class FetchCaste(ListAPIView):
    
    def post(self, request):
        try:

            

            selected_religion=request.data.getlist("selected_religion[]")

            caste_obj=UserCasteMaster.objects.filter(
                religion_id__in=selected_religion
            )
            

            casteObj=CasteSerializer(caste_obj,many=True).data


            casteObj = unique_everseen(casteObj)
            

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"casteObj": casteObj},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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




class FetchAdmissionYear(ListAPIView):
    def post(self, request):
        try:
            

            admn_obj=AdmissionYearMaster.objects.all()
            

            admn_obj=AdmisnSerializer(admn_obj,many=True).data


            admn_obj = unique_everseen(admn_obj)
            

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"admnObj": admn_obj},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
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




def generate_dynamic_csv(finalmarkdata, condition):
    # Transform the data based on condition
    flat_data = []

    for item in finalmarkdata:
        if condition == 'AllSemSgpa':
            flat_data.append({
                'Candidate Name': item['candidateName'],
                'Candidate Code': item['candidateCode'],
                'Grand Total': item['GrandTotal'],
                **item['semwisesgpa']  # Add semester-wise SGPA as separate columns
            })
        elif condition == 'AllCourse':
            flat_data.append({
                'Candidate Name': item['candidateName'],
                'Candidate Code': item['candidateCode'],
                'Grand Total': item['GrandTotal'],
                **item['semwisesgpa']
            })
        elif condition == 'CourseWise': 
            flat_data.append({
                'Candidate Name': item['candidateName'],
                'Candidate Code': item['candidateCode'],
                'Course Total': item['CourseTotal'],
                **item['Courses']  # Add course-wise marks as separate columns
            })
    
    # Convert to DataFrame
    df = pd.DataFrame(flat_data)

    # Create an in-memory CSV
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)

    # Create an HTTP response with the CSV content
    response = HttpResponse(csv_buffer, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="finalmarkdata.csv"'
    return response







class RegisterOfRecord(APIView):

    def get(self, request):
        try:
            user = request.user

            prg_type = request.data.get("prg_type")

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
                template_name="register_records.html",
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
            
            user = request.user
              
            

            prgm = request.data.get("prgm")
            prg_type = request.data.get("prg_type")
            prg_grp = request.data.get("prg_grp")
            prg_cls = request.data.get("prg_cls")

            scheme = request.data.getlist("selected_scheme_values[]")
            semesters = request.data.getlist("selected_sem_values[]")
            courses = request.data.getlist("selectedprg_course[]")
            district = request.data.getlist("selected_district[]")
            college = request.data.getlist("selected_college[]")
            gender = request.data.getlist("selected_gender[]")
            religion = request.data.getlist("selected_religion[]")
            castes = request.data.getlist("selected_caste[]")
            admsnyear = request.data.getlist("selectedadmssion[]")
            count = request.data.get("selected_count_values")
            count=int(count)
            examTypes = request.data.getlist("selected_exam_type_values[]")
            

            AllSemSgpa = 'AllSem' in semesters
            if AllSemSgpa:
                semesters = [sem for sem in semesters if sem != 'AllSem']

            AllCourse = 'AlLCourses' in courses
            if AllCourse:
                courses = [crs for crs in courses if crs != 'AlLCourses']

            AlLAdmsn = 'AlLAdmsn' in admsnyear
            if AlLAdmsn:
                admsnyear = [adm for adm in admsnyear if adm != 'AlLAdmsn']

            
            progSems = ProgrammeSemester.objects.filter(id__in=semesters).values_list('semester_id', flat=True)
            progSems = [ int(sem) for sem in progSems ]
            
            # Prefetch all required data
            exam_obj = Examination.objects.filter(prgm_sem__id__in=semesters)
            exams = {exam['id']: exam for exam in ExaminationSerializer(exam_obj, many=True).data}

            resultpublishedExams = set(
                ResultPublish.objects.filter(
                    exam_id__in=ExaminationSchedule.objects.filter(
                        programme_semester_course__scheme_id__in=scheme,
                        exam_id__in=exams.keys()
                    ).values_list('exam_id', flat=True),
                    status__label="RESULT PUBLISHED"
                ).values_list('exam_id', flat=True)
            )

            examregs = ExamRegistration.objects.filter(
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id__in=college,
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm,
                exam_id__in=resultpublishedExams,
                status_id=13,
                registered_courses__exam_type_id__in=examTypes,
                student_semester__student_details__admission_year_id__in=admsnyear,
                # exam__admission_year__id__in=admsnyear
            ).exclude(status_id=5)

            user_profiles = UserProfiles.objects.filter(
                user__username__in=examregs.values_list('student_semester__student_details__student__user__username', flat=True),
                gender_id__in=gender,
                caste_id__in=castes
            ).select_related("user")
            

            user_ids = user_profiles.values_list('user__username', flat=True)
            
            finalmarkdata = []

            if AllSemSgpa:
                
                condition = 'AllSemSgpa'

                matching_users = SGPA.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm,
                    student_semester__colg_batch_prgm_sem__prgm_semester__semester_id__in=progSems,
                    student_semester__student_details__student__user__username__in=user_ids,
                ).exclude(
                    status_id__in=[5, 49]
                ).values(
                    'student_semester__student_details__student__user__username'
                ).annotate(
                    # Create a set of all semester IDs for each user
                    all_sem_ids=ArrayAgg('student_semester__colg_batch_prgm_sem__prgm_semester__semester_id', distinct=True)
                ).filter(
                    # Ensure the set of semester IDs matches the `progSems` set
                    all_sem_ids__contains=progSems,
                    
                )

               
                # Extract user IDs with all matching semesters
                user_ids_with_all_sems = [
                    user['student_semester__student_details__student__user__username']
                    for user in matching_users
                ]
                
                
                sgpa_data = SGPA.objects.filter(
                    student_semester__student_details__student__user__username__in=user_ids_with_all_sems,
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm,
                    exam_reg__registered_courses__exam_type_id__in=examTypes
                ).exclude(
                    status_id__in=[5, 49]
                )

                sgpa_mark_dict = {}
                for user_id, sgpa_records in groupby(sgpa_data, key=lambda x: x.student_semester.student_details.student.user.username):
                    sgpa_serialized = AllSemSGPASerializer(list(sgpa_records), many=True).data
                    sgpa_filtered = sgpa_mark_filter(sgpa_serialized)
                    
                    for sgpa in sgpa_filtered:

                        sgpa_mark_dict[user_id] = sgpa_mark_dict.get(user_id, 0) + float(sgpa['total'])


                
                sorted_sgpa_mark_dict = dict(sorted(sgpa_mark_dict.items(), key=lambda item: item[1], reverse=True)[:count])

                for rank, (user_id, total) in enumerate(sorted_sgpa_mark_dict.items(), start=1):
                    
                    profile = user_profiles.get(user__username=user_id)
                    sgpa_filtered = sgpa_mark_filter(
                        AllSemSGPASerializer(SGPA.objects.filter(
                            student_semester__student_details__student__user__username=user_id
                        ).exclude(status_id__in=[5, 49]), many=True).data
                    )

                    finalmarkdata.append({
                        'candidateName': profile.full_name,
                        'candidateCode': user_id,
                        'GrandTotal': total,
                        'semwisesgpa': {sg['semester']: sg['total'] for sg in sgpa_filtered},
                        'Rank': rank
                    })
                
            
            elif AllSemSgpa == False and AllCourse == True:

                condition = 'AllCourse'
                
                sgpa_data = SGPA.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester_id__in=semesters,
                    student_semester__student_details__student__user__username__in=user_ids,
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm,
                    exam_reg__registered_courses__exam_type_id__in=examTypes
                ).exclude(status_id__in=[5, 49])

                sgpa_mark_dict = {}
                for user_id, sgpa_records in groupby(sgpa_data, key=lambda x: x.student_semester.student_details.student.user.username):
                    sgpa_serialized = AllSemSGPASerializer(list(sgpa_records), many=True).data
                    sgpa_filtered = sgpa_mark_filter(sgpa_serialized)
                    
                    for sgpa in sgpa_filtered:
                        
                        if int(sgpa['semester']) in progSems:
                            
                            sgpa_mark_dict[user_id] = sgpa_mark_dict.get(user_id, 0) + float(sgpa['total'])

                sorted_sgpa_mark_dict = dict(sorted(sgpa_mark_dict.items(), key=lambda item: item[1], reverse=True)[:count])

                for rank, (user_id, total) in enumerate(sorted_sgpa_mark_dict.items(), start=1):
                    
                    profile = user_profiles.get(user__username=user_id)
                    sgpa_filtered = sgpa_mark_filter(
                        AllSemSGPASerializer(SGPA.objects.filter(
                            student_semester__colg_batch_prgm_sem__prgm_semester_id__in=semesters,
                            student_semester__student_details__student__user__username=user_id
                        ).exclude(status_id__in=[5, 49]), many=True).data
                    )

                    finalmarkdata.append({
                        'candidateName': profile.full_name,
                        'candidateCode': user_id,
                        'GrandTotal': total,
                        'semwisesgpa': {sg['semester']: sg['total'] for sg in sgpa_filtered},
                        'Rank': rank
                    })

            
            else:

                condition = 'CourseWise'

                dfm_list=[]

                for userid in user_ids:

                    examregcourse = ExamRegistrationCourseMapper.objects.filter(
                        student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester_id__in=semesters,
                        student_semester_course__student_semester__student_details__student__user__username=userid,
                        exam_registration__exam_id__in=resultpublishedExams,
                        student_semester_course__prgm_sem_course__course_id__in=courses,
                        exam_type_id__in=examTypes
                    ).exclude(status_id__in=EXAM_CANCEL)

                    

                    digitfalsenum_raw = DigitalFalseNumber.objects.filter(
                                exam_registration_course__in=examregcourse
                            ).values_list("id", flat=True)
                            
                            
                    digital_false_nums = dfm_obj_filter(digitfalsenum_raw,prg_cls)
                    dfm_list.append(digital_false_nums)

                dfm_list = [item for subset in dfm_list for item in subset]
                gradecards = GradeCard.objects.filter(
                    digital_false_no_id__in=dfm_list, status_id=48
                )

                mark_dict = {}
                course_dict = {}
                for grade in gradecards:
                                       
                    def get_description(grade):
                        try:
                            return mark_decrypt(grade.description)
                        except:
                            return '-'
                    
                    mark=get_description(grade)
                    user_id = grade.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user.username
                    
                    mark_dict[user_id] = mark_dict.get(user_id, 0) + mark

                    if user_id not in course_dict:
                        course_dict[user_id] = {}

                    course_code=grade.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                    course_dict[user_id][course_code] = mark


                sorted_mark_dict = dict(sorted(mark_dict.items(), key=lambda item: item[1], reverse=True)[:count])

                for rank, (user_id, total) in enumerate(sorted_mark_dict.items(), start=1):
                    profile = user_profiles.get(user__username=user_id)

                    finalmarkdata.append({
                        'candidateName': profile.full_name,
                        'candidateCode': user_id,
                        'CourseTotal': total,
                        'Rank': rank,
                        'Courses': course_dict[user_id]
                    })

            

            return generate_dynamic_csv(finalmarkdata,condition)

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
