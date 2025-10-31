import ast
import json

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
from collections import defaultdict, Counter

from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import connection
from django.db.models import F, FloatField, Prefetch, Q, Sum
from django.db.models.functions import Cast


# from util.models import *
# from util.models import *
# from .serializers import *
from django.http import Http404, HttpResponse  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from django.shortcuts import redirect, render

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
from certificates.serializers import *
from util.constants import *
from util.models import *
from util.serializers import *


from django.utils import timezone

from certificates.certificate_utilities import * 


# def dfm_obj_filter(digitfalsenum): ----- Old
#     """
#     Returns <DigitalFalseNumber objects> with distinct <StudentSemesterCourse objects> with highest mark.
#     """

#     dfm_obj_list = DigitalFalseNumber.objects.filter(id__in=digitfalsenum).all()
#     stu_sm_crs_list = [x.exam_registration_course.student_semester_course for x in dfm_obj_list]
#     crs_counts = Counter(stu_sm_crs_list)
#     repeated_crs_list = [ele for ele,count in crs_counts.items() if count>1]

#     removable_dfm_obj = []
#     if repeated_crs_list != [] :
#         for std_crs in repeated_crs_list:
#             fnm_obj = FalseNumberMark.objects.filter(digital_false_no__exam_registration_course__student_semester_course=std_crs).all()
#             ### Creates a list of tuples --> [(falsenumber.id),(falsenumber.mark),(),(),....] ###
#             ### And sorts the list in descending order of marks In case of equal marks takes obj of first exam###
#             mark_list_sorted = sorted(
#                 [(fn,mark_decrypt(fn.mark)) for fn in fnm_obj], 
#                 key =lambda x : (-x[1],x[0].id)
#                 )

#             # removable_falsenumber_obj.extend([x[0] for x in mark_list_sorted[1:]])

#             removable_dfm_obj.extend([x[0].digital_false_no.id for x in mark_list_sorted[1:]])
    

#     finalized_list = [x for x in digitfalsenum if x not in removable_dfm_obj]
    
#     return set(finalized_list)

# def mark_decrypt(data):
#     try:
#         with open("pvt_key_me.pem", "r") as privatefile:
#             private_key = privatefile.read()
#         f = Fernet(private_key.encode())
#         decrypted_mark = f.decrypt(
#             (str(data[2 : len(data) - 1]).encode())
#         ).decode()
#         return float(decrypted_mark)
#     except Exception as e:
#         return 0.0


# def final_pass_month_and_year(sem_list,sgpaserilizer):
#     """
#     Returns the final pass month and year with exam code
#     """
#     m_n_y_obj = datetime.datetime.min
#     for sem in sem_list:
#         temp_list = []
#         for sgpa in list(sgpaserilizer.data):
#             if sem == sgpa["semester_id"]:
#                 temp_list.append(sgpa)

#         ##------- Gets all PASSed sgpa and sorts by examcode -------##
#         if len(temp_list) > 1:
#             temp_list = sorted(
#                 list(
#                     filter(
#                     lambda x : x['status'] == 48, temp_list
#                 )),
#                 key=lambda y: y['exam']['exam__code']
#             )

#         month = temp_list[0]['exam']['exam__month']
#         year = temp_list[0]['exam']['exam__year']
        
#         date_obj = datetime.datetime.strptime(f"{month} {year}","%B %Y")
#         if m_n_y_obj < date_obj:
#             m_n_y_obj = date_obj
#             exam_cd = temp_list[0]['exam']['exam__code']

#     mnth_n_yr = m_n_y_obj.strftime("%B %Y")

#     return mnth_n_yr,exam_cd


# def dfm_obj_filter(digitfalsenum):
#     """
#     Returns DigitalFalseNumber objects with distinct student_semester_course with highest mark.
#     """
#     dfm_raw_obj_lst = DigitalFalseNumber.objects.filter(id__in=digitfalsenum)

#     stu_sm_crs_list = [x.exam_registration_course.student_semester_course for x in dfm_raw_obj_lst]
#     crs_counts = Counter(stu_sm_crs_list)
    
#     repeated_course_code_list = list(
#         unique_everseen(
#             [ele.prgm_sem_course.course.code for ele,count in crs_counts.items() if count>1]
#         )
#     ) 
    
#     ##-- Eliminates all unwanted DFMS --##
#     dfm_obj_list =list(
#         filter(
#             lambda x: (
#                 (x.exam_registration_course.student_semester_course.prgm_sem_course.course.code in repeated_course_code_list)
#                 and 
#                 (GradeCard.objects.filter(digital_false_no = x).exists())
#             ),
#             dfm_raw_obj_lst
#         )
#     )

#     if dfm_obj_list != []:

#         exam_data = list(
#             unique_everseen(
#                 [x.exam_registration_course.exam_registration.exam.id for x in dfm_obj_list]
#             )
#         )

#         # course_dict = defaultdict(list)
#         removable_dfmid_lst = []
#         for crs_cd in repeated_course_code_list:
#             fin_dfm_data = []
#             for exm in exam_data:
#                 dfm_tupl = list(
#                     filter(
#                         lambda x: (
#                                 x.exam_registration_course.exam_registration.exam.id == exm 
#                                 and
#                                 x.exam_registration_course.student_semester_course.prgm_sem_course.course.code == crs_cd
#                             ),
#                         dfm_obj_list
#                     )
#                 )

#                 if dfm_tupl != []:
#                     ##---- Create a list with a tuple of DigitalFalseNumber objects and total mark of that course ----##
#                     ##-- [ [(dfm1,dfm2),mark], ....] -->case for subcourse #-- OR --# [ [(dfm1,),mark], ...] -->normal case --##
                    
#                     mark_list = []
#                     RevaluationCourseObj=RevaluationCourse.objects.filter(
#                         digital_false_no__in=dfm_tupl,
#                         revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION,
#                         status_id=RESULT_GENERATED
#                     )

#                     ##-- All available marks fetch Revaluation, Regular, Grace, Moderation --##
#                     if RevaluationCourseObj.exists():
#                         mark_list = [
#                             float(mark_decrypt(x.new_mark) ) 
#                             for x in RevaluationCourseObj 
#                             if  x.new_mark != 0 and x.new_mark !="NA" and x.new_mark is not None
#                         ]

#                     if mark_list == []:
#                         flno_lst = [ x for x in FalseNumberMark.objects.filter(digital_false_no__in=dfm_tupl) ]
#                         mark_list = [float(mark_decrypt(x.mark) ) for x in flno_lst ]
                    

#                     mark_list.extend(
#                         [mark_decrypt(grc.mark) for grc in StudentGraceMark.objects.filter(digital_false_no__in=dfm_tupl)]
#                     )
#                     mark_list.extend(
#                         [mark_decrypt(mod.mark) for mod in StudentModerationMark.objects.filter(digital_false_no__in=dfm_tupl)]
#                     )


#                     ##---- In case of ABSENT or SMP, mark_list will be empty ----##
#                     if mark_list != []:
#                         mark = sum(mark_list)
#                         data_lst = [dfm_tupl,mark]
#                         fin_dfm_data.append(data_lst)

#                     else:
#                         ##-- Get dfms of other exams --##
#                         dfm_tupl_temp = list(
#                             filter(
#                                 lambda x: (
#                                         x.exam_registration_course.exam_registration.exam_id != exm 
#                                         and
#                                         x.exam_registration_course.student_semester_course.prgm_sem_course.course.code == crs_cd
#                                     ),
#                                 dfm_obj_list
#                             )
#                         )

#                         ##-- DFM list groupby exam id --##
#                         dfm_tupl_temp.sort(key= lambda x : x.exam_registration_course.exam_registration.exam_id)

#                         dfm_tup_temp_grouped = [
#                             ([i for i in group])
#                             for _,group in groupby(
#                                 dfm_tupl_temp,
#                                 key=lambda x: x.exam_registration_course.exam_registration.exam
#                             )
#                         ]

#                         ##--- Cheks for any other DFM of this course with present status ---#
#                         if any(any(dfm.exam_registration_course.status.id == 24 for dfm in dfm_tup) for dfm_tup in dfm_tup_temp_grouped):
#                             removable_dfmid_lst.extend(dfm_tupl)

#                         ##--- If no DFM with present status remove all others except the first one ---#
#                         else:
#                             removable_dfmid_lst.extend(dfm for dfmtup in dfm_tupl_temp for dfm in dfmtup)
#                             break
            

#             ##--- Sorts the data list with:
#             ##------ 1st Priority -> Marks
#             ##------ 2nd Priority -> lowest DigitalFalseNumber.id
#             mark_list_sorted_new = sorted(
#                 fin_dfm_data,
#                 key= lambda x : (-x[1],min(i.id for i in x[0]))
#             )
            
#             removable_dfmid_lst.extend(y.id for x in mark_list_sorted_new[1:] for y in x[0])

#         finalized_list = [x for x in digitfalsenum if x not in removable_dfmid_lst]
        
#     else:
#         finalized_list = digitfalsenum


#     return set(finalized_list)


# def sgpa_mark_filter_sem_wise(sgpa_mark):
#     """
#     Returns the Best SGPA --> Total, sgpa of a particular sem.
#     """
#     max_totals = defaultdict(float)
#     for item in sgpa_mark:
#         semester_id = item['semester_id']
#         total = float(item['total'])
#         if total > max_totals[semester_id]:
#             max_totals[semester_id] = total
#     sgpa_mark=[item for item in sgpa_mark if float(item['total']) == max_totals[item['semester_id']]]

#     seen_semester_ids=set ()
#     new_sgpa_mark = []
#     sgpa = []
#     for item in sgpa_mark:
#         semester_id = item['semester_id']
#         if semester_id not in seen_semester_ids:
#             seen_semester_ids.add(semester_id)
#             new_sgpa_mark.append(float(item['total']))
#             sgpa.append(float(item['sgpa']))
#     return new_sgpa_mark, sgpa

# ##------------------------Grade / Class Processing Utilities------------------------##

# def ug_grade_classifier(programme_details,ccpa=None):
#     """ Returns the Final Grade, 
#     Takes programme_deails < dict > and CCPA < int > as arguments \n
#     programme_details = {"programme_type":<int>,"programme_group":<int>,"programme_class":<int>}\n
#     ccpa = <float>
#     """

#     prg_type = programme_details.get("programme_type")
#     prg_grp  = programme_details.get("programme_group")
#     prg_class  = programme_details.get("programme_class")

#     ##----------------- B.Ed -----------------##
#     if prg_type == 8 and prg_grp == 3 and prg_class == 15:
#         if ccpa>=9.00 and ccpa<=10.00 :
#             grades = 'A+'
#         elif ccpa>=8.00 and ccpa<9.00:
#             grades = 'A'    
#         elif ccpa>=7.00 and ccpa<8.00:
#             grades = 'B+'
#         elif ccpa>=6.00 and ccpa<7.00:
#             grades = 'B'    
#         elif ccpa>=5.00 and ccpa<6.00:
#             grades = 'C+'
#         elif ccpa>=4.00 and ccpa<5.00:
#             grades = 'C'
#         elif ccpa<4.00:
#             grades = 'D'
#     ##----------------- B.Tech -----------------##
#     elif prg_type == 8 and prg_grp == 3 and prg_class == 6:
#         if ccpa>=10.0:
#             grades = 'S'	
#         elif ccpa>=9.0 and ccpa<10.0:
#             grades = 'A+'
#         elif ccpa>=8.5 and ccpa<9.0:
#             grades = 'A'	
#         elif ccpa>=8.0 and ccpa<8.5:
#             grades = 'B+'
#         elif ccpa>=7.5 and ccpa<8.0:
#             grades = 'B'	
#         elif ccpa>=7.0 and ccpa<7.5:
#             grades = 'C+'
#         elif ccpa>=6.5 and ccpa<7.0:
#             grades = 'C'
#         elif ccpa>=6.0 and ccpa<6.5:
#             grades = 'D'
#         elif ccpa>=5.5 and ccpa<6.0:
#             grades = 'E'
#         elif ccpa<5.5:
#             grades = 'F'
#     ##----------------- All other UG & MPES -----------------##
#     else:
#         if ccpa>=9.00 and ccpa<=10.00 :
#             grades = 'A+'
#         elif ccpa>=8.00 and ccpa<9.00:
#             grades = 'A'    
#         elif ccpa>=7.00 and ccpa<8.00:
#             grades = 'B'
#         elif ccpa>=6.00 and ccpa<7.00:
#             grades = 'C'    
#         elif ccpa>=5.00 and ccpa<6.00:
#             grades = 'D'
#         elif ccpa>=3.50 and ccpa<5.00:
#             grades = 'E'
#         elif ccpa<3.50:
#             grades = 'F'
#         else:
#             grades = '--'

#     return grades

# def find_bed_ug_ccpa(std_det):
#     """ Returns CCPA of B.ed, Takes < StudentDetails >  obj as input"""

#     std_sem_list = StudentSemester.objects.filter(student_details = std_det).all()
    
#     ccpa_clc = 0.0
#     total_credit = 0.0
#     for std_sem in std_sem_list:

#         sgpa_obj = SGPA.objects.filter(student_semester=std_sem).all()
#         sgpa_seralizer = AllSemSGPASerializer(sgpa_obj, many=True)
#         _, sgpa_mark = sgpa_mark_filter_sem_wise(list(sgpa_seralizer.data))
        

#         course_list = StudentSemesterCourse.objects.filter(
#             student_semester = std_sem).values_list('prgm_sem_course__course')

#         course_param = CourseParamsValue.objects.filter(
#                 course_parms_programme_type__course_parms__code=COURSE_PARAM_CREDIT,
#                 course__in=course_list
#             ).values_list("course_parmas_value").all()
#         tot_credit_per_sem=sum(float(x[0]) for x in course_param)

#         total_credit += tot_credit_per_sem
#         ccpa_clc += sgpa_mark[0] * tot_credit_per_sem

#     ccpa = float(f'{ccpa_clc/total_credit:.3f}')

#     return ccpa

# def find_ug_ccpa(digitfalsenum):
#     """Returns the CCPA.\n
#     Digital False Number list with unique student-semester-course as arguments \n
#     """
                                       
#     grd_lst = GradeCard.objects.filter(digital_false_no__in = digitfalsenum).values_list(
#             "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__code",
#             "credit_point"
#             )
    
#     crs_lst = [x[0] for x in grd_lst]
#     tot_credit_point = sum(float(x[1]) for x in grd_lst)

#     course_param = CourseParamsValue.objects.filter(
#             course_parms_programme_type__course_parms__code=COURSE_PARAM_CREDIT,
#             course__code__in=crs_lst
#         ).values_list("course_parmas_value").all()
#     tot_credit=sum(float(x[0]) for x in course_param)

#     ccpa = tot_credit_point / tot_credit ## Normal CCPA
        
#     return ccpa

# def find_grade_two(stud_det):
#     """
#         Returns the final grade of given <StudentDetail object>.
#     """
    
#     ##-------------------------- Published DFM Fetch --------------------------##

#     examlist = ExamRegistrationCourseMapper.objects.filter(
#         student_semester_course__student_semester__student_details=stud_det,
#     ).values_list("exam_registration__exam__id", flat=True).distinct()

#     res_published = ResultPublish.objects.filter(
#         exam_id__in=examlist, status__label="RESULT PUBLISHED"
#     ).all()

#     exm_published = [x.exam.id for x in res_published]

#     examregcousr = ExamRegistrationCourseMapper.objects.filter(
#         exam_registration__exam_id__in = exm_published, 
#         student_semester_course__student_semester__student_details = stud_det
#     ).exclude(Q(status_id__in=[25,26])).all()

#     digitfalsenum_raw = set(
#         DigitalFalseNumber.objects.filter(
#             exam_registration_course__in=examregcousr
#         ).values_list("id", flat=True)
#     )
    
#     ### Compare and remove low mark dfms ###
#     digitfalsenum = dfm_obj_filter(digitfalsenum_raw)

#     ##-------------------------- Published DFM Fetch END--------------------------##
    
#     prgm = examregcousr.first().student_semester_course.prgm_sem_course.programme_semester.programme

#     prg_type = prgm.programme_type.id
#     prg_grp = prgm.programme_group.id
#     prg_class = prgm.programme_class.id
    
#     ##-------------------------- CCPA Calculation --------------------------##
    
#     ##------------------Professional UG B.ed & B.tech------------------##
#     if prg_type == 8 and prg_grp == 3 and prg_class in [15,6]:
#         ccpa = find_bed_ug_ccpa(stud_det)

#     ##------------------Other UG------------------##
#     else:
#         ccpa = find_ug_ccpa(digitfalsenum)
    
    
#     ##-------------------------- Grade --------------------------##
#     prgm_det = {
#         "programme_type":prg_type,
#         "programme_group":prg_grp,
#         "programme_class":prg_class,
#     }
    
#     grades = ug_grade_classifier(programme_details=prgm_det, ccpa=ccpa)

#     return grades



# def find_class(agr_total, gnd_total):
#     per = float(gnd_total) / float(agr_total) * 100
#     if per >= 60.0:
#         # return "FIRST CLASS"
#         return "I"
#     elif per < 60 and per >= 50:
#         # return "SECOND CLASS"
#         return "II"
#     else:
#         # return "THIRD CLASS"
#         return "III"

# ##------------------------Grade / Class Processing Utilities END------------------------##



class CertificateApplicationList(ListAPIView):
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
                template_name="certificate_application_list.html",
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

    def post(self,request):
        try:
            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            schm_id = request.data.get("scheme")
            admissionyear = request.data.get("admissionyear")
            re_print = request.data.get("re-print")
            certificate_type = request.data.get("certtype")

            examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    # exam=exam_id,
                    student_semester__student_details__admission_year_id = admissionyear
                )
                .all().order_by("student_semester__student_details__candidate_code")
            )

            # sts_list = [GENERATED,COMPLETED_STATE]
            # if re_print == "true":
            #     ### Filters out unprinted students ###
            #     examregs = list(filter(
            #         lambda x: StudentCertificateApplication.objects.filter(stud_base=x.student_semester.student_details.student).exists(),
            #         examregs
            #     ))
            #     sts_list.remove(COMPLETED_STATE)

            cert_appln_lst = []

            for exam_reg in examregs:
                candidate = exam_reg.student_semester.student_details.student.user.id
                usr_prfl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()
                if usr_prfl:
                    fullname = usr_prfl.full_name.upper()
                else:
                    fullname = exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                candidate_code = exam_reg.student_semester.student_details.student.user.username

                exmprgmsemeter = ExamProgrammeSemesterMapping.objects.get(
                    exam=exam_reg.exam
                )
                current_semester = (
                    exmprgmsemeter.programme_semester.semester.title
                )
                prgm_id = exmprgmsemeter.programme_semester.programme.id
                prgmsem = (
                    ProgrammeSemester.objects.filter(programme=prgm_id)
                    .order_by("semester_id")
                    .last()
                )
                final_sem = prgmsem.semester.title

                if current_semester == final_sem:

                    is_failed = StudentSemesterCourse.objects.filter(
                        student_semester__student_details = exam_reg.student_semester.student_details, status_id = 49
                        ).exists()

                    if not is_failed:

                        stud_det = exam_reg.student_semester.student_details
                        sgpa = SGPA.objects.filter(
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            student_semester__student_details=stud_det,
                        ).all().order_by("exam_reg__exam__id")


                        sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)

                        sgpa_mark_list, _ = sgpa_mark_filter_two(list(sgpaserilizer.data))
                        sgpa_mark_obj_list = sgpa_mark_filter(list(sgpaserilizer.data))

                        gnd_total = sum(sgpa_mark_list)
                        
                        reg_obj = (
                            UniversityRegulationSchemeProgrammeParams.objects.filter(
                                regulation_scheme_pgm__programme__id=prgm_id,
                                regulation_scheme_pgm__scheme_id=schm_id,
                                parameter__title="Aggregate Marks",
                            ).first()
                        )

                                              
                        pgm_grp = prgmsem.programme.programme_group.id
                        pgm_cls_id = prgmsem.programme.programme_class.id
                        prgm_type_id = prgmsem.programme.programme_type


                        if (pgm_cls_id == MPES) :
                        

                            # Extracting sgpa and total_cp from the sgpa_mark_obj_list
                            sgpa_cp_list = [(float(entry['sgpa']), float(entry['total_cp'])) for entry in sgpa_mark_obj_list]

                            # Calculating the sum of SGPA * total credit points
                            total_weighted_sgpa = sum(sgpa * cp for sgpa, cp in sgpa_cp_list)

                            # Calculating the total credit points
                            total_credit_points = sum(cp for _, cp in sgpa_cp_list)

                            # Calculate CGPA by dividing total weighted SGPA by total credit points
                            if total_credit_points > 0:
                                mpes_cgpa = total_weighted_sgpa / total_credit_points
                                mpes_cgpa = float(str(mpes_cgpa)[:str(mpes_cgpa).find('.') + 4])
                            else:
                                mpes_cgpa = None
                        
                        
                        if (prgm_type_id.id == CSS) :
                
                            sem_wise_courses =list(
                                StudentSemesterCourse.objects.filter(
                                    student_semester__student_details__student__user_id=candidate,
                                    prgm_sem_course__programme_semester__programme_id=prgm_id,
                                ).values(
                                    course=F(
                                        "prgm_sem_course__course"
                                    ),
                                    semester=F(
                                        "student_semester__colg_batch_prgm_sem__prgm_semester__semester__title"
                                    ),
                                )
                            )
                            sem_dic = {}
                            #----------SemWise allocation-----------------#


                            for sem_wise_course in sem_wise_courses:
                                semester = sem_wise_course.get("semester")
                                semester_id = sem_wise_course.get("semester_id")
                                course = sem_wise_course.get("course")

                                semester_courses = sem_dic.get(semester, [])

                                semester_courses.append(course)
                                sem_dic[semester] = semester_courses

                            
                           

                            for key, val in sem_dic.items():
                                # val is the list of course IDs, and we want to ensure all elements in val are accessed
                                
                                
                                # Ensure you process the whole list in val
                                crs_temp = (
                                    CourseParamsValue.objects.filter(
                                        course_id__in=val,  # This will use the entire list of course IDs
                                        course_parms_programme_type__course_parms__title__in=[
                                            "Internal Marks",
                                            "External Marks",
                                        ],
                                        course_parms_programme_type__programme_type_id=prgm_type_id,
                                    )
                                    .values("course__code")
                                    .order_by("course__code")
                                    .annotate(
                                        mrk_flt=Cast("course_parmas_value", FloatField())
                                    )
                                    .aggregate(max_mark=Sum("mrk_flt"))
                                )

                                course_temp_esa = (
                                    CourseParamsValue.objects.filter(
                                        course_id__in=val,  # Again, filtering using all course IDs in val
                                        course_parms_programme_type__course_parms__title__in=[
                                            "Course Pass Minimum",
                                        ],
                                        course_parms_programme_type__programme_type_id=prgm_type_id,
                                    )
                                    .values("course__code")
                                    .order_by("course__code")
                                    .annotate(
                                        mrk_flt=Cast("course_parmas_value", FloatField())
                                    )
                                    .aggregate(min_mark=Sum("mrk_flt"))
                                )

                                course_temp_credits = (
                                    CourseParamsValue.objects.filter(
                                        course_id__in=val,  # Ensure you use the full list of course IDs
                                        course_parms_programme_type__course_parms__title__in=[
                                            "Credits",
                                        ],
                                        course_parms_programme_type__programme_type_id=prgm_type_id,
                                    )
                                    .values("course__code")
                                    .order_by("course__code")
                                    .annotate(
                                        mrk_flt=Cast("course_parmas_value", FloatField())
                                    )
                                    .aggregate(credits=Sum("mrk_flt"))
                                )

                                tmp_dict = {}
                                tmp_lst = list(
                                    filter(
                                        lambda x: x.get("semester") == key,sgpa_mark_obj_list
                                    )
                                )
                                if tmp_lst:
                                    tmp_dict = tmp_lst[0]
                                    tmp_dict["max_mark"] = crs_temp["max_mark"]
                                    tmp_dict["credits"] = course_temp_credits["credits"]
                                    tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                                    
                                    mark_dict_list = {
                                       
                                        "sgpa_mark": sgpa_mark_obj_list,
                                    }
                                


                            
                            totalcredpoints=0
                            electivecreditpoints=0
                            corecreditpoints=0
                            for sgpa in mark_dict_list["sgpa_mark"]:
                                   
                                corecreditpoints += float(sgpa["core_credits_earned"])
                                electivecreditpoints += float(sgpa["elective_credits_earned"])
                                        
                                totalcredpoints += float(sgpa['total_cp'])
                    
                                    
                                    # Trim to 2 decimal places without rounding
                            totalcredpoints_str = "{:.2f}".format(totalcredpoints)

                                    # If you need it back as a float
                            totalcredpoints = float(totalcredpoints_str)

                                    
                            credit=0
                            credit_points=0
                            for crd in mark_dict_list["sgpa_mark"]:
                                
                                credit+=float(crd["credits"])
                                        # credit_points+=float(crd["credit_points"])
                                    
                            cgpa = totalcredpoints / credit
                                
                                                            
                            cgpa = "{:.2f}".format(cgpa)                     

                        sgpa_dict = {}
                        semester_credits = {}
                        credit_result = 0
                        total_credit = 0

                        if pgm_cls_id == 6:
                            
                            b_tech_grade = StudentSemesterCourse.objects.filter(student_semester__student_details__student__user__username=candidate_code)

                            course_semester_dict = {x.prgm_sem_course.course.id: x.prgm_sem_course.programme_semester.semester.title for x in b_tech_grade}


                            # print(course_semester_dict)

                            course_temp_credit = CourseParamsValue.objects.filter(
                                course_id__in=course_semester_dict.keys(),
                                course_parms_programme_type__course_parms__title__in=["Credits"],
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            ).values("course_id", "course__code").order_by("course__code").annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            # for item in course_temp_credit:
                            #     print(item['mrk_flt'], "------;-;-;-;-----;;;-;-;-;--;-;--;-")

                            for entry in course_temp_credit:
                                course_id = entry['course_id']
                                credits = entry['mrk_flt']
                                semester = course_semester_dict.get(course_id, 'Unknown')
                                semester_credits[semester] = semester_credits.get(semester, 0) + credits
                            
                            

                            for entry in sgpa_mark_obj_list:
                                semester = entry.get('semester')
                                sgpa = float(entry.get('sgpa'))
                                sgpa_dict[semester] = sgpa

                            for semester, sgpa in sgpa_dict.items():
                                credit_value = semester_credits.get(semester)
                                if credit_value is not None:
                                    credit_result +=(sgpa * credit_value)
                                    total_credit +=credit_value
                            
                        

                            credit_result = round(credit_result, 2)

                        prgm_type=prgm_type_id.id
                        ### Check if Class or Grade ###
                        if (pgm_grp == PG_PGM and pgm_cls_id != MPES and prgm_type != 5) or pgm_cls_id in [BCOM_LLB, BA_LLB, BBA_LLB, LLB]:
                            if reg_obj:
                                aggr_mark = reg_obj.parameter_value
                                grade_class = find_class_two(aggr_mark, gnd_total,pgm_cls_id)
                            else:
                                # aggr_mark = 5000
                                return format_response(False,"Aggregate Mark Not Available",{},status_code=status.HTTP_200_OK,)
                        
                        elif prgm_type == 5:
                            grade_class = CSS_Grade(cgpa)

                        elif pgm_cls_id == MPES:
                            grade_class = finalMpesGrade(mpes_cgpa)
                        
                        elif pgm_cls_id == 6:
                            grade_class = b_tech_class(credit_result,total_credit)
                            
                        elif pgm_cls_id == 7 and prgm_type_id.id == 7: #Code added to take cgpa credit as final grade instead of cgpas
                                # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(candidate_code)
                                other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(candidate_code)
                                api_key = 'a205ce2c1554fb6f3d905805c99c8078d41d5a01'
                                        
                                headers = {
                                        'Authorization': f'Token {api_key}',
                                        'Accept': 'application/json',
                                        'Content-Type': 'application/json',
                                        'data':json.dumps(request.data)
                                    }

                                try:
                                    response = requests.get(other_api_url, headers=headers,verify=False)
                                    response.raise_for_status()  # This checks for HTTP error responses
                                    data=response.json()
                                    grade_class = data[0]['consolgradecard']['ccpagrade']
                                except requests.exceptions.RequestException as e:
                                    logger.error(e, exc_info=True)
                                    print(f'Request error: {e}')
                                    return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                        
                        else:
                            grade_class = find_grade_two(stud_det,pgm_cls_id)
                        
                        
                          
                        if certificate_type == '1' :

                            sts_list = [GENERATED,COMPLETED_STATE]
                            if re_print == "true":
                                ### Filters out unprinted students ###
                                examregs = list(filter(
                                    lambda x: StudentCertificateApplication.objects.filter(stud_base=x.student_semester.student_details.student,degree_cert_type__id=certificate_type).exists(),
                                    examregs
                                ))
                                sts_list.remove(COMPLETED_STATE)

                            
                            cert_appln = StudentCertificateApplication.objects.filter(
                                stud_base = exam_reg.student_semester.student_details.student,
                                status__id__in = sts_list,
                                degree_cert_type__id='1'
                                
                                ).first()
                            
                            data_set = {
                                    "stud_det_id":exam_reg.student_semester.student_details.id,
                                    "candidate_code":candidate_code,
                                    "candidate_name":fullname,
                                    "class":grade_class,
                                    "status":cert_appln.status.label if cert_appln else "PENDING"
                                    }

                            if re_print == "true":
                                if cert_appln:
                                    cert_appln_lst.append(data_set)
                            else:
                                cert_appln_lst.append(data_set)
                        
                        elif certificate_type == '2':

                            sts_list = [GENERATED,COMPLETED_STATE]
                            if re_print == "true":
                                ### Filters out unprinted students ###
                                examregs = list(filter(
                                    lambda x: StudentCertificateApplication.objects.filter(stud_base=x.student_semester.student_details.student,degree_cert_type__id=certificate_type).exists(),
                                    examregs
                                ))
                                sts_list.remove(COMPLETED_STATE)

                                cert_appln = StudentCertificateApplication.objects.filter(
                                    stud_base = exam_reg.student_semester.student_details.student,
                                    status__id__in = sts_list,
                                    degree_cert_type__id='2'
                                    
                                    ).first()
                            
                            else:
                                cert_appln = StudentCertificateApplication.objects.filter(
                                    stud_base = exam_reg.student_semester.student_details.student,
                                    status__id__in = sts_list,
                                    degree_cert_type__id='1'
                                    
                                    ).first()
                                
                            
                            cert_appln2 = StudentCertificateApplication.objects.filter(
                                stud_base = exam_reg.student_semester.student_details.student,
                                status__id__in = sts_list,
                                degree_cert_type__id='2'
                                
                                ).first()
                           
                            data_set = {
                                    "stud_det_id":exam_reg.student_semester.student_details.id,
                                    "candidate_code":candidate_code,
                                    "candidate_name":fullname,
                                    "class":grade_class,
                                    "status":cert_appln2.status.label if cert_appln2 else "PENDING"
                                    }

                            if re_print == "true":
                                if cert_appln:
                                    cert_appln_lst.append(data_set)
                            elif cert_appln:
                                cert_appln_lst.append(data_set)
                               
 
                        elif certificate_type == '3':
                            
                            sts_list = [GENERATED,COMPLETED_STATE]
                            if re_print == "true":
                                ### Filters out unprinted students ###
                                examregs = list(filter(
                                    lambda x: StudentCertificateApplication.objects.filter(stud_base=x.student_semester.student_details.student,degree_cert_type__id=certificate_type).exists(),
                                    examregs
                                ))
                                sts_list.remove(COMPLETED_STATE)
                            
                                cert_appln = StudentCertificateApplication.objects.filter(
                                    stud_base = exam_reg.student_semester.student_details.student,
                                    status__id__in = sts_list,
                                    degree_cert_type__id='3'
                                    
                                    ).first()
                            
                            else:
                                cert_appln = StudentCertificateApplication.objects.filter(
                                    stud_base = exam_reg.student_semester.student_details.student,
                                    status__id__in = sts_list,
                                    degree_cert_type__id='2'
                                    
                                    ).first()
                            
                            cert_appln2 = StudentCertificateApplication.objects.filter(
                                stud_base = exam_reg.student_semester.student_details.student,
                                status__id__in = sts_list,
                                degree_cert_type__id='3'
                                
                                ).first()
                           
                            data_set = {
                                    "stud_det_id":exam_reg.student_semester.student_details.id,
                                    "candidate_code":candidate_code,
                                    "candidate_name":fullname,
                                    "class":grade_class,
                                    "status":cert_appln2.status.label if cert_appln2 else "PENDING"
                                    }

                            if cert_appln:
                                    cert_appln_lst.append(data_set)


                        elif certificate_type == '4':

                                sts_list = [GENERATED,COMPLETED_STATE]
                                if re_print == "true":
                                    ### Filters out unprinted students ###
                                    examregs = list(filter(
                                        lambda x: StudentCertificateApplication.objects.filter(stud_base=x.student_semester.student_details.student,degree_cert_type__id=certificate_type).exists(),
                                        examregs
                                    ))
                                    sts_list.remove(COMPLETED_STATE)

                                    cert_appln = StudentCertificateApplication.objects.filter(
                                        stud_base = exam_reg.student_semester.student_details.student,
                                        status__id__in = sts_list,
                                        degree_cert_type__id='4'
                                        
                                        ).first()
                                
                                else:
                                
                                    cert_appln = StudentCertificateApplication.objects.filter(
                                        stud_base = exam_reg.student_semester.student_details.student,
                                        status__id__in = sts_list,
                                        degree_cert_type__id='3'
                                        
                                        ).first()
                                
                                cert_appln2 = StudentCertificateApplication.objects.filter(
                                    stud_base = exam_reg.student_semester.student_details.student,
                                    status__id__in = sts_list,
                                    degree_cert_type__id='4'
                                    
                                    ).first()
                            
                                data_set = {
                                        "stud_det_id":exam_reg.student_semester.student_details.id,
                                        "candidate_code":candidate_code,
                                        "candidate_name":fullname,
                                        "class":grade_class,
                                        "status":cert_appln2.status.label if cert_appln2 else "PENDING"
                                        }

                                if cert_appln:
                                        cert_appln_lst.append(data_set)



 
            cert_appln_lst = unique_everseen(cert_appln_lst)                
            data = {"certificate_application" : cert_appln_lst}

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data,
                status_code=status.HTTP_200_OK,
                template_name="certificate_application_list.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="certificate_application_list.html",
            )


class CertificateApplicationPrint(ListAPIView):
    def post(self,request):
        try:
            prgm_id= request.data.get("programme_id")
            schm_id=request.data.get("scheme")
            std_det_list = request.data.get("stud_det_list").split(',')
            cert_type = request.data.get("certtype")

            stud_list = StudentDetail.objects.filter(id__in=std_det_list)
            prgmsem = (
                    ProgrammeSemester.objects.filter(programme=prgm_id)
                    .order_by("semester_id")
                )
            
            prgm = prgmsem.first().programme
            pgm_grp = prgm.programme_group.id
            pgm_cls_id = prgm.programme_class.id
            prgm_name = prgm.name
            

            cert_appln_lst = []
            for stud_det in stud_list:

                candidate = stud_det.student.user.id
                usr_prfl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()
                if usr_prfl:
                    fullname = usr_prfl.full_name.upper()
                    if usr_prfl.gender != None: 
                        gender = usr_prfl.gender.name
                    else:
                        gender = "NA"
                else:
                    fullname = stud_det.student.user.get_full_name().upper()
                candidate_code = stud_det.student.user.username

                sgpa = SGPA.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    student_semester__student_details=stud_det,
                ).all().order_by()

                sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)

                ##---------------------- Month and Year ----------------------##
                sem_list = [
                            int(x.colg_batch_prgm_sem.prgm_semester.semester.title) 
                            for x in StudentSemester.objects.filter(student_details = stud_det)
                        ]
                mnth_n_yr,exam_cd,_ = final_pass_month_and_year(sem_list,sgpaserilizer)

                ##---------------------- Class/Grade ----------------------##
                sgpa_mark_list, _ = sgpa_mark_filter_two(list(sgpaserilizer.data))
                sgpa_mark_obj_list = sgpa_mark_filter(list(sgpaserilizer.data))

                gnd_total = sum(sgpa_mark_list)

                reg_obj = (
                    UniversityRegulationSchemeProgrammeParams.objects.filter(
                        regulation_scheme_pgm__programme__id=prgm_id,
                        regulation_scheme_pgm__scheme_id=schm_id,
                        parameter__title="Aggregate Marks",
                    ).first()
                )


                prgm_type_id = prgm.programme_type

                if (pgm_cls_id == MPES) :
                        

                    # Extracting sgpa and total_cp from the sgpa_mark_obj_list
                    sgpa_cp_list = [(float(entry['sgpa']), float(entry['total_cp'])) for entry in sgpa_mark_obj_list]

                    # Calculating the sum of SGPA * total credit points
                    total_weighted_sgpa = sum(sgpa * cp for sgpa, cp in sgpa_cp_list)

                    # Calculating the total credit points
                    total_credit_points = sum(cp for _, cp in sgpa_cp_list)

                    # Calculate CGPA by dividing total weighted SGPA by total credit points
                    if total_credit_points > 0:
                        mpes_cgpa = total_weighted_sgpa / total_credit_points
                        mpes_cgpa = float(str(mpes_cgpa)[:str(mpes_cgpa).find('.') + 4])
                    else:
                        mpes_cgpa = None
                        
                        



                if (prgm_type_id.id == CSS) :
        
                    sem_wise_courses =list(
                        StudentSemesterCourse.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            prgm_sem_course__programme_semester__programme_id=prgm_id,
                        ).values(
                            course=F(
                                "prgm_sem_course__course"
                            ),
                            semester=F(
                                "student_semester__colg_batch_prgm_sem__prgm_semester__semester__title"
                            ),
                        )
                    )
                    sem_dic = {}
                    #----------SemWise allocation-----------------#


                    for sem_wise_course in sem_wise_courses:
                        semester = sem_wise_course.get("semester")
                        semester_id = sem_wise_course.get("semester_id")
                        course = sem_wise_course.get("course")

                        semester_courses = sem_dic.get(semester, [])

                        semester_courses.append(course)
                        sem_dic[semester] = semester_courses

                    
                    

                    for key, val in sem_dic.items():
                        # val is the list of course IDs, and we want to ensure all elements in val are accessed
                        
                        
                        # Ensure you process the whole list in val
                        crs_temp = (
                            CourseParamsValue.objects.filter(
                                course_id__in=val,  # This will use the entire list of course IDs
                                course_parms_programme_type__course_parms__title__in=[
                                    "Internal Marks",
                                    "External Marks",
                                ],
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .aggregate(max_mark=Sum("mrk_flt"))
                        )

                        course_temp_esa = (
                            CourseParamsValue.objects.filter(
                                course_id__in=val,  # Again, filtering using all course IDs in val
                                course_parms_programme_type__course_parms__title__in=[
                                    "Course Pass Minimum",
                                ],
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .aggregate(min_mark=Sum("mrk_flt"))
                        )

                        course_temp_credits = (
                            CourseParamsValue.objects.filter(
                                course_id__in=val,  # Ensure you use the full list of course IDs
                                course_parms_programme_type__course_parms__title__in=[
                                    "Credits",
                                ],
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .aggregate(credits=Sum("mrk_flt"))
                        )

                        tmp_dict = {}
                        tmp_lst = list(
                            filter(
                                lambda x: x.get("semester") == key,sgpa_mark_obj_list
                            )
                        )
                        if tmp_lst:
                            tmp_dict = tmp_lst[0]
                            tmp_dict["max_mark"] = crs_temp["max_mark"]
                            tmp_dict["credits"] = course_temp_credits["credits"]
                            tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                            
                            mark_dict_list = {
                                
                                "sgpa_mark": sgpa_mark_obj_list,
                            }
                        


                    
                    totalcredpoints=0
                    electivecreditpoints=0
                    corecreditpoints=0
                    for sgpa in mark_dict_list["sgpa_mark"]:
                            
                        corecreditpoints += float(sgpa["core_credits_earned"])
                        electivecreditpoints += float(sgpa["elective_credits_earned"])
                                
                        totalcredpoints += float(sgpa['total_cp'])
            
                            
                            # Trim to 2 decimal places without rounding
                    totalcredpoints_str = "{:.2f}".format(totalcredpoints)

                            # If you need it back as a float
                    totalcredpoints = float(totalcredpoints_str)

                            
                    credit=0
                    credit_points=0
                    for crd in mark_dict_list["sgpa_mark"]:
                        
                        credit+=float(crd["credits"])
                                # credit_points+=float(crd["credit_points"])
                            
                    cgpa = totalcredpoints / credit
                        
                                                    
                    cgpa = "{:.2f}".format(cgpa)                     

                sgpa_dict = {}
                semester_credits = {}
                credit_result = 0
                total_credit = 0

                if pgm_cls_id == 6:
                    
                    b_tech_grade = StudentSemesterCourse.objects.filter(student_semester__student_details__student__user__username=candidate_code)

                    course_semester_dict = {x.prgm_sem_course.course.id: x.prgm_sem_course.programme_semester.semester.title for x in b_tech_grade}


                    # print(course_semester_dict)

                    course_temp_credit = CourseParamsValue.objects.filter(
                        course_id__in=course_semester_dict.keys(),
                        course_parms_programme_type__course_parms__title__in=["Credits"],
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    ).values("course_id", "course__code").order_by("course__code").annotate(
                        mrk_flt=Cast("course_parmas_value", FloatField())
                    )
                    # for item in course_temp_credit:
                    #     print(item['mrk_flt'], "------;-;-;-;-----;;;-;-;-;--;-;--;-")

                    for entry in course_temp_credit:
                        course_id = entry['course_id']
                        credits = entry['mrk_flt']
                        semester = course_semester_dict.get(course_id, 'Unknown')
                        semester_credits[semester] = semester_credits.get(semester, 0) + credits
                    
                    

                    for entry in sgpa_mark_obj_list:
                        semester = entry.get('semester')
                        sgpa = float(entry.get('sgpa'))
                        sgpa_dict[semester] = sgpa

                    for semester, sgpa in sgpa_dict.items():
                        credit_value = semester_credits.get(semester)
                        if credit_value is not None:
                            credit_result +=(sgpa * credit_value)
                            total_credit +=credit_value
                    
                

                    credit_result = round(credit_result, 2)


                prgm_type=prgm_type_id.id


                ### Check if Class or Grade ###
                if (pgm_grp == PG_PGM and pgm_cls_id != MPES and prgm_type != 5) or pgm_cls_id in [BCOM_LLB, BA_LLB, BBA_LLB, LLB]:
                    if reg_obj:
                        aggr_mark = reg_obj.parameter_value
                        grade_class = find_class_two(aggr_mark, gnd_total,pgm_cls_id)
                    else:
                        # aggr_mark = 5000
                        return format_response(False,"Aggregate Mark Not Available",{},status_code=status.HTTP_200_OK,)
                
                elif prgm_type == 5:
                    grade_class = CSS_Grade(cgpa)    
                
                elif pgm_cls_id == MPES:
                    grade_class = finalMpesGrade(mpes_cgpa)
                                  
                elif pgm_cls_id == 6:
                                
                    grade_class = b_tech_class(credit_result,total_credit)
                    
                elif pgm_cls_id == 7 and prgm_type_id.id == 7: #Code added to take cgpa credit as final grade instead of cgpas
                    # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(candidate_code)
                    other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(candidate_code)
                    api_key = 'a205ce2c1554fb6f3d905805c99c8078d41d5a01'

                    val = request.data.pop('programme_id', None) or request.data.get('prgm')
                    request.data['prgm'] = val[0] if isinstance(val, list) else val

                    headers = {
                                'Authorization': f'Token {api_key}',
                                'Accept': 'application/json',
                                'Content-Type': 'application/json',
                                'data':json.dumps(request.data)
                                }

                    try:
                        response = requests.get(other_api_url, headers=headers,verify=False)
                        response.raise_for_status()  # This checks for HTTP error responses
                        data=response.json()
                        grade_class = data[0]['consolgradecard']['ccpagrade']
                    except requests.exceptions.RequestException as e:
                        logger.error(e, exc_info=True)
                        print(f'Request error: {e}')
                        return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                else:
                    grade_class = find_grade_two(stud_det,pgm_cls_id)
                
                
                cert_appln = StudentCertificateApplication.objects.filter(
                    stud_base = stud_det.student,
                    status__id = GENERATED,
                    degree_cert_type__id = cert_type
                    )

                std_cert_cre = StudentCertificateApplication(
                    created_on= timezone.now(),
                    created_by= request.user,
                    status_id  = INACTIVE_STATE if cert_appln.exists() else GENERATED,
                    stud_base = stud_det.student,
                    certificate_type = StudentCertificateTypeMaster.objects.get(code="102"),
                    degree_cert_type = DegreeCertificateCopy.objects.get(id=cert_type),
                    application_date = cert_appln.first().application_date if cert_appln else date.today(), 
                    comments = request.data.get("comment") if cert_appln else None,
                )

                degree_cert= DegreeCertificateCopy.objects.filter(id=cert_type).first()
                

                degree_cert_name=degree_cert.name

                

                fclty_prgm = FacultyProgramme.objects.filter(programme_id=prgm_id).first()
                
                if not fclty_prgm:
                    return JsonResponse({"message":FEC_NOT_FOUND})

                pgm_cls_nm = fclty_prgm.programme.programme_class.title
                pgm_nm = fclty_prgm.programme.name
                fclty_nm = fclty_prgm.faculty.short_description

                final_sem = ProgrammeSemester.objects.filter(programme_id = prgm_id).last()

                if pgm_cls_nm == "M.Com":
                    stud_sem = StudentSemester.objects.filter(student_details = stud_det).last()
                    if final_sem == stud_sem.colg_batch_prgm_sem.prgm_semester:
                        dec_fin = [MCOM_FIN_1,MCOM_FIN_2]
                        dec_mar = [MCOM_MAR_1,MCOM_MAR_2]
                        stud_fin_cors = StudentSemesterCourse.objects.filter(student_semester = stud_sem, prgm_sem_course__course__code__in = dec_fin).exists()
                        stud_mar_cors = StudentSemesterCourse.objects.filter(student_semester = stud_sem, prgm_sem_course__course__code__in = dec_mar).exists()
                        if stud_fin_cors:
                            prgm_name = f"{pgm_cls_nm} - ""Finance (Elective)"
                        if stud_mar_cors:
                            prgm_name = f"{pgm_cls_nm} - ""Marketing (Elective)"

                else:
                    prgm_name = f"{pgm_cls_nm}-{pgm_nm}"

                std_cert_cre.save()
                cert_appln_lst.append({
                            
                            "programme":prgm_name,
                            "stud_det_id":gender,
                            "candidate_code":candidate_code,
                            "candidate_name":fullname,
                            "gender":gender,
                            "mnth_nd_yr":mnth_n_yr,
                            "faculty":fclty_nm,
                            "exam_code":exam_cd,
                            "class":grade_class,
                            
                            })

            data = {
                "certificate_application": cert_appln_lst,
                "degreecertname":degree_cert_name,
                # "examination":f"{exam.title} ({exam.code})" if exam else "",
                # "programme":f"{programme.programme_class.title} {programme.title} ({programme.code})" if programme else "",
                "date":date.today(),

            }
            
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data,
                status_code=status.HTTP_200_OK,
                template_name="certificate_application_list_print.html",
            )
        
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="certificate_application_list_print.html",
            )


class StudentCertificateFolioEntry(ListAPIView):
    def post(self,request):
        try:
            stud_det = request.data.get("stud_det_id")
            folio_num = request.data.get("folio")

            std_dt = StudentDetail.objects.filter(id=stud_det).first()

            std_cert = StudentCertificateApplication.objects.filter(
                stud_base=std_dt.student,
                status_id = GENERATED
            ).first()

            std_cert.folio_number = folio_num
            std_cert.updated_by = request.user
            std_cert.updated_on = timezone.now()
            std_cert.status_id = COMPLETED_STATE
            std_cert.save()


            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name="certificate_application_list.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="certificate_application_list.html",
            )
