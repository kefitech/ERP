import ast
import json

# from util.constants import *
import logging
import random
import traceback
from datetime import datetime
from functools import reduce
from itertools import zip_longest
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
    SubsectionProgramTypeSerializer,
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
    ResultGenerationStatus,
    SyllabusMaster,SchemeMaster
)
from util.serializers import (
    CollegeProgrammeSerializer,
    ExaminationSerializer,
    UniversityRegulationSchemeProgrammeNewSerializer,
)

def find_attendance_grade(attendance_per):
    if attendance_per>=str(95.00) :
        grades = 'A+'
    elif attendance_per>=str(90.00) and attendance_per<str(95.00):
        grades = 'A'    
    elif attendance_per>=str(85.00) and attendance_per<str(90.00):
        grades = 'B+'
    elif attendance_per>=str(80.00) and attendance_per<str(85.00):
        grades = 'B'    
    elif attendance_per>=str(75.00) and attendance_per<str(80.00):
        grades = 'C+'
    elif attendance_per<str(75.00) :
        grades = 'C'
    
    return grades



def find_gpa_bed(prg_type, prg_grp, prg_class, ca, totalec):
    if prg_type == 8 and prg_grp == 3 and prg_class == 15:
        if ca != 0:
            gpa = (((0 + ca) * 100) / (0 + totalec)) / 10
            
            return round(gpa, 2)  # Rounding GPA to two decimal places
        else:
            return 0.0  # Handle the case where totalec is zero
    else:
        return None


def find_grade_ug(prg_type,prg_grp,prg_class,gpoints):
    if prg_type == 8 and prg_grp == 3 and prg_class == 15:
        if gpoints>=9.00 and gpoints<=10.00 :
            grades = 'A+'
        elif gpoints>=8.00 and gpoints<9.00:
            grades = 'A'    
        elif gpoints>=7.00 and gpoints<8.00:
            grades = 'B+'
        elif gpoints>=6.00 and gpoints<7.00:
            grades = 'B'    
        elif gpoints>=5.00 and gpoints<6.00:
            grades = 'C+'
        elif gpoints>=4.00 and gpoints<5.00:
            grades = 'C'
        elif gpoints<4.00:
            grades = 'D'
            
    elif prg_type == 8 and prg_grp == 3 and prg_class == 6:
        if gpoints>=10.0:
            grades = 'S'	
        elif gpoints>=9.0 and gpoints<10.0:
            grades = 'A+'
        elif gpoints>=8.5 and gpoints<9.0:
            grades = 'A'	
        elif gpoints>=8.0 and gpoints<8.5:
            grades = 'B+'
        elif gpoints>=7.5 and gpoints<8.0:
            grades = 'B'	
        elif gpoints>=7.0 and gpoints<7.5:
            grades = 'C+'
        elif gpoints>=6.5 and gpoints<7.0:
            grades = 'C'
        elif gpoints>=6.0 and gpoints<6.5:
            grades = 'D'
        elif gpoints>=5.5 and gpoints<6.0:
            grades = 'E'
        elif gpoints<5.5:
            grades = 'F'
    
    return grades

def mark_decrypt(data):
    try:
        with open("pvt_key_me.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        decrypted_mark = f.decrypt(
            (str(data[2 : len(data) - 1]).encode())
        ).decode()
        return float(decrypted_mark)
    except Exception as e:
        return 0.0



def find_class(agr_total, gnd_total):
    if gnd_total !=0 and agr_total !=0 :
        per = float(gnd_total) / float(agr_total) * 100
        if per >= 60.0:
            return "FIRST CLASS"
        elif per >= 59 and per <= 50:
            return "SECOND CLASS"
        else:
            return "THIRD CLASS"
    else :
        return 0


def find_gpa_bed(prg_type, prg_grp, prg_class, ca, totalec):
    if prg_type == 8 and prg_grp == 3 and prg_class == 15:
        print('function is calling',ca)
        if ca != 0:
            gpa = (((0 + ca) * 100) / (0 + totalec)) / 10
            print(gpa,'gpa')
            print(totalec,'totalec')
            return round(gpa, 2)  # Rounding GPA to two decimal places
        else:
            return 0.0  # Handle the case where totalec is zero
    elif prg_type == 8 and prg_grp == 3 and prg_class == 6:
        print('btech function is calling',ca)
        if ca != 0:
            gpa = (((0 + ca) * 100) / (0 + totalec)) / 10
            print(gpa,'gpa')
            print(totalec,'totalec')
            return round(gpa, 2)  # Rounding GPA to two decimal places
        else:
            return 0.0  # 
    else:
        return None
        


def find_grade(total_ccpa):
    if gnd_total !=0 and agr_total !=0 :
        per = float(gnd_total) / float(agr_total) * 100
        if per >= 60.0:
            return "FIRST CLASS"
        elif per >= 59 and per <= 50:
            return "SECOND CLASS"
        else:
            return "THIRD CLASS"
    else :
        return 0



class ConsolidatedMarkListPublish(APIView):
    def get(self, request):
        try:
            user = request.user

            prg_type = request.data.get("prg_type")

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
                template_name="marklist_publish.html",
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
            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.name
            # candidate_code = request.user.username
            gen_time = datetime.timestamp
            random_data = random.randint(10000, 999999)
            exam_id = Examination.objects.filter(id=exam_data).first()
            # (f"{exam_id=}")
            active_status = State.objects.filter(label=ACTIVE).first()
            _ = StudentMarkList.objects.filter(
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                exam_registration__exam=exam_id,
                status__label=PENDING,
                mark_list_type__name="CONSOLIDATED",
            ).update(status=active_status, updated_by=user)

            return format_response(
                True,
                MRK_PUBLISH_MSG,
                data={"": []},
                status_code=status.HTTP_200_OK,
                template_name="marklist_publish.html",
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


class ConsolidatedMarkListGenerate(APIView):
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

    def post(self, request):
        try:
            user = request.user
            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            scheme_id = request.data.get("schme")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_class=programme.programme_class.title
            prgm_type_id = programme.programme_type
            prgm_name = programme.title

            exam_id = Examination.objects.filter(id=exam_data).first()
            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).first()
            if rslt_sts is None:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,
                )
            examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam=exam_id,
                )
                .all()
            )

            complete_data = []

            student_semesters = examregs.values_list("student_semester")

            mark_list_type = MarkListTypeMaster.objects.filter(
                name="CONSOLIDATED"
            ).first()

            with open("public_key_certificate.pem", "r") as privatefile:
                private_key_cert = privatefile.read()
            f_cert = Fernet(private_key_cert.encode())

            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()

            f_mark = Fernet(private_key.encode())

            for exam_reg in examregs:
                examreg = {exam_reg}
                std_mrk_obj = StudentMarkList.objects.filter(
                    exam_registration_id=exam_reg.id,
                    mark_list_type=mark_list_type,
                ).first()
                if std_mrk_obj:
                    mark_list_id = std_mrk_obj.id
                    is_generated = True
                else:
                    mark_list_id = "0"
                    is_generated = False
                verification_data = f"{mark_list_id}"

                encrypted_message = f_cert.encrypt(
                    str(verification_data).encode()
                ).decode()

                std_cert = (
                    StudentCertificateApprovalDetails.objects.filter(
                        stud_mark_list=std_mrk_obj
                    )
                    .exclude(stud_mark_list=None)
                    .first()
                )
                date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                if std_cert:
                    sign = std_cert.appr_auth_sign.tobytes()
                    date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                else:
                    sign = b""
                sign = sign.decode()

                generation_status = "PENDING"
                if is_generated:
                    generation_status = "GENERATED"
                    if std_mrk_obj.status.label == ACTIVE:
                        generation_status = "PUBLISHED"

                candidate = (
                    exam_reg.student_semester.student_details.student.user.id
                )

                usr_prfl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()

                if usr_prfl:
                    fullname = usr_prfl.full_name.upper()
                else:
                    fullname = (
                        exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                    )
                # #f"{fullname=}")
                candidate_code = (
                    exam_reg.student_semester.student_details.student.user.username
                )

                examregcousr = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in=examreg,
                    student_semester_course__student_semester__student_details__student__user_id=candidate,
                )

                # f"{examregcousr=}")

                digitfalsenum = set(
                    DigitalFalseNumber.objects.filter(
                        exam_registration_course__in=examregcousr
                    ).values_list("id", flat=True)
                )

                internalmark_list = []
                internalmark_list2 = []
                exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                    exam=exam_id
                )
                examsem = exmprgmsemeters.programme_semester.semester.id

                internalmark = (
                    StudentSemesterCourseInternalMark.objects.select_related(
                        "student_semester_course",
                        "student_semester_course__prgm_sem_course",
                        "student_semester_course__prgm_sem_course__course",
                        "student_semester_course__prgm_sem_course__course__course_type",
                    )
                    .filter(
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                        student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                        student_semester_course__student_semester__in=student_semesters,
                    )
                    .all()
                    .order_by(
                        "student_semester_course__prgm_sem_course__course_order"
                    )
                )

                courses = set(
                    (
                        examregcousr.select_related(
                            "student_semester_course__prgm_sem_course"
                        )
                        .all()
                        .values_list(
                            "student_semester_course__prgm_sem_course__course__id",
                            flat=True,
                        )
                    )
                )

                crs_prms_value = (
                    CourseParamsValue.objects.filter(
                        course_id__in=courses,
                        course_parms_programme_type__course_parms__title="Internal Marks",
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    )
                    .values("course__code")
                    .order_by("course__code")
                    .annotate(
                        mrk_flt=Cast("course_parmas_value", FloatField())
                    )
                    .annotate(max_mark=Sum("mrk_flt"))
                )

                for intern in internalmark:
                    cours_name = (
                        intern.student_semester_course.prgm_sem_course.course.title
                    )
                    cours_code = (
                        intern.student_semester_course.prgm_sem_course.course.code
                    )
                    cours_type = (
                        intern.student_semester_course.prgm_sem_course.course.course_type.id
                    )
                    # (f"{cours_code=}")
                    intrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value,
                        )
                    )
                    # f"{cours_code=}")
                    # f"{intrl_=}")
                    max_mark = 0
                    if intrl_:
                        max_mark = intrl_[0].get("max_mark")

                    if intern:
                        # ("intern enteered")

                        lenth = len(intern.internal_mark) - 1
                        myStr = intern.internal_mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(myStr).encode())
                        )
                        internal_mark_dict = {
                            "internal_mark": decrypted_message.decode()
                        }

                        intrr_value = internal_mark_dict["internal_mark"]
                        inter = float(intrr_value)
                        intrr_vale = list(
                            filter(
                                lambda x: x.get("course_code") == cours_code,
                                internalmark_list,
                            )
                        )
                        if intrr_vale:
                            inter_value_dict = intrr_vale[0]
                            inter_value_dict["intern"] += inter

                        else:
                            internalmark_list.append(
                                {
                                    "intern": inter,
                                    "course_name": cours_name,
                                    "course_code": cours_code,
                                    "course_type": cours_type,
                                    "internstatus": "True",
                                    "max_mark": max_mark,
                                }
                            )
                            internalmark_list2.append(
                                {
                                    "intern": inter,
                                    "course_name": cours_name,
                                    "course_code": cours_code,
                                    "course_type": cours_type,
                                    "internstatus": "True",
                                    "max_mark": max_mark,
                                }
                            )

                    else:
                        intrr_value = {
                            "intrr_value": "NA",
                            "internstatus": "False",
                        }
                        internalmark_list.append(internal_mark_dict)

                externalmark_list = []

                # ==============PLVF Mark ===========================#
                # f"{digitfalsenum=}")
                plvfmarkentry = PLVFMarkEntry.objects.filter(
                    digital_false_no_id__in=digitfalsenum,
                    student_semester_course__student_semester__student_details__student__user_id=candidate,
                )
                attended_plvf = set()
                if not plvfmarkentry:
                    plvfmarkentry = "NA"

                    ##################################

                else:
                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="External Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )

                    crs_prms_value_esa = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )

                    plvf_pass = True

                    for plvf in plvfmarkentry:
                        plvffinalmark_list = 0
                        digi_false = plvf.digital_false_no
                        attended_plvf.add(digi_false.id)
                        # =====================PLVF Student Grace Mark Decryptions =========================#
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_false
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict[
                                "studgrace_mark"
                            ]
                            plvffinalmark_list = float(
                                plvffinalmark_list
                            ) + float(stud_grc_value)
                        # ------------------------------PLVF Mark Decryptions--------------------------#
                        cours_name = (
                            plvf.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            plvf.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            plvf.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        plvf_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        lenth = len(plvf.mark) - 1
                        plvfmark = plvf.mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(plvfmark).encode())
                        )
                        plvf_mark_dict = {
                            "plvf_mark": decrypted_message.decode()
                        }

                        plvf_value = plvf_mark_dict["plvf_mark"]
                        plvffinalmark_list = float(plvffinalmark_list) + float(
                            plvf_value
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        plvffinalmark_dict = {
                            "final": plvffinalmark_list,
                            "course_name": cours_name,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                        }
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=plvf.digital_false_no,
                            status_id=ACTIVE_STATE,
                        )
                        # f"plvf{wth_hld=}")
                        if wth_hld:
                            plvf_pass = False
                            plvffinalmark_dict["externalstatus"] = False
                        else:
                            plvffinalmark_dict["externalstatus"] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                plvf_pass = False
                                plvffinalmark_dict["externalstatus"] = "Absent"

                        externalmark_list.append(plvffinalmark_dict)

                ############################################

                ##################################

                digis = (
                    DigitalFalseNumber.objects.select_related(
                        "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                    )
                    .filter(
                        id__in=digitfalsenum,
                        exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                        exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                            "Project/Dissertation ",
                            "Practical",
                            "Viva voce",
                            "Field Practicum",
                        ],
                    )
                    .exclude(id__in=attended_plvf)
                    .all()
                )
                is_pass = True

                ###########################################
                falsenumark = (
                    FalseNumberMark.objects.select_related(
                        "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                    )
                    .filter(digital_false_no_id__in=digitfalsenum)
                    .all()
                )

                crs_prms_value_exr = (
                    CourseParamsValue.objects.filter(
                        course_id__in=courses,
                        course_parms_programme_type__course_parms__title="External Marks",
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    )
                    .values("course__code")
                    .order_by("course__code")
                    .annotate(
                        mrk_flt=Cast("course_parmas_value", FloatField())
                    )
                    .annotate(max_mark=Sum("mrk_flt"))
                )

                crs_prms_value_esa = (
                    CourseParamsValue.objects.filter(
                        course_id__in=courses,
                        course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    )
                    .values("course__code")
                    .order_by("course__code")
                    .annotate(
                        mrk_flt=Cast("course_parmas_value", FloatField())
                    )
                    .annotate(min_mark=Sum("mrk_flt"))
                )
                attended_externals = set()
                for mark in falsenumark:
                    attended_externals.add(mark.digital_false_no.id)
                    finalmark_list = 0
                    digi_mark = mark.digital_false_no

                    cours_nme = (
                        mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                    )
                    cours_code = (
                        mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                    )
                    cours_type = (
                        mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                    )

                    extrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value_exr,
                        )
                    )
                    ext_max_mark = 0
                    if extrl_:
                        ext_max_mark = extrl_[0].get("max_mark")
                    m_extrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value_esa,
                        )
                    )
                    ext_min_mark = 0
                    if m_extrl_:
                        ext_min_mark = m_extrl_[0].get("min_mark")

                    if mark:
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        lenth = len(mark.mark) - 1
                        mymark = mark.mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(mymark).encode())
                        )
                        external_mark_dict = {
                            "external_mark": decrypted_message.decode()
                        }
                        
                        exnl_value = external_mark_dict["external_mark"]

                        finalmark_list = float(exnl_value)
                       
                    else:
                        external_mark_dict = {"external_mark": "NA"}

                    # ==================Student Moderation Mark Decryptions=========================================#
                    studmodemark = StudentModerationMark.objects.filter(
                        digital_false_no=digi_mark
                    ).first()

                    if not studmodemark:
                        studmodemark = "NA"

                    else:
                        stud_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        lenth = len(studmodemark.mark) - 1
                        mystudmark = studmodemark.mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(mystudmark).encode())
                        )
                        studmoder_mark_dict = {
                            "studexternal_mark": decrypted_message.decode()
                        }

                        stud_value = studmoder_mark_dict["studexternal_mark"]

                        finalmark_list = float(finalmark_list) + float(
                            stud_value
                        )

                    # =====================Student Grace Mark Decryptions =========================#
                    studgracemark = StudentGraceMark.objects.filter(
                        digital_false_no=digi_mark
                    ).first()

                    if not studgracemark:
                        studgracemark = "NA"

                    else:
                        stud_grc_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        lenth = len(studgracemark.mark) - 1
                        mystudgrace = studgracemark.mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(mystudgrace).encode())
                        )
                        studgrace_mark_dict = {
                            "studgrace_mark": decrypted_message.decode()
                        }

                        stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                        finalmark_list = float(finalmark_list) + float(
                            stud_grc_value
                        )

                    # ==================== plvfmarkentry ====================================#
                    plvfmarkentry = PLVFMarkEntry.objects.filter(
                        digital_false_no=digi_mark,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    ).first()
                    if not plvfmarkentry:
                        plvfmarkentry = "NA"
                    else:
                        plvf_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        lenth = len(plvfmarkentry.mark) - 1
                        plvfmark = plvfmarkentry.mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(plvfmark).encode())
                        )
                        plvf_mark_dict = {
                            "plvf_mark": decrypted_message.decode()
                        }

                        plvf_value = plvf_mark_dict["plvf_mark"]
                        finalmark_list = float(finalmark_list) + float(
                            plvf_value
                        )
                    extre_vale = list(
                        filter(
                            lambda x: x.get("course_code") == cours_code,
                            externalmark_list,
                        )
                    )

                    if extre_vale:
                        extr_value_dict = extre_vale[0]
                        extr_value_dict["final"] += finalmark_list
                    else:
                        finalmark_dict = {
                            "final": finalmark_list,
                            "course_name": cours_nme,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                        }
                        # (f"{finalmark_dict=}")
                    d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                    wth_hld = WithHeldStudentsCourse.objects.filter(
                        digital_false_no=d_f_no.digital_false_no,
                        status_id=ACTIVE_STATE,
                    )
                    # #f"{wth_hld=}")
                    if wth_hld:
                        finalmark_dict["externalstatus"] = False
                    else:
                        finalmark_dict["externalstatus"] = True
                        abst = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course=mark.digital_false_no.exam_registration_course.student_semester_course
                        ).first()
                        if abst.status_id == 25 or abst.status_id == 26:
                            finalmark_dict["externalstatus"] = "Absent"
                    externalmark_list.append(finalmark_dict)
                    # externalmark_list.append(finalmark_dict)
                # -------- Grade card fetching -----------------------------------

                # (f"{externalmark_list=}")
                not_attended_externals = (
                    DigitalFalseNumber.objects.select_related(
                        "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                    )
                    .filter(
                        id__in=digitfalsenum,
                        exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )
                    .exclude(
                        id__in=attended_externals,
                    )
                    .exclude(
                        exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                            "Project/Dissertation ",
                            "Practical",
                            "Viva voce",
                            "Field Practicum",
                        ],
                    )
                    .all()
                )
                for mark in not_attended_externals:
                    finalmark_list = 0
                    cours_nme = (
                        mark.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                    )
                    cours_code = (
                        mark.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                    )
                    cours_type = (
                        mark.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                    )

                    extrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value_exr,
                        )
                    )
                    ext_max_mark = 0
                    if extrl_:
                        ext_max_mark = extrl_[0].get("max_mark")

                    m_extrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value_esa,
                        )
                    )
                    ext_min_mark = 0
                    if m_extrl_:
                        ext_min_mark = m_extrl_[0].get("min_mark")
                    plvf_value = 0
                    finalmark_dict = {
                        "final": finalmark_list,
                        "course_name": cours_nme,
                        "course_code": cours_code,
                        "course_type": cours_type,
                        "max_mark": ext_max_mark,
                        "min_mark": ext_min_mark,
                        "externalstatus": "True",
                    }

                externalmark_list.append(finalmark_dict)
                digital_marks_list = []
                falsenumbermark = FalseNumberMark.objects.filter(
                    digital_false_no_id__in=digitfalsenum
                )
                for false_mark in falsenumbermark:
                    # digi_mark=false_mark.digital_false_no
                    digital_marks_list.append(false_mark.digital_false_no)
                if falsenumbermark:
                    gradecard = GradeCard.objects.filter(
                        digital_false_no__in=digital_marks_list
                    )
                    gradeserializer = GradeCardSerializer(gradecard, many=True)

                else:
                    gradecard = GradeCard.objects.filter(
                        digital_false_no_id__in=digitfalsenum
                    )
                    gradeserializer = GradeCardSerializer(gradecard, many=True)

                grade_list = []
                gragdata = gradeserializer.data
                for grd in gragdata:
                    grade_list.append(
                        {
                            "grade": grd["grade"],
                            "grade_status": grd["status"],
                            "grade_couser": grd["course_code"],
                            "grade_course_type": grd["course_type"],
                            "total": grd["description"],
                        }
                    )

                # ================================PLVF Grade Card Fetching===========================#
                plvf_marks_list = []
                plvfmarks = PLVFMarkEntry.objects.filter(
                    digital_false_no__in=digitfalsenum
                )
                # (f"{plvfmarks=}")
                for plvfmark in plvfmarks:
                    # digi_mark=false_mark.digital_false_no
                    plvf_marks_list.append(plvfmark.digital_false_no)
                if plvfmarks:
                    gradecard = GradeCard.objects.filter(
                        digital_false_no__in=plvf_marks_list
                    )
                    gradeserializer = GradeCardSerializer(gradecard, many=True)

                else:
                    gradecard = GradeCard.objects.filter(
                        digital_false_no__in=digitfalsenum
                    )
                    gradeserializer = GradeCardSerializer(gradecard, many=True)

                plvf_gragdata = gradeserializer.data
                for grd in plvf_gragdata:
                    grade_list.append(
                        {
                            "grade": grd["grade"],
                            "grade_status": grd["status"],
                            "grade_couser": grd["course_code"],
                            "grade_course_type": grd["course_type"],
                            "total": grd["description"],
                        }
                    )

                # StudentSemesterCourseInternalMark
                # ------------------------------------------------------------------------------
                # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

                # examprgmsem mapping to get semester

                exmprgmsemeter = ExamProgrammeSemesterMapping.objects.get(
                    exam=exam_id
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
                # condition checking current semester equal to final semester
                sem_wise_mark = []
                is_final_sem = False
                sgpa_mark = []
                course_pass = "PASSED"
                if current_semester == final_sem:
                    cgpa_status = True
                    mark_dict_list = {"status": cgpa_status}

                    sgpa = SGPA.objects.filter(
                        student_semester__student_details__student__user_id=candidate,
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    ).all()

                    # (f"{sgpa=}")
                    sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                    is_final_sem = True
                    sgpa_mark = list(sgpaserilizer.data)

                    failed_sgpa = list(
                        filter(lambda x: x.get("status") != 48, sgpa_mark)
                    )
                    if failed_sgpa != []:
                        course_pass = "FAILED"

                    sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))

                    sem_wise_courses = list(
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
                    # studsemidlist=[]
                    # for studsemid in sem_wise_courses:
                    #     if studsemid["stdsemid"] not in studsemidlist:
                    #         studsemidlist.append(studsemid["stdsemid"])

                    # sem_wise_courses2 = list(
                    #     DigitalFalseNumber.objects.filter(
                    #         exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                    #         exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    #     ).values(
                    #         programmesemcourse=F(
                    #             "exam_registration_course__student_semester_course__prgm_sem_course"
                    #         ),
                    #         semester=F(
                    #             "exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester__title"
                    #         ),
                    #     )
                    # )
                    # print("sem_wise_courses2======",sem_wise_courses2)
                    # syll = SyllabusMaster.objects.filter(programme__id=prgm_id).first()
                    # # print(syll)
                    # exampgmsem=ExamProgrammeSemesterMapping.objects.filter(scheme__id=scheme_id,programme_semester__programme__id=prgm_id).all().distinct('programme_semester__id')
                    # pgmsemlist=[]
                    # for pgmsem in exampgmsem:
                    #     pgmsemlist.append(pgmsem.programme_semester.id)
                    # sem_wise_courses2=ProgrammeCourseSemester.objects.filter(programme_semester__id__in=pgmsemlist).values('course__id','programme_semester__semester','id')
                    # programmecrssemidlist=[]
                    # for programmecrssemid in sem_wise_courses2:
                    #     if programmecrssemid["id"] not in programmecrssemidlist:
                    #         programmecrssemidlist.append(programmecrssemid["id"])

        
                    # sem_wise_courses2id=
                    # for i in  sem_wise_courses2:
                    #     print(i)

                    # stdsemid=[241,720,11792,12635]
                    # sem_wise_courses2id=[65,66,67,68,69,92,169,168,171,167,70,684,685,686,687,688,689,690,738,810,811,812,813,814,815,816,817,818,819,820,170]
                    # sem_wise_courses_list=StudentSemesterCourse.objects.filter(student_semester__id__in=studsemidlist,prgm_sem_course__id__in=programmecrssemidlist).values('prgm_sem_course__programme_semester__semester__id','prgm_sem_course__course__id')

                    sem_dic = {}
                    # print("sem_wise_courses",sem_wise_courses)
                    for sem_wise_course in sem_wise_courses:

                        semester = sem_wise_course.get("semester")
                        course = sem_wise_course.get("course")
                        semester_courses = sem_dic.get(semester, [])

                        semester_courses.append(course)
                        sem_dic[semester] = semester_courses
                    # print("sem_dic=====",sem_dic)
                    for key, val in sem_dic.items():
                        crs_temp = (
                            CourseParamsValue.objects.filter(
                                course_id__in=val,
                                course_parms_programme_type__course_parms__title__in=[
                                    "Internal Marks",
                                    "External Marks",
                                ],
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast(
                                    "course_parmas_value", FloatField()
                                )
                            )
                            .aggregate(max_mark=Sum("mrk_flt"))
                        )

                        # crs_temp["semester"] = key
                        # ((crs_temp))

                        course_temp_esa = (
                            CourseParamsValue.objects.filter(
                                course_id__in=val,
                                course_parms_programme_type__course_parms__title__in=[
                                    "Course Pass Minimum",
                                ],
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast(
                                    "course_parmas_value", FloatField()
                                )
                            )
                            .aggregate(min_mark=Sum("mrk_flt"))
                        )

                        tmp_dict = {}
                        tmp_lst = list(
                            filter(
                                lambda x: x.get("semester") == key, sgpa_mark
                            )
                        )
                        if tmp_lst:
                            tmp_dict = tmp_lst[0]
                            tmp_dict["max_mark"] = crs_temp["max_mark"]
                            tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                            mark_dict_list = {
                                "status": cgpa_status,
                                "sgpa_mark": sgpa_mark,
                            }
                            # print("mark_dict_list",mark_dict_list)  
                else:
                    # print("internalmarkkkkkkkkk_list======",internalmark_list)
                    cgpa_status = False

                    sgpa = SGPA.objects.filter(
                        student_semester__student_details__student__user_id=candidate,
                        student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                    )
                    sgpaserilizer = SGPASerializer(sgpa, many=True)
                    is_final_sem = False

                    sgpa_mark = list(sgpaserilizer.data)
                    sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))
                    mark_dict_list = {
                        "status": cgpa_status,
                        "sgpa_mark": sgpa_mark,
                    }
                external_data = []
                new_data = []
                finalmarkdata = []
                exam_datas = {
                    "exam_name": exmprgmsemeter.exam.title,
                    "exam_code": exmprgmsemeter.exam.code,
                    "exam_year": exmprgmsemeter.exam.year,
                    "exam_month": exmprgmsemeter.exam.month,
                    "semester": current_semester,
                }

                if len(externalmark_list) > 0:
                    course_codes = set()
                    for ext in externalmark_list:
                        for inte in internalmark_list:
                            if ext["course_code"] == inte["course_code"]:
                                x = float(ext["final"]) + float(inte["intern"])
                                external_data.append(
                                    {
                                        "externalstatus": ext[
                                            "externalstatus"
                                        ],
                                        "course_name": inte["course_name"],
                                        "total": x,
                                        "intern": inte["intern"],
                                        "intern_max": inte.get("max_mark"),
                                        "final": ext["final"],
                                        "external_max": ext.get("max_mark"),
                                        "external_min": ext.get("min_mark"),
                                        "coure": inte["course_code"],
                                        "course_type": inte["course_type"],
                                    }
                                )
                            else:
                                
                                # "in else")
                                if inte["course_type"] == 13:
                                    # print("--------------",inte["course_name"])
                                    # f"{inte=}")
                                    # f"{ext=}")

                                    crs = (
                                        CourseParamsValue.objects.filter(
                                            course__code=inte.get(
                                                "course_code"
                                            ),
                                            course_parms_programme_type__course_parms__title="Internal Marks",
                                            course_parms_programme_type__programme_type_id=prgm_type_id,
                                        )
                                        .values("course__code")
                                        .order_by("course__code")
                                        .annotate(
                                            mrk_flt=Cast(
                                                "course_parmas_value",
                                                FloatField(),
                                            )
                                        )
                                        .annotate(max_mark=Sum("mrk_flt"))
                                    )

                                    intern_max = "-"
                                    intern_min = "="
                                    if crs:
                                        intern_max = crs[0].get("max_mark")
                                    # f"{intern_max=}")
                                    x = float(inte["intern"])
                                    external_data.append(
                                        {
                                            "externalstatus": True,
                                            "course_name": inte["course_name"],
                                            "total": x,
                                            "intern": inte["intern"],
                                            "intern_max": intern_max,
                                            "final": "-",
                                            "external_max": "-",
                                            "external_min": "-",
                                            "coure": inte["course_code"],
                                            "course_type": inte["course_type"],
                                        }
                                    )
                    
                    graderesultstatr = []
                    # f"{external_data=}")
                    graded_courses = set(
                        map(lambda x: x.get("grade_couser"), grade_list)
                    )
                    ungraded_courses = list(
                        filter(
                            lambda x: x.get("coure") not in graded_courses,
                            external_data,
                        )
                    )

                    for i in grade_list:
                        for j in external_data:
                            if i["grade_couser"] == j["coure"]:
                                graderesultstatr.append(i["grade_status"])
                                if j["coure"] not in course_codes:
                                    lenth = len(i["total"]) - 1
                                    plvfmark = i["total"][2:lenth]
                                    decrypted_message = f_mark.decrypt(
                                        (str(plvfmark).encode())
                                    )

                                    new_data.append(
                                        {
                                            "externalstatus": j[
                                                "externalstatus"
                                            ],
                                            "final": j["final"],
                                            "external_max": j.get(
                                                "external_max"
                                            ),
                                            "external_min": j.get(
                                                "external_min"
                                            ),
                                            "course_name": j["course_name"],
                                            "course_code": j["coure"],
                                            "course_type": j["course_type"],
                                            "gradestatus": i["grade_status"],
                                            "total": decrypted_message.decode(),
                                            "grade": i["grade"],
                                            "intern": j["intern"],
                                        }
                                    )
                                course_codes.add(j["coure"])
                            if j["course_type"] == 13:
                                if j["coure"] not in course_codes:
                                    crs = (
                                        CourseParamsValue.objects.filter(
                                            course__code=inte.get(
                                                "course_code"
                                            ),
                                            course_parms_programme_type__course_parms__title="Internal Marks",
                                            course_parms_programme_type__programme_type_id=prgm_type_id,
                                        )
                                        .values("course__code")
                                        .order_by("course__code")
                                        .annotate(
                                            mrk_flt=Cast(
                                                "course_parmas_value",
                                                FloatField(),
                                            )
                                        )
                                        .annotate(max_mark=Sum("mrk_flt"))
                                    )

                                    intern_max = "-"
                                    intern_min = "="
                                    if crs:
                                        intern_max = crs[0].get("max_mark")
                                    # f"{intern_max=}")

                                    new_data.append(
                                        {
                                            "externalstatus": j[
                                                "externalstatus"
                                            ],
                                            "final": j["final"],
                                            "external_max": "-",
                                            "external_min": "-",
                                            "internal_max": intern_max,
                                            "course_name": j["course_name"],
                                            "course_code": j["coure"],
                                            "course_type": j["course_type"],
                                            "gradestatus": "PASS",
                                            "total": j["total"],
                                            "grade": "",
                                            "intern": j["intern"],
                                        }
                                    )
                                course_codes.add(j["coure"])

                        for j in ungraded_courses:
                        # graderesultstatr.append(i["grade_status"])
                        # if j["coure"] not in course_codes:
                        #     lenth = len(i["total"]) - 1
                        #     plvfmark = i["total"][2:lenth]
                        #     decrypted_message = f_mark.decrypt(
                        #         (str(plvfmark).encode())
                        #     )
                        
                            if j["final"] == 0 :
                                total_maark=0
                            else :
                                total_maark = decrypted_message.decode(),

                            new_data.append(
                                {
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": i["grade_status"],
                                    "total":total_maark,
                                    "grade": "FAIL",
                                    "intern": j["intern"],
                                }
                            )
                            course_codes.add(j["coure"])
                else:
                    is_pass = False
                    is_with_hld = not (
                        all(
                            map(
                                lambda x: (x.get("externalstatus")),
                                externalmark_list,
                            )
                        )
                    )
                    # #f"{is_with_hld=}")
                    # print("mark_dict_list2222222222222",mark_dict_list)
                    finalmarkdata.sort(key=lambda x: x.get("course_code"))
                    data = {
                        "candidate_name": fullname,
                        "candidate_code": candidate_code,
                        "user": candidate,
                        "programme_name": prgm_name,
                        "semester": current_semester,
                        "is_final_sem": is_final_sem,
                        "intern_mark": internalmark_list,
                        "internal_data": finalmarkdata,
                        "sgpa_list": mark_dict_list,
                        "internalmark_list2": internalmark_list2,
                        "exam_data": exam_datas,
                        "grade_list": grade_list,
                        "externalmark_list": externalmark_list,
                        "ca_awarded": 0,
                        "ca_max": 0,
                        "ca_min": 0,
                        "esa_awarded": 0,
                        "esa_max": 0,
                        "esa_min": 0,
                        "total_awarded": 0,
                        "total_max": 0,
                        "total_min": 0,
                        "result_status": "WITH HELD"
                        if is_with_hld
                        else "PASSED"
                        if is_pass
                        else (
                            "FAILED"
                            if (len(finalmarkdata) > 0)
                            else "EXTERNL MARK ENTRY EMPTY"
                        ),
                        "semester_marks": sem_wise_mark,
                        "grand_total": 0,
                        "generation_status": generation_status,
                        "exam_reg": exam_reg.id,
                        "verify": encrypted_message,
                        "sign": sign,
                        "gen_date": date_gen,
                        "course_pass": "FAILED"
                        # "apprvl_date": signed_date,
                    }
                    # #f"{internalmark_list=}")
                    for inte in internalmark_list:
                        # (f"{inte=}")
                        # #"III")
                        external_data.append(
                            {
                                "externalstatus": "ABSENT",
                                "course_name": inte["course_name"],
                                "total": "-",
                                "intern": inte["intern"],
                                "intern_max": inte.get("max_mark"),
                                "final": "-",
                                "external_max": "-",
                                "external_min": "-",
                                "max_mark": "-",
                                "coure": inte["course_code"],
                                "course_type": inte["course_type"],
                            }
                        )
                    graderesultstatr = []
                    # f"{external_data=}")
                    for j in external_data:
                        # "herre...")
                        new_data.append(
                            {
                                "user": int(request.user.id),
                                "externalstatus": j["externalstatus"],
                                "final": j["final"],
                                "external_max": j.get("external_max"),
                                "external_min": j.get("external_min"),
                                "course_name": j["course_name"],
                                "course_code": j["coure"],
                                "course_type": j["course_type"],
                                "gradestatus": "ABSENT",
                                "total": j["total"],
                                "grade": "ABSENT",
                                "intern": j["intern"],
                            }
                        )
                finalmarkdata = []
                coursecodeslist = set()
                # Course Pass Minimum
                crs_prms_value = (
                    CourseParamsValue.objects.filter(
                        course_id__in=courses,
                        course_parms_programme_type__course_parms__title="Course Pass Minimum",
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    )
                    .values("course__code")
                    .order_by("course__code")
                    .annotate(
                        mrk_flt=Cast("course_parmas_value", FloatField())
                    )
                    .annotate(min_mark=Sum("mrk_flt"))
                )
                # (f"{internalmark_list=}")
                # f"{new_data=}")
                for i in internalmark_list:
                    for j in new_data:
                        if i["course_code"] == j["course_code"]:
                            # ("TTTT")
                            crs_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code")
                                    == i["course_code"],
                                    crs_prms_value,
                                )
                            )
                            crs_min_mark = 0
                            if crs_extrl_:
                                crs_min_mark = crs_extrl_[0].get("min_mark")

                            if i["course_code"] not in coursecodeslist:
                                finalmarkdata.append(
                                    {
                                        "externalstatus": i["internstatus"],
                                        "final": j["final"],
                                        "external_max": j.get("external_max"),
                                        "external_min": j.get("external_min"),
                                        "course_name": i["course_name"],
                                        "course_code": i["course_code"],
                                        "course_type": i["course_type"],
                                        "gradestatus": j["gradestatus"],
                                        "total": j["total"],
                                        "grade": j["grade"],
                                        "intern": i["intern"],
                                        "intern_max": i.get("max_mark")
                                        if i.get("course_type") != 13
                                        else j.get("internal_max"),
                                        "course_min": crs_min_mark,
                                    }
                                )
                                coursecodeslist.add(i["course_code"])

            
                # f"{finalmarkdata=}")

                for i in internalmark_list:
                    for j in new_data:
                        crs_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code")
                                == j["course_code"],
                                crs_prms_value,
                            )
                        )
                        crs_min_mark = 0
                        if crs_extrl_:
                            crs_min_mark = crs_extrl_[0].get("min_mark")

                        if i["course_code"] not in coursecodeslist:
                            if i["course_type"] == 13:
                                grades = ""
                                gradestatus = "PASS"
                            else:
                                percentage = (int(i["intern"]) / 100) * 100
                                gpoints = percentage / 10

                                if gpoints >= 9.0:
                                    grades = "A+"
                                if gpoints >= 8.0 and gpoints < 9.0:
                                    grades = "A"
                                if gpoints >= 7.0 and gpoints < 8.0:
                                    grades = "B"
                                if gpoints >= 6.0 and gpoints < 7.0:
                                    grades = "C"
                                if gpoints >= 5.0 and gpoints < 6.0:
                                    grades = "D"
                                if gpoints >= 4.0 and gpoints < 5.0:
                                    grades = "E"
                                if gpoints < 4.0:
                                    grades = "F"
                                if (int(i["intern"]) / 100) * 100 >= 50:
                                    gradestatus = "PASS"
                                else:
                                    gradestatus = "FAIL"

                                finalmarkdata.append(
                                    {
                                        "externalstatus": i["internstatus"],
                                        "final": "-",
                                        "external_max": "-",
                                        "external_min": "-",
                                        "course_name": i["course_name"],
                                        "course_code": i["course_code"],
                                        "course_type": i["course_type"],
                                        "gradestatus": gradestatus,
                                        "total": i["intern"],
                                        "grade": grades,
                                        "intern": i["intern"],
                                        "intern_max": i.get("max_mark"),
                                        "course_min": crs_min_mark,
                                    }
                                )
                                coursecodeslist.add(i["course_code"])

                ca_awarded = 0.0
                ca_max = 0.0
                ca_min = 0.0

                esa_awarded = 0.0
                esa_max = 0.0
                esa_min = 0.0

                total_awarded = 0.0
                total_max = 0.0
                total_min = 0.0
                # ("is", finalmarkdata)
                # #f"{finalmarkdata=}")
                # and (len(finalmarkdata) > 0)

                total_previous = 0.0

                for mrk_ in sgpa_mark:
                    if mrk_.get("semester"):
                        if (mrk_.get("semester") != current_semester) and (
                            mrk_.get("total") != ""
                        ):
                            total_previous += float(mrk_.get("total"))
                # f"{externalmark_list=}")

                for digi in digis:
                    is_pass = False
                    digi_false = digi.id
                    cours_type = (
                        digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                    )

                    # f"{cours_type=}")
                    studgracemark = StudentGraceMark.objects.filter(
                        digital_false_no=digi_false
                    ).first()

                    if not studgracemark:
                        studgracemark = "NA"

                    else:
                        stud_grc_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        lenth = len(studgracemark.mark) - 1
                        mystudgrace = studgracemark.mark[2:lenth]

                        decrypted_message = f_mark.decrypt(
                            (str(mystudgrace).encode())
                        )
                        studgrace_mark_dict = {
                            "studgrace_mark": decrypted_message.decode()
                        }

                        stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                        plvffinalmark_list = float(plvffinalmark_list) + float(
                            stud_grc_value
                        )
                    # ------------------------------PLVF Mark Decryptions--------------------------#
                    cours_name = (
                        digi.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                    )
                    cours_code = (
                        digi.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                    )
                    cours_type = (
                        digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                    )

                    plvf_value = 0
                    # with open("pvt_key_me.pem", "r") as privatefile:
                    #     private_key = privatefile.read()

                    # f = Fernet(private_key.encode())

                    plvf_value = 0.0  # plvf_mark_dict["plvf_mark"]
                    plvffinalmark_list = 0.0

                    extrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value,
                        )
                    )
                    ext_max_mark = 0
                    if extrl_:
                        ext_max_mark = extrl_[0].get("max_mark", 0.0)

                    m_extrl_ = tuple(
                        filter(
                            lambda x: x.get("course__code") == cours_code,
                            crs_prms_value_esa,
                        )
                    )
                    ext_min_mark = 0
                    if m_extrl_:
                        ext_min_mark = m_extrl_[0].get("min_mark")

                    plvffinalmark_dict = {
                        "final": plvffinalmark_list,
                        "course_name": cours_name,
                        "course_code": cours_code,
                        "course_type": cours_type,
                        "max_mark": ext_max_mark,
                        "min_mark": ext_min_mark,
                        "grade_status": "ABSENT",
                    }
                    wth_hld = WithHeldStudentsCourse.objects.filter(
                        digital_false_no=digi.id,
                        status_id=ACTIVE_STATE,
                    )
                    # f"plvf{wth_hld=}")
                    if wth_hld:
                        plvffinalmark_dict["externalstatus"] = False
                    else:
                        plvffinalmark_dict["externalstatus"] = True
                        abst = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course=digi.exam_registration_course.student_semester_course
                        ).first()
                        if abst.status_id == 25 or abst.status_id == 26:
                            plvffinalmark_dict["externalstatus"] = "Absent"
                    externalmark_list.append(plvffinalmark_dict)
                # "Y")
                # f"{externalmark_list=}")
                for extr_mrk in externalmark_list:
                    # f"{extr_mrk=}")
                    temp_ex = list(
                        filter(
                            lambda x: x.get("course_code")
                            == extr_mrk.get("course_code"),
                            finalmarkdata,
                        )
                    )
                    if temp_ex == []:
                        finalmarkdata.append(
                            {
                                "externalstatus": "True",
                                "final": extr_mrk.get("final", "-"),
                                "external_max": extr_mrk.get("max_mark", "-"),
                                "external_min": extr_mrk.get("min_mark", "-"),
                                "course_name": extr_mrk.get(
                                    "course_name", "-"
                                ),
                                "course_code": extr_mrk.get(
                                    "course_code", "-"
                                ),
                                "course_type": extr_mrk.get("course_type"),
                                "gradestatus": "PASS"
                                if extr_mrk.get("final", -1)
                                >= extr_mrk.get("min_mark", "0")
                                else "FAIL",
                                "total": extr_mrk.get("final", "-"),
                                "grade": "",
                                "intern": "-",
                                "intern_max": "-",
                                "course_min": extr_mrk.get("min_mark", "-"),
                            }
                        )
                plvf_course_types = {8, 9, 19}
                plvf_courses_list = list(
                    filter(
                        lambda x: x.get("course_type") in plvf_course_types,
                        finalmarkdata,
                    )
                )
                plvf_pass = (
                    len(plvf_courses_list) > 0
                    and len(
                        list(
                            filter(
                                lambda x: (x.get("gradestatus") != "PASS"),
                                plvf_courses_list,
                            )
                        )
                    )
                    == 0
                )

                for mrk in finalmarkdata:
                    # (f"{is_pass=}")
                    # (f"{mrk.get('externalstatus')=}")
                    is_pass = is_pass and (mrk.get("gradestatus") == "PASS")
                    intern_ = mrk.get("intern", 0.0)
                    intern_max = mrk.get("intern_max", 0.0)
                    intern_min = mrk.get("intern_min", 0.0)
                    if intern_ != "-":
                        ca_awarded += intern_
                    if intern_max != "-":
                        # intern_max)
                        ca_max += intern_max
                    if intern_min != "-":
                        ca_min += intern_min

                    if mrk.get("final") == "-":
                        esa_awarded += 0.0
                        if mrk.get("grade") == "ABSENT":
                            mrk["final"] = "AB"
                    else:
                        esa_awarded += mrk.get("final", 0.0)
                    if (
                        mrk.get("external_max", "-") == "-"
                        or mrk.get("external_max") is None
                    ):
                        esa_max += 0.0
                    else:
                        esa_max += mrk.get("external_max", 0)

                    if mrk.get("external_min") == "-":
                        esa_min += 0.0
                    else:
                        esa_min += mrk.get("external_min")

                    if mrk.get("total") == "-":
                        total_awarded += 0.0
                    else:
                        total_awarded += float(mrk.get("total", 0.0))
                    if mrk.get("external_max") == "-":
                        if mrk.get("intern_max") == "-":
                            total_max += 0.0
                        else:
                            total_max += mrk.get("intern_max")
                    else:
                        if mrk.get("intern_max") == "-":
                            if mrk.get("external_max") is None:
                                total_max += 0
                            else:
                                total_max += mrk.get("external_max")
                        else:
                            total_max += mrk.get("external_max") + mrk.get(
                                "intern_max"
                            )
                    if mrk.get("course_min") == "-":
                        total_min += 0.0
                    else:
                        total_min += mrk.get("course_min")

                    # #f"{total_min=}")
                    # #f"{mrk.get('intern_min')=}")
                    # #f"{mrk.get('external_min')=}")
                    if mrk.get("external_min") == 0.0:
                        mrk["external_min"] = "-"

                    if mrk.get("course_min") == 0.0:
                        mrk["course_min"] = "-"

                    if mrk.get("final") == 0.0:
                        mrk["final"] = "AB"

                    if mrk.get("external_max") == 0.0:
                        mrk["external_max"] = "-"
                    if mrk.get("total") == 0.0:
                        mrk["total"] = "-"
                    if mrk.get("total_min") == 0.0:
                        mrk["total_min"] = "-"
                    if mrk.get("total_max") == 0.0:
                        mrk["total_max"] = "-"

                if (ca_min == 0.0) or (ca_min == 0):
                    ca_min = "-"
                if (esa_min == 0.0) or (esa_min == 0):
                    esa_min = "-"

                if course_pass == "PASSED":
                    grand_total = total_previous + total_awarded
                else:
                    grand_total = total_awarded

                # #f"{externalmark_list=}")

                is_with_hld = not (
                    all(
                        map(
                            lambda x: (x.get("externalstatus")),
                            externalmark_list,
                        )
                    )
                )
                # #f"{is_with_hld=}")
                # #f"{externalmark_list=}")
                finalmarkdata.sort(key=lambda x: x.get("course_code"))
                data = {
                    "candidate_name": fullname,
                    "candidate_code": candidate_code,
                    "user": candidate,
                    "programme_name": prgm_name,
                    "semester": current_semester,
                    "is_final_sem": is_final_sem,
                    "intern_mark": internalmark_list,
                    "internal_data": finalmarkdata,
                    "sgpa_list": mark_dict_list,
                    "internalmark_list2": internalmark_list2,
                    "exam_data": exam_datas,
                    "grade_list": grade_list,
                    "externalmark_list": externalmark_list,
                    "ca_awarded": ca_awarded,
                    "ca_max": ca_max,
                    "ca_min": ca_min,
                    "esa_awarded": esa_awarded,
                    "esa_max": esa_max,
                    "esa_min": esa_min,
                    "total_awarded": total_awarded,
                    "total_max": total_max,
                    "total_min": total_min,
                    "result_status": "WITH HELD"
                    if is_with_hld
                    else "PASSED"
                    if is_pass
                    # TODOdn:if class PRO MCA show Failed
                    else "FAILED"
                    if prgm_id==92 # PRO MCA only need "PASSED" or "FAILED"
                    else "PASSED IN PRACTICAL ONLY"
                    if plvf_pass
                    else (
                        "FAILED"
                        if (len(finalmarkdata) > 0)
                        else "EXTERNL MARK ENTRY EMPTY"
                    ),
                    "semester_marks": sem_wise_mark,
                    "grand_total": int(grand_total+0.5)
                    if is_final_sem
                    else grand_total,
                    "generation_status": generation_status,
                    "exam_reg": exam_reg.id,
                    "verify": encrypted_message,
                    "sign": sign,
                    "gen_date": date_gen,
                    "course_pass": course_pass,
                    "prgm_class":prgm_class
                    # "apprvl_date": signed_date,
                }

                # ("UUFGGFG")

                # (f"{finalmarkdata=}")

                # #json.dumps(data, indent=4))

                complete_data.append(data)

                # return format_response(
                #     True,
                #     FETCH_SUCCESS_MSG,
                #     data={
                #         "candidate_name": request.user.get_full_name().upper(),
                #         "candidate_code": request.user.username,
                #         "user": request.user.id,
                #         "programme_name": prgm_name,
                #         "semester": current_semester,
                #         "is_final_sem": is_final_sem,
                #         "intern_mark": internalmark_list,
                #         "internal_data": finalmarkdata,
                #         "sgpa_list": mark_dict_list,
                #         "internalmark_list2": internalmark_list2,
                #         "exam_data": exam_datas,
                #         "grade_list": grade_list,
                #         "externalmark_list": externalmark_list,
                #         "ca_awarded": ca_awarded,
                #         "ca_max": ca_max,
                #         "ca_min": ca_min,
                #         "esa_awarded": esa_awarded,
                #         "esa_max": esa_max,
                #         "esa_min": esa_min,
                #         "total_awarded": total_awarded,
                #         "total_max": total_max,
                #         "total_min": total_min,
                #         "result_status": "PASSED" if is_pass else "FAILED",
                #         "semester_marks": sem_wise_mark,
                #         "grand_total": grand_total,
                #         "verify": encrypted_message,
                #         "sign": sign,
                #         "apprvl_date": signed_date,
                #     },
                #     status_code=status.HTTP_200_OK,
                #     template_name="mark_list_pg_#.html",
                # )
            complete_data = list(unique_everseen(complete_data))

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"candidates": complete_data},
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


class ConsolidatedMarkListProgrammeGroup(APIView):
    def post(self, request):
        try:
            user = request.user
            prg_type = request.data.get("prg_type")

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_group",
                )
                .filter(programme__programme_type=prg_type)
                .all()
            )

            prg_grp = SubsectionProgramGroupSerializer(
                sub_section_objs, many=True
            ).data
            prg_grp = unique_everseen(prg_grp)

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"programme_groups": prg_grp},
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


class ConsolidatedProgrammes(ListAPIView):
    def post(self, request):
        try:
            user = request.user

            prg_type = request.data.get("prg_type")
            prg_grp = request.data.get("prg_grp")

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


class ConsolidatedColleges(ListAPIView):
    def post(self, request):
        try:
            user = request.user

            prgm_id = request.data.get("prgm")

            clg_prgms = CollegeProgramme.objects.filter(
                programme_id=prgm_id
            ).all()
            colleges = CollegeSerializer(clg_prgms, many=True).data

            colleges = list(unique_everseen(colleges))
            # #(f"{colleges=}")
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"colleges": colleges},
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


class FetchScheme(ListAPIView):
    def post(self, request):
        user = request.user

        programme_id = request.data.get("prgm")
        # (f"{programme_id=}")
        prgm_obj = (
            UniversityRegulationSchemeProgramme.objects.filter(
                programme_id=programme_id
            )
            .all()
            .exclude(status__label=DELETE)
        )

        schemes = UniversityRegulationSchemeProgrammeNewSerializer(
            prgm_obj, many=True
        ).data
        # (f"{schemes=}")
        return format_response(
            True,
            SCHEME_FETCH_MSG,
            data={"schemes": schemes},
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
        )


class FetchSemester(ListAPIView):
    def post(self, request):
        user = request.user

        programme_id = request.data.get("prgm")
        semester_obj = (
            ProgrammeSemester.objects.prefetch_related(
                Prefetch(
                    "course_list",
                    queryset=CourseMaster.objects.filter(
                        prgm_course_sem_id__status__label=ACTIVE,
                        status__label=ACTIVE,
                    ),
                ),
                Prefetch(
                    "course_list__prgm_course_sem_id",
                    queryset=ProgrammeCourseSemester.objects.filter(
                        status__label=ACTIVE,
                    ),
                ),
            )
            .filter(programme_id=programme_id)
            .all()
        )

        semesters = ProgrammeSemesterListSerializers(
            semester_obj, many=True
        ).data

        # (f"{semesters=}")

        return format_response(
            True,
            SEMESTER_FETCH_SUCCESS_MSG,
            data={"semesters": semesters},
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
        )


class FetchExams(ListAPIView):
    def post(self, request):
        user = request.user

        prgm_sem_id = request.data.get("prgm_sem")
        # f"{prgm_sem_id=}")
        # print(prgm_sem_id)
        # print(ProgrammeSemester.objects.get(id=prgm_sem_id))
        exam_obj = Examination.objects.filter(prgm_sem__id=prgm_sem_id)
        # print(exam_obj)
        exams = ExaminationSerializer(exam_obj, many=True).data
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={"examinations": exams},
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
        )


class ConsolidatedMarkList(APIView):
    def post(self, request):
        try:
            exam_reg_ids = set(request.data.getlist("exam_reg_ids[]"))
            if "" in exam_reg_ids:
                exam_reg_ids.remove("")
            exam_reg_ids = set(map(int, exam_reg_ids))
            prgm = request.data.get("prgm")
            sign = request.data.get("sign").encode()

            user = request.user
            created_on = timezone.now()
            student_mark_list = []

            # g = user.groups.first()

            # m_ = MarkListTypeMaster(
            #     name="CONSOLIDATED",
            #     code=101,
            #     description="",
            #     created_by=user,
            #     created_on=created_on,
            # )
            # m_.save()

            mark_list_type = MarkListTypeMaster.objects.filter(
                name="CONSOLIDATED"
            ).first()

            if mark_list_type is None:
                return format_response(
                    False,
                    "Mark List Type master data does not exit.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="marklist_gen.html",
                )
            pending_state = State.objects.filter(label=PENDING).first()

            stud_cert_aprvl_det = []
            # std_ = StudentCertificateApproval(
            #     programme_id=prgm,
            #     mark_list_type=mark_list_type,
            #     admission_year_id=1,
            #     description="",
            #     created_by=user,
            #     created_on=created_on,
            # )
            # std_.save()
            # s_ = StudentCertificateApprovalHeirarchy(
            #     title="CE",
            #     code=101,
            #     level=1,
            #     group=g,
            #     std_cert_appr=std_,
            #     description="",
            #     created_by=user,
            #     created_on=created_on,
            # )
            # s_.save()
            appr_auth = StudentCertificateApprovalHeirarchy.objects.filter(
                std_cert_appr__programme_id=prgm,
                std_cert_appr__mark_list_type=mark_list_type,
            ).first()
            # #f"{appr_auth.std_cert_appr.programme_id=}")

            if appr_auth is None:
                return format_response(
                    False,
                    "MarkList Approval Hirarchy not specified.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="marklist_gen.html",
                )

            exiting_mark_list = list(
                StudentMarkList.objects.filter(
                    exam_registration_id__in=exam_reg_ids
                ).values_list("exam_registration_id", flat=True)
            )
            # #f"{exam_reg_ids=}")
            exam_reg_ids = set(exam_reg_ids) - set(exiting_mark_list)
            # #f"{exiting_mark_list=}")
            # #f"{exam_reg_ids=}")

            if exam_reg_ids == set():
                return format_response(
                    False,
                    "Already Generated",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="marklist_gen.html",
                )

            for exam_reg_id in exam_reg_ids:
                if exam_reg_id != "":
                    temp = StudentMarkList(
                        exam_registration_id=exam_reg_id,
                        mark_list_type=mark_list_type,
                        description="generated",
                        serial_num="",
                        ref_num="",
                        created_by=user,
                        created_on=created_on,
                        status=pending_state,
                    )
                    student_mark_list.append(temp)
            created_ids = bulk_create_with_history(
                student_mark_list, StudentMarkList, batch_size=5000
            )
            for temp in created_ids:
                temp_cert = StudentCertificateApprovalDetails(
                    # mark_list_type=mark_list_type,
                    stud_mark_list=temp,
                    appr_auth=appr_auth,
                    appr_auth_sign=sign,
                    description="",
                    created_by=user,
                    created_on=created_on,
                    status=pending_state,
                )

                stud_cert_aprvl_det.append(temp_cert)
            # #student_mark_list)

            # #stud_cert_aprvl_det)
            created_aprvl_ids = bulk_create_with_history(
                stud_cert_aprvl_det,
                StudentCertificateApprovalDetails,
                batch_size=5000,
            )

            # #f"{created_ids=}")
            return format_response(
                True,
                MRK_GENERATE_MSG,
                data={},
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


class ConsolidatedPublish(APIView):
    def post(self, request):
        try:
            user = request.user
            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.title
            # candidate_code = request.user.username
            gen_time = datetime.timestamp
            random_data = random.randint(10000, 999999)
            exam_id = Examination.objects.filter(id=exam_data).first()
            # (f"{exam_id=}")
            active_status = State.objects.filter(label=ACTIVE).first()
            _ = StudentMarkList.objects.filter(
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                exam_registration__exam=exam_id,
                status__label=PENDING,
                mark_list_type__name="CONSOLIDATED",
            ).update(
                status=active_status, updated_by=user, comments="PUBLISHED"
            )
            # examregs = ExamRegistration.objects.filter(
            #     student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
            #     student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
            #     exam=exam_id,
            # )

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"": []},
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


class ProvisionalGenerate(APIView):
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
                template_name="provisional_cert_gen.html",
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
            # request.data)
            stud_det_ids = set(request.data.getlist("stud_det_ids[]"))

            # f"{stud_det_ids=}")
            if "" in stud_det_ids:
                stud_det_ids.remove("")
            stud_det_ids = set(map(int, stud_det_ids))
            prgm = request.data.get("prgm")
            sign = request.data.get("sign").encode()

            user = request.user
            created_on = timezone.now()
            student_certificates = []

            stud_cert_type = StudentCertificateTypeMaster.objects.filter(
                name="PROVISIONAL"
            ).first()

            if stud_cert_type is None:
                return format_response(
                    False,
                    "Student Certificate Type master data does not exit.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="provisional_cert_gen.html",
                )
            pending_state = State.objects.filter(label=PENDING).first()

            stud_cert_aprvl_det = []

            appr_auth = StudentCertificateApprovalHeirarchy.objects.filter(
                std_cert_appr__programme_id=prgm,
                std_cert_appr__std_cert_type=stud_cert_type,
            ).first()
            # #f"{appr_auth.std_cert_appr.programme_id=}")

            if appr_auth is None:
                return format_response(
                    False,
                    "Certificate Approval Hirarchy not specified.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="provisional_cert_gen.html",
                )

            exiting_stud_det_ids = list(
                StudentCertificate.objects.filter(
                    stud_detail_id__in=stud_det_ids
                ).values_list("stud_detail_id", flat=True)
            )
            # f"{exiting_stud_det_ids=}")

            stud_det_ids = set(stud_det_ids) - set(exiting_stud_det_ids)

            if stud_det_ids == set():
                return format_response(
                    False,
                    "Already Generated",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="provisional_cert_gen.html",
                )

            for stud_det_id in stud_det_ids:
                if stud_det_id != "":
                    temp = StudentCertificate(
                        stud_detail_id=stud_det_id,
                        std_cert_type=stud_cert_type,
                        description="generated",
                        serial_num="",
                        ref_num="",
                        created_by=user,
                        created_on=created_on,
                        status=pending_state,
                    )
                    student_certificates.append(temp)
            created_ids = bulk_create_with_history(
                student_certificates, StudentCertificate, batch_size=5000
            )
            for temp in created_ids:
                temp_cert = StudentCertificateApprovalDetails(
                    # mark_list_type=mark_list_type,
                    stud_cert=temp,
                    appr_auth=appr_auth,
                    appr_auth_sign=sign,
                    description="",
                    created_by=user,
                    created_on=created_on,
                    status=pending_state,
                )

                stud_cert_aprvl_det.append(temp_cert)
            # #student_mark_list)

            # #stud_cert_aprvl_det)
            created_aprvl_ids = bulk_create_with_history(
                stud_cert_aprvl_det,
                StudentCertificateApprovalDetails,
                batch_size=5000,
            )

            return format_response(
                True,
                MRK_GENERATE_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name="provisional_cert_gen.html",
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


class ProvisionalPublish(APIView):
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
                template_name="provisional_cert_publish.html",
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
            exam_data = request.data.get("exam")
            stud_det_ids = set(request.data.getlist("stud_det_id[]"))

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.name
            # candidate_code = request.user.username
            gen_time = datetime.timestamp
            random_data = random.randint(10000, 999999)
            exam_id = Examination.objects.filter(id=exam_data).first()
            # (f"{exam_id=}")
            active_status = State.objects.filter(label=ACTIVE).first()
            _ = StudentCertificate.objects.filter(
                stud_detail__id__in=stud_det_ids,
                status__label=PENDING,
            ).update(
                status=active_status, updated_by=user, comments="PUBLISHED"
            )

            # f"{s=}")

            return format_response(
                True,
                MRK_PUBLISH_MSG,
                data={"": []},
                status_code=status.HTTP_200_OK,
                template_name="provisional_cert_publish.html",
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


class ProvisionalCandidates(APIView):
    def post(self, request):
        try:
            user = request.user
            created_on = timezone.now()

            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            schm_id = request.data.get("scheme")
            programme = Programme.objects.filter(id=prgm_id).first()

            prgm_name = programme.name
            prg_class = programme.programme_class.title
            prg_grp = programme.programme_group.title

            course_name = f"{prg_class} {prgm_name}"

            if prg_grp == "PG":
                prgm_name = "Post Graduation Degree Examination"
            else:
                prgm_name = "Graduation Degree Examination"

            exam = Examination.objects.filter(id=exam_data).first()

            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).first()
            exam_name = exam.title
            if rslt_sts is None:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,
                )
            examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam=exam,
                )
                .all()
            )

            complete_data = []
            exam_code = exam.code
            student_semesters = examregs.values_list("student_semester")

            std_cert_type = StudentCertificateTypeMaster.objects.filter(
                name="PROVISIONAL"
            ).first()

            # f"{std_cert_type=}")

            # std_ = StudentCertificateApproval.objects.filter(
            #     programme_id=prgm_id,
            #     mark_list_type=mark_list_type,
            # ).first()

            with open("public_key_certificate.pem", "r") as privatefile:
                private_key_cert = privatefile.read()
            f_cert = Fernet(private_key_cert.encode())

            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()

            f_mark = Fernet(private_key.encode())
            month_year = exam.month + " " + exam.year
            for exam_reg in examregs:
                examreg = {exam_reg}
                stud_detail_id = exam_reg.student_semester.student_details.id
                # f"{stud_detail_id=}")
                # f"{std_cert_type=}")
                std_cert_obj = StudentCertificate.objects.filter(
                    stud_detail=exam_reg.student_semester.student_details.id,
                    std_cert_type=std_cert_type,
                ).first()
                # f"{std_cert_obj=}")
                date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                sign = b""
                if std_cert_obj:
                    std_cert_id = std_cert_obj.id
                    is_generated = True
                    std_cert = (
                        StudentCertificateApprovalDetails.objects.filter(
                            stud_cert=std_cert_obj
                        )
                        .exclude(stud_cert=None)
                        .first()
                    )

                    if std_cert:
                        sign = std_cert.appr_auth_sign.tobytes()
                        date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    else:
                        sign = b""
                else:
                    std_cert_id = "0"
                    is_generated = False
                verification_data = f"{std_cert_id}"

                encrypted_message = f_cert.encrypt(
                    str(verification_data).encode()
                ).decode()

                sign = sign.decode()

                generation_status = "PENDING"
                if is_generated:
                    generation_status = "GENERATED"
                    if std_cert_obj.status.label == ACTIVE:
                        generation_status = "PUBLISHED"

                stud_det = exam_reg.student_semester.student_details

                candidate_code = (
                    exam_reg.student_semester.student_details.student.user.username
                )

                candidate = (
                    exam_reg.student_semester.student_details.student.user.id
                )
                usr_profl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()
                if usr_profl:
                    fullname = usr_profl.full_name.upper()
                else:
                    fullname = (
                        exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                    )
                # f"{fullname=}")
                examregcousr = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in=examreg,
                    student_semester_course__student_semester__student_details__student__user_id=candidate,
                )

                exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                    exam=exam
                )
                sem = exmprgmsemeters.programme_semester.semester.id

                is_failed = SGPA.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    student_semester__student_details=stud_det,
                    status__label="FAIL",
                ).exists()

                sum_mrk = SGPA.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    student_semester__student_details=stud_det,
                ).values_list("description", flat=True)
                # list((map(mark_decrypt, sum_mrk))))
                gnd_total = sum(map(mark_decrypt, sum_mrk))
                # gnd_total)

                reg_obj = (
                    UniversityRegulationSchemeProgrammeParams.objects.filter(
                        regulation_scheme_pgm__programme__id=prgm_id,
                        regulation_scheme_pgm__scheme_id=schm_id,
                        parameter__title="Aggregate Marks",
                    ).first()
                )

                # f"{reg_obj=}")

                if reg_obj:
                    aggr_mark = reg_obj.parameter_value
                else:
                    aggr_mark = 0.0
                # f"{fullname=}")
                # aggr_mark)
                # gnd_total)

                grade_class = find_class(aggr_mark, gnd_total)
                # f"{grade_class=}")
                if is_failed:
                    result_status = "FAILED"
                else:
                    result_status = "PASSED"
                # f"{date_gen=}")
                data = {
                    "stud_det": stud_detail_id,
                    "candidate_code": candidate_code,
                    "candidate_name": fullname,
                    "result_status": result_status,
                    "generation_status": generation_status,
                    "date_gen": date_gen,
                    "programme_name": prgm_name,
                    "exam_code": exam_code,
                    "candidate_code": candidate_code,
                    "month_year": month_year,
                    "exam_name": exam_name,
                    "user": candidate,
                    "course_name": course_name,
                    "acc_class": grade_class,
                    "sign": sign,
                    "verify": encrypted_message,
                }
                # f"{data=}")
                complete_data.append(data)

            complete_data = list(
                filter(
                    lambda x: x.get("result_status") == "PASSED", complete_data
                )
            )

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"candidates": complete_data},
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




###############New Gen Ug Section############################
class UGMarkListGenerate(APIView):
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
                template_name="marklist_ug_generate.html",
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
            exam_data = request.data.get("exam")
            prgm_sem=request.data.get("prgm_sem")
            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_type=programme.programme_type_id
            prgm_name = programme.name
            prgm_group_id=programme.programme_group_id
            program_class_id=programme.programme_class_id
            program_class=programme.programme_class.title
            exam_id = Examination.objects.filter(id=exam_data).first()
            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).first()
            if rslt_sts is None:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,
                )
                # print(True)
            if program_class_id == 6:
                print('btechhh')
                examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam=exam_id,
                )
                .all()
                )

                complete_data = []

                student_semesters = examregs.values_list("student_semester")

                mark_list_type = MarkListTypeMaster.objects.filter(
                    name="CONSOLIDATED"
                ).first()

                with open("public_key_certificate.pem", "r") as privatefile:
                    private_key_cert = privatefile.read()
                f_cert = Fernet(private_key_cert.encode())

                with open("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f_mark = Fernet(private_key.encode())

                for exam_reg in examregs:
                    examreg = {exam_reg}
                    std_mrk_obj = StudentMarkList.objects.filter(
                        exam_registration_id=exam_reg.id,
                        mark_list_type=mark_list_type,
                    ).first()
                    if std_mrk_obj:
                        mark_list_id = std_mrk_obj.id
                        is_generated = True
                    else:
                        mark_list_id = "0"
                        is_generated = False
                    verification_data = f"{mark_list_id}"

                    encrypted_message = f_cert.encrypt(
                        str(verification_data).encode()
                    ).decode()

                    std_cert = (
                        StudentCertificateApprovalDetails.objects.filter(
                            stud_mark_list=std_mrk_obj
                        )
                        .exclude(stud_mark_list=None)
                        .first()
                    )
                    date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    # print(date_gen,'date')
                    if std_cert:
                        sign = std_cert.appr_auth_sign.tobytes()
                        date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                        # print(date_gen,'gen')
                    else:
                        sign = b""
                    sign = sign.decode()

                    generation_status = "PENDING"
                    if is_generated:
                        generation_status = "GENERATED"
                        if std_mrk_obj.status.label == ACTIVE:
                            generation_status = "PUBLISHED"

                    candidate = (
                        exam_reg.student_semester.student_details.student.user.id
                    )

                    usr_prfl = UserProfiles.objects.filter(
                        user_id=candidate
                    ).first()

                    if usr_prfl:
                        fullname = usr_prfl.full_name.upper()
                    else:
                        fullname = (
                            exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                        )
                    # #f"{fullname=}")
                    candidate_code = (
                        exam_reg.student_semester.student_details.student.user.username
                    )


                    examregcousr = ExamRegistrationCourseMapper.objects.filter(
                        exam_registration__in=examreg,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )

                    # f"{examregcousr=}")

                    digitfalsenum = set(
                        DigitalFalseNumber.objects.filter(
                            exam_registration_course__in=examregcousr
                        ).values_list("id", flat=True)
                    )

                    internalmark_list = []
                    internalmark_list2 = []
                    exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam_id
                    )
                    examsem = exmprgmsemeters.programme_semester.semester.id
                    # with connection.cursor() as cursor:
                    #     cursor.execute("SELECT calculate_grade_point_bed('%s%');")
                    #     result = cursor.fetchall()
                    #     print(result,'result')
                
                    internalmark = (
                        StudentSemesterCourseInternalMark.objects.select_related(
                            "student_semester_course",
                            "student_semester_course__prgm_sem_course",
                            "student_semester_course__prgm_sem_course__course",
                            "student_semester_course__prgm_sem_course__course__course_type",
                        )
                        .filter(
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                            student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                            student_semester_course__student_semester__in=student_semesters,
                        )
                        .all()
                        .order_by(
                            "student_semester_course__prgm_sem_course__course_order"
                        )
                    )

                    courses = set(
                        (
                            examregcousr.select_related(
                                "student_semester_course__prgm_sem_course"
                            )
                            .all()
                            .values_list(
                                "student_semester_course__prgm_sem_course__course__id",
                                flat=True,
                            )
                        )
                    )

                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Internal Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )
                    # print(courses,'cooooo')
                    type_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                    # print(type_credit,'type')
                    for intern in internalmark:
                        # print(intern.student_semester_course.prgm_sem_course.course.id,'iddd')
                        core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=intern.student_semester_course.prgm_sem_course.course.id,
                                    course__course_type=13,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )




                        cours_cred = None  
                        for core in core_credit:
                            cours_cred = core['credits']

                    
                            
                        # print(cours_cred,'corsscred')
                        cours_name = (
                            intern.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            intern.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            intern.student_semester_course.prgm_sem_course.course.course_type.id
                        )
                        # (f"{cours_code=}")
                        intrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        credit_val = list(
                                filter(
                                    lambda x: x.get("credits") == credits,
                                    internalmark_list,
                                )
                            )
                        # print(credit_val,'vaal')
                        # f"{cours_code=}")
                        # f"{intrl_=}")
                        cours_type = (
                            intern.student_semester_course.prgm_sem_course.course.course_type.id
                        )
                        max_mark = 0
                        if intrl_:
                            max_mark = intrl_[0].get("max_mark")

                        if intern:
                            # ("intern enteered")

                            lenth = len(intern.internal_mark) - 1
                            myStr = intern.internal_mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(myStr).encode())
                            )
                            internal_mark_dict = {
                                "internal_mark": decrypted_message.decode()
                            }

                            intrr_value = internal_mark_dict["internal_mark"]
                            inter = float(intrr_value)
                            # print(cours_code,'coourse')
                            intrr_vale = list(
                                filter(
                                    lambda x: x.get("course_code") == cours_code,
                                    internalmark_list,
                                )
                            )
                            if intrr_vale:
                                inter_value_dict = intrr_vale[0]
                                inter_value_dict["intern"] += inter

                            else:
                                # print(core_credit,'credit')
                                for core in core_credit :
                                    # print(core['credits'],'crr')
                                    creditt=core['credits']
                                    # print(creditt,'coreeeee')
                                    internalmark_list.append
                                    # internalmark_list['credits']=core'credits']
                            
                                internalmark_list.append(
                                    {
                                        "intern": inter,
                                        "course_name": cours_name,
                                        "course_code": cours_code,
                                        "course_type": cours_type,
                                        "internstatus": "True",
                                        "max_mark": max_mark,
                                        "credits":cours_cred
                                        
                                    }
                                )
                                print(internalmark_list,"internalmark_list")
                                # print(internalmark_list,'list')
                                internalmark_list2.append(
                                    {
                                        "intern": inter,
                                        "course_name": cours_name,
                                        "course_code": cours_code,
                                        "course_type": cours_type,
                                        "internstatus": "True",
                                        "max_mark": max_mark,
                                        # "credits":core_credit['credits']
                                    }
                                )

                        else:
                            intrr_value = {
                                "intrr_value": "NA",
                                "internstatus": "False",
                            }
                            internalmark_list.append(internal_mark_dict)

                    externalmark_list = []

                    # ==============PLVF Mark ===========================#
                    # f"{digitfalsenum=}")
                    plvfmarkentry = PLVFMarkEntry.objects.filter(
                        digital_false_no_id__in=digitfalsenum,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )
                    attended_plvf = set()
                    if not plvfmarkentry:
                        plvfmarkentry = "NA"

                        ##################################

                    else:
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="External Marks",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(max_mark=Sum("mrk_flt"))
                        )

                        crs_prms_value_esa = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(min_mark=Sum("mrk_flt"))
                        )

                        plvf_pass = True

                        for plvf in plvfmarkentry:
                            plvffinalmark_list = 0
                            digi_false = plvf.digital_false_no
                            attended_plvf.add(digi_false.id)
                            # =====================PLVF Student Grace Mark Decryptions =========================#
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_false
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0

                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict[
                                    "studgrace_mark"
                                ]
                                plvffinalmark_list = float(
                                    plvffinalmark_list
                                ) + float(stud_grc_value)
                            # ------------------------------PLVF Mark Decryptions--------------------------#
                            cours_name = (
                                plvf.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                plvf.student_semester_course.prgm_sem_course.course.code
                            )
                            cours_type = (
                                plvf.student_semester_course.prgm_sem_course.course.course_type.id
                            )

                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(plvf.mark) - 1
                            plvfmark = plvf.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(plvfmark).encode())
                            )
                            plvf_mark_dict = {
                                "plvf_mark": decrypted_message.decode()
                            }

                            plvf_value = plvf_mark_dict["plvf_mark"]
                            plvffinalmark_list = float(plvffinalmark_list) + float(
                                plvf_value
                            )

                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")

                            plvffinalmark_dict = {
                                "final": plvffinalmark_list,
                                "course_name": cours_name,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                            }
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=plvf.digital_false_no,
                                status_id=ACTIVE_STATE,
                            )
                            # f"plvf{wth_hld=}")
                            if wth_hld:
                                plvf_pass = False
                                plvffinalmark_dict["externalstatus"] = False
                            else:
                                plvffinalmark_dict["externalstatus"] = True
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    plvf_pass = False
                                    plvffinalmark_dict["externalstatus"] = "Absent"

                            externalmark_list.append(plvffinalmark_dict)

                    ############################################

                    ##################################

                    digis = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation ",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .exclude(id__in=attended_plvf)
                        .all()
                    )
                    is_pass = True

                    ###########################################
                    falsenumark = (
                        FalseNumberMark.objects.select_related(
                            "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(digital_false_no_id__in=digitfalsenum)
                        .all()
                    )

                    crs_prms_value_exr = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="External Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )

                    crs_prms_value_esa = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )
                    attended_externals = set()
                    for mark in falsenumark:
                        attended_externals.add(mark.digital_false_no.id)
                        finalmark_list = 0
                        digi_mark = mark.digital_false_no

                        cours_nme = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_exr,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")
                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        credits_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )

                        if mark:
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(mark.mark) - 1
                            mymark = mark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mymark).encode())
                            )
                            external_mark_dict = {
                                "external_mark": decrypted_message.decode()
                            }
                            
                            exnl_value = external_mark_dict["external_mark"]

                            finalmark_list = float(exnl_value)
                        
                        else:
                            external_mark_dict = {"external_mark": "NA"}

                        # ==================Student Moderation Mark Decryptions=========================================#
                        studmodemark = StudentModerationMark.objects.filter(
                            digital_false_no=digi_mark
                        ).first()

                        if not studmodemark:
                            studmodemark = "NA"

                        else:
                            stud_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studmodemark.mark) - 1
                            mystudmark = studmodemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudmark).encode())
                            )
                            studmoder_mark_dict = {
                                "studexternal_mark": decrypted_message.decode()
                            }

                            stud_value = studmoder_mark_dict["studexternal_mark"]

                            finalmark_list = float(finalmark_list) + float(
                                stud_value
                            )

                        # =====================Student Grace Mark Decryptions =========================#
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_mark
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                            finalmark_list = float(finalmark_list) + float(
                                stud_grc_value
                            )

                        # ==================== plvfmarkentry ====================================#
                        plvfmarkentry = PLVFMarkEntry.objects.filter(
                            digital_false_no=digi_mark,
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                        ).first()
                        if not plvfmarkentry:
                            plvfmarkentry = "NA"
                        else:
                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(plvfmarkentry.mark) - 1
                            plvfmark = plvfmarkentry.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(plvfmark).encode())
                            )
                            plvf_mark_dict = {
                                "plvf_mark": decrypted_message.decode()
                            }

                            plvf_value = plvf_mark_dict["plvf_mark"]
                            finalmark_list = float(finalmark_list) + float(
                                plvf_value
                            )
                        extre_vale = list(
                            filter(
                                lambda x: x.get("course_code") == cours_code,
                                externalmark_list,
                            )
                        )

                        if extre_vale:
                            extr_value_dict = extre_vale[0]
                            extr_value_dict["final"] += finalmark_list
                        else:
                            finalmark_dict = {
                                "final": finalmark_list,
                                "course_name": cours_nme,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                            }
                            # (f"{finalmark_dict=}")
                        d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=d_f_no.digital_false_no,
                            status_id=ACTIVE_STATE,
                        )
                        # #f"{wth_hld=}")
                        if wth_hld:
                            finalmark_dict["externalstatus"] = False
                        else:
                            finalmark_dict["externalstatus"] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=mark.digital_false_no.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                finalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(finalmark_dict)
                        # externalmark_list.append(finalmark_dict)
                    # -------- Grade card fetching -----------------------------------

                    # (f"{externalmark_list=}")
                    not_attended_externals = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                        )
                        .exclude(
                            id__in=attended_externals,
                        )
                        .exclude(
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation ",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .all()
                    )
                    for mark in not_attended_externals:
                        finalmark_list = 0
                        cours_nme = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_exr,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")
                        plvf_value = 0
                        finalmark_dict = {
                            "final": finalmark_list,
                            "course_name": cours_nme,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                            "externalstatus": "True",
                        }

                    externalmark_list.append(finalmark_dict)
                    digital_marks_list = []
                    falsenumbermark = FalseNumberMark.objects.filter(
                        digital_false_no_id__in=digitfalsenum
                    )
                    for false_mark in falsenumbermark:
                        # digi_mark=false_mark.digital_false_no
                        digital_marks_list.append(false_mark.digital_false_no)
                    if falsenumbermark:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digital_marks_list
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    else:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no_id__in=digitfalsenum
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    grade_list = []
                    gragdata = gradeserializer.data
                    # print(gragdata,'ga')
                    for grd in gragdata:
                        grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "total": grd["description"],
                                "grade_point":grd['grade_point'],
                                "credit_point":grd['credit_point'],
                            }
                        )
                    # print(grade_list,'glist')
                    # ================================PLVF Grade Card Fetching===========================#
                    plvf_marks_list = []
                    plvfmarks = PLVFMarkEntry.objects.filter(
                        digital_false_no__in=digitfalsenum
                    )
                    # (f"{plvfmarks=}")
                    for plvfmark in plvfmarks:
                        # digi_mark=false_mark.digital_false_no
                        plvf_marks_list.append(plvfmark.digital_false_no)
                    if plvfmarks:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=plvf_marks_list
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    else:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    plvf_gragdata = gradeserializer.data
                    # print(plvf_gragdata,'plvv')
                    for grd in plvf_gragdata:
                        grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "total": grd["description"],
                                "grade_point":grd['grade_point'],
                                "credit_point":grd['credit_point'],
                            }
                        )

                    # StudentSemesterCourseInternalMark
                    # ------------------------------------------------------------------------------
                    # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

                    # examprgmsem mapping to get semester

                    exmprgmsemeter = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam_id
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
                    # condition checking current semester equal to final semester
                    sem_wise_mark = []
                    is_final_sem = False
                    sgpa_mark = []
                    course_pass = "PASSED"
                    if current_semester == final_sem:
                        cgpa_status = True
                        mark_dict_list = {"status": cgpa_status}

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        ).all()

                        # (f"{sgpa=}")
                        sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                        is_final_sem = True
                        sgpa_mark = list(sgpaserilizer.data)

                        failed_sgpa = list(
                            filter(lambda x: x.get("status") != 48, sgpa_mark)
                        )
                        if failed_sgpa != []:
                            course_pass = "FAILED"

                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))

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

                        for sem_wise_course in sem_wise_courses:
                            semester = sem_wise_course.get("semester")
                            course = sem_wise_course.get("course")

                            semester_courses = sem_dic.get(semester, [])

                            semester_courses.append(course)
                            sem_dic[semester] = semester_courses

                        for key, val in sem_dic.items():
                            crs_temp = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Internal Marks",
                                        "External Marks",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(max_mark=Sum("mrk_flt"))
                            )

                            # crs_temp["semester"] = key
                            # ((crs_temp))

                            course_temp_esa = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Course Pass Minimum",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(min_mark=Sum("mrk_flt"))
                            )

                            course_temp_credits = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Credits",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(credits=Sum("mrk_flt"))
                            )


                            tmp_dict = {}
                            tmp_lst = list(
                                filter(
                                    lambda x: x.get("semester") == key, sgpa_mark
                                )
                            )
                            if tmp_lst:
                                tmp_dict = tmp_lst[0]
                                tmp_dict["max_mark"] = crs_temp["max_mark"]
                                tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                                tmp_dict["credits"] = course_temp_credits["credits"]
                                mark_dict_list = {
                                    "status": cgpa_status,
                                    "sgpa_mark": sgpa_mark,
                                }
                    else:
                        cgpa_status = False

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                        )
                        sgpaserilizer = SGPASerializer(sgpa, many=True)
                        is_final_sem = False
                        print("444",sgpaserilizer.data,candidate_code)
                        sgpa_mark = list(sgpaserilizer.data)
                        print(sgpa_mark,'sgpaa')
                        semester_data = []  # Dictionary to store semester data by semester_id
                        filtered_courses = []
                        # if len(sgpa_mark)>1 :
                        #     print(sgpa_mark,candidate_code,'candidatesgpa')
                        #     max_total = None
                        #     for entry in sgpa_mark:
                        #         total_value = float(entry['total'])
                        #         print("ppppppppp",total_value)
                        #         if max_total is None or total_value > max_total:
                        #             max_total = total_value
                        #             max_total_ordered_dict  = entry
                               
                                    
                                    
                        # max_total_json = json.dumps(max_total_ordered_dict, indent=4)
                        # print(max_total_json,candidate_code,'max_total_json')
                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))
                        mark_dict_list = {
                            "status": cgpa_status,
                            "sgpa_mark": sgpa_mark,
                        }
                
                    external_data = []
                    new_data = []
                    finalmarkdata = []
                    exam_datas = {
                        "exam_name": exmprgmsemeter.exam.title,
                        "exam_code": exmprgmsemeter.exam.code,
                        "exam_year": exmprgmsemeter.exam.year,
                        "exam_month": exmprgmsemeter.exam.month,
                        "semester": current_semester,
                    }

                    if len(externalmark_list) > 0:
                        course_codes = set()
                        for ext in externalmark_list:
                            for inte in internalmark_list:
                                if ext["course_code"] == inte["course_code"]:
                                    x = float(ext["final"]) + float(inte["intern"])
                                    external_data.append(
                                        {

                                            "externalstatus": ext[
                                                "externalstatus"
                                            ],
                                            "course_name": inte["course_name"],
                                            "total": x,
                                            "intern": inte["intern"],
                                            "intern_max": inte.get("max_mark"),
                                            "final": ext["final"],
                                            "external_max": ext.get("max_mark"),
                                            "external_min": ext.get("min_mark"),
                                            "coure": inte["course_code"],
                                            "credits": inte["credits"],
                                            "course_type": inte["course_type"],
                                            "credits":ext.get("credits"),
                                        }
                                    )
                                else:
                                    # "in else")
                                    print(inte["course_type"],'inte["course_type"]')
                                    if inte["course_type"] == 13:
                                        # f"{inte=}")
                                        # f"{ext=}")
                                        print('coursetype=13')
                                        print(inte.get("course_code"),'credd')
                                        print(CourseParamsValue.objects.filter(course__course_type=13,course__code=inte["course_code"],course_parms_programme_type__course_parms__title= "Credits"),"mmmm")
                                        crs_credit = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title=
                                                    "Credits",
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                credits=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            
                                            
                                        )
                                            )
                                        print(crs_credit,'crsssss')
                                        
                                        crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title=
                                                    "Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            
                                            
                                        )
                                            )
                                        # print(gpa,'gpa')
                                    
                                        # 
                                        # core_thirteen = (
                                        # CourseParamsValue.objects.filter(
                                        #     course__code=inte.get(
                                        #             "course_code"
                                        #         ),
                                        #     course_parms_programme_type__course_parms__title__in=[
                                        #         "Credits",
                                        #     ],
                                        #     course_parms_programme_type__programme_type_id=prgm_type_id,
                                        # )
                                        # .values("course__code")
                                        # .order_by("course__code")
                                        # .annotate(
                                        #     credits=Cast(
                                        #         "course_parmas_value", FloatField()
                                        # )
                                        #     )
                                        # )
                                    
                                        print(crs_credit,'13')
                                        intern_max = "-"
                                        intern_min = "="
                                        if crs:
                                            intern_max = crs[0].get("mrk_flt")
                                        if crs_credit:
                                            print("777")
                                            credits_l = crs[0].get("credits")
                                      
                                        x = float(inte["intern"])
                                        print(intern_max,'innnn')
                                        external_data.append(
                                            {
                                                "externalstatus": True,
                                                "course_name": inte["course_name"],
                                                "total": x,
                                                "intern": inte["intern"],
                                                "intern_max": intern_max,
                                                "final": "-",
                                                "external_max": "-",
                                                "external_min": "-",
                                                "credits": inte["credits"],
                                                "coure": inte["course_code"],
                                                "course_type": inte["course_type"],
                                            }
                                        )
                                        # print(external_data,'externaldata')
                                        # print(intern_max,'intern_max')
                        
                        graderesultstatr = []
                        # f"{external_data=}")
                        graded_courses = set(
                            map(lambda x: x.get("grade_couser"), grade_list)
                        )
                        ungraded_courses = list(
                            filter(
                                lambda x: x.get("coure") not in graded_courses,
                                external_data,
                            )
                        )
                        # print(ungraded_courses,'glistttt')

                        for i in grade_list:
                            # print(i,'iiiii')
                            for j in external_data:
                                # print(j,'exjjjjjjjj')
                                if i["grade_couser"] == j["coure"]:
                                    graderesultstatr.append(i["grade_status"])
                                    if j["coure"] not in course_codes:
                                        lenth = len(i["total"]) - 1
                                        plvfmark = i["total"][2:lenth]
                                        decrypted_message = f_mark.decrypt(
                                            (str(plvfmark).encode())
                                        )

                                        new_data.append(
                                            {
                                                "externalstatus": j[
                                                    "externalstatus"
                                                ],
                                                "final": j["final"],
                                                "external_max": j.get(
                                                    "external_max"
                                                ),
                                                "external_min": j.get(
                                                    "external_min"
                                                ),
                                                "course_name": j["course_name"],
                                                "course_code": j["coure"],
                                                "course_type": j["course_type"],
                                                "gradestatus": i["grade_status"],
                                                "total": decrypted_message.decode(),
                                                "grade": i["grade"],
                                                "grade_point":i['grade_point'],
                                                "credit_point":i['credit_point'],
                                                "intern": j["intern"],
                                                "credits":j["credits"]
                                            }
                                        )
                                    course_codes.add(j["coure"])
                                if j["course_type"] == 13:
                                    # creditscrs = (
                                    #         CourseParamsValue.objects.filter(
                                    #             # course__code=inte.get(
                                    #             #     "course_code"
                                    #             # ),
                                    #             course__course_type__id=13,
                                    #             course_parms_programme_type__course_parms__title__in=
                                    #                 "Credits",
                                    #             # course_parms_programme_type__programme_type_id=prgm_type_id,
                                    #         )
                                    #         .values("course__code")
                                    #         .order_by("course__code")
                                    #         .annotate(
                                    #             credits=Cast(
                                    #                 "course_parmas_value",
                                    #                 FloatField(),
                                    #             )
                                    #         )
                                    #         .annotate(credits=Sum("credits"))
                                    #     )
                                    # print('cree',creditscrs)
                                    if j["coure"] not in course_codes:
                                        crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title__in=
                                                    "Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            )
                                           
                                        )
                                        creditscrs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title__in=
                                                    "Credits",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                credits=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            )
                                            .annotate(credits=Sum("credits"))
                                        )
                                        print(creditscrs,'j["final"]')
                                        print(inte["intern"],'inte["intern"]')
                                        
                                        intern_max = "-"
                                        intern_min = "="
                                        if crs:
                                            intern_max = crs[0].get("max_mark")
                                        # f"{intern_max=}")
                                        # print(i,'iiiii')
                                        # print(j,'jjjj')
                                        new_data.append(
                                            {
                                                "externalstatus": j[
                                                    "externalstatus"
                                                ],
                                                "final": j["final"],
                                                "external_max": "-",
                                                "external_min": "-",
                                                "internal_max": j['intern_max'],
                                                "course_name": j["course_name"],
                                                "course_code": j["coure"],
                                                "course_type": j["course_type"],
                                                "gradestatus": "PASS",
                                                "total": j["total"],
                                                "grade": "",
                                                "grade_point":i['grade_point'],
                                                "intern": j["intern"],
                                                # "credits":i['credit'],
                                                "credit_point":i['credit_point']
                                            }
                                        )
                                    course_codes.add(j["coure"])
                                    # print(new_data,'newdata')

                        for j in ungraded_courses:
                            # graderesultstatr.append(i["grade_status"])
                            # if j["coure"] not in course_codes:
                            #     lenth = len(i["total"]) - 1
                            #     plvfmark = i["total"][2:lenth]
                            #     decrypted_message = f_mark.decrypt(
                            #         (str(plvfmark).encode())
                            #     )
                            # print(j,'ingraded')
                            if j["final"] == 0 :
                                total_maark=0
                            else :
                                total_maark = decrypted_message.decode(),

                            new_data.append(
                                {
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": i["grade_status"],
                                    "total":total_maark,
                                    "grade": "FAIL",
                                    "grade_point":i['grade_point'],
                                    "credits":j['credits'],
                                    "credit_point":i['credit_point'],
                                    "intern": j["intern"],
                                }
                            )
                            course_codes.add(j["coure"])
                    else:
                        is_pass = False
                        is_with_hld = not (
                            all(
                                map(
                                    lambda x: (x.get("externalstatus")),
                                    externalmark_list,
                                )
                            )
                        )
                        # #f"{is_with_hld=}")
                        finalmarkdata.sort(key=lambda x: x.get("course_code"))
                        # print(internalmark_list,'ionternam')
                        data = {
                            "candidate_name": fullname,
                            "candidate_code": candidate_code,
                            "user": candidate,
                            "programme_name": prgm_name,
                            "semester": current_semester,
                            "is_final_sem": is_final_sem,
                            "intern_mark": internalmark_list,
                            "internal_data": finalmarkdata,
                            "sgpa_list": mark_dict_list,
                            "internalmark_list2": internalmark_list2,
                            "exam_data": exam_datas,
                            "grade_list": grade_list,
                            "externalmark_list": externalmark_list,
                            "ca_awarded": 0,
                            "ca_max": 0,
                            "ca_min": 0,
                            "esa_awarded": 0,
                            "esa_max": 0,
                            "esa_min": 0,
                            "total_awarded": 0,
                            "total_max": 0,
                            "total_min": 0,
                            "result_status": "WITH HELD"
                            if is_with_hld
                            else "PASSED"
                            if is_pass
                            else (
                                "FAILED"
                                if (len(finalmarkdata) > 0)
                                else "EXTERNL MARK ENTRY EMPTY"
                            ),
                            "semester_marks": sem_wise_mark,
                            "grand_total": 0,
                            "generation_status": generation_status,
                            "exam_reg": exam_reg.id,
                            "verify": encrypted_message,
                            "sign": sign,
                            "gen_date": date_gen,
                            "course_pass": "FAILED"
                            # "apprvl_date": signed_date,
                        }
                        # #f"{internalmark_list=}")
                        for inte in internalmark_list:
                            # (f"{inte=}")
                            # #"III")
                            external_data.append(
                                {
                                    "externalstatus": "ABSENT",
                                    "course_name": inte["course_name"],
                                    "total": "-",
                                    "intern": inte["intern"],
                                    "intern_max": inte.get("max_mark"),
                                    "final": "-",
                                    "external_max": "-",
                                    "external_min": "-",
                                    "max_mark": "-",
                                    "coure": inte["course_code"],
                                    "course_type": inte["course_type"],
                                }
                            )
                        graderesultstatr = []
                        # f"{external_data=}")
                        for j in external_data:
                            # "herre...")
                            new_data.append(
                                {
                                    "user": int(request.user.id),
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": "ABSENT",
                                    "total": j["total"],
                                    "grade": "ABSENT",
                                    "intern": j["intern"],
                                }
                            )
                    finalmarkdata = []
                    coursecodeslist = set()
                    # Course Pass Minimum
                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Course Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )
                    # print(crs_prms_value,"crs_prms_value")
                    # print(courses,"courses")                    
                    crs_prms_credits = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast(
                                "course_parmas_value", FloatField()
                            )
                        )
                        .annotate(credits=Sum("mrk_flt"))
                    )
                    print(crs_prms_credits,"crs_prms_credits")
                    
                
                    # (f"{internalmark_list=}")
                    # f"{new_data=}")
                    for i in internalmark_list:
                        print(i,'internamiiii')
                        for j in new_data:
                            print(new_data,'newdaaataa')
                            if i["course_code"] == j["course_code"]:
                                # ("TTTT")
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == i["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")

                                crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                crs_credits = 0
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")

                                if i["course_code"] not in coursecodeslist:
                                    print(j.get("internal_max"),'maxmark')
                                    finalmarkdata.append(
                                        {
                                            "externalstatus": i["internstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": i["course_name"],
                                            "course_code": i["course_code"],
                                            "course_type": i["course_type"],
                                            "gradestatus": j["gradestatus"],
                                            "total": j["total"],
                                            "grade": j["grade"],
                                            "intern": i["intern"],
                                            "credit_point":j['credit_point'],
                                            "grade_point":j['grade_point'],
                                            "intern_max": i.get("max_mark")
                                            if i.get("course_type") != 13
                                            else j.get("internal_max"),
                                            "course_min": crs_min_mark,
                                            "credits": crs_credits
                                            if i.get("course_type") != 13
                                            else i.get("credits")

                                        }
                                    )
                                    print(finalmarkdata,'finalmark')
                                    coursecodeslist.add(i["course_code"])

                
                    # f"{finalmarkdata=}")
                
                    for i in internalmark_list:
                        # print(i,'internamiiii')
                        for j in new_data:
                            # print(j,'newdaaataa')
                            if i["course_code"] != j["course_code"]:
                                # ("TTTT")
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == i["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")

                                crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                crs_credits = 0
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")

                                if i["course_code"] not in coursecodeslist:
                                    print("iii",i)
                                    print("jjj",j)
                                    finalmarkdata.append(
                                        {
                                            "externalstatus": i["internstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": i["course_name"],
                                            "course_code": i["course_code"],
                                            "course_type": i["course_type"],
                                            "gradestatus": j["gradestatus"],
                                            "total": j["total"],
                                            "grade": j["grade"],
                                            "intern": i["intern"],
                                            "credit_point":j['credit_point'],
                                            "grade_point":j['grade_point'],
                                            "intern_max": i.get("max_mark")
                                            if i.get("course_type") != 13
                                            else j.get("internal_max"),
                                            "course_min": crs_min_mark,
                                            "credits": crs_credits
                                            if i.get("course_type") != 13
                                            else i.get("credits")

                                        }
                                    )
                                    
                                    coursecodeslist.add(i["course_code"])

                    # print(internalmark_list,'internalll')
                    for i in internalmark_list:
                        for j in new_data:
                            crs_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code")
                                    == j["course_code"],
                                    crs_prms_value,
                                )
                            )
                            crs_min_mark = 0
                            if crs_extrl_:
                                crs_min_mark = crs_extrl_[0].get("min_mark")

                            if i["course_code"] not in coursecodeslist:
                                if i["course_type"] == 13:
                                    print('fff')
                                    grades = ""
                                    gradestatus = "PASS"
                                    # finalmarkdata.append(
                                    #     {
                                    #         "externalstatus": i["internstatus"],
                                    #         "final": "-",
                                    #         "external_max": "-",
                                    #         "external_min": "-",
                                    #         "course_name": i["course_name"],
                                    #         "course_code": i["course_code"],
                                    #         "course_type": i["course_type"],
                                    #         "gradestatus": gradestatus,
                                    #         "total": i["intern"],
                                    #         "grade": grades,
                                    #         "intern": i["intern"],
                                    #         "intern_max": i.get("max_mark"),
                                    #         "course_min": crs_min_mark,
                                    #         "credits":i["credits"],
                                    #         "grade_point":j['grade_point'],
                                    #     }
                                    # )
                                    # coursecodeslist.add(i["course_code"])

                                else:
                                    percentage = (int(i["intern"]) / 100) * 100
                                    gpoints = percentage / 10

                                    if gpoints >= 9.0:
                                        grades = "A+"
                                    if gpoints >= 8.0 and gpoints < 9.0:
                                        grades = "A"
                                    if gpoints >= 7.0 and gpoints < 8.0:
                                        grades = "B+"
                                    if gpoints >= 6.0 and gpoints < 7.0:
                                        grades = "B"
                                    if gpoints >= 5.0 and gpoints < 6.0:
                                        grades = "C+"
                                    if gpoints >= 4.0 and gpoints < 5.0:
                                        grades = "C"
                                    if gpoints < 4.0:
                                        grades = "D"
                                    if (int(i["intern"]) / 100) * 100 >= 50:
                                        gradestatus = "PASS"
                                    else:
                                        gradestatus = "FAIL"
                                    print(i.get(max_mark),'imaxmark')
                                finalmarkdata.append(
                                    {
                                        "externalstatus": i["internstatus"],
                                        "final": "-",
                                        "external_max": "-",
                                        "external_min": "-",
                                        "course_name": i["course_name"],
                                        "course_code": i["course_code"],
                                        "course_type": i["course_type"],
                                        "gradestatus": gradestatus,
                                        "total": i["intern"],
                                        "grade": grades,
                                        "intern": i["intern"],
                                        "intern_max": i.get("max_mark"),
                                        "course_min": crs_min_mark,
                                        "credits":i["credits"],
                                        "grade_point":j['grade_point'],
                                    }
                                )
                                print(finalmarkdata,'13set')
                                coursecodeslist.add(i["course_code"])

                    ca_awarded = 0.0
                    ca_max = 0.0
                    ca_min = 0.0

                    esa_awarded = 0.0
                    esa_max = 0.0
                    esa_min = 0.0

                    total_awarded = 0.0
                    total_max = 0.0
                    total_min = 0.0
                    # ("is", finalmarkdata)
                    # #f"{finalmarkdata=}")
                    # and (len(finalmarkdata) > 0)

                    total_previous = 0.0

                    for mrk_ in sgpa_mark:
                        if mrk_.get("semester"):
                            if (mrk_.get("semester") != current_semester) and (
                                mrk_.get("total") != ""
                            ):
                                total_previous += float(mrk_.get("total"))
                    # f"{externalmark_list=}")

                    for digi in digis:
                        is_pass = False
                        digi_false = digi.id
                        cours_type = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        # f"{cours_type=}")
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_false
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                            plvffinalmark_list = float(plvffinalmark_list) + float(
                                stud_grc_value
                            )
                        # ------------------------------PLVF Mark Decryptions--------------------------#
                        cours_name = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        plvf_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        plvf_value = 0.0  # plvf_mark_dict["plvf_mark"]
                        plvffinalmark_list = 0.0

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark", 0.0)

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        plvffinalmark_dict = {
                            "final": plvffinalmark_list,
                            "course_name": cours_name,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                            "grade_status": "ABSENT",
                        }
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=digi.id,
                            status_id=ACTIVE_STATE,
                        )
                        # f"plvf{wth_hld=}")
                        if wth_hld:
                            plvffinalmark_dict["externalstatus"] = False
                        else:
                            plvffinalmark_dict["externalstatus"] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=digi.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                plvffinalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(plvffinalmark_dict)
                    # "Y")
                    # f"{externalmark_list=}")
                    for extr_mrk in externalmark_list:
                        # f"{extr_mrk=}")
                        temp_ex = list(
                            filter(
                                lambda x: x.get("course_code")
                                == extr_mrk.get("course_code"),
                                finalmarkdata,
                            )
                        )
                        if temp_ex == []:
                         
                            finalmarkdata.append(
                                {
                                    "externalstatus": "True",
                                    "final": extr_mrk.get("final", "-"),
                                    "external_max": extr_mrk.get("max_mark", "-"),
                                    "external_min": extr_mrk.get("min_mark", "-"),
                                    "course_name": extr_mrk.get(
                                        "course_name", "-"
                                    ),
                                    "course_code": extr_mrk.get(
                                        "course_code", "-"
                                    ),
                                    "course_type": extr_mrk.get("course_type"),
                                    "gradestatus": "PASS"
                                    if extr_mrk.get("final", -1)
                                    >= extr_mrk.get("min_mark", "0")
                                    else "FAIL",
                                    "total": extr_mrk.get("final", "-"),
                                    "grade": "",
                                    "intern": "-",
                                    "intern_max": "-",
                                    "course_min": extr_mrk.get("min_mark", "-"),
                                    "credits": extr_mrk.get("credits", "-")
                                }
                            )
                            # print(finalmarkdata,'temp_ex')
                    plvf_course_types = {8, 9, 19}
                    plvf_courses_list = list(
                        filter(
                            lambda x: x.get("course_type") in plvf_course_types,
                            finalmarkdata,
                        )
                    )
                    plvf_pass = (
                        len(plvf_courses_list) > 0
                        and len(
                            list(
                                filter(
                                    lambda x: (x.get("gradestatus") != "PASS"),
                                    plvf_courses_list,
                                )
                            )
                        )
                        == 0
                    )
                    # print(finalmarkdata,'lastmarkdatas')
                    for mrk in finalmarkdata:
                        # (f"{is_pass=}")
                        # (f"{mrk.get('externalstatus')=}")
                        is_pass = is_pass and (mrk.get("gradestatus") == "PASS")
                        intern_ = mrk.get("intern", 0.0)
                        intern_max = mrk.get("intern_max", 0.0)
                        intern_min = mrk.get("intern_min", 0.0)
                        if intern_ != "-":
                            ca_awarded += intern_
                        if intern_max != "-":
                            # intern_max)
                            ca_max += intern_max
                        if intern_min != "-":
                            ca_min += intern_min

                        if mrk.get("final") == "-":
                            esa_awarded += 0.0
                            if mrk.get("grade") == "ABSENT":
                                mrk["final"] = "AB"
                        else:
                            esa_awarded += mrk.get("final", 0.0)
                        if (
                            mrk.get("external_max", "-") == "-"
                            or mrk.get("external_max") is None
                        ):
                            esa_max += 0.0
                        else:
                            esa_max += mrk.get("external_max", 0)

                        if mrk.get("external_min") == "-":
                            esa_min += 0.0
                        else:
                            esa_min += mrk.get("external_min")

                        if mrk.get("total") == "-":
                            total_awarded += 0.0
                        else:
                            total_awarded += float(mrk.get("total", 0.0))
                        if mrk.get("external_max") == "-":
                            if mrk.get("intern_max") == "-":
                                total_max += 0.0
                            else:
                                total_max += mrk.get("intern_max")
                        else:
                            if mrk.get("intern_max") == "-":
                                if mrk.get("external_max") is None:
                                    total_max += 0
                                else:
                                    total_max += mrk.get("external_max")
                            else:
                                total_max += mrk.get("external_max") + mrk.get(
                                    "intern_max"
                                )
                        if mrk.get("course_min") == "-":
                            total_min += 0.0
                        else:
                            total_min += mrk.get("course_min")

                        # #f"{total_min=}")
                        # #f"{mrk.get('intern_min')=}")
                        # #f"{mrk.get('external_min')=}")
                        if mrk.get("external_min") == 0.0:
                            mrk["external_min"] = "-"

                        if mrk.get("course_min") == 0.0:
                            mrk["course_min"] = "-"

                        if mrk.get("final") == 0.0:
                            mrk["final"] = "AB"

                        if mrk.get("external_max") == 0.0:
                            mrk["external_max"] = "-"
                        if mrk.get("total") == 0.0:
                            mrk["total"] = "-"
                        if mrk.get("total_min") == 0.0:
                            mrk["total_min"] = "-"
                        if mrk.get("total_max") == 0.0:
                            mrk["total_max"] = "-"

                    if (ca_min == 0.0) or (ca_min == 0):
                        ca_min = "-"
                    if (esa_min == 0.0) or (esa_min == 0):
                        esa_min = "-"

                    if course_pass == "PASSED":
                        grand_total = total_previous + total_awarded
                    else:
                        grand_total = total_awarded

                    # #f"{externalmark_list=}")

                    is_with_hld = not (
                        all(
                            map(
                                lambda x: (x.get("externalstatus")),
                                externalmark_list,
                            )
                        )
                    )
                
                    
                    finalmarkdata.sort(key=lambda x: x.get("course_code"))
                    filtered_courses = filter(lambda course: course['course_type'] == 13, finalmarkdata)
                    print("222222",filtered_courses)
                    # Convert the filtered_courses to a list if needed
                    filtered_courses = list(filtered_courses)
                    print(filtered_courses,'FILTERED')
                    for course in filtered_courses:

                           
                            prg_type=prgm_type
                            prg_grp=prgm_group_id
                            prg_class=program_class_id
                            ca=course["intern"]
                            totalec=course["intern_max"]
                           
                            gpoint=find_gpa_bed(prg_type, prg_grp, prg_class, ca, totalec)
                            course["grade_point"]=gpoint
                            course['credits']=3
                            if course['credits'] :
                                course["credit_point"] = round(gpoint * course['credits'], 2)
                            ug_grade=find_grade_ug(prg_type,prg_grp,prg_class,gpoint)
                            course["grade"]=ug_grade
                    if program_class_id == 15 :
                        attendance_clg_wrk_days=AttendanceCollegeWorkingDays.objects.filter(attendance=AttendanceUpload.objects.filter(colg_batch_prgm__college_programm__college_department__college__id=clg_id,prgm_semester__id=prgm_sem).first()).first()
                        total_no_of_working_days=attendance_clg_wrk_days.total_no_of_working_days
                        student_attandances=AttendanceStudents.objects.filter(attendance_colg_working_day=attendance_clg_wrk_days.id,student__user__id=candidate)
                        

                        for student_attandance in student_attandances :
                            no_of_days_prsnt=student_attandance.no_of_days_present
                            percentage_std = student_attandance.percentage
                            attnd_grade=find_attendance_grade(percentage_std)
                
                
                            
                    data = {
                        "candidate_name": fullname,
                        "candidate_code": candidate_code,
                        "user": candidate,
                        "prgm_group_id":prgm_group_id,
                        "prgm_type_id":prgm_type,
                        "program_class_id":program_class_id,
                        "program_class":program_class,
                        "programme_name": prgm_name,
                        "semester": current_semester,
                        "is_final_sem": is_final_sem,
                        "intern_mark": internalmark_list,
                        "internal_data": finalmarkdata,
                        "sgpa_list": mark_dict_list,
                        "internalmark_list2": internalmark_list2,
                        "exam_data": exam_datas,
                        "grade_list": grade_list,
                        "externalmark_list": externalmark_list,
                        "ca_awarded": ca_awarded,
                        "ca_max": ca_max,
                        "ca_min": ca_min,
                        "esa_awarded": esa_awarded,
                        "esa_max": esa_max,
                        "esa_min": esa_min,
                        "total_awarded": total_awarded,
                        "total_max": total_max,
                        "total_min": total_min,
                        "result_status": "WITH HELD"
                        if is_with_hld
                        else "PASSED"
                        if is_pass
                        else "PASSED IN PRACTICAL ONLY"
                        if plvf_pass
                        else (
                            "FAILED"
                            if (len(finalmarkdata) > 0)
                            else "EXTERNL MARK ENTRY EMPTY"
                        ),
                        "semester_marks": sem_wise_mark,
                        "grand_total": int(grand_total+0.5)
                        if is_final_sem
                        else grand_total,
                        "generation_status": generation_status,
                        "exam_reg": exam_reg.id,
                        "verify": encrypted_message,
                        "sign": sign,
                        "gen_date": date_gen,
                        "course_pass": course_pass,
                        
                        # "apprvl_date": signed_date,
                    }
                    # print(finalmarkdata,'finalmarkdata')
                
        

                    complete_data.append(data)

                complete_data = list(unique_everseen(complete_data))
       
                return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data={"candidates": complete_data},
                    status_code=status.HTTP_200_OK,
                    template_name="marklist_ug_generate.html",
                )

                
            else:
                examregs = (
                    ExamRegistration.objects.select_related("student_semester")
                    .filter(
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                        exam=exam_id,
                    )
                    .all()
                )

                complete_data = []

                student_semesters = examregs.values_list("student_semester")

                mark_list_type = MarkListTypeMaster.objects.filter(
                    name="CONSOLIDATED"
                ).first()

                with open("public_key_certificate.pem", "r") as privatefile:
                    private_key_cert = privatefile.read()
                f_cert = Fernet(private_key_cert.encode())

                with open("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f_mark = Fernet(private_key.encode())

                for exam_reg in examregs:
                    examreg = {exam_reg}
                    std_mrk_obj = StudentMarkList.objects.filter(
                        exam_registration_id=exam_reg.id,
                        mark_list_type=mark_list_type,
                    ).first()
                    if std_mrk_obj:
                        mark_list_id = std_mrk_obj.id
                        is_generated = True
                    else:
                        mark_list_id = "0"
                        is_generated = False
                    verification_data = f"{mark_list_id}"

                    encrypted_message = f_cert.encrypt(
                        str(verification_data).encode()
                    ).decode()

                    std_cert = (
                        StudentCertificateApprovalDetails.objects.filter(
                            stud_mark_list=std_mrk_obj
                        )
                        .exclude(stud_mark_list=None)
                        .first()
                    )
                    date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    # print(date_gen,'date')
                    if std_cert:
                        sign = std_cert.appr_auth_sign.tobytes()
                        date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                        # print(date_gen,'gen')
                    else:
                        sign = b""
                    sign = sign.decode()

                    generation_status = "PENDING"
                    if is_generated:
                        generation_status = "GENERATED"
                        if std_mrk_obj.status.label == ACTIVE:
                            generation_status = "PUBLISHED"

                    candidate = (
                        exam_reg.student_semester.student_details.student.user.id
                    )

                    usr_prfl = UserProfiles.objects.filter(
                        user_id=candidate
                    ).first()

                    if usr_prfl:
                        fullname = usr_prfl.full_name.upper()
                    else:
                        fullname = (
                            exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                        )
                    # #f"{fullname=}")
                    candidate_code = (
                        exam_reg.student_semester.student_details.student.user.username
                    )


                    examregcousr = ExamRegistrationCourseMapper.objects.filter(
                        exam_registration__in=examreg,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )

                    # f"{examregcousr=}")

                    digitfalsenum = set(
                        DigitalFalseNumber.objects.filter(
                            exam_registration_course__in=examregcousr
                        ).values_list("id", flat=True)
                    )

                    internalmark_list = []
                    internalmark_list2 = []
                    exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam_id
                    )
                    examsem = exmprgmsemeters.programme_semester.semester.id
                    # with connection.cursor() as cursor:
                    #     cursor.execute("SELECT calculate_grade_point_bed('%s%');")
                    #     result = cursor.fetchall()
                    #     print(result,'result')
                
                    internalmark = (
                        StudentSemesterCourseInternalMark.objects.select_related(
                            "student_semester_course",
                            "student_semester_course__prgm_sem_course",
                            "student_semester_course__prgm_sem_course__course",
                            "student_semester_course__prgm_sem_course__course__course_type",
                        )
                        .filter(
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                            student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                            student_semester_course__student_semester__in=student_semesters,
                        )
                        .all()
                        .order_by(
                            "student_semester_course__prgm_sem_course__course_order"
                        )
                    )

                    courses = set(
                        (
                            examregcousr.select_related(
                                "student_semester_course__prgm_sem_course"
                            )
                            .all()
                            .values_list(
                                "student_semester_course__prgm_sem_course__course__id",
                                flat=True,
                            )
                        )
                    )

                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Internal Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )
                    # print(courses,'cooooo')
                    type_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                    # print(type_credit,'type')
                    for intern in internalmark:
                        # print(intern.student_semester_course.prgm_sem_course.course.id,'iddd')
                        core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=intern.student_semester_course.prgm_sem_course.course.id,
                                    course__course_type=13,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )




                        cours_cred = None  
                        for core in core_credit:
                            cours_cred = core['credits']

                    
                            
                        # print(cours_cred,'corsscred')
                        cours_name = (
                            intern.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            intern.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            intern.student_semester_course.prgm_sem_course.course.course_type.id
                        )
                        # (f"{cours_code=}")
                        intrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        credit_val = list(
                                filter(
                                    lambda x: x.get("credits") == credits,
                                    internalmark_list,
                                )
                            )
                        # print(credit_val,'vaal')
                        # f"{cours_code=}")
                        # f"{intrl_=}")
                        cours_type = (
                            intern.student_semester_course.prgm_sem_course.course.course_type.id
                        )
                        max_mark = 0
                        if intrl_:
                            max_mark = intrl_[0].get("max_mark")

                        if intern:
                            # ("intern enteered")

                            lenth = len(intern.internal_mark) - 1
                            myStr = intern.internal_mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(myStr).encode())
                            )
                            internal_mark_dict = {
                                "internal_mark": decrypted_message.decode()
                            }

                            intrr_value = internal_mark_dict["internal_mark"]
                            inter = float(intrr_value)
                            # print(cours_code,'coourse')
                            intrr_vale = list(
                                filter(
                                    lambda x: x.get("course_code") == cours_code,
                                    internalmark_list,
                                )
                            )
                            if intrr_vale:
                                inter_value_dict = intrr_vale[0]
                                inter_value_dict["intern"] += inter

                            else:
                                # print(core_credit,'credit')
                                for core in core_credit :
                                    # print(core['credits'],'crr')
                                    creditt=core['credits']
                                    # print(creditt,'coreeeee')
                                    internalmark_list.append
                                    # internalmark_list['credits']=core'credits']
                            
                                internalmark_list.append(
                                    {
                                        "intern": inter,
                                        "course_name": cours_name,
                                        "course_code": cours_code,
                                        "course_type": cours_type,
                                        "internstatus": "True",
                                        "max_mark": max_mark,
                                        "credits":cours_cred
                                        
                                    }
                                )
                                # print(internalmark_list,'list')
                                internalmark_list2.append(
                                    {
                                        "intern": inter,
                                        "course_name": cours_name,
                                        "course_code": cours_code,
                                        "course_type": cours_type,
                                        "internstatus": "True",
                                        "max_mark": max_mark,
                                        # "credits":core_credit['credits']
                                    }
                                )

                        else:
                            intrr_value = {
                                "intrr_value": "NA",
                                "internstatus": "False",
                            }
                            internalmark_list.append(internal_mark_dict)

                    externalmark_list = []

                    # ==============PLVF Mark ===========================#
                    # f"{digitfalsenum=}")
                    plvfmarkentry = PLVFMarkEntry.objects.filter(
                        digital_false_no_id__in=digitfalsenum,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )
                    attended_plvf = set()
                    if not plvfmarkentry:
                        plvfmarkentry = "NA"

                        ##################################

                    else:
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="External Marks",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(max_mark=Sum("mrk_flt"))
                        )

                        crs_prms_value_esa = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(min_mark=Sum("mrk_flt"))
                        )

                        plvf_pass = True

                        for plvf in plvfmarkentry:
                            plvffinalmark_list = 0
                            digi_false = plvf.digital_false_no
                            attended_plvf.add(digi_false.id)
                            # =====================PLVF Student Grace Mark Decryptions =========================#
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_false
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0

                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict[
                                    "studgrace_mark"
                                ]
                                plvffinalmark_list = float(
                                    plvffinalmark_list
                                ) + float(stud_grc_value)
                            # ------------------------------PLVF Mark Decryptions--------------------------#
                            cours_name = (
                                plvf.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                plvf.student_semester_course.prgm_sem_course.course.code
                            )
                            cours_type = (
                                plvf.student_semester_course.prgm_sem_course.course.course_type.id
                            )

                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(plvf.mark) - 1
                            plvfmark = plvf.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(plvfmark).encode())
                            )
                            plvf_mark_dict = {
                                "plvf_mark": decrypted_message.decode()
                            }

                            plvf_value = plvf_mark_dict["plvf_mark"]
                            plvffinalmark_list = float(plvffinalmark_list) + float(
                                plvf_value
                            )

                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")

                            plvffinalmark_dict = {
                                "final": plvffinalmark_list,
                                "course_name": cours_name,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                            }
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=plvf.digital_false_no,
                                status_id=ACTIVE_STATE,
                            )
                            # f"plvf{wth_hld=}")
                            if wth_hld:
                                plvf_pass = False
                                plvffinalmark_dict["externalstatus"] = False
                            else:
                                plvffinalmark_dict["externalstatus"] = True
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    plvf_pass = False
                                    plvffinalmark_dict["externalstatus"] = "Absent"

                            externalmark_list.append(plvffinalmark_dict)

                    ############################################

                    ##################################

                    digis = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation ",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .exclude(id__in=attended_plvf)
                        .all()
                    )
                    is_pass = True

                    ###########################################
                    falsenumark = (
                        FalseNumberMark.objects.select_related(
                            "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(digital_false_no_id__in=digitfalsenum)
                        .all()
                    )

                    crs_prms_value_exr = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="External Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )

                    crs_prms_value_esa = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )
                    attended_externals = set()
                    for mark in falsenumark:
                        attended_externals.add(mark.digital_false_no.id)
                        finalmark_list = 0
                        digi_mark = mark.digital_false_no

                        cours_nme = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_exr,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")
                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        credits_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )

                        if mark:
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(mark.mark) - 1
                            mymark = mark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mymark).encode())
                            )
                            external_mark_dict = {
                                "external_mark": decrypted_message.decode()
                            }
                            
                            exnl_value = external_mark_dict["external_mark"]

                            finalmark_list = float(exnl_value)
                        
                        else:
                            external_mark_dict = {"external_mark": "NA"}

                        # ==================Student Moderation Mark Decryptions=========================================#
                        studmodemark = StudentModerationMark.objects.filter(
                            digital_false_no=digi_mark
                        ).first()

                        if not studmodemark:
                            studmodemark = "NA"

                        else:
                            stud_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studmodemark.mark) - 1
                            mystudmark = studmodemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudmark).encode())
                            )
                            studmoder_mark_dict = {
                                "studexternal_mark": decrypted_message.decode()
                            }

                            stud_value = studmoder_mark_dict["studexternal_mark"]

                            finalmark_list = float(finalmark_list) + float(
                                stud_value
                            )

                        # =====================Student Grace Mark Decryptions =========================#
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_mark
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                            finalmark_list = float(finalmark_list) + float(
                                stud_grc_value
                            )

                        # ==================== plvfmarkentry ====================================#
                        plvfmarkentry = PLVFMarkEntry.objects.filter(
                            digital_false_no=digi_mark,
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                        ).first()
                        if not plvfmarkentry:
                            plvfmarkentry = "NA"
                        else:
                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(plvfmarkentry.mark) - 1
                            plvfmark = plvfmarkentry.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(plvfmark).encode())
                            )
                            plvf_mark_dict = {
                                "plvf_mark": decrypted_message.decode()
                            }

                            plvf_value = plvf_mark_dict["plvf_mark"]
                            finalmark_list = float(finalmark_list) + float(
                                plvf_value
                            )
                        extre_vale = list(
                            filter(
                                lambda x: x.get("course_code") == cours_code,
                                externalmark_list,
                            )
                        )

                        if extre_vale:
                            extr_value_dict = extre_vale[0]
                            extr_value_dict["final"] += finalmark_list
                        else:
                            finalmark_dict = {
                                "final": finalmark_list,
                                "course_name": cours_nme,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                            }
                            # (f"{finalmark_dict=}")
                        d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=d_f_no.digital_false_no,
                            status_id=ACTIVE_STATE,
                        )
                        # #f"{wth_hld=}")
                        if wth_hld:
                            finalmark_dict["externalstatus"] = False
                        else:
                            finalmark_dict["externalstatus"] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=mark.digital_false_no.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                finalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(finalmark_dict)
                        # externalmark_list.append(finalmark_dict)
                    # -------- Grade card fetching -----------------------------------

                    # (f"{externalmark_list=}")
                    not_attended_externals = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                        )
                        .exclude(
                            id__in=attended_externals,
                        )
                        .exclude(
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation ",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .all()
                    )
                    for mark in not_attended_externals:
                        finalmark_list = 0
                        cours_nme = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_exr,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")
                        plvf_value = 0
                        finalmark_dict = {
                            "final": finalmark_list,
                            "course_name": cours_nme,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                            "externalstatus": "True",
                        }

                    externalmark_list.append(finalmark_dict)
                    digital_marks_list = []
                    falsenumbermark = FalseNumberMark.objects.filter(
                        digital_false_no_id__in=digitfalsenum
                    )
                    for false_mark in falsenumbermark:
                        # digi_mark=false_mark.digital_false_no
                        digital_marks_list.append(false_mark.digital_false_no)
                    if falsenumbermark:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digital_marks_list
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    else:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no_id__in=digitfalsenum
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    grade_list = []
                    gragdata = gradeserializer.data
                    # print(gragdata,'ga')
                    for grd in gragdata:
                        grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "total": grd["description"],
                                "grade_point":grd['grade_point'],
                                "credit_point":grd['credit_point'],
                            }
                        )
                    # print(grade_list,'glist')
                    # ================================PLVF Grade Card Fetching===========================#
                    plvf_marks_list = []
                    plvfmarks = PLVFMarkEntry.objects.filter(
                        digital_false_no__in=digitfalsenum
                    )
                    # (f"{plvfmarks=}")
                    for plvfmark in plvfmarks:
                        # digi_mark=false_mark.digital_false_no
                        plvf_marks_list.append(plvfmark.digital_false_no)
                    if plvfmarks:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=plvf_marks_list
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    else:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    plvf_gragdata = gradeserializer.data
                    # print(plvf_gragdata,'plvv')
                    for grd in plvf_gragdata:
                        grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "total": grd["description"],
                                "grade_point":grd['grade_point'],
                                "credit_point":grd['credit_point'],
                            }
                        )

                    # StudentSemesterCourseInternalMark
                    # ------------------------------------------------------------------------------
                    # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

                    # examprgmsem mapping to get semester

                    exmprgmsemeter = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam_id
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
                    # condition checking current semester equal to final semester
                    sem_wise_mark = []
                    is_final_sem = False
                    sgpa_mark = []
                    course_pass = "PASSED"
                    if current_semester == final_sem:
                        cgpa_status = True
                        mark_dict_list = {"status": cgpa_status}

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        ).all()

                        # (f"{sgpa=}")
                        sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                        is_final_sem = True
                        sgpa_mark = list(sgpaserilizer.data)

                        failed_sgpa = list(
                            filter(lambda x: x.get("status") != 48, sgpa_mark)
                        )
                        if failed_sgpa != []:
                            course_pass = "FAILED"

                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))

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

                        for sem_wise_course in sem_wise_courses:
                            semester = sem_wise_course.get("semester")
                            course = sem_wise_course.get("course")

                            semester_courses = sem_dic.get(semester, [])

                            semester_courses.append(course)
                            sem_dic[semester] = semester_courses

                        for key, val in sem_dic.items():
                            crs_temp = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Internal Marks",
                                        "External Marks",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(max_mark=Sum("mrk_flt"))
                            )

                            # crs_temp["semester"] = key
                            # ((crs_temp))

                            course_temp_esa = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Course Pass Minimum",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(min_mark=Sum("mrk_flt"))
                            )

                            course_temp_credits = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Credits",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(credits=Sum("mrk_flt"))
                            )


                            tmp_dict = {}
                            tmp_lst = list(
                                filter(
                                    lambda x: x.get("semester") == key, sgpa_mark
                                )
                            )
                            if tmp_lst:
                                tmp_dict = tmp_lst[0]
                                tmp_dict["max_mark"] = crs_temp["max_mark"]
                                tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                                tmp_dict["credits"] = course_temp_credits["credits"]
                                mark_dict_list = {
                                    "status": cgpa_status,
                                    "sgpa_mark": sgpa_mark,
                                }
                    else:
                        cgpa_status = False

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                        )
                        sgpaserilizer = SGPASerializer(sgpa, many=True)
                        is_final_sem = False

                        sgpa_mark = list(sgpaserilizer.data)
                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))
                        mark_dict_list = {
                            "status": cgpa_status,
                            "sgpa_mark": sgpa_mark,
                        }

                    external_data = []
                    new_data = []
                    finalmarkdata = []
                    exam_datas = {
                        "exam_name": exmprgmsemeter.exam.title,
                        "exam_code": exmprgmsemeter.exam.code,
                        "exam_year": exmprgmsemeter.exam.year,
                        "exam_month": exmprgmsemeter.exam.month,
                        "semester": current_semester,
                    }

                    if len(externalmark_list) > 0:
                        course_codes = set()
                        for ext in externalmark_list:
                            for inte in internalmark_list:
                                if ext["course_code"] == inte["course_code"]:
                                    x = float(ext["final"]) + float(inte["intern"])
                                    external_data.append(
                                        {

                                            "externalstatus": ext[
                                                "externalstatus"
                                            ],
                                            "course_name": inte["course_name"],
                                            "total": x,
                                            "intern": inte["intern"],
                                            "intern_max": inte.get("max_mark"),
                                            "final": ext["final"],
                                            "external_max": ext.get("max_mark"),
                                            "external_min": ext.get("min_mark"),
                                            "coure": inte["course_code"],
                                            "credits": inte["credits"],
                                            "course_type": inte["course_type"],
                                            "credits":ext.get("credits"),
                                        }
                                    )
                                else:
                                    # "in else")
                                    print(inte["course_type"],'inte["course_type"]')
                                    if inte["course_type"] == 13:
                                        # f"{inte=}")
                                        # f"{ext=}")
                                        print('coursetype=13')

                                        crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title=
                                                    "Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            
                                            
                                        )
                                            )
                                        # print(gpa,'gpa')
                                    
                                        # 
                                        # core_thirteen = (
                                        # CourseParamsValue.objects.filter(
                                        #     course_id__in=val,
                                        #     course_parms_programme_type__course_parms__title__in=[
                                        #         "Credits",
                                        #     ],
                                        #     course_parms_programme_type__programme_type_id=prgm_type_id,
                                        # )
                                        # .values("course__code")
                                        # .order_by("course__code")
                                        # .annotate(
                                        #     credits=Cast(
                                        #         "course_parmas_value", FloatField()
                                        # )
                                        #     )
                                    
                                        print(crs[0].get("mrk_flt"),'13')
                                        intern_max = "-"
                                        intern_min = "="
                                        if crs:
                                            intern_max = crs[0].get("mrk_flt")
                                        # f"{intern_max=}")
                                        x = float(inte["intern"])
                                        print(intern_max,'innnn')
                                        external_data.append(
                                            {
                                                "externalstatus": True,
                                                "course_name": inte["course_name"],
                                                "total": x,
                                                "intern": inte["intern"],
                                                "intern_max": intern_max,
                                                "final": "-",
                                                "external_max": "-",
                                                "external_min": "-",
                                                "credits": inte["credits"],
                                                "coure": inte["course_code"],
                                                "course_type": inte["course_type"],
                                            }
                                        )
                                        # print(external_data,'externaldata')
                                        # print(intern_max,'intern_max')
                        
                        graderesultstatr = []
                        # f"{external_data=}")
                        graded_courses = set(
                            map(lambda x: x.get("grade_couser"), grade_list)
                        )
                        ungraded_courses = list(
                            filter(
                                lambda x: x.get("coure") not in graded_courses,
                                external_data,
                            )
                        )
                        # print(ungraded_courses,'glistttt')

                        for i in grade_list:
                            # print(i,'iiiii')
                            for j in external_data:
                                # print(j,'exjjjjjjjj')
                                if i["grade_couser"] == j["coure"]:
                                    graderesultstatr.append(i["grade_status"])
                                    if j["coure"] not in course_codes:
                                        lenth = len(i["total"]) - 1
                                        plvfmark = i["total"][2:lenth]
                                        decrypted_message = f_mark.decrypt(
                                            (str(plvfmark).encode())
                                        )

                                        new_data.append(
                                            {
                                                "externalstatus": j[
                                                    "externalstatus"
                                                ],
                                                "final": j["final"],
                                                "external_max": j.get(
                                                    "external_max"
                                                ),
                                                "external_min": j.get(
                                                    "external_min"
                                                ),
                                                "course_name": j["course_name"],
                                                "course_code": j["coure"],
                                                "course_type": j["course_type"],
                                                "gradestatus": i["grade_status"],
                                                "total": decrypted_message.decode(),
                                                "grade": i["grade"],
                                                "grade_point":i['grade_point'],
                                                "credit_point":i['credit_point'],
                                                "intern": j["intern"],
                                                "credits":j["credits"]
                                            }
                                        )
                                    course_codes.add(j["coure"])
                                if j["course_type"] == 13:
                                    # print(i,'jaaj')
                                    if j["coure"] not in course_codes:
                                        crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title__in=
                                                    "Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            )
                                            .annotate(max_mark=Sum("mrk_flt"))
                                        )
                                        # creditscrs = (
                                        #     CourseParamsValue.objects.filter(
                                        #         course__code=inte.get(
                                        #             "course_code"
                                        #         ),
                                        #         course_parms_programme_type__course_parms__title__in=
                                        #             "Credits",
                                        #         course_parms_programme_type__programme_type_id=prgm_type_id,
                                        #     )
                                        #     .values("course__code")
                                        #     .order_by("course__code")
                                        #     .annotate(
                                        #         credits=Cast(
                                        #             "course_parmas_value",
                                        #             FloatField(),
                                        #         )
                                        #     )
                                        #     .annotate(credits=Sum("credits"))
                                        # )
                                        # print(creditscrs.get("credits"),'j["final"]')
                                        # print(inte["intern"],'inte["intern"]')
                                        
                                        intern_max = "-"
                                        intern_min = "="
                                        if crs:
                                            intern_max = crs[0].get("max_mark")
                                        # f"{intern_max=}")
                                        # print(i,'iiiii')
                                        # print(j,'jjjj')
                                        new_data.append(
                                            {
                                                "externalstatus": j[
                                                    "externalstatus"
                                                ],
                                                "final": j["final"],
                                                "external_max": "-",
                                                "external_min": "-",
                                                "internal_max": j['intern_max'],
                                                "course_name": j["course_name"],
                                                "course_code": j["coure"],
                                                "course_type": j["course_type"],
                                                "gradestatus": "PASS",
                                                "total": j["total"],
                                                "grade": "",
                                                "grade_point":i['grade_point'],
                                                "intern": j["intern"],
                                                # "credits":i['credit'],
                                                "credit_point":i['credit_point']
                                            }
                                        )
                                    course_codes.add(j["coure"])
                                    # print(new_data,'newdata')

                        for j in ungraded_courses:
                            # graderesultstatr.append(i["grade_status"])
                            # if j["coure"] not in course_codes:
                            #     lenth = len(i["total"]) - 1
                            #     plvfmark = i["total"][2:lenth]
                            #     decrypted_message = f_mark.decrypt(
                            #         (str(plvfmark).encode())
                            #     )
                            # print(j,'ingraded')
                            if j["final"] == 0 :
                                total_maark=0
                            else :
                                total_maark = decrypted_message.decode(),

                            new_data.append(
                                {
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": i["grade_status"],
                                    "total":total_maark,
                                    "grade": "FAIL",
                                    "grade_point":i['grade_point'],
                                    "credits":j['credits'],
                                    "credit_point":i['credit_point'],
                                    "intern": j["intern"],
                                }
                            )
                            course_codes.add(j["coure"])
                    else:
                        is_pass = False
                        is_with_hld = not (
                            all(
                                map(
                                    lambda x: (x.get("externalstatus")),
                                    externalmark_list,
                                )
                            )
                        )
                        # #f"{is_with_hld=}")
                        finalmarkdata.sort(key=lambda x: x.get("course_code"))
                        # print(internalmark_list,'ionternam')
                        data = {
                            "candidate_name": fullname,
                            "candidate_code": candidate_code,
                            "user": candidate,
                            "programme_name": prgm_name,
                            "semester": current_semester,
                            "is_final_sem": is_final_sem,
                            "intern_mark": internalmark_list,
                            "internal_data": finalmarkdata,
                            "sgpa_list": mark_dict_list,
                            "internalmark_list2": internalmark_list2,
                            "exam_data": exam_datas,
                            "grade_list": grade_list,
                            "externalmark_list": externalmark_list,
                            "ca_awarded": 0,
                            "ca_max": 0,
                            "ca_min": 0,
                            "esa_awarded": 0,
                            "esa_max": 0,
                            "esa_min": 0,
                            "total_awarded": 0,
                            "total_max": 0,
                            "total_min": 0,
                            "result_status": "WITH HELD"
                            if is_with_hld
                            else "PASSED"
                            if is_pass
                            else (
                                "FAILED"
                                if (len(finalmarkdata) > 0)
                                else "EXTERNL MARK ENTRY EMPTY"
                            ),
                            "semester_marks": sem_wise_mark,
                            "grand_total": 0,
                            "generation_status": generation_status,
                            "exam_reg": exam_reg.id,
                            "verify": encrypted_message,
                            "sign": sign,
                            "gen_date": date_gen,
                            "course_pass": "FAILED"
                            # "apprvl_date": signed_date,
                        }
                        # #f"{internalmark_list=}")
                        for inte in internalmark_list:
                            # (f"{inte=}")
                            # #"III")
                            external_data.append(
                                {
                                    "externalstatus": "ABSENT",
                                    "course_name": inte["course_name"],
                                    "total": "-",
                                    "intern": inte["intern"],
                                    "intern_max": inte.get("max_mark"),
                                    "final": "-",
                                    "external_max": "-",
                                    "external_min": "-",
                                    "max_mark": "-",
                                    "coure": inte["course_code"],
                                    "course_type": inte["course_type"],
                                }
                            )
                        graderesultstatr = []
                        # f"{external_data=}")
                        for j in external_data:
                            # "herre...")
                            new_data.append(
                                {
                                    "user": int(request.user.id),
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": "ABSENT",
                                    "total": j["total"],
                                    "grade": "ABSENT",
                                    "intern": j["intern"],
                                }
                            )
                    finalmarkdata = []
                    coursecodeslist = set()
                    # Course Pass Minimum
                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Course Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )
                    # print(crs_prms_value,"crs_prms_value")
                    # print(courses,"courses")                    
                    crs_prms_credits = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast(
                                "course_parmas_value", FloatField()
                            )
                        )
                        .annotate(credits=Sum("mrk_flt"))
                    )
                    # print(crs_prms_credits,"crs_prms_credits")
                    
                
                    # (f"{internalmark_list=}")
                    # f"{new_data=}")
                    for i in internalmark_list:
                        # print(i,'internamiiii')
                        for j in new_data:
                            # print(new_data,'newdaaataa')
                            if i["course_code"] == j["course_code"]:
                                # ("TTTT")
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == i["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")

                                crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                crs_credits = 0
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")

                                if i["course_code"] not in coursecodeslist:
                                    print(j.get("internal_max"),'maxmark')
                                    finalmarkdata.append(
                                        {
                                            "externalstatus": i["internstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": i["course_name"],
                                            "course_code": i["course_code"],
                                            "course_type": i["course_type"],
                                            "gradestatus": j["gradestatus"],
                                            "total": j["total"],
                                            "grade": j["grade"],
                                            "intern": i["intern"],
                                            "credit_point":j['credit_point'],
                                            "grade_point":j['grade_point'],
                                            "intern_max": i.get("max_mark")
                                            if i.get("course_type") != 13
                                            else j.get("internal_max"),
                                            "course_min": crs_min_mark,
                                            "credits": crs_credits
                                            if i.get("course_type") != 13
                                            else i.get("credits")

                                        }
                                    )
                                    # print(finalmarkdata,'finalmark')
                                    coursecodeslist.add(i["course_code"])

                
                    # f"{finalmarkdata=}")
                
                    for i in internalmark_list:
                        # print(i,'internamiiii')
                        for j in new_data:
                            # print(j,'newdaaataa')
                            if i["course_code"] != j["course_code"]:
                                # ("TTTT")
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == i["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")

                                crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                crs_credits = 0
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")

                                if i["course_code"] not in coursecodeslist:
                                    finalmarkdata.append(
                                        {
                                            "externalstatus": i["internstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": i["course_name"],
                                            "course_code": i["course_code"],
                                            "course_type": i["course_type"],
                                            "gradestatus": j["gradestatus"],
                                            "total": j["total"],
                                            "grade": j["grade"],
                                            "intern": i["intern"],
                                            "credit_point":j['credit_point'],
                                            "grade_point":j['grade_point'],
                                            "intern_max": i.get("max_mark")
                                            if i.get("course_type") != 13
                                            else j.get("internal_max"),
                                            "course_min": crs_min_mark,
                                            "credits": crs_credits
                                            if i.get("course_type") != 13
                                            else i.get("credits")

                                        }
                                    )
                                    print(finalmarkdata,'datalist')
                                    coursecodeslist.add(i["course_code"])

                    # print(internalmark_list,'internalll')
                    for i in internalmark_list:
                        for j in new_data:
                            crs_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code")
                                    == j["course_code"],
                                    crs_prms_value,
                                )
                            )
                            crs_min_mark = 0
                            if crs_extrl_:
                                crs_min_mark = crs_extrl_[0].get("min_mark")

                            if i["course_code"] not in coursecodeslist:
                                if i["course_type"] == 13:
                                    grades = ""
                                    gradestatus = "PASS"
                                    # finalmarkdata.append(
                                    #     {
                                    #         "externalstatus": i["internstatus"],
                                    #         "final": "-",
                                    #         "external_max": "-",
                                    #         "external_min": "-",
                                    #         "course_name": i["course_name"],
                                    #         "course_code": i["course_code"],
                                    #         "course_type": i["course_type"],
                                    #         "gradestatus": gradestatus,
                                    #         "total": i["intern"],
                                    #         "grade": grades,
                                    #         "intern": i["intern"],
                                    #         "intern_max": i.get("max_mark"),
                                    #         "course_min": crs_min_mark,
                                    #         "credits":i["credits"],
                                    #         "grade_point":j['grade_point'],
                                    #     }
                                    # )
                                    # coursecodeslist.add(i["course_code"])

                                else:
                                    percentage = (int(i["intern"]) / 100) * 100
                                    gpoints = percentage / 10

                                    if gpoints >= 9.0:
                                        grades = "A+"
                                    if gpoints >= 8.0 and gpoints < 9.0:
                                        grades = "A"
                                    if gpoints >= 7.0 and gpoints < 8.0:
                                        grades = "B+"
                                    if gpoints >= 6.0 and gpoints < 7.0:
                                        grades = "B"
                                    if gpoints >= 5.0 and gpoints < 6.0:
                                        grades = "C+"
                                    if gpoints >= 4.0 and gpoints < 5.0:
                                        grades = "C"
                                    if gpoints < 4.0:
                                        grades = "D"
                                    if (int(i["intern"]) / 100) * 100 >= 50:
                                        gradestatus = "PASS"
                                    else:
                                        gradestatus = "FAIL"
                                    print(i.get(max_mark),'imaxmark')
                                finalmarkdata.append(
                                    {
                                        "externalstatus": i["internstatus"],
                                        "final": "-",
                                        "external_max": "-",
                                        "external_min": "-",
                                        "course_name": i["course_name"],
                                        "course_code": i["course_code"],
                                        "course_type": i["course_type"],
                                        "gradestatus": gradestatus,
                                        "total": i["intern"],
                                        "grade": grades,
                                        "intern": i["intern"],
                                        "intern_max": i.get("max_mark"),
                                        "course_min": crs_min_mark,
                                        "credits":i["credits"],
                                        "grade_point":j['grade_point'],
                                    }
                                )
                                print(finalmarkdata,'13set')
                                coursecodeslist.add(i["course_code"])

                    ca_awarded = 0.0
                    ca_max = 0.0
                    ca_min = 0.0

                    esa_awarded = 0.0
                    esa_max = 0.0
                    esa_min = 0.0

                    total_awarded = 0.0
                    total_max = 0.0
                    total_min = 0.0
                    # ("is", finalmarkdata)
                    # #f"{finalmarkdata=}")
                    # and (len(finalmarkdata) > 0)

                    total_previous = 0.0

                    for mrk_ in sgpa_mark:
                        if mrk_.get("semester"):
                            if (mrk_.get("semester") != current_semester) and (
                                mrk_.get("total") != ""
                            ):
                                total_previous += float(mrk_.get("total"))
                    # f"{externalmark_list=}")

                    for digi in digis:
                        is_pass = False
                        digi_false = digi.id
                        cours_type = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        # f"{cours_type=}")
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_false
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                            plvffinalmark_list = float(plvffinalmark_list) + float(
                                stud_grc_value
                            )
                        # ------------------------------PLVF Mark Decryptions--------------------------#
                        cours_name = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        plvf_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        plvf_value = 0.0  # plvf_mark_dict["plvf_mark"]
                        plvffinalmark_list = 0.0

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark", 0.0)

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        plvffinalmark_dict = {
                            "final": plvffinalmark_list,
                            "course_name": cours_name,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                            "grade_status": "ABSENT",
                        }
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=digi.id,
                            status_id=ACTIVE_STATE,
                        )
                        # f"plvf{wth_hld=}")
                        if wth_hld:
                            plvffinalmark_dict["externalstatus"] = False
                        else:
                            plvffinalmark_dict["externalstatus"] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=digi.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                plvffinalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(plvffinalmark_dict)
                    # "Y")
                    # f"{externalmark_list=}")

                    for grade in grade_list:
                        print(type(grade['grade_course_type'] ))
                        if (grade['grade_course_type']) == '7':
                            credit_points = grade['credit_point']
                            grade_points = grade['grade_point']
                            grade = grade['grade']
                    for extr_mrk in externalmark_list:
                        # f"{extr_mrk=}")
                        temp_ex = list(
                            filter(
                                lambda x: x.get("course_code")
                                == extr_mrk.get("course_code"),
                                finalmarkdata,
                            )
                        )
                        if extr_mrk.get("course_type") == 7:
                            crs_prms_credits = CourseParamsValue.objects.filter(
                            course_id__in=courses,course__course_type__id =7,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,).values("course_parmas_value")
                            for crs_val in crs_prms_credits:
                                crsval=crs_val['course_parmas_value']
                        if temp_ex == []:
                            finalmarkdata.append(
                                {
                                    "externalstatus": "True",
                                    "final": extr_mrk.get("final", "-"),
                                    "external_max": extr_mrk.get("max_mark", "-"),
                                    "external_min": extr_mrk.get("min_mark", "-"),
                                    "course_name": extr_mrk.get(
                                        "course_name", "-"
                                    ),
                                    "course_code": extr_mrk.get(
                                        "course_code", "-"
                                    ),
                                    "course_type": extr_mrk.get("course_type"),
                                    "gradestatus": "PASS"
                                    if extr_mrk.get("final", -1)
                                    >= extr_mrk.get("min_mark", "0")
                                    else "FAIL",
                                    "total": extr_mrk.get("final", "-"),
                                    "grade": "",
                                    "intern": "-",
                                    "intern_max": "-",
                                    "course_min": extr_mrk.get("min_mark", "-"),
                                    "credits": crsval,
                                    "credit_point":credit_points,
                                    "grade_point":grade_points,
                                    "grade":grade,
                                }
                            )
                    plvf_course_types = {8, 9, 19}
                    plvf_courses_list = list(
                        filter(
                            lambda x: x.get("course_type") in plvf_course_types,
                            finalmarkdata,
                        )
                    )
                    plvf_pass = (
                        len(plvf_courses_list) > 0
                        and len(
                            list(
                                filter(
                                    lambda x: (x.get("gradestatus") != "PASS"),
                                    plvf_courses_list,
                                )
                            )
                        )
                        == 0
                    )
                    # print(finalmarkdata,'lastmarkdatas')
                    for mrk in finalmarkdata:
                        # (f"{is_pass=}")
                        # (f"{mrk.get('externalstatus')=}")
                        is_pass = is_pass and (mrk.get("gradestatus") == "PASS")
                        intern_ = mrk.get("intern", 0.0)
                        intern_max = mrk.get("intern_max", 0.0)
                        intern_min = mrk.get("intern_min", 0.0)
                        if intern_ != "-":
                            ca_awarded += intern_
                        if intern_max != "-":
                            # intern_max)
                            ca_max += intern_max
                        if intern_min != "-":
                            ca_min += intern_min

                        if mrk.get("final") == "-":
                            esa_awarded += 0.0
                            if mrk.get("grade") == "ABSENT":
                                mrk["final"] = "AB"
                        else:
                            esa_awarded += mrk.get("final", 0.0)
                        if (
                            mrk.get("external_max", "-") == "-"
                            or mrk.get("external_max") is None
                        ):
                            esa_max += 0.0
                        else:
                            esa_max += mrk.get("external_max", 0)

                        if mrk.get("external_min") == "-":
                            esa_min += 0.0
                        else:
                            esa_min += mrk.get("external_min")

                        if mrk.get("total") == "-":
                            total_awarded += 0.0
                        else:
                            total_awarded += float(mrk.get("total", 0.0))
                        if mrk.get("external_max") == "-":
                            if mrk.get("intern_max") == "-":
                                total_max += 0.0
                            else:
                                total_max += mrk.get("intern_max")
                        else:
                            if mrk.get("intern_max") == "-":
                                if mrk.get("external_max") is None:
                                    total_max += 0
                                else:
                                    total_max += mrk.get("external_max")
                            else:
                                total_max += mrk.get("external_max") + mrk.get(
                                    "intern_max"
                                )
                        if mrk.get("course_min") == "-":
                            total_min += 0.0
                        else:
                            total_min += mrk.get("course_min")

                        # #f"{total_min=}")
                        # #f"{mrk.get('intern_min')=}")
                        # #f"{mrk.get('external_min')=}")
                        if mrk.get("external_min") == 0.0:
                            mrk["external_min"] = "-"

                        if mrk.get("course_min") == 0.0:
                            mrk["course_min"] = "-"

                        if mrk.get("final") == 0.0:
                            mrk["final"] = "AB"

                        if mrk.get("external_max") == 0.0:
                            mrk["external_max"] = "-"
                        if mrk.get("total") == 0.0:
                            mrk["total"] = "-"
                        if mrk.get("total_min") == 0.0:
                            mrk["total_min"] = "-"
                        if mrk.get("total_max") == 0.0:
                            mrk["total_max"] = "-"

                    if (ca_min == 0.0) or (ca_min == 0):
                        ca_min = "-"
                    if (esa_min == 0.0) or (esa_min == 0):
                        esa_min = "-"

                    if course_pass == "PASSED":
                        grand_total = total_previous + total_awarded
                    else:
                        grand_total = total_awarded

                    # #f"{externalmark_list=}")

                    is_with_hld = not (
                        all(
                            map(
                                lambda x: (x.get("externalstatus")),
                                externalmark_list,
                            )
                        )
                    )
                
                    
                    finalmarkdata.sort(key=lambda x: x.get("course_code"))
                    filtered_courses = filter(lambda course: course['course_type'] == 13, finalmarkdata)
                    # Convert the filtered_courses to a list if needed
                    filtered_courses = list(filtered_courses)
                    #print(filtered_courses,'FILTERED')
                    for course in filtered_courses:

                            print(course,'courses')
                            prg_type=prgm_type
                            prg_grp=prgm_group_id
                            prg_class=program_class_id
                            ca=course["intern"]
                            totalec=course["intern_max"]

                            gpoint=find_gpa_bed(prg_type, prg_grp, prg_class, ca, totalec)
                            course["grade_point"]=gpoint
                            course["credit_point"] = round(gpoint * course['credits'], 2)
                            ug_grade=find_grade_ug(prg_type,prg_grp,prg_class,gpoint)
                            course["grade"]=ug_grade
                    if program_class_id == 15 :
                        attendance_clg_wrk_days=AttendanceCollegeWorkingDays.objects.filter(attendance=AttendanceUpload.objects.filter(colg_batch_prgm__college_programm__college_department__college__id=clg_id,prgm_semester__id=prgm_sem).first()).first()
                        total_no_of_working_days=attendance_clg_wrk_days.total_no_of_working_days
                        student_attandances=AttendanceStudents.objects.filter(attendance_colg_working_day=attendance_clg_wrk_days.id,student__user__id=candidate)

                        for student_attandance in student_attandances :
                            no_of_days_prsnt=student_attandance.no_of_days_present
                            percentage_std = student_attandance.percentage
                            attnd_grade=find_attendance_grade(percentage_std)
                
                
                            
                    data = {
                        "candidate_name": fullname,
                        "candidate_code": candidate_code,
                        "user": candidate,
                        "prgm_group_id":prgm_group_id,
                        "prgm_type_id":prgm_type,
                        "program_class_id":program_class_id,
                        "program_class":program_class,
                        "programme_name": prgm_name,
                        "semester": current_semester,
                        "is_final_sem": is_final_sem,
                        "intern_mark": internalmark_list,
                        "internal_data": finalmarkdata,
                        "sgpa_list": mark_dict_list,
                        "internalmark_list2": internalmark_list2,
                        "exam_data": exam_datas,
                        "grade_list": grade_list,
                        "externalmark_list": externalmark_list,
                        "ca_awarded": ca_awarded,
                        "ca_max": ca_max,
                        "ca_min": ca_min,
                        "esa_awarded": esa_awarded,
                        "esa_max": esa_max,
                        "esa_min": esa_min,
                        "total_awarded": total_awarded,
                        "total_max": total_max,
                        "total_min": total_min,
                        "result_status": "WITH HELD"
                        if is_with_hld
                        else "PASSED"
                        if is_pass
                        else "PASSED IN PRACTICAL ONLY"
                        if plvf_pass
                        else (
                            "FAILED"
                            if (len(finalmarkdata) > 0)
                            else "EXTERNL MARK ENTRY EMPTY"
                        ),
                        "semester_marks": sem_wise_mark,
                        "grand_total": int(grand_total+0.5)
                        if is_final_sem
                        else grand_total,
                        "generation_status": generation_status,
                        "exam_reg": exam_reg.id,
                        "verify": encrypted_message,
                        "sign": sign,
                        "gen_date": date_gen,
                        "course_pass": course_pass,
                        "attnd_grade":attnd_grade if program_class_id == 15
                        else ""
                        # "apprvl_date": signed_date,
                    }
                    # print(finalmarkdata,'finalmarkdata')
                
        

                    complete_data.append(data)

                complete_data = list(unique_everseen(complete_data))
                # print(complete_data)
                # print(data,'dataaa')
                # print(complete_data,'complete')
                return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data={"candidates": complete_data},
                    status_code=status.HTTP_200_OK,
                    template_name="marklist_ug_generate.html",
                )


        except Exception as e:
            # print(e)
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )




class UGMarkListPublish(APIView):
    def get(self, request):
        try:
            user = request.user

            prg_type = request.data.get("prg_type")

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
                template_name="marklist_ug_publish.html",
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
            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.name
            # candidate_code = request.user.username
            gen_time = datetime.timestamp
            random_data = random.randint(10000, 999999)
            exam_id = Examination.objects.filter(id=exam_data).first()
            # (f"{exam_id=}")
            active_status = State.objects.filter(label=ACTIVE).first()
            _ = StudentMarkList.objects.filter(
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                exam_registration__exam=exam_id,
                status__label=PENDING,
                mark_list_type__name="CONSOLIDATED",
            ).update(status=active_status, updated_by=user)

            return format_response(
                True,
                MRK_PUBLISH_MSG,
                data={"": []},
                status_code=status.HTTP_200_OK,
                template_name="marklist_ug_publish.html",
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





class UGProvisionalGenerate(APIView):
    def get(self, request):
        print('ugg')
        try:
            user = request.user
            print(user)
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
                template_name="provisional_ug_cert_gen.html",
            )
        except Exception as e:
            print(e)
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
            # request.data)
            stud_det_ids = set(request.data.getlist("stud_det_ids[]"))

            # f"{stud_det_ids=}")
            if "" in stud_det_ids:
                stud_det_ids.remove("")
            stud_det_ids = set(map(int, stud_det_ids))
            prgm = request.data.get("prgm")
            sign = request.data.get("sign").encode()

            user = request.user
            created_on = timezone.now()
            student_certificates = []
            pgd=Programme.objects.filter(id=prgm).first()
            prgm_dur_count=pgd.programme_duration_count
            stud_cert_type = StudentCertificateTypeMaster.objects.filter(
                name="PROVISIONAL"
            ).first()
            # print(std_cert_type,'typeeee')
            if stud_cert_type is None:
                return format_response(
                    False,
                    "Student Certificate Type master data does not exit.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="provisional_ug_cert_gen.html",
                )
            pending_state = State.objects.filter(label=PENDING).first()

            stud_cert_aprvl_det = []

            appr_auth = StudentCertificateApprovalHeirarchy.objects.filter(
                std_cert_appr__programme_id=prgm,
                std_cert_appr__std_cert_type=stud_cert_type,
            ).first()
            # #f"{appr_auth.std_cert_appr.programme_id=}")

            if appr_auth is None:
                return format_response(
                    False,
                    "Certificate Approval Hirarchy not specified.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="provisional_ug_cert_gen.html",
                )

            exiting_stud_det_ids = list(
                StudentCertificate.objects.filter(
                    stud_detail_id__in=stud_det_ids
                ).values_list("stud_detail_id", flat=True)
            )
            # f"{exiting_stud_det_ids=}")

            stud_det_ids = set(stud_det_ids) - set(exiting_stud_det_ids)

            if stud_det_ids == set():
                return format_response(
                    False,
                    "Already Generated",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="provisional_ug_cert_gen.html",
                )

            for stud_det_id in stud_det_ids:
                if stud_det_id != "":
                    temp = StudentCertificate(
                        stud_detail_id=stud_det_id,
                        std_cert_type=stud_cert_type,
                        description="generated",
                        serial_num="",
                        ref_num="",
                        created_by=user,
                        created_on=created_on,
                        status=pending_state,
                    )
                    student_certificates.append(temp)
            created_ids = bulk_create_with_history(
                student_certificates, StudentCertificate, batch_size=5000
            )
            for temp in created_ids:
                temp_cert = StudentCertificateApprovalDetails(
                    # mark_list_type=mark_list_type,
                    stud_cert=temp,
                    appr_auth=appr_auth,
                    appr_auth_sign=sign,
                    description="",
                    created_by=user,
                    created_on=created_on,
                    status=pending_state,
                )

                stud_cert_aprvl_det.append(temp_cert)
            # #student_mark_list)

            # #stud_cert_aprvl_det)
            created_aprvl_ids = bulk_create_with_history(
                stud_cert_aprvl_det,
                StudentCertificateApprovalDetails,
                batch_size=5000,
            )

            return format_response(
                True,
                MRK_GENERATE_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name="provisional_ug_cert_gen.html",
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


class UG_ProvisionalCandidates(APIView):
    def post(self, request):
        try:
            user = request.user
            created_on = timezone.now()

            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            schm_id = request.data.get("scheme")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_dur_count=programme.programme_duration_count
            prgm_name = programme.name
            prg_class = programme.programme_class.title
            prg_class_id=programme.programme_class.id
            prg_grp = programme.programme_group.title
            prg_grp_id= programme.programme_group.id
            prgm_type=programme.programme_type.id
            course_name = f"{prg_class} {prgm_name}"

            # if prg_grp == "PG":
            #     prgm_name = "Post Graduation Degree Examination"
            # else:
            #     prgm_name = "Graduation Degree Examination"

            exam = Examination.objects.filter(id=exam_data).first()

            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).first()
            exam_name = exam.title
            if rslt_sts is None:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,

                )
            
            ########## BED Provisional Starting here ###############
            if prg_class_id == 15 :
                print('bed')
                examregs = (
                    ExamRegistration.objects.select_related("student_semester")
                    .filter(
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                        exam=exam,
                    )
                    .all()
                )
                # print(prgm_id,'prgmiddd')
                complete_data = []
                exam_code = exam.code
                student_semesters = examregs.values_list("student_semester")

                std_cert_type = StudentCertificateTypeMaster.objects.filter(
                    name="PROVISIONAL"
                ).first()
                
                # f"{std_cert_type=}")

                # std_ = StudentCertificateApproval.objects.filter(
                #     programme_id=prgm_id,
                #     mark_list_type=mark_list_type,
                # ).first()

                with open("public_key_certificate.pem", "r") as privatefile:
                    private_key_cert = privatefile.read()
                f_cert = Fernet(private_key_cert.encode())

                with open("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f_mark = Fernet(private_key.encode())
                month_year = exam.month + " " + exam.year
               
                for exam_reg in examregs:
                    examreg = {exam_reg}
                    stud_detail_id = exam_reg.student_semester.student_details.id
                    # f"{stud_detail_id=}")
                    # f"{std_cert_type=}")
                    
                    std_cert_obj = StudentCertificate.objects.filter(
                        stud_detail=exam_reg.student_semester.student_details.id,
                        std_cert_type=std_cert_type,
                    ).first()
                   
                    # f"{std_cert_obj=}")
                    date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    sign = b""
                    if std_cert_obj:
                        std_cert_id = std_cert_obj.id
                        is_generated = True
                        std_cert = (
                            StudentCertificateApprovalDetails.objects.filter(
                                stud_cert=std_cert_obj
                            )
                            .exclude(stud_cert=None)
                            .first()
                        )

                        if std_cert:
                            sign = std_cert.appr_auth_sign.tobytes()
                            date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                        else:
                            sign = b""
                    else:
                        std_cert_id = "0"
                        is_generated = False
                    verification_data = f"{std_cert_id}"

                    encrypted_message = f_cert.encrypt(
                        str(verification_data).encode()
                    ).decode()

                    sign = sign.decode()

                    generation_status = "PENDING"
                    if is_generated:
                        generation_status = "GENERATED"
                        if std_cert_obj.status.label == ACTIVE:
                            generation_status = "PUBLISHED"

                    stud_det = exam_reg.student_semester.student_details
                    # print(stud_det,)

                    candidate_code = (
                        exam_reg.student_semester.student_details.student.user.username
                    )

                    candidate = (
                        exam_reg.student_semester.student_details.student.user.id
                    )
                    
                    usr_profl = UserProfiles.objects.filter(
                        user_id=candidate
                    ).first()
                    if usr_profl:
                        fullname = usr_profl.full_name.upper()
                    else:
                        fullname = (
                            exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                        )
                    # f"{fullname=}")
                    examregcousr = ExamRegistrationCourseMapper.objects.filter(
                        exam_registration__in=examreg,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )
                    
                    exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam
                    )
                    sem = exmprgmsemeters.programme_semester.semester.id

                    is_failed = SGPA.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        student_semester__student_details=stud_det,
                        status__label="FAIL",
                    ).exists()
                    examid=ExamRegistration.objects.filter(student_semester__student_details=stud_det).distinct()
                    
                    exam_id_list=[]
                    data_col_list=[]
                    result_gen_status_list=[]
                    for examreg in examid :
                            exam_id_list.append(examreg.exam.id)
                    
                    sgpa_mrk = SGPA.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        student_semester__student_details=stud_det,
                    ).values_list("sgpa", flat=True)
                    numbers = [str(number) for number in sgpa_mrk.values_list('sgpa', flat=True)]
                    serialized_numbers = json.dumps(numbers)
                    num=ast.literal_eval(serialized_numbers)
                    
                    sum_ccpa = sum(map(float,num))
                    # #(sum_ccpa,'ser')
                    gpoint=sum_ccpa/4
                    ug_grade=find_grade_ug(prgm_type,prg_grp_id,prg_class_id,gpoint)
                    

                    
                    if is_failed:
                        result_status = "FAILED"
                    else:
                        result_status = "PASSED"
                    # f"{date_gen=}")
                    data = {
                        "stud_det": stud_detail_id,
                        "candidate_code": candidate_code,
                        "candidate_name": fullname,
                        "result_status": result_status,
                        "prgm_class":prg_class,
                        "generation_status": generation_status,
                        "date_gen": date_gen,
                        "programme_name": prgm_name,
                        "programme_class":prg_class_id,
                        "prgramme_duration":prgm_dur_count,
                        "exam_code": exam_code,
                        "candidate_code": candidate_code,
                        "month_year": month_year,
                        "exam_name": exam_name,
                        "user": candidate,
                        "course_name": course_name,
                        # "total_ccpa":total_ccpa,
                        # "proced_result":result,
                        "sign": sign,
                        "grade":ug_grade,
                        "verify": encrypted_message,
                    }
                    # f"{data=}")
                    complete_data.append(data)
                # print(data,'data')
                complete_data = list(
                    filter(
                        lambda x: x.get("result_status") == "PASSED", complete_data
                    )
                )

                return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data={"candidates": complete_data},
                    status_code=status.HTTP_200_OK,
                    template_name="generate-ug-consolidated.html",
                )
            ################ bed  prov certificate ends here ####################
            else :
                examregs = (
                    ExamRegistration.objects.select_related("student_semester")
                    .filter(
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                        exam=exam,
                    )
                    .all()
                )
                # print(prgm_id,'prgmiddd')
                complete_data = []
                exam_code = exam.code
                student_semesters = examregs.values_list("student_semester")

                std_cert_type = StudentCertificateTypeMaster.objects.filter(
                    name="PROVISIONAL"
                ).first()
                
                # f"{std_cert_type=}")

                # std_ = StudentCertificateApproval.objects.filter(
                #     programme_id=prgm_id,
                #     mark_list_type=mark_list_type,
                # ).first()

                with open("public_key_certificate.pem", "r") as privatefile:
                    private_key_cert = privatefile.read()
                f_cert = Fernet(private_key_cert.encode())

                with open("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f_mark = Fernet(private_key.encode())
                month_year = exam.month + " " + exam.year
               
                for exam_reg in examregs:
                    examreg = {exam_reg}
                    stud_detail_id = exam_reg.student_semester.student_details.id
                    # f"{stud_detail_id=}")
                    # f"{std_cert_type=}")
                    
                    std_cert_obj = StudentCertificate.objects.filter(
                        stud_detail=exam_reg.student_semester.student_details.id,
                        std_cert_type=std_cert_type,
                    ).first()
                   
                    # f"{std_cert_obj=}")
                    date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    sign = b""
                    if std_cert_obj:
                        std_cert_id = std_cert_obj.id
                        is_generated = True
                        std_cert = (
                            StudentCertificateApprovalDetails.objects.filter(
                                stud_cert=std_cert_obj
                            )
                            .exclude(stud_cert=None)
                            .first()
                        )

                        if std_cert:
                            sign = std_cert.appr_auth_sign.tobytes()
                            date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                        else:
                            sign = b""
                    else:
                        std_cert_id = "0"
                        is_generated = False
                    verification_data = f"{std_cert_id}"

                    encrypted_message = f_cert.encrypt(
                        str(verification_data).encode()
                    ).decode()

                    sign = sign.decode()

                    generation_status = "PENDING"
                    if is_generated:
                        generation_status = "GENERATED"
                        if std_cert_obj.status.label == ACTIVE:
                            generation_status = "PUBLISHED"

                    stud_det = exam_reg.student_semester.student_details
                    # print(stud_det,)

                    candidate_code = (
                        exam_reg.student_semester.student_details.student.user.username
                    )

                    candidate = (
                        exam_reg.student_semester.student_details.student.user.id
                    )
                    
                    usr_profl = UserProfiles.objects.filter(
                        user_id=candidate
                    ).first()
                    if usr_profl:
                        fullname = usr_profl.full_name.upper()
                    else:
                        fullname = (
                            exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                        )
                    # f"{fullname=}")
                    examregcousr = ExamRegistrationCourseMapper.objects.filter(
                        exam_registration__in=examreg,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )
                    
                    exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam
                    )
                    sem = exmprgmsemeters.programme_semester.semester.id

                    is_failed = SGPA.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        student_semester__student_details=stud_det,
                        status__label="FAIL",
                    ).exists()
                    examid=ExamRegistration.objects.filter(student_semester__student_details=stud_det).distinct()
                    
                    exam_id_list=[]
                    data_col_list=[]
                    result_gen_status_list=[]
                    for examreg in examid :
                            exam_id_list.append(examreg.exam.id)
                        
                    result_gen_status=ResultGenerationStatus.objects.filter(exam__id__in=exam_id_list).distinct()
                    for result_gen in result_gen_status:
                        result_gen_status_list.append(result_gen.id)
                    
                    data_col_list.append(
                        {
                            "programme_type" : prgm_type,
                            "programme_group" : prg_grp_id,
                            "programme_class" : prg_class_id,
                            "programme" :  request.data.get("prgm"),
                            "res_gen_status" : result_gen_status_list,
                            "candidate_code" : candidate_code
                        }
                        )
                    converted_data = {
                        "programme_type": [str(data_col_list[0]['programme_type'])],
                        "programme_group": [str(data_col_list[0]['programme_group'])],
                        "programme_class": [str(data_col_list[0]['programme_class'])],
                        "programme": [str(int(data_col_list[0]['programme']) )],  # Adding 2 to 'programme' as per your example
                        "res_gen_status": [str(item) for item in sorted(data_col_list[0]['res_gen_status'])],
                        "candidate_code":[str(data_col_list[0]['candidate_code'])],
                        # Sorting the list and converting to string
                        }
                    input_data = str(converted_data).replace("'", '"')
                    # #(input_data,'input')
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.find_ccpa_new_gen_ug_proc(%s,%s);",[input_data,'result'])      
                    cur2 = conn.cursor('result')
                    result = cur2.fetchall()
                    
                    sgpa_mrk = SGPA.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        student_semester__student_details=stud_det,
                    ).values_list("sgpa", flat=True)
                    numbers = [str(number) for number in sgpa_mrk.values_list('sgpa', flat=True)]
                    serialized_numbers = json.dumps(numbers)
                    num=ast.literal_eval(serialized_numbers)
                    
                    sum_ccpa = sum(map(float,num))
                    # #(sum_ccpa,'ser')
                    total_ccpa=sum_ccpa/4
                    reg_obj = (
                        UniversityRegulationSchemeProgrammeParams.objects.filter(
                            regulation_scheme_pgm__programme__id=prgm_id,
                            regulation_scheme_pgm__scheme_id=schm_id,
                            parameter__title="Aggregate Marks",
                        ).first()
                    )


                    if total_ccpa>=9.0 :

                        grades = 'A+'

                    elif total_ccpa>=8.0 and total_ccpa<9.0:

                        grades = 'A'    

                    elif total_ccpa>=7.0 and total_ccpa<8.0:

                        grades = 'B'

                    elif total_ccpa>=6.0 and total_ccpa<7.0:

                        grades = 'C'    

                    elif total_ccpa>=5.0 and total_ccpa<6.0:

                        grades = 'D'

                    elif total_ccpa>=4.0 and total_ccpa<5.0:

                        grades = 'E'

                    elif total_ccpa<4.0:

                        grades = 'F'


                    grade= grades

                    if is_failed:
                        result_status = "FAILED"
                    else:
                        result_status = "PASSED"
                    # f"{date_gen=}")
                    data = {
                        "stud_det": stud_detail_id,
                        "candidate_code": candidate_code,
                        "candidate_name": fullname,
                        "result_status": result_status,
                        "prgm_class":prg_class,
                        "generation_status": generation_status,
                        "date_gen": date_gen,
                        "programme_name": prgm_name,
                        "prgramme_duration":prgm_dur_count,
                        "exam_code": exam_code,
                        "candidate_code": candidate_code,
                        "month_year": month_year,
                        "exam_name": exam_name,
                        "user": candidate,
                        "course_name": course_name,
                        "total_ccpa":total_ccpa,
                        "proced_result":result,
                        "sign": sign,
                        "grade":grade,
                        "verify": encrypted_message,
                    }
                    # f"{data=}")
                    complete_data.append(data)
                
                complete_data = list(
                    filter(
                        lambda x: x.get("result_status") == "PASSED", complete_data
                    )
                )

                return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data={"candidates": complete_data},
                    status_code=status.HTTP_200_OK,
                    template_name="generate-ug-consolidated.html",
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




class UGProvisionalPublish(APIView):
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
                template_name="provisional_ug_cert_publish.html",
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
            exam_data = request.data.get("exam")
            stud_det_ids = set(request.data.getlist("stud_det_id[]"))

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.name
            #(prgm_name)
            # candidate_code = request.user.username
            gen_time = datetime.timestamp
            random_data = random.randint(10000, 999999)
            exam_id = Examination.objects.filter(id=exam_data).first()
            # (f"{exam_id=}")
            active_status = State.objects.filter(label=ACTIVE).first()
            
            up = StudentCertificate.objects.filter(
                stud_detail__id__in=stud_det_ids,
                status__label=PENDING,
            ).update(
                status=active_status, updated_by=user, comments="PUBLISHED"
            )
            print(up,'kkkk')
            # f"{s=}")

            return format_response(
                True,
                MRK_PUBLISH_MSG,
                data={"": []},
                status_code=status.HTTP_200_OK,
                template_name="provisional_ug_cert_publish.html",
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


class GenerateUGConsolidate(APIView):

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
                template_name="ug_generate_consolidate.html",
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
            created_on = timezone.now()
            # print(request.data,'request')
            exam_data = request.data.get("exam")
            # print(exam_data,'exaam')
            prgm_id = request.data.get("prgm")
            # print(prgm_id,'prgm_id')
            clg_id = request.data.get("clg")
            schm_id = request.data.get("scheme")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_dur_count=programme.programme_duration_count
            prgm_name = programme.name
            prg_class = programme.programme_class.title
            prg_class_id = programme.programme_class.id
            prgm_code = programme.code
            prg_grp = programme.programme_group.title
            prg_grp_id = programme.programme_group.id
            prgm_type_id =  programme.programme_type.id
            prg_class_name =programme.programme_class.title

            course_name = f"{prg_class} {prgm_name}"

            # if prg_grp == "PG":
            #     prgm_name = "Post Graduation Degree Examination"
            # else:
            #     prgm_name = "Graduation Degree Examination"

            exam = Examination.objects.filter(id=exam_data).first()
            exreg=ExamRegistration.objects.filter(exam=exam).first()
            last_exam=Examination.objects.filter(id=exam_data).first()
            last_exam_year=last_exam.year
            last_exam_month=last_exam.month
            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).first()
            exam_name = exam.title
            if rslt_sts is None:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,
                )
            examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam=exam,
                )
                .all()
            )

            complete_data = []
            exam_code = exam.code
            student_semesters = examregs.values_list("student_semester")
            
            std_cert_type = MarkListTypeMaster.objects.filter(
                code=CONSOLIDATED_ORIGINAL
            ).first()
            # std_cert_type = StudentMarkList.objects.filter(
            #     name="CONSOLIDATED"
            # ).first()
            with open("public_key_certificate.pem", "r") as privatefile:
                private_key_cert = privatefile.read()
            f_cert = Fernet(private_key_cert.encode())

            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()

            f_mark = Fernet(private_key.encode())
            month_year = exam.month + " " + exam.year

            # print(examregs,'examregs')
            for exam_reg in examregs:
                examreg = {exam_reg}
                stud_detail_id = exam_reg.student_semester.student_details.id
                std_cert_obj =  StudentMarkList.objects.filter(
                    exam_registration_id__exam=exam,
                    mark_list_type=std_cert_type,
                    is_consolidated=True
                ).first()
                date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                sign = b""
                if std_cert_obj:
                    std_cert_id = std_cert_obj.id
                    is_generated = True
                    std_cert = (
                        StudentCertificateApprovalDetails.objects.filter(
                            stud_mark_list=std_cert_obj
                        )
                        .exclude(stud_cert=None)
                        .first()
                    )

                    if std_cert:
                        sign = std_cert.appr_auth_sign.tobytes()
                        date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    else:
                        sign = b""
                else:
                    std_cert_id = "0"
                    is_generated = False
                verification_data = f"{std_cert_id}"

                encrypted_message = f_cert.encrypt(
                    str(verification_data).encode()
                ).decode()

                sign = sign.decode()

                generation_status = "PENDING"
                if is_generated:
                    generation_status = "GENERATED"
                    if std_cert_obj.status.label == ACTIVE:
                        generation_status = "PUBLISHED"

                stud_det = exam_reg.student_semester.student_details
                # print(stud_det,'stud_det')
                candidate_code = (
                    exam_reg.student_semester.student_details.student.user.username
                )

                candidate = (
                    exam_reg.student_semester.student_details.student.user.id
                )
                usr_profl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()
                if usr_profl:
                    fullname = usr_profl.full_name.upper()
                else:
                    fullname = (
                        exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                    )
                # f"{fullname=}")
                std_sem_crs=StudentSemesterCourse.objects.filter(student_semester__student_details=stud_det).distinct()
                student_semester_list=[]
                for std_sem_cr in std_sem_crs:
                    student_semester_list.append(std_sem_cr.student_semester.id)

                examsem_list=[]
                exam_id_list=[]
                examprgm_id=[]
                result_gen_status_list=[]
                data_col_list=[]
                is_failed = SGPA.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    student_semester__student_details=stud_det,
                    status_id=49).exists()
                if is_failed is False :
                    if prg_class_id == 15 :
                        sgpa_mrk = SGPA.objects.filter(
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            student_semester__student_details=stud_det,
                        ).values_list("sgpa", flat=True)

                        internalmark_list = []
                        internalmark_list2 = []
                        examregcousr = ExamRegistrationCourseMapper.objects.filter(
                        # exam_registration__in=examreg,
                        student_semester_course__in=std_sem_crs,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                        ).distinct()
                        digitfalsenum = set(
                        DigitalFalseNumber.objects.filter(
                            exam_registration_course__in=examregcousr
                        ).values_list("id", flat=True)
                        )
                        examid=ExamRegistration.objects.filter(student_semester__id__in=set(student_semester_list)).distinct()
                        for examreg in examid :
                            exam_id_list.append(examreg.exam.id)
                        exmprgmsemeters = ExamProgrammeSemesterMapping.objects.filter(
                            exam__in=exam_id_list
                        # programme_semester__semester__in=set(student_semester_list)
                        )

                        for exmprgmsemeter in exmprgmsemeters:
                            examsem_list.append(exmprgmsemeter.programme_semester.semester.id)
                            examprgm_id.append(exmprgmsemeter.programme_semester.programme.id)

                        result_gen_status=ResultGenerationStatus.objects.filter(exam__id__in=exam_id_list).distinct()
                      
                    

                        internalmark = (
                        StudentSemesterCourseInternalMark.objects.select_related(
                            "student_semester_course",
                            "student_semester_course__prgm_sem_course",
                            "student_semester_course__prgm_sem_course__course",
                            "student_semester_course__prgm_sem_course__course__course_type",
                        )
                        .filter(
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                            student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id__in=examsem_list,
                            student_semester_course__student_semester__in=set(student_semester_list),
                        )
                        .all()
                        .order_by(
                            "student_semester_course__prgm_sem_course__course_order"
                        )
                        )

                        courses = set(
                            (
                                examregcousr.select_related(
                                    "student_semester_course__prgm_sem_course"
                                )
                                .all()
                                .values_list(
                                    "student_semester_course__prgm_sem_course__course__id",
                                    flat=True,
                                )
                            )
                        )
            
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="Internal Marks",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(max_mark=Sum("mrk_flt"))
                        )
                    
                        type_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        grade_card=GradeCard.objects.filter(digital_false_no__in=digitfalsenum,status_id=48)
                        gradecard_ser=GradeCardSerializer(grade_card,many=True).data
                        for intern in internalmark:
                            core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=intern.student_semester_course.prgm_sem_course.course.id,
                                    course__course_type=13,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        
                            cours_cred = None 
                            prgm_sem_value_type=None
                            prgm_sem_value = (
                                ProgrammeSemesterCourseType.objects.filter(
                                    comments=intern.student_semester_course.prgm_sem_course.course.code,
                                    programme_course_semester__programme_semester__programme__programme_type__id = prgm_type_id,
                                )
                                .values("comments","course_type_id")
                                .order_by("comments")
                            
                            ).distinct()
                            # print(prgm_sem_value,'prgm_sem_value')
                            for core in core_credit:
                                cours_cred = core['credits'] 
                            for core in core_credit:
                                cours_cred = core['credits']
                            cours_name = (
                                intern.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                intern.student_semester_course.prgm_sem_course.course.code
                            )
                            # cours_type = (
                            #     intern.student_semester_course.prgm_sem_course.course.course_type.id
                            # )
                            semesters = (
                                intern.student_semester_course.prgm_sem_course.programme_semester.semester.title
                            )
                            semester_id = (
                                intern.student_semester_course.prgm_sem_course.programme_semester.semester.id
                            )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                cours_type=crs_type.course_type.id
                           
                            intrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            credit_val = list(
                                filter(
                                    lambda x: x.get("credits") == credits,
                                    internalmark_list,
                                )
                            )
                        
                            cours_type = (
                                intern.student_semester_course.prgm_sem_course.course.course_type.id
                            )
                        # f"{cours_code=}")
                        # f"{intrl_=}")
                            max_mark = 0
                            if intrl_:
                                max_mark = intrl_[0].get("max_mark")

                            if intern:
                                # ("intern enteered")

                                lenth = len(intern.internal_mark) - 1
                                myStr = intern.internal_mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(myStr).encode())
                                )
                                internal_mark_dict = {
                                    "internal_mark": decrypted_message.decode()
                                }

                                intrr_value = internal_mark_dict["internal_mark"]
                                inter = float(intrr_value)
                                intrr_vale = list(
                                    filter(
                                        lambda x: x.get("course_code") == cours_code,
                                        internalmark_list,
                                    )
                                )
                                if intrr_vale:
                                    inter_value_dict = intrr_vale[0]
                                    inter_value_dict["intern"] += inter

                                else:
                                    for core in core_credit :
                                    # print(core['credits'],'crr')
                                        creditt=core['credits']
                                    # print(creditt,'coreeeee')
                                        internalmark_list.append
                                    internalmark_list.append(
                                        {
                                            "intern": inter,
                                            "course_name": cours_name,
                                            "course_code": cours_code,
                                            "course_type": cours_type,
                                            "internstatus": "True",
                                            "max_mark": max_mark,
                                            "credits":cours_cred,
                                            "semesters":int(semesters),
                                            "semester_id":int(semester_id)
                                        }
                                    )
                                    internalmark_list2.append(
                                        {
                                            "intern": inter,
                                            "course_name": cours_name,
                                            "course_code": cours_code,
                                            "course_type": cours_type,
                                            "internstatus": "True",
                                            "max_mark": max_mark,
                                            "credits":cours_cred,
                                            "semesters":int(semesters),
                                            "semester_id":int(semester_id)
                                        }
                                    )

                            else:
                                intrr_value = {
                                    "intrr_value": "NA",
                                    "internstatus": "False",
                                }
                                internalmark_list.append(internal_mark_dict)

                        # print(internalmark_list,'internalmark_list')
                        externalmark_list = []
                        # ==============PLVF Mark ===========================#
                        # print(candidate,'candidate')
                        # print(digitfalsenum,'digitfalsenum')
                        plvfmarkentry = PLVFMarkEntry.objects.filter(
                            digital_false_no_id__in=digitfalsenum,
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                        )
                        attended_plvf = set()
                        if not plvfmarkentry:
                            plvfmarkentry = "NA"

                        ##################################

                        else:
                            crs_prms_value = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title="External Marks",
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                                )
                                .annotate(max_mark=Sum("mrk_flt"))
                            )
                            # print(courses,'courses')
                            crs_prms_value_esa = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast("course_parmas_value", FloatField())
                                )
                                .annotate(min_mark=Sum("mrk_flt"))
                            )
                        

                            plvf_pass = True

                            for plvf in plvfmarkentry:
                                plvffinalmark_list = 0
                                digi_false = plvf.digital_false_no
                                attended_plvf.add(digi_false.id)
                                # =====================PLVF Student Grace Mark Decryptions =========================#
                                studgracemark = StudentGraceMark.objects.filter(
                                    digital_false_no=digi_false
                                ).first()

                                if not studgracemark:
                                    studgracemark = "NA"

                                else:
                                    stud_grc_value = 0

                                    lenth = len(studgracemark.mark) - 1
                                    mystudgrace = studgracemark.mark[2:lenth]

                                    decrypted_message = f_mark.decrypt(
                                        (str(mystudgrace).encode())
                                    )
                                    studgrace_mark_dict = {
                                        "studgrace_mark": decrypted_message.decode()
                                    }

                                    stud_grc_value = studgrace_mark_dict[
                                        "studgrace_mark"
                                    ]
                                    plvffinalmark_list = float(
                                        plvffinalmark_list
                                    ) + float(stud_grc_value)
                                # ------------------------------PLVF Mark Decryptions--------------------------#
                                cours_name = (
                                    plvf.student_semester_course.prgm_sem_course.course.title
                                )
                                cours_code = (
                                    plvf.student_semester_course.prgm_sem_course.course.code
                                )
                                # cours_type = (
                                #     plvf.student_semester_course.prgm_sem_course.course.course_type.id
                                # )
                                semesters=(
                                    plvf.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                    )
                                semester_id = (
                                        plvf.student_semester_course.prgm_sem_course.programme_semester.semester.id
                                )
                                for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                    # print(semester_id,crs_type.course_type_id.id,'plvfsem_crs')
                                    cours_type=crs_type.course_type.id
                                # print(cours_name,'cours_name')
                                crs_prms_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=plvf.student_semester_course.prgm_sem_course.course.id,
                                    
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                                )
                                # print(crs_prms_credit,'plvfmrk')
                            
                                plvf_value = 0
                                # with open("pvt_key_me.pem", "r") as privatefile:
                                #     private_key = privatefile.read()

                                # f = Fernet(private_key.encode())

                                lenth = len(plvf.mark) - 1
                                plvfmark = plvf.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(plvfmark).encode())
                                )
                                plvf_mark_dict = {
                                    "plvf_mark": decrypted_message.decode()
                                }

                                plvf_value = plvf_mark_dict["plvf_mark"]
                                plvffinalmark_list = float(plvffinalmark_list) + float(
                                    plvf_value
                                )

                                extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value,
                                    )
                                )
                                ext_max_mark = 0
                                if extrl_:
                                    ext_max_mark = extrl_[0].get("max_mark")

                                m_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value_esa,
                                    )
                                )
                                gradecard = GradeCard.objects.filter(
                                digital_false_no=digi_false
                                )
                                gradeserializer = GradeCardSerializer(gradecard, many=True)

                                plvf_gragdata = gradeserializer.data
                                # for grd in plvf_gragdata:
                                #     grade_list.append(
                                #     {
                                #         "grade": grd["grade"],
                                #         "grade_status": grd["status"],
                                #         "grade_couser": grd["course_code"],
                                #         "grade_course_type": grd["course_type"],
                                #         "total": grd["description"],
                                #         "grade_point":grd['grade_point'],
                                #         "credit_point":grd['credit_point'],
                                #     }
                                # )
                                # print(plvf_gragdata[0]['grade_point'],'plvf_gragdata')
                                ext_min_mark = 0
                                if m_extrl_:
                                    ext_min_mark = m_extrl_[0].get("min_mark")

                                plvf_credit = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_credit,
                                )
                                )
                                plvf_credits = 0
                                if plvf_credit:
                                    plvf_credits = plvf_credit[0].get("credits")
                                # print(plvf_credit)
                                plvffinalmark_dict = {
                                    "final": plvffinalmark_list,
                                    "course_name": cours_name,
                                    "course_code": cours_code,
                                    "course_type": cours_type,
                                    "max_mark": ext_max_mark,
                                    "min_mark": ext_min_mark,
                                    "credits":plvf_credits,
                                    "semesters":int(semesters),
                                    "semester_id":int(semester_id),
                                    "grade_point":plvf_gragdata[0]['grade_point'],
                                    "credit_point":plvf_gragdata[0]['credit_point'],
                                    "grade":plvf_gragdata[0]['grade']
                                }
                                # print(plvffinalmark_dict,'plvffinalmark_data')
                                wth_hld = WithHeldStudentsCourse.objects.filter(
                                    digital_false_no=plvf.digital_false_no,
                                    status_id=ACTIVE_STATE,
                                )
                                # f"plvf{wth_hld=}")
                                if wth_hld:
                                    plvf_pass = False
                                    plvffinalmark_dict["externalstatus"] = False
                                else:
                                    plvffinalmark_dict["externalstatus"] = True
                                    abst = ExamRegistrationCourseMapper.objects.filter(
                                        student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                                    ).first()
                                    if abst.status_id == 25 or abst.status_id == 26:
                                        plvf_pass = False
                                        plvffinalmark_dict["externalstatus"] = "Absent"

                                externalmark_list.append(plvffinalmark_dict)
                                # print(externalmark_list,'exter')

                        digis = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .exclude(id__in=attended_plvf)
                        .all()
                        )
                        is_pass = True
                        falsenumark = (
                        FalseNumberMark.objects.select_related(
                            "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(digital_false_no_id__in=digitfalsenum)
                        .all()
                        )

                        crs_prms_value_exr = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="External Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                        )

                        crs_prms_value_esa = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                        )
                        core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        
                        crs_prms_value_credits = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                    

                        # print(courses,'courses','plvf')
                    
                        
                        # print(crs_prms_value_credits,courses)
                        attended_externals = set()
                        for mark in falsenumark:
                            attended_externals.add(mark.digital_false_no.id)
                            finalmark_list = 0
                            digi_mark = mark.digital_false_no

                            cours_nme = (
                                mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                            )
                            # cours_type = (
                            #     mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                            # )
                            semesters=(
                                mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                )
                            semester_id = (
                                        mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id
                            )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                # print(semester_id,crs_type.course_type.id,'sem_crs')
                                cours_type=crs_type.course_type.id
                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_exr,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")
                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")
                            credit_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        
                            # )
                            credits_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value_credits,
                                    )
                            )

                            # print(credits_extrl_,'crs_prms_value_credits')

                            if mark:
                                # with open("pvt_key_me.pem", "r") as privatefile:
                                #     private_key = privatefile.read()

                                # f = Fernet(private_key.encode())

                                lenth = len(mark.mark) - 1
                                mymark = mark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mymark).encode())
                                )
                                external_mark_dict = {
                                    "external_mark": decrypted_message.decode()
                                }
                                
                                exnl_value = external_mark_dict["external_mark"]

                                finalmark_list = float(exnl_value)
                            
                            else:
                                external_mark_dict = {"external_mark": "NA"}


                            studmodemark = StudentModerationMark.objects.filter(
                                digital_false_no=digi_mark
                            ).first()

                            if not studmodemark:
                                studmodemark = "NA"

                            else:
                                stud_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                                lenth = len(studmodemark.mark) - 1
                                mystudmark = studmodemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                (str(mystudmark).encode())
                                )
                                studmoder_mark_dict = {
                                    "studexternal_mark": decrypted_message.decode()
                                }

                                stud_value = studmoder_mark_dict["studexternal_mark"]

                                finalmark_list = float(finalmark_list) + float(
                                    stud_value
                                )
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_mark
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0
                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                                finalmark_list = float(finalmark_list) + float(
                                    stud_grc_value
                                )
                            plvfmarkentry = PLVFMarkEntry.objects.filter(
                                digital_false_no=digi_mark,
                                student_semester_course__student_semester__student_details__student__user_id=candidate,
                            ).first()
                            if not plvfmarkentry:
                                plvfmarkentry = "NA"
                            else:
                                plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                                lenth = len(plvfmarkentry.mark) - 1
                                plvfmark = plvfmarkentry.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(plvfmark).encode())
                                )
                                plvf_mark_dict = {
                                    "plvf_mark": decrypted_message.decode()
                                }

                                plvf_value = plvf_mark_dict["plvf_mark"]
                                finalmark_list = float(finalmark_list) + float(
                                    plvf_value
                                )
                            extre_vale = list(
                                filter(
                                    lambda x: x.get("course_code") == cours_code,
                                    externalmark_list,
                                )
                            )
                            gradecard = GradeCard.objects.filter(
                                digital_false_no=digi_mark
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                            plvf_gragdata = gradeserializer.data
                            if extre_vale:
                                extr_value_dict = extre_vale[0]
                                extr_value_dict["final"] += finalmark_list
                            else:
                                # print("hoiiiii",plvf_gragdata[0]["credit_point"])
                                finalmark_dict = {
                                    "final": finalmark_list,
                                    "course_name": cours_nme,
                                    "course_code": cours_code,
                                    "course_type": cours_type,
                                    "max_mark": ext_max_mark,
                                    "min_mark": ext_min_mark,
                                    "semesters":int(semesters),
                                    "credits":credits_extrl_,
                                    "semester_id":int(semester_id),
                                    "credit_point":plvf_gragdata[0]["credit_point"] if plvf_gragdata else "" ,
                                    "grade_point":plvf_gragdata[0]["grade_point"] if plvf_gragdata else "" ,
                                }
                            # (f"{finalmark_dict=}")
                            d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=d_f_no.digital_false_no,
                                status_id=ACTIVE_STATE,
                            )
                            # #f"{wth_hld=}")
                            if wth_hld:
                                finalmark_dict["externalstatus"] = False
                            else:
                                finalmark_dict["externalstatus"] = True
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=mark.digital_false_no.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    finalmark_dict["externalstatus"] = "Absent"
                            externalmark_list.append(finalmark_dict)
                        # -------- Grade card fetching -----------------------------------

                
                        not_attended_externals = (
                            DigitalFalseNumber.objects.select_related(
                                "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                            )
                            .filter(
                                id__in=digitfalsenum,
                                exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            )
                            .exclude(
                                id__in=attended_externals,
                            )
                            .exclude(
                                exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                    "Project/Dissertation ",
                                    "Practical",
                                    "Viva voce",
                                    "Field Practicum",
                                ],
                            )
                            .all()
                        )

                        for mark in not_attended_externals:
                            finalmark_list = 0
                            cours_nme = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                            )
                            cours_id = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.course.id
                            )
                            semesters = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                )
                            semester_id = (
                                        mark.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id
                            )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                cours_type=crs_type.course_type.id
                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_exr,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )

                            credits_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value_credits,
                                    )
                            )
                            gradecard = GradeCard.objects.filter(
                                digital_false_no__in=digitfalsenum
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                            plvf_gragdata = gradeserializer.data
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")
                            plvf_value = 0
                            finalmark_dict = {
                                "final": finalmark_list,
                                "course_name": cours_nme,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                                "semesters":int(semesters),
                                "semester_id":int(semester_id),
                                "externalstatus": "True",
                                "credits":credits_extrl_,
                                "credit_point":plvf_gragdata[0]["credit_point"],
                                "grade_point":plvf_gragdata[0]["grade_point"]
                            }

                        core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=cours_id,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        



                        externalmark_list.append(finalmark_dict)

                        digital_marks_list = []
                        falsenumbermark = FalseNumberMark.objects.filter(
                            digital_false_no_id__in=digitfalsenum
                        )
                        for false_mark in falsenumbermark:
                            # digi_mark=false_mark.digital_false_no
                            digital_marks_list.append(false_mark.digital_false_no)
                            # print(digital_marks_list,candidate_code,'digital_marks_list')
                        if falsenumbermark:
                            gradecard = GradeCard.objects.filter(
                                digital_false_no__in=digital_marks_list,status_id=48
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        else:
                            gradecard = GradeCard.objects.filter(
                                digital_false_no_id__in=digitfalsenum,status_id=48
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        grade_list = []
                        gragdata = gradeserializer.data
                        for grd in gragdata:
                            grade_list.append(
                                {
                                    "grade": grd["grade"],
                                    "grade_status": grd["status"],
                                    "grade_couser": grd["course_code"],
                                    "grade_course_type": grd["course_type"],
                                    "credit_point":grd["credit_point"],
                                    "grade_point":grd["grade_point"],
                                    "gpa":grd["gpa"],
                                    "total": grd["description"],
                                }
                            )

                        # ================================PLVF Grade Card Fetching===========================#
                        
                        plvf_marks_list = []
                        plvfmarks = PLVFMarkEntry.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
            
                        for plvfmark in plvfmarks:
                        # digi_mark=false_mark.digital_false_no
                            plvf_marks_list.append(plvfmark.digital_false_no)
                        if plvfmarks:
                            gradecard = GradeCard.objects.filter(
                                digital_false_no__in=plvf_marks_list
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        else:
                            gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        plvf_gragdata = gradeserializer.data
                        for grd in plvf_gragdata:
                            grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "total": grd["description"],
                                "grade_point":grd['grade_point'],
                                "credit_point":grd['credit_point'],
                            }
                        )
                        distinct_exam_ids = ExamRegistration.objects.filter(exam__id__in=exam_id_list).values('exam__id').distinct()
                        exmprgmsemeters = ExamRegistration.objects.filter(
                            exam__id__in=distinct_exam_ids,
                            student_semester__student_details=stud_det
                        ).order_by('exam__id', '-id').distinct('exam__id')
                        current_semester__list=[]
                        for semester_title in exmprgmsemeters:

                            current_semester = (
                                semester_title.student_semester.colg_batch_prgm_sem.prgm_semester.semester.title
                            )
                            current_semester__list.append(current_semester)
                        
                            prgm_id = semester_title.student_semester.colg_batch_prgm_sem.prgm_semester.programme.id
                    
                        prgmsem = (
                            ProgrammeSemester.objects.filter(programme=prgm_id)
                            .order_by("semester_id")
                            .last()
                        )
                        final_sem = prgmsem.semester.title
                        # condition checking current semester equal to final semester
                        sem_wise_mark = []
                        is_final_sem = False
                        sgpa_mark = []
                        course_pass = "PASSED"
                        # if final_sem in current_semester__list: 
                        #     print(True,'true')
                        #     cgpa_status = True
                        #     mark_dict_list = {"status": cgpa_status}

                        #     sgpa = SGPA.objects.filter(
                        #         student_semester__student_details__student__user_id=candidate,
                        #         student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        #     ).all()

                        #     # (f"{sgpa=}")
                        #     sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                        #     is_final_sem = True
                        #     sgpa_mark = list(sgpaserilizer.data)

                        #     failed_sgpa = list(
                        #         filter(lambda x: x.get("status") != 48, sgpa_mark)
                        #     )
                        #     if failed_sgpa != []:
                        #         course_pass = "FAILED"

                        #     sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))

                        #     sem_wise_courses =list(
                        #         StudentSemesterCourse.objects.filter(
                        #             student_semester__student_details__student__user_id=candidate,
                        #             prgm_sem_course__programme_semester__programme_id=prgm_id,
                        #         ).values(
                        #             course=F(
                        #                 "prgm_sem_course__course"
                        #             ),
                        #             semester=F(
                        #                 "student_semester__colg_batch_prgm_sem__prgm_semester__semester__title"
                        #             ),
                        #         )
                        #     )
                        #     sem_dic = {}

                        #     for sem_wise_course in sem_wise_courses:
                        #         semester = sem_wise_course.get("semester")
                        #         semester_id = sem_wise_course.get("semester_id")
                        #         course = sem_wise_course.get("course")

                        #         semester_courses = sem_dic.get(semester, [])

                        #         semester_courses.append(course)
                        #         sem_dic[semester] = semester_courses

                        #     for key, val in sem_dic.items():
                        #         crs_temp = (
                        #                 CourseParamsValue.objects.filter(
                        #                     course_id__in=val,
                        #                     course_parms_programme_type__course_parms__title__in=[
                        #                         "Internal Marks",
                        #                         "External Marks",
                        #                     ],
                        #                     course_parms_programme_type__programme_type_id=prgm_type_id,
                        #                 )
                        #                 .values("course__code")
                        #                 .order_by("course__code")
                        #                 .annotate(
                        #                     mrk_flt=Cast(
                        #                         "course_parmas_value", FloatField()
                        #                     )
                        #                 )
                        #                 .aggregate(max_mark=Sum("mrk_flt"))
                        #             )


                        #         course_temp_esa = (
                        #             CourseParamsValue.objects.filter(
                        #                 course_id__in=val,
                        #                 course_parms_programme_type__course_parms__title__in=[
                        #                     "Course Pass Minimum",
                        #                 ],
                        #                 course_parms_programme_type__programme_type_id=prgm_type_id,
                        #             )
                        #             .values("course__code")
                        #             .order_by("course__code")
                        #             .annotate(
                        #                 mrk_flt=Cast(
                        #                     "course_parmas_value", FloatField()
                        #                 )
                        #             )
                        #             .aggregate(min_mark=Sum("mrk_flt"))
                        #         )

                        #         course_temp_credits = (
                        #             CourseParamsValue.objects.filter(
                        #                 course_id__in=val,
                        #                 course_parms_programme_type__course_parms__title__in=[
                        #                     "Credits",
                        #                 ],
                        #                 course_parms_programme_type__programme_type_id=prgm_type_id,
                        #             )
                        #             .values("course__code")
                        #             .order_by("course__code")
                        #             .annotate(
                        #                 mrk_flt=Cast(
                        #                     "course_parmas_value", FloatField()
                        #                 )
                        #             )
                        #             .aggregate(credits=Sum("mrk_flt"))
                        #         )


                        #         tmp_dict = {}
                        #         tmp_lst = list(
                        #             filter(
                        #                 lambda x: x.get("semester") == key,sgpa_mark
                        #             )
                        #         )
                        #         if tmp_lst:
                        #             tmp_dict = tmp_lst[0]
                        #             tmp_dict["max_mark"] = crs_temp["max_mark"]
                        #             tmp_dict["credits"] = course_temp_credits["credits"]
                        #             tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                        #             mark_dict_list = {
                        #                 "status": cgpa_status,
                        #                 "sgpa_mark": sgpa_mark,
                        #             }
                        # else :
                        cgpa_status = False

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__semester_id__in=examsem_list,
                        )
                        sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                        prgm_sem_id_list=[]
                        for prgmsem in sgpaserilizer.data:
                            prgm_sem_id_list.append(prgmsem['prgm_sem_id'])
                        is_final_sem = False

                        sgpa_mark = list(sgpaserilizer.data)
                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))
                        mark_dict_list = {
                            "status": cgpa_status,
                            "sgpa_mark": sgpa_mark,
                        }


                        external_data = []
                        new_data = []
                        finalmarkdata = []
                        exam_datas=[]
                        for exmprgmsemeter in exmprgmsemeters :
                            exam_datas.append(
                                {

                                "exam_name":exmprgmsemeter.exam.title ,
                                "exam_code":exmprgmsemeter.exam.code ,
                                "exam_year":exmprgmsemeter.exam.year,
                                "exam_months":exmprgmsemeter.exam.month,
                                "semester_id" :exmprgmsemeter.student_semester.colg_batch_prgm_sem.prgm_semester.semester.id,
                                "semester": current_semester 

                                }

                                )
                        if len(externalmark_list) > 0:
                            course_codes = set()
                            for ext in externalmark_list:
                                for inte in internalmark_list:
                                    if ext["course_code"] == inte["course_code"]:
                                        x = float(ext["final"]) + float(inte["intern"])
                                        external_data.append(
                                            {
                                                "externalstatus": ext[
                                                    "externalstatus"
                                                ],
                                                "course_name": inte["course_name"],
                                                "total": x,
                                                "intern": inte["intern"],
                                                "intern_max": inte.get("max_mark"),
                                                "final": ext["final"],
                                                "external_max": ext.get("max_mark"),
                                                "external_min": ext.get("min_mark"),
                                                "coure": inte["course_code"],
                                                "credits": inte["credits"],
                                                "semesters":inte["semesters"],
                                                "semester_id":inte["semester_id"],
                                                "course_type": inte["course_type"],
                                                "credits":ext.get("credits"),
                                            }
                                        )
                                    else:
                                        # "in else")
                                        if inte["course_type"] == 13:
                                            # f"{inte=}")
                                            # f"{ext=}")

                                            crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title=
                                                    "Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            
                                            
                                            )
                                                )
                                 
                                
                                            intern_max = "-"
                                            intern_min = "="
                                            if crs:
                                                intern_max = crs[0].get("mrk_flt")
                                            # f"{intern_max=}")
                                            x = float(inte["intern"])
                                            external_data.append(
                                                {
                                                    "externalstatus": True,
                                                    "course_name": inte["course_name"],
                                                    "total": x,
                                                    "intern": inte["intern"],
                                                    "intern_max": intern_max,
                                                    "final": "-",
                                                    "external_max": "-",
                                                    "external_min": "-",
                                                    "credits": inte["credits"],
                                                    "coure": inte["course_code"],
                                                    "course_type": inte["course_type"],
                                                }
                                            )
                                  
                            
                            graderesultstatr = []
                            # f"{external_data=}")
                            graded_courses = set(
                                map(lambda x: x.get("grade_couser"), grade_list)
                            )
                            ungraded_courses = list(
                                filter(
                                    lambda x: x.get("coure") not in graded_courses,
                                    external_data,
                                )
                            )

                            for i in grade_list:
                                for j in external_data:
                                    if i["grade_couser"] == j["coure"]:
                                        graderesultstatr.append(i["grade_status"])
                                        if j["coure"] not in course_codes:
                                            lenth = len(i["total"]) - 1
                                            plvfmark = i["total"][2:lenth]
                                            decrypted_message = f_mark.decrypt(
                                                (str(plvfmark).encode())
                                            )

                                            new_data.append(
                                                {
                                                    "externalstatus": j[
                                                        "externalstatus"
                                                    ],
                                                    "final": j["final"],
                                                    "external_max": j.get(
                                                        "external_max"
                                                    ),
                                                    "external_min": j.get(
                                                        "external_min"
                                                    ),
                                                    "course_name": j["course_name"],
                                                    "course_code": j["coure"],  
                                                    "course_type": j["course_type"],
                                                    "gradestatus": i["grade_status"],
                                                    "total": decrypted_message.decode(),
                                                    "grade": i["grade"],
                                                    "intern": j["intern"],
                                                    "semesters":j["semesters"],
                                                    "semester_id":j["semester_id"],
                                                    "credit_point":i['credit_point'],
                                                    "grade_point":i['grade_point']
                                                }
                                            )
                                        course_codes.add(j["coure"])
                                    if j["course_type"] == 13:
                                        if j["coure"] not in course_codes:
                                            crs = (
                                                CourseParamsValue.objects.filter(
                                                    course__code=inte.get(
                                                        "course_code"
                                                    ),
                                                    course_parms_programme_type__course_parms__title="Internal Marks",
                                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                                )
                                                .values("course__code")
                                                .order_by("course__code")
                                                .annotate(
                                                    mrk_flt=Cast(
                                                        "course_parmas_value",
                                                        FloatField(),
                                                    )
                                                )
                                               
                                            )

                                            intern_max = "-"
                                            intern_min = "="
                                            if crs:
                                                intern_max = crs[0].get("mrk_flt")
                                            # f"{intern_max=}")

                                            new_data.append(
                                                {
                                                    "externalstatus": j[
                                                        "externalstatus"
                                                    ],
                                                    "final": j["final"],
                                                    "external_max": "-",
                                                    "external_min": "-",
                                                    "internal_max": j['intern_max'],
                                                    "course_name": j["course_name"],
                                                    "course_code": j["coure"],
                                                    "course_type": j["course_type"],
                                                    "gradestatus": "PASS",
                                                    "total": j["total"],
                                                    "grade": "",
                                                    "grade_point":i['grade_point'],
                                                    "intern": j["intern"],
                                                    # "credits":i['credit'],
                                                    "credit_point":i['credit_point']
                                                }
                                            )
                                        course_codes.add(j["coure"])

                                for j in ungraded_courses:
                                
                                    if j["final"] == 0 :
                                        total_maark=0
                                    else :
                                        total_maark = decrypted_message.decode(),

                                    new_data.append(
                                        {
                                            "externalstatus": j["externalstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": j["course_name"],
                                            "course_code": j["coure"],
                                            "course_type": j["course_type"],
                                            "gradestatus": i["grade_status"],
                                            "total":total_maark,
                                            "grade": "FAIL",
                                            "grade_point":i['grade_point'],
                                            "credits":j['credits'],
                                            "credit_point":i['credit_point'],
                                            "intern": j["intern"],
                                        }
                                    )
                                    course_codes.add(j["coure"])

                        else :
                            is_pass = False
                            is_with_hld = not (
                                all(
                                    map(
                                        lambda x: (x.get("externalstatus")),
                                        externalmark_list,
                                    )
                                )
                            )
                            # #f"{is_with_hld=}")
                            finalmarkdata.sort(key=lambda x: x.get("course_code"))
                            data = {
                                "candidate_name": fullname,
                                "candidate_code": candidate_code,
                                "user": candidate,
                                "programme_name": prgm_name,
                                "semester": current_semester,
                                "is_final_sem": is_final_sem,
                                "intern_mark": internalmark_list,
                                "internal_data": finalmarkdata,
                                "sgpa_list": mark_dict_list,
                                "internalmark_list2": internalmark_list2,
                                "exam_data": exam_datas,
                                "grade_list": grade_list,
                                "externalmark_list": externalmark_list,
                                "ca_awarded": 0,
                                "ca_max": 0,
                                "ca_min": 0,
                                "esa_awarded": 0,
                                "esa_max": 0,
                                "esa_min": 0,
                                "total_awarded": 0,
                                "total_max": 0,
                                "total_min": 0,
                                "result_status": "WITH HELD"
                                if is_with_hld
                                else "PASSED"
                                if is_pass
                                else (
                                    "FAILED"
                                    if (len(finalmarkdata) > 0)
                                    else "EXTERNL MARK ENTRY EMPTY"
                                ),
                                "semester_marks": sem_wise_mark,
                                "grand_total": 0,
                                "generation_status": generation_status,
                                "exam_reg": exam_reg.id,
                                "verify": encrypted_message,
                                "sign": sign,
                                "gen_date": date_gen,
                                "course_pass": "FAILED"
                                # "apprvl_date": signed_date,
                            }
                            # #f"{internalmark_list=}")
                            for inte in internalmark_list:
                                # (f"{inte=}")
                                # #"III")
                                external_data.append(
                                    {
                                        "externalstatus": "ABSENT",
                                        "course_name": inte["course_name"],
                                        "total": "-",
                                        "intern": inte["intern"],
                                        "intern_max": inte.get("max_mark"),
                                        "final": "-",
                                        "external_max": "-",
                                        "external_min": "-",
                                        "max_mark": "-",
                                        "coure": inte["course_code"],
                                        "course_type": inte["course_type"],
                                        "semesters":inte["semesters"]
                                    }
                                )
                            graderesultstatr = []
                            # f"{external_data=}")
                            for j in external_data:
                                # "herre...")
                                new_data.append(
                                    {
                                        "user": int(request.user.id),
                                        "externalstatus": j["externalstatus"],
                                        "final": j["final"],
                                        "external_max": j.get("external_max"),
                                        "external_min": j.get("external_min"),
                                        "course_name": j["course_name"],
                                        "course_code": j["coure"],
                                        "course_type": j["course_type"],
                                        "gradestatus": "ABSENT",
                                        "total": j["total"],
                                        "grade": "ABSENT",
                                        "intern": j["intern"],
                                        "semesters":j["semesters"],
                                        "semester_id":j["semester_id"],
                                    }
                                )

                        finalmarkdata = []
                        coursecodeslist = set()
                        # Course Pass Minimum
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="Course Pass Minimum",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(min_mark=Sum("mrk_flt"))
                        )
                        crs_prms_credits = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast(
                                "course_parmas_value", FloatField()
                            )
                        )
                        .annotate(credits=Sum("mrk_flt"))
                        )
                        # (f"{internalmark_list=}")
                        # f"{new_data=}")
                        for i in internalmark_list:
                            for j in new_data:
                                if i["course_code"] == j["course_code"]:
                                    # ("TTTT")
                                    crs_extrl_ = tuple(
                                        filter(
                                            lambda x: x.get("course__code")
                                            == i["course_code"],
                                            crs_prms_value,
                                        )
                                    )
                                    crs_min_mark = 0
                                    if crs_extrl_:
                                        crs_min_mark = crs_extrl_[0].get("min_mark")
                                    crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                    crs_credits = 0
                                    if crs_credits_extrl_:
                                        crs_credits = crs_credits_extrl_[0].get("credits")


                                    if i["course_code"] not in coursecodeslist:
                                        finalmarkdata.append(
                                            {
                                                "externalstatus": i["internstatus"],
                                                "final": j["final"],
                                                "external_max": j.get("external_max"),
                                                "external_min": j.get("external_min"),
                                                "course_name": i["course_name"],
                                                "course_code": i["course_code"],
                                                "course_type": i["course_type"],
                                                "gradestatus": j["gradestatus"],
                                                "credit_point":j['credit_point'],
                                                "semesters":i["semesters"],
                                                "semester_id":i["semester_id"],
                                                "grade_point":j['grade_point'],
                                                "total": j["total"],
                                                "grade": j["grade"],
                                                "intern": i["intern"],
                                                "intern_max": i.get("max_mark")
                                                if i.get("course_type") != 13
                                                else j.get("internal_max"),
                                                "course_min": crs_min_mark,
                                                "credits": crs_credits
                                                if i.get("course_type") != 13
                                                else i.get("credits")
                                            }
                                        )
                                        coursecodeslist.add(i["course_code"])
                        for i in internalmark_list:
                            # print(i,'internamiiii')
                            for j in new_data:
                                # print(j,'newdaaataa')
                                if i["course_code"] != j["course_code"]:
                                    # ("TTTT")
                                    crs_extrl_ = tuple(
                                        filter(
                                            lambda x: x.get("course__code")
                                            == i["course_code"],
                                            crs_prms_value,
                                        )
                                    )
                                    crs_min_mark = 0
                                    if crs_extrl_:
                                        crs_min_mark = crs_extrl_[0].get("min_mark")

                                    crs_credits_extrl_ = tuple(
                                                    filter(
                                                        lambda x: x.get("course__code")
                                                        == i["course_code"],
                                                        crs_prms_credits,
                                                    )
                                                )
                                    crs_credits = 0
                                    if crs_credits_extrl_:
                                        crs_credits = crs_credits_extrl_[0].get("credits")

                                    if i["course_code"] not in coursecodeslist:
                                        finalmarkdata.append(
                                            {
                                                "externalstatus": i["internstatus"],
                                                "final": j["final"],
                                                "external_max": j.get("external_max"),
                                                "external_min": j.get("external_min"),
                                                "course_name": i["course_name"],
                                                "course_code": i["course_code"],
                                                "course_type": i["course_type"],
                                                "semesters":i["semesters"],
                                                "semester_id":i["semester_id"],
                                                "gradestatus": j["gradestatus"],
                                                "total": j["total"],
                                                "grade": j["grade"],
                                                "intern": i["intern"],
                                                "credit_point":j['credit_point'],
                                                "grade_point":j['grade_point'],
                                                "intern_max": i.get("max_mark")
                                                if i.get("course_type") != 13
                                                else j.get("internal_max"),
                                                "course_min": crs_min_mark,
                                                "credits": crs_credits
                                                if i.get("course_type") != 13
                                                else i.get("credits")

                                            }
                                        )
                                        print("heloooooooooooooooooo")
                                        coursecodeslist.add(i["course_code"])
                        for i in internalmark_list:
                            for j in new_data:
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == j["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")


                                if i["course_code"] not in coursecodeslist:
                                    if i["course_type"] == 13:
                                        grades = ""
                                        gradestatus = "PASS"
                                    else:
                                        print(i['intern'],'internns')
                                        percentage = (int(i["intern"]) / 100) * 100
                                        gpoints = percentage / 10

                                        if gpoints >= 9.0:
                                            grades = "A+"
                                        if gpoints >= 8.0 and gpoints < 9.0:
                                            grades = "A"
                                        if gpoints >= 7.0 and gpoints < 8.0:
                                            grades = "B"
                                        if gpoints >= 6.0 and gpoints < 7.0:
                                            grades = "C"
                                        if gpoints >= 5.0 and gpoints < 6.0:
                                            grades = "D"
                                        if gpoints >= 4.0 and gpoints < 5.0:
                                            grades = "E"
                                        if gpoints < 4.0:
                                            grades = "F"
                                        if (int(i["intern"]) / 100) * 100 >= 50:
                                            gradestatus = "PASS"
                                        else:
                                            print(course_codes,'course codeeeeee')
                                            gradestatus = "FAIL"

                                        finalmarkdata.append(
                                            {
                                                "externalstatus": i["internstatus"],
                                                "final": "-",
                                                "external_max": "-",
                                                "external_min": "-",
                                                "course_name": i["course_name"],
                                                "course_code": i["course_code"],
                                                "course_type": i["course_type"],
                                                "semesters":i["semesters"],
                                                "semester_id":i["semester_id"],
                                                "gradestatus": gradestatus,
                                                "total": i["intern"],
                                                "grade": grades,
                                                "intern": i["intern"],
                                                "intern_max": i.get("max_mark"),
                                                "course_min": crs_min_mark,
                                                "credits":i["credits"],
                                                "grade_point":j['grade_point'],
                                            }
                                        )
                                        coursecodeslist.add(i["course_code"])



                        ca_awarded = 0.0
                        ca_max=0.0
                        ca_min = 0.0

                        esa_awarded = 0.0
                        esa_max=0.0
                        esa_min=0.0 

                        total_awarded = 0.0
                        total_max=0.0
                        total_min=0.0
                        total_previous=0.0
                    

                        for mrk_ in sgpa_mark:
                            if mrk_.get("semester"):
                                if (mrk_.get("semester") != current_semester) and (
                                    mrk_.get("total") != ""
                                ):
                                    total_previous += float(mrk_.get("total"))
                        # f"{externalmark_list=}")

                        for digi in digis:
                            is_pass = False
                            digi_false = digi.id
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id):
                                cours_type=crs_type.course_type.id
                            # cours_type = (
                            #     digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                            # )

                            # f"{cours_type=}")
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_false
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0
                                # with open("pvt_key_me.pem", "r") as privatefile:
                                #     private_key = privatefile.read()

                                # f = Fernet(private_key.encode())

                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                                plvffinalmark_list = float(plvffinalmark_list) + float(
                                    stud_grc_value
                                )
                            # ------------------------------PLVF Mark Decryptions--------------------------#
                            cours_name = (
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                            )
                            # cours_type = (
                            #     digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                            # )
                            semesters=(
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                )
                            semester_id=(
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id
                                )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id):
                                
                                
                                # print(semester_id,crs_type.course_type_id.id)
                                cours_type=crs_type.course_type.id
                            # print(semester_id,cours_type,'sem_crs')

                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            plvf_value = 0.0  # plvf_mark_dict["plvf_mark"]
                            plvffinalmark_list = 0.0

                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark", 0.0)

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")

                            plvffinalmark_dict = {
                                "final": plvffinalmark_list,
                                "course_name": cours_name,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                                "semesters":semesters,
                                "semester_id":semester_id,
                                "grade_status": "ABSENT",
                            }
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=digi.id,
                                status_id=ACTIVE_STATE,
                            )
                            # f"plvf{wth_hld=}")
                            if wth_hld:
                                plvffinalmark_dict["externalstatus"] = False
                            else:
                                plvffinalmark_dict["externalstatus"] = True
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=digi.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    plvffinalmark_dict["externalstatus"] = "Absent"
                            externalmark_list.append(plvffinalmark_dict)
                        # "Y")
                        # f"{externalmark_list=}")

                        for extr_mrk in externalmark_list:
                            # f"{extr_mrk=}")
                            temp_ex = list(
                                filter(
                                    lambda x: x.get("course_code")
                                    == extr_mrk.get("course_code"),
                                    finalmarkdata,
                                )
                            )
                            # print(temp_ex,'temp_ex')
                            if temp_ex == []:
                                finalmarkdata.append(
                                    {
                                        "externalstatus": "True",
                                        "final": extr_mrk.get("final", "-"),
                                        "external_max": extr_mrk.get("max_mark", "-"),
                                        "external_min": extr_mrk.get("min_mark", "-"),
                                        "course_name": extr_mrk.get(
                                            "course_name", "-"
                                        ),
                                        "course_code": extr_mrk.get(
                                            "course_code", "-"
                                        ),
                                        "semesters" : extr_mrk.get(
                                            "semesters", "-"
                                        ),
                                        "semester_id" : extr_mrk.get(
                                            "semester_id", "-"
                                        ),
                                        "course_type": extr_mrk.get("course_type"),
                                        "gradestatus": "PASS"
                                        if extr_mrk.get("final", -1)
                                        >= extr_mrk.get("min_mark", "0")
                                        else "FAIL",
                                        "total": extr_mrk.get("final", "-"),
                                        "grade":extr_mrk.get("grade", "-"),
                                        "intern": extr_mrk.get("intern", "-"),
                                        "grade_point":extr_mrk.get("grade_point", "-"),
                                        "credit_point": extr_mrk.get("credit_point", "-"),
                                        "intern": extr_mrk.get("intern", "-"),
                                        "intern_max":extr_mrk.get("intern_max", "-"),
                                        "course_min": extr_mrk.get("min_mark", "-"),
                                        "credits": extr_mrk.get("credits", "-")
                                    }
                                )

                        plvf_course_types = {15,16}
                        plvf_courses_list = list(
                            filter(
                                lambda x: x.get("course_type") in plvf_course_types,
                                finalmarkdata,
                            )
                        )
                        plvf_pass = (
                            len(plvf_courses_list) > 0
                            and len(
                                list(
                                    filter(
                                        lambda x: (x.get("gradestatus") != "PASS"),
                                        plvf_courses_list,
                                    )
                                )
                            )
                            == 0
                        )

                        for mrk in finalmarkdata:
                            # (f"{is_pass=}")
                            # (f"{mrk.get('externalstatus')=}")
                            is_pass = is_pass and (mrk.get("gradestatus") == "PASS")
                            intern_ = mrk.get("intern", 0.0)
                            intern_max = mrk.get("intern_max", 0.0)

                            intern_min = mrk.get("intern_min", 0.0)
                            if intern_ != "-":
                                ca_awarded += intern_
                            if intern_max != "-":
                                # intern_max)
                                ca_max += intern_max
                            if intern_min != "-":
                                ca_min += intern_min

                            if mrk.get("final") == "-":
                                esa_awarded += 0.0
                                if mrk.get("grade") == "ABSENT":
                                    mrk["final"] = "AB"
                            else:
                                esa_awarded += mrk.get("final", 0.0)
                            if (
                                mrk.get("external_max", "-") == "-"
                                or mrk.get("external_max") is None
                            ):
                                esa_max += 0.0
                            else:
                                esa_max += mrk.get("external_max", 0)

                            if mrk.get("external_min") == "-":
                                esa_min += 0.0
                            else:
                                esa_min += mrk.get("external_min")

                            if mrk.get("total") == "-":
                                total_awarded += 0.0
                            else:
                                total_awarded +=0
                            if mrk.get("external_max") == "-":
                                if mrk.get("intern_max") == "-":
                                    total_max += 0.0
                                else:
                                    total_max += mrk.get("intern_max")
                            else:
                                if mrk.get("intern_max") == "-":
                                    if mrk.get("external_max") is None:
                                        total_max += 0
                                    else:
                                        total_max += mrk.get("external_max")
                                else:
                                    total_max += mrk.get("external_max") + mrk.get(
                                        "intern_max"
                                    )
                            if mrk.get("course_min") == "-":
                                total_min += 0.0
                            else:
                                total_min += mrk.get("course_min")

                            # #f"{total_min=}")
                            # #f"{mrk.get('intern_min')=}")
                            # #f"{mrk.get('external_min')=}")
                            if mrk.get("external_min") == 0.0:
                                mrk["external_min"] = "-"

                            if mrk.get("course_min") == 0.0:
                                mrk["course_min"] = "-"

                            if mrk.get("final") == 0.0:
                                mrk["final"] = "AB"

                            if mrk.get("external_max") == 0.0:
                                mrk["external_max"] = "-"
                            if mrk.get("total") == 0.0:
                                mrk["total"] = "-"
                            if mrk.get("total_min") == 0.0:
                                mrk["total_min"] = "-"
                            if mrk.get("total_max") == 0.0:
                                mrk["total_max"] = "-"

                        if (ca_min == 0.0) or (ca_min == 0):
                            ca_min = "-"
                        if (esa_min == 0.0) or (esa_min == 0):
                            esa_min = "-"

                        if course_pass == "PASSED":
                            grand_total = total_previous + total_awarded
                        else:
                            grand_total = total_awarded

                        # #f"{externalmark_list=}")

                        is_with_hld = not (
                            all(
                                map(
                                    lambda x: (x.get("externalstatus")),
                                    externalmark_list,
                                )
                            )
                        )
                        
                        finalmarkdata.sort(key=lambda x: x.get("course_code"))
                        filtered_courses = filter(lambda course: course['course_type'] == 13, finalmarkdata)
                        # Convert the filtered_courses to a list if needed
                        filtered_courses = list(filtered_courses)
                        
                        #print(filtered_courses,'FILTERED')
                        for course in filtered_courses:
                            prg_type=prgm_type_id
                            prg_grp=prg_grp_id
                            prg_class=prg_class_id
                            ca=course["intern"]
                            totalec=course["intern_max"]
                       

                            gpoint=find_gpa_bed(prg_type, prg_grp, prg_class, ca, totalec)
                            course["grade_point"]=gpoint
                            course["credit_point"] = round(gpoint * course['credits'], 2)
                            ug_grade=find_grade_ug(prg_type,prg_grp,prg_class,gpoint)
                            course["grade"]=ug_grade
                        attendance_up_list=[]
                        attendance_upload = AttendanceUpload.objects.filter(colg_batch_prgm__college_programm__college_department__college__id=clg_id,prgm_semester__id__in=prgm_sem_id_list)
                        for upload in attendance_upload:
                            attendance_up_list.append(upload.id)
                        attendance_clg_wrk_days=AttendanceCollegeWorkingDays.objects.filter(attendance__id__in=attendance_up_list)
                        student_attandances=AttendanceStudents.objects.filter(attendance_colg_working_day__id__in=[attndclgid.id for attndclgid in attendance_clg_wrk_days ],student__user__id=candidate)
                        attendgradelist=[]
                        for student_attandance in student_attandances :
                            no_of_days_prsnt=student_attandance.no_of_days_present
                            percentage_std = student_attandance.percentage
                            sem_id=student_attandance.attendance_colg_working_day.attendance.prgm_semester.semester.id
                            attnd_grade=find_attendance_grade(percentage_std)
                            attendgradelist.append(sem_id)
                            attendgradelist.append(attnd_grade)
                        reformatted_data = []
                        for i in range(0, len(attendgradelist), 2):
                            semester_id = attendgradelist[i]
                            grade = attendgradelist[i + 1]
                            data_dict = {'semester_id': semester_id, 'attendgrade': grade}
                            reformatted_data.append(data_dict)
                        data = {
                            "candidate_name": fullname,
                            "candidate_code": candidate_code,
                            "user": candidate,
                            "programme_name": prgm_name,
                            "programme_class_id": prg_class_id,
                            "programme_code":prgm_code,
                            "programme_class_name":prg_class_name,
                            "semester": current_semester,
                            "is_final_sem": is_final_sem,
                            "intern_mark": internalmark_list,
                            # "res_abs":res_abs,
                            "internal_data": sorted(finalmarkdata, key=lambda x: x['semester_id']),
                            "last_exam_year":last_exam_year,
                            "last_exam_month":last_exam_month,
                            "sgpa_list": mark_dict_list,
                            "internalmark_list2": internalmark_list2,

                            "exam_data": sorted(exam_datas, key=lambda x: x['semester_id']),
                            "grade_list": grade_list,
                            "externalmark_list": externalmark_list,
                            "ca_awarded": ca_awarded,
                            "ca_max": ca_max,
                            "ca_min": ca_min,
                            "esa_awarded": esa_awarded,
                            "esa_max": esa_max,
                            "esa_min": esa_min,
                            "total_awarded": total_awarded,
                            "total_max": total_max,
                            "total_min": total_min,
                            "result_status": "WITH HELD"
                            if is_with_hld
                            else "PASSED"
                            if is_pass
                            else "PASSED IN PRACTICAL ONLY"
                            if plvf_pass
                            else (
                                "FAILED"
                                if (len(finalmarkdata) > 0)
                                else "EXTERNL MARK ENTRY EMPTY"
                            ),
                            "semester_marks": sem_wise_mark,
                            "grand_total": int(grand_total+0.5)
                            if is_final_sem
                            else grand_total,
                            "generation_status": generation_status,
                            "exam_reg": exam_reg.id,
                            "verify": encrypted_message,
                            "sign": sign,
                            "gen_date": date_gen,
                            "course_pass": course_pass,
                            "attenddancegrade":reformatted_data,
                            # "apprvl_date": signed_date,
                        }
                        # print(data,'data')

                        # ("UUFGGFG")

                        # (f"{finalmarkdata=}")

                        # #json.dumps(data, indent=4))

                        complete_data.append(data)

                        complete_data = list(unique_everseen(complete_data))
                        print("beeeeeeeeeeeeeeeeeeeeeeeeedddddddddddddddddd")
                    else :
                        sgpa_mrk = SGPA.objects.filter(
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            student_semester__student_details=stud_det,
                        ).values_list("sgpa", flat=True)

                        internalmark_list = []
                        internalmark_list2 = []
                        examregcousr = ExamRegistrationCourseMapper.objects.filter(
                        # exam_registration__in=examreg,
                        student_semester_course__in=std_sem_crs,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                        ).distinct()
                        digitfalsenum = set(
                        DigitalFalseNumber.objects.filter(
                            exam_registration_course__in=examregcousr
                        ).values_list("id", flat=True)
                        )
                        examid=ExamRegistration.objects.filter(student_semester__id__in=set(student_semester_list)).distinct()
                        for examreg in examid :
                            exam_id_list.append(examreg.exam.id)
                        exmprgmsemeters = ExamProgrammeSemesterMapping.objects.filter(
                            exam__in=exam_id_list
                        # programme_semester__semester__in=set(student_semester_list)
                        )

                        for exmprgmsemeter in exmprgmsemeters:
                            examsem_list.append(exmprgmsemeter.programme_semester.semester.id)
                            examprgm_id.append(exmprgmsemeter.programme_semester.programme.id)

                        result_gen_status=ResultGenerationStatus.objects.filter(exam__id__in=exam_id_list).distinct()
                        for result_gen in result_gen_status:
                            result_gen_status_list.append(result_gen.id)
                        data_col_list.append(
                        {
                            "programme_type" : prgm_type_id,
                            "programme_group" : prg_grp_id,
                            "programme_class" : prg_class_id,
                            "programme" :  request.data.get("prgm"),
                            "res_gen_status" : result_gen_status_list,
                            "candidate_code" : candidate_code
                        }
                        )
                        converted_data = {
                        "programme_type": [str(data_col_list[0]['programme_type'])],
                        "programme_group": [str(data_col_list[0]['programme_group'])],
                        "programme_class": [str(data_col_list[0]['programme_class'])],
                        "programme": [str(int(data_col_list[0]['programme']) )],  # Adding 2 to 'programme' as per your example
                        "res_gen_status": [str(item) for item in sorted(data_col_list[0]['res_gen_status'])],
                        "candidate_code":[str(data_col_list[0]['candidate_code'])],
                        # Sorting the list and converting to string
                        }
                        input_data = str(converted_data).replace("'", '"')
                        # print(input_data,'input')
                        params = config_uat2()
                        conn = psycopg2.connect(**params)
                        cur = conn.cursor()
                        cur.execute("CALL uok.find_ccpa_new_gen_ug_proc(%s,%s);",[input_data,'result'])      
                        cur2 = conn.cursor('result')
                        result = cur2.fetchall()
                        res_abs=[x[0] for x in result]
                        # print(res_abs,'res_abs')
                    

                        internalmark = (
                        StudentSemesterCourseInternalMark.objects.select_related(
                            "student_semester_course",
                            "student_semester_course__prgm_sem_course",
                            "student_semester_course__prgm_sem_course__course",
                            "student_semester_course__prgm_sem_course__course__course_type",
                        )
                        .filter(
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                            student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id__in=examsem_list,
                            student_semester_course__student_semester__in=set(student_semester_list),
                        )
                        .all()
                        .order_by(
                            "student_semester_course__prgm_sem_course__course_order"
                        )
                        )

                        courses = set(
                            (
                                examregcousr.select_related(
                                    "student_semester_course__prgm_sem_course"
                                )
                                .all()
                                .values_list(
                                    "student_semester_course__prgm_sem_course__course__id",
                                    flat=True,
                                )
                            )
                        )
            
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="Internal Marks",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(max_mark=Sum("mrk_flt"))
                        )
                    
                        type_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        # print(crs_prms_value,'crs_prms_value')
                        grade_card=GradeCard.objects.filter(digital_false_no__in=digitfalsenum,status_id=48)
                        # print(grade_card,'gradecard',candidate_code)
                        gradecard_ser=GradeCardSerializer(grade_card,many=True).data
                        for intern in internalmark:
                            core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=intern.student_semester_course.prgm_sem_course.course.id,
                                    course__course_type=13,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        
                            cours_cred = None 
                            prgm_sem_value_type=None
                            prgm_sem_value = (
                                ProgrammeSemesterCourseType.objects.filter(
                                    comments=intern.student_semester_course.prgm_sem_course.course.code,
                                    programme_course_semester__programme_semester__programme__programme_type__id = prgm_type_id,
                                )
                                .values("comments","course_type_id")
                                .order_by("comments")
                            
                            ).distinct()
                            # print(prgm_sem_value,'prgm_sem_value')
                            for core in core_credit:
                                cours_cred = core['credits'] 
                            for core in core_credit:
                                cours_cred = core['credits']
                            cours_name = (
                                intern.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                intern.student_semester_course.prgm_sem_course.course.code
                            )
                            # cours_type = (
                            #     intern.student_semester_course.prgm_sem_course.course.course_type.id
                            # )
                            semesters = (
                                intern.student_semester_course.prgm_sem_course.programme_semester.semester.title
                            )
                            semester_id = (
                                intern.student_semester_course.prgm_sem_course.programme_semester.semester.id
                            )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                # print(semester_id,crs_type.course_type_id.id,'sem_crs')
                                cours_type=crs_type.course_type.id
                            # (f"{cours_code=}")
                            # print(cours_type,'cours_type')
                            intrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            credit_val = list(
                                filter(
                                    lambda x: x.get("credits") == credits,
                                    internalmark_list,
                                )
                            )
                        # print(credit_val,'vaal')
                        # f"{cours_code=}")
                        # f"{intrl_=}")
                            cours_type = (
                                intern.student_semester_course.prgm_sem_course.course.course_type.id
                            )
                        # f"{cours_code=}")
                        # f"{intrl_=}")
                            max_mark = 0
                            if intrl_:
                                max_mark = intrl_[0].get("max_mark")

                            if intern:
                                # ("intern enteered")

                                lenth = len(intern.internal_mark) - 1
                                myStr = intern.internal_mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(myStr).encode())
                                )
                                internal_mark_dict = {
                                    "internal_mark": decrypted_message.decode()
                                }

                                intrr_value = internal_mark_dict["internal_mark"]
                                inter = float(intrr_value)
                                intrr_vale = list(
                                    filter(
                                        lambda x: x.get("course_code") == cours_code,
                                        internalmark_list,
                                    )
                                )
                                if intrr_vale:
                                    inter_value_dict = intrr_vale[0]
                                    inter_value_dict["intern"] += inter

                                else:
                                    for core in core_credit :
                                    # print(core['credits'],'crr')
                                        creditt=core['credits']
                                    # print(creditt,'coreeeee')
                                        internalmark_list.append
                                    internalmark_list.append(
                                        {
                                            "intern": inter,
                                            "course_name": cours_name,
                                            "course_code": cours_code,
                                            "course_type": cours_type,
                                            "internstatus": "True",
                                            "max_mark": max_mark,
                                            "credits":cours_cred,
                                            "semesters":int(semesters),
                                            "semester_id":int(semester_id)
                                        }
                                    )
                                    internalmark_list2.append(
                                        {
                                            "intern": inter,
                                            "course_name": cours_name,
                                            "course_code": cours_code,
                                            "course_type": cours_type,
                                            "internstatus": "True",
                                            "max_mark": max_mark,
                                            "credits":cours_cred,
                                            "semesters":int(semesters),
                                            "semester_id":int(semester_id)
                                        }
                                    )

                            else:
                                intrr_value = {
                                    "intrr_value": "NA",
                                    "internstatus": "False",
                                }
                                internalmark_list.append(internal_mark_dict)

                        # print(internalmark_list,'internalmark_list')
                        externalmark_list = []
                        # ==============PLVF Mark ===========================#
                        # print(candidate,'candidate')
                        # print(digitfalsenum,'digitfalsenum')
                        plvfmarkentry = PLVFMarkEntry.objects.filter(
                            digital_false_no_id__in=digitfalsenum,
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                        )
                        attended_plvf = set()
                        if not plvfmarkentry:
                            plvfmarkentry = "NA"

                        ##################################

                        else:
                            crs_prms_value = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title="External Marks",
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                                )
                                .annotate(max_mark=Sum("mrk_flt"))
                            )
                            # print(courses,'courses')
                            crs_prms_value_esa = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast("course_parmas_value", FloatField())
                                )
                                .annotate(min_mark=Sum("mrk_flt"))
                            )
                        

                            plvf_pass = True

                            for plvf in plvfmarkentry:
                                plvffinalmark_list = 0
                                digi_false = plvf.digital_false_no
                                attended_plvf.add(digi_false.id)
                                # =====================PLVF Student Grace Mark Decryptions =========================#
                                studgracemark = StudentGraceMark.objects.filter(
                                    digital_false_no=digi_false
                                ).first()

                                if not studgracemark:
                                    studgracemark = "NA"

                                else:
                                    stud_grc_value = 0

                                    lenth = len(studgracemark.mark) - 1
                                    mystudgrace = studgracemark.mark[2:lenth]

                                    decrypted_message = f_mark.decrypt(
                                        (str(mystudgrace).encode())
                                    )
                                    studgrace_mark_dict = {
                                        "studgrace_mark": decrypted_message.decode()
                                    }

                                    stud_grc_value = studgrace_mark_dict[
                                        "studgrace_mark"
                                    ]
                                    plvffinalmark_list = float(
                                        plvffinalmark_list
                                    ) + float(stud_grc_value)
                                # ------------------------------PLVF Mark Decryptions--------------------------#
                                cours_name = (
                                    plvf.student_semester_course.prgm_sem_course.course.title
                                )
                                cours_code = (
                                    plvf.student_semester_course.prgm_sem_course.course.code
                                )
                                # cours_type = (
                                #     plvf.student_semester_course.prgm_sem_course.course.course_type.id
                                # )
                                semesters=(
                                    plvf.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                    )
                                semester_id = (
                                        plvf.student_semester_course.prgm_sem_course.programme_semester.semester.id
                                )
                                for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                    # print(semester_id,crs_type.course_type_id.id,'plvfsem_crs')
                                    cours_type=crs_type.course_type.id
                                # print(cours_name,'cours_name')
                                crs_prms_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=plvf.student_semester_course.prgm_sem_course.course.id,
                                    
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                                )
                                # print(crs_prms_credit,'plvfmrk')
                            
                                plvf_value = 0
                                # with open("pvt_key_me.pem", "r") as privatefile:
                                #     private_key = privatefile.read()

                                # f = Fernet(private_key.encode())

                                lenth = len(plvf.mark) - 1
                                plvfmark = plvf.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(plvfmark).encode())
                                )
                                plvf_mark_dict = {
                                    "plvf_mark": decrypted_message.decode()
                                }

                                plvf_value = plvf_mark_dict["plvf_mark"]
                                plvffinalmark_list = float(plvffinalmark_list) + float(
                                    plvf_value
                                )

                                extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value,
                                    )
                                )
                                ext_max_mark = 0
                                if extrl_:
                                    ext_max_mark = extrl_[0].get("max_mark")

                                m_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value_esa,
                                    )
                                )
                                gradecard = GradeCard.objects.filter(
                                digital_false_no=digi_false
                                )
                                gradeserializer = GradeCardSerializer(gradecard, many=True)

                                plvf_gragdata = gradeserializer.data
                                # for grd in plvf_gragdata:
                                #     grade_list.append(
                                #     {
                                #         "grade": grd["grade"],
                                #         "grade_status": grd["status"],
                                #         "grade_couser": grd["course_code"],
                                #         "grade_course_type": grd["course_type"],
                                #         "total": grd["description"],
                                #         "grade_point":grd['grade_point'],
                                #         "credit_point":grd['credit_point'],
                                #     }
                                # )
                                # print(plvf_gragdata[0]['grade_point'],'plvf_gragdata')
                                ext_min_mark = 0
                                if m_extrl_:
                                    ext_min_mark = m_extrl_[0].get("min_mark")

                                plvf_credit = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_credit,
                                )
                                )
                                plvf_credits = 0
                                if plvf_credit:
                                    plvf_credits = plvf_credit[0].get("credits")
                                # print(plvf_credit)
                                plvffinalmark_dict = {
                                    "final": plvffinalmark_list,
                                    "course_name": cours_name,
                                    "course_code": cours_code,
                                    "course_type": cours_type,
                                    "max_mark": ext_max_mark,
                                    "min_mark": ext_min_mark,
                                    "credits":plvf_credits,
                                    "semesters":int(semesters),
                                    "semester_id":int(semester_id),
                                    "grade_point":plvf_gragdata[0]['grade_point'],
                                    "credit_point":plvf_gragdata[0]['credit_point'],
                                    "grade":plvf_gragdata[0]['grade']
                                }
                                # print(plvffinalmark_dict,'plvffinalmark_data')
                                wth_hld = WithHeldStudentsCourse.objects.filter(
                                    digital_false_no=plvf.digital_false_no,
                                    status_id=ACTIVE_STATE,
                                )
                                # f"plvf{wth_hld=}")
                                if wth_hld:
                                    plvf_pass = False
                                    plvffinalmark_dict["externalstatus"] = False
                                else:
                                    plvffinalmark_dict["externalstatus"] = True
                                    abst = ExamRegistrationCourseMapper.objects.filter(
                                        student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                                    ).first()
                                    if abst.status_id == 25 or abst.status_id == 26:
                                        plvf_pass = False
                                        plvffinalmark_dict["externalstatus"] = "Absent"

                                externalmark_list.append(plvffinalmark_dict)
                                # print(externalmark_list,'exter')

                        digis = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .exclude(id__in=attended_plvf)
                        .all()
                        )
                        is_pass = True
                        falsenumark = (
                        FalseNumberMark.objects.select_related(
                            "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(digital_false_no_id__in=digitfalsenum)
                        .all()
                        )

                        crs_prms_value_exr = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="External Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                        )

                        crs_prms_value_esa = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                        )
                        core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        
                        crs_prms_value_credits = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=courses,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                    

                        # print(courses,'courses','plvf')
                    
                        
                        # print(crs_prms_value_credits,courses)
                        attended_externals = set()
                        for mark in falsenumark:
                            attended_externals.add(mark.digital_false_no.id)
                            finalmark_list = 0
                            digi_mark = mark.digital_false_no

                            cours_nme = (
                                mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                            )
                            # cours_type = (
                            #     mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                            # )
                            semesters=(
                                mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                )
                            semester_id = (
                                        mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id
                            )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                # print(semester_id,crs_type.course_type.id,'sem_crs')
                                cours_type=crs_type.course_type.id
                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_exr,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")
                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")
                            credit_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        
                            # )
                            credits_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value_credits,
                                    )
                            )

                            # print(credits_extrl_,'crs_prms_value_credits')

                            if mark:
                                # with open("pvt_key_me.pem", "r") as privatefile:
                                #     private_key = privatefile.read()

                                # f = Fernet(private_key.encode())

                                lenth = len(mark.mark) - 1
                                mymark = mark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mymark).encode())
                                )
                                external_mark_dict = {
                                    "external_mark": decrypted_message.decode()
                                }
                                
                                exnl_value = external_mark_dict["external_mark"]

                                finalmark_list = float(exnl_value)
                            
                            else:
                                external_mark_dict = {"external_mark": "NA"}


                            studmodemark = StudentModerationMark.objects.filter(
                                digital_false_no=digi_mark
                            ).first()

                            if not studmodemark:
                                studmodemark = "NA"

                            else:
                                stud_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                                lenth = len(studmodemark.mark) - 1
                                mystudmark = studmodemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                (str(mystudmark).encode())
                                )
                                studmoder_mark_dict = {
                                    "studexternal_mark": decrypted_message.decode()
                                }

                                stud_value = studmoder_mark_dict["studexternal_mark"]

                                finalmark_list = float(finalmark_list) + float(
                                    stud_value
                                )
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_mark
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0
                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                                finalmark_list = float(finalmark_list) + float(
                                    stud_grc_value
                                )
                            plvfmarkentry = PLVFMarkEntry.objects.filter(
                                digital_false_no=digi_mark,
                                student_semester_course__student_semester__student_details__student__user_id=candidate,
                            ).first()
                            if not plvfmarkentry:
                                plvfmarkentry = "NA"
                            else:
                                plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                                lenth = len(plvfmarkentry.mark) - 1
                                plvfmark = plvfmarkentry.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(plvfmark).encode())
                                )
                                plvf_mark_dict = {
                                    "plvf_mark": decrypted_message.decode()
                                }

                                plvf_value = plvf_mark_dict["plvf_mark"]
                                finalmark_list = float(finalmark_list) + float(
                                    plvf_value
                                )
                            extre_vale = list(
                                filter(
                                    lambda x: x.get("course_code") == cours_code,
                                    externalmark_list,
                                )
                            )
                            gradecard = GradeCard.objects.filter(
                                digital_false_no=digi_mark
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                            plvf_gragdata = gradeserializer.data
                            if extre_vale:
                                extr_value_dict = extre_vale[0]
                                extr_value_dict["final"] += finalmark_list
                            else:
                                finalmark_dict = {
                                    "final": finalmark_list,
                                    "course_name": cours_nme,
                                    "course_code": cours_code,
                                    "course_type": cours_type,
                                    "max_mark": ext_max_mark,
                                    "min_mark": ext_min_mark,
                                    "semesters":int(semesters),
                                    "credits":credits_extrl_,
                                    "semester_id":int(semester_id),
                                    "credit_point":plvf_gragdata[0]["credit_point"],
                                    "grade_point":plvf_gragdata[0]["grade_point"]
                                }
                                # print(finalmark_dict,'finalmark')
                            # (f"{finalmark_dict=}")
                            d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=d_f_no.digital_false_no,
                                status_id=ACTIVE_STATE,
                            )
                            # #f"{wth_hld=}")
                            if wth_hld:
                                finalmark_dict["externalstatus"] = False
                            else:
                                finalmark_dict["externalstatus"] = True
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=mark.digital_false_no.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    finalmark_dict["externalstatus"] = "Absent"
                            externalmark_list.append(finalmark_dict)
                            # print(externalmark_list,candidate_code,'externalmark_listexternalmark_list')
                        # -------- Grade card fetching -----------------------------------

                
                        not_attended_externals = (
                            DigitalFalseNumber.objects.select_related(
                                "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                            )
                            .filter(
                                id__in=digitfalsenum,
                                exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            )
                            .exclude(
                                id__in=attended_externals,
                            )
                            .exclude(
                                exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                    "Project/Dissertation ",
                                    "Practical",
                                    "Viva voce",
                                    "Field Practicum",
                                ],
                            )
                            .all()
                        )

                        for mark in not_attended_externals:
                            finalmark_list = 0
                            cours_nme = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                            )
                            cours_id = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.course.id
                            )
                            semesters = (
                                mark.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                )
                            semester_id = (
                                        mark.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id
                            )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=semester_id):
                                # print(semester_id,crs_type.course_type.id,'not_attended_externals')
                                cours_type=crs_type.course_type.id
                            # print()
                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_exr,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )

                            credits_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code") == cours_code,
                                        crs_prms_value_credits,
                                    )
                            )
                            # print(mark.exam_registration_course.student_semester_course.prgm_sem_course.course.id,'non_atttend')
                            # print(credits_extrl_,'non_atttend_creditss')
                            gradecard = GradeCard.objects.filter(
                                digital_false_no__in=digitfalsenum
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                            plvf_gragdata = gradeserializer.data
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")
                            plvf_value = 0
                            finalmark_dict = {
                                "final": finalmark_list,
                                "course_name": cours_nme,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                                "semesters":int(semesters),
                                "semester_id":int(semester_id),
                                "externalstatus": "True",
                                "credits":credits_extrl_,
                                "credit_point":plvf_gragdata[0]["credit_point"],
                                "grade_point":plvf_gragdata[0]["grade_point"]
                            }
                            # print(finalmark_dict,'finalmarkdiict')

                        core_credit = (
                                CourseParamsValue.objects.filter(
                                    course_id=cours_id,
                                    course_parms_programme_type__course_parms__title=
                                        "Credits",
                                    
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    credits=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                
                            )
                        



                        # print(finalmark_dict,'finalmark_dict')
                        externalmark_list.append(finalmark_dict)

                        digital_marks_list = []
                        falsenumbermark = FalseNumberMark.objects.filter(
                            digital_false_no_id__in=digitfalsenum
                        )
                        for false_mark in falsenumbermark:
                            # digi_mark=false_mark.digital_false_no
                            digital_marks_list.append(false_mark.digital_false_no)
                            # print(digital_marks_list,candidate_code,'digital_marks_list')
                        if falsenumbermark:
                            gradecard = GradeCard.objects.filter(
                                digital_false_no__in=digital_marks_list,status_id=48
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        else:
                            gradecard = GradeCard.objects.filter(
                                digital_false_no_id__in=digitfalsenum,status_id=48
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        grade_list = []
                        gragdata = gradeserializer.data
                        for grd in gragdata:
                            grade_list.append(
                                {
                                    "grade": grd["grade"],
                                    "grade_status": grd["status"],
                                    "grade_couser": grd["course_code"],
                                    "grade_course_type": grd["course_type"],
                                    "credit_point":grd["credit_point"],
                                    "grade_point":grd["grade_point"],
                                    "gpa":grd["gpa"],
                                    "total": grd["description"],
                                }
                            )
                        # print(grade_list,candidate_code,'grr')

                        # ================================PLVF Grade Card Fetching===========================#
                        
                        plvf_marks_list = []
                        plvfmarks = PLVFMarkEntry.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
            
                        for plvfmark in plvfmarks:
                        # digi_mark=false_mark.digital_false_no
                            plvf_marks_list.append(plvfmark.digital_false_no)
                        if plvfmarks:
                            gradecard = GradeCard.objects.filter(
                                digital_false_no__in=plvf_marks_list
                            )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        else:
                            gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
                            gradeserializer = GradeCardSerializer(gradecard, many=True)

                        plvf_gragdata = gradeserializer.data
                        for grd in plvf_gragdata:
                            grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "total": grd["description"],
                                "grade_point":grd['grade_point'],
                                "credit_point":grd['credit_point'],
                            }
                        )
                        # print(grade_list,'exam_id_list','exam_id_list')
                        distinct_exam_ids = ExamRegistration.objects.filter(exam__id__in=exam_id_list).values('exam__id').distinct()
                        exmprgmsemeters = ExamRegistration.objects.filter(
                            exam__id__in=distinct_exam_ids,
                            student_semester__student_details=stud_det
                        ).order_by('exam__id', '-id').distinct('exam__id')
                        current_semester__list=[]
                        for semester_title in exmprgmsemeters:

                            current_semester = (
                                semester_title.student_semester.colg_batch_prgm_sem.prgm_semester.semester.title
                            )
                            current_semester__list.append(current_semester)
                        
                            prgm_id = semester_title.student_semester.colg_batch_prgm_sem.prgm_semester.programme.id
                    
                        prgmsem = (
                            ProgrammeSemester.objects.filter(programme=prgm_id)
                            .order_by("semester_id")
                            .last()
                        )
                        final_sem = prgmsem.semester.title
                        # condition checking current semester equal to final semester
                        sem_wise_mark = []
                        is_final_sem = False
                        sgpa_mark = []
                        course_pass = "PASSED"
                        if final_sem in current_semester__list: 
                            print(True,'true')
                            cgpa_status = True
                            mark_dict_list = {"status": cgpa_status}

                            sgpa = SGPA.objects.filter(
                                student_semester__student_details__student__user_id=candidate,
                                student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            ).all()

                            # (f"{sgpa=}")
                            sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                            is_final_sem = True
                            sgpa_mark = list(sgpaserilizer.data)

                            failed_sgpa = list(
                                filter(lambda x: x.get("status") != 48, sgpa_mark)
                            )
                            if failed_sgpa != []:
                                course_pass = "FAILED"

                            sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))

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

                            for sem_wise_course in sem_wise_courses:
                                semester = sem_wise_course.get("semester")
                                semester_id = sem_wise_course.get("semester_id")
                                course = sem_wise_course.get("course")

                                semester_courses = sem_dic.get(semester, [])

                                semester_courses.append(course)
                                sem_dic[semester] = semester_courses

                            for key, val in sem_dic.items():
                                crs_temp = (
                                        CourseParamsValue.objects.filter(
                                            course_id__in=val,
                                            course_parms_programme_type__course_parms__title__in=[
                                                "Internal Marks",
                                                "External Marks",
                                            ],
                                            course_parms_programme_type__programme_type_id=prgm_type_id,
                                        )
                                        .values("course__code")
                                        .order_by("course__code")
                                        .annotate(
                                            mrk_flt=Cast(
                                                "course_parmas_value", FloatField()
                                            )
                                        )
                                        .aggregate(max_mark=Sum("mrk_flt"))
                                    )


                                course_temp_esa = (
                                    CourseParamsValue.objects.filter(
                                        course_id__in=val,
                                        course_parms_programme_type__course_parms__title__in=[
                                            "Course Pass Minimum",
                                        ],
                                        course_parms_programme_type__programme_type_id=prgm_type_id,
                                    )
                                    .values("course__code")
                                    .order_by("course__code")
                                    .annotate(
                                        mrk_flt=Cast(
                                            "course_parmas_value", FloatField()
                                        )
                                    )
                                    .aggregate(min_mark=Sum("mrk_flt"))
                                )

                                course_temp_credits = (
                                    CourseParamsValue.objects.filter(
                                        course_id__in=val,
                                        course_parms_programme_type__course_parms__title__in=[
                                            "Credits",
                                        ],
                                        course_parms_programme_type__programme_type_id=prgm_type_id,
                                    )
                                    .values("course__code")
                                    .order_by("course__code")
                                    .annotate(
                                        mrk_flt=Cast(
                                            "course_parmas_value", FloatField()
                                        )
                                    )
                                    .aggregate(credits=Sum("mrk_flt"))
                                )


                                tmp_dict = {}
                                tmp_lst = list(
                                    filter(
                                        lambda x: x.get("semester") == key,sgpa_mark
                                    )
                                )
                                if tmp_lst:
                                    tmp_dict = tmp_lst[0]
                                    tmp_dict["max_mark"] = crs_temp["max_mark"]
                                    tmp_dict["credits"] = course_temp_credits["credits"]
                                    tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                                    mark_dict_list = {
                                        "status": cgpa_status,
                                        "sgpa_mark": sgpa_mark,
                                    }
                        else :
                            cgpa_status = False

                            sgpa = SGPA.objects.filter(
                                student_semester__student_details__student__user_id=candidate,
                                student_semester__colg_batch_prgm_sem__prgm_semester__semester_id__in=examsem_list,
                            )
                            sgpaserilizer = SGPASerializer(sgpa, many=True)
                            is_final_sem = False

                            sgpa_mark = list(sgpaserilizer.data)
                            # print(sgpa_mark,'sgpamarrkkk')
                            sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))
                            mark_dict_list = {
                                "status": cgpa_status,
                                "sgpa_mark": sgpa_mark,
                            }


                        external_data = []
                        new_data = []
                        finalmarkdata = []
                        exam_datas=[]
                        for exmprgmsemeter in exmprgmsemeters :
                            exam_datas.append(
                                {

                                "exam_name":exmprgmsemeter.exam.title ,
                                "exam_code":exmprgmsemeter.exam.code ,
                                "exam_year":exmprgmsemeter.exam.year,
                                "exam_months":exmprgmsemeter.exam.month,
                                "semester_id" :exmprgmsemeter.student_semester.colg_batch_prgm_sem.prgm_semester.semester.id,
                                "semester": current_semester 

                                }

                                )
                        if len(externalmark_list) > 0:
                            course_codes = set()
                            for ext in externalmark_list:
                                for inte in internalmark_list:
                                    if ext["course_code"] == inte["course_code"]:
                                        x = float(ext["final"]) + float(inte["intern"])
                                        external_data.append(
                                            {
                                                "externalstatus": ext[
                                                    "externalstatus"
                                                ],
                                                "course_name": inte["course_name"],
                                                "total": x,
                                                "intern": inte["intern"],
                                                "intern_max": inte.get("max_mark"),
                                                "final": ext["final"],
                                                "external_max": ext.get("max_mark"),
                                                "external_min": ext.get("min_mark"),
                                                "coure": inte["course_code"],
                                                "credits": inte["credits"],
                                                "semesters":inte["semesters"],
                                                "semester_id":inte["semester_id"],
                                                "course_type": inte["course_type"],
                                                "credits":ext.get("credits"),
                                            }
                                        )
                                    else:
                                        # "in else")
                                        if inte["course_type"] == 13:
                                            # f"{inte=}")
                                            # f"{ext=}")

                                            crs = (
                                                CourseParamsValue.objects.filter(
                                                    course__code=inte.get(
                                                        "course_code"
                                                    ),
                                                    course_parms_programme_type__course_parms__title="Internal Marks",
                                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                                )
                                                .values("course__code")
                                                .order_by("course__code")
                                                .annotate(
                                                    mrk_flt=Cast(
                                                        "course_parmas_value",
                                                        FloatField(),
                                                    )
                                                )
                                                .annotate(max_mark=Sum("mrk_flt"))
                                            )

                                            intern_max = "-"
                                            intern_min = "="
                                            if crs:
                                                intern_max = crs[0].get("max_mark")
                                            # f"{intern_max=}")
                                            x = float(inte["intern"])
                                            external_data.append(
                                                {
                                                    "externalstatus": True,
                                                    "course_name": inte["course_name"],
                                                    "total": x,
                                                    "intern": inte["intern"],
                                                    "intern_max": intern_max,
                                                    "final": "-",
                                                    "external_max": "-",
                                                    "external_min": "-",
                                                    "credits": inte["credits"],
                                                    "coure": inte["course_code"],
                                                    "semesters":inte["semesters"],
                                                    "semester_id":inte["semester_id"],
                                                    "course_type": inte["course_type"],
                                                }
                                            )
                            
                            graderesultstatr = []
                            # f"{external_data=}")
                            graded_courses = set(
                                map(lambda x: x.get("grade_couser"), grade_list)
                            )
                            ungraded_courses = list(
                                filter(
                                    lambda x: x.get("coure") not in graded_courses,
                                    external_data,
                                )
                            )

                            for i in grade_list:
                                for j in external_data:
                                    if i["grade_couser"] == j["coure"]:
                                        graderesultstatr.append(i["grade_status"])
                                        if j["coure"] not in course_codes:
                                            lenth = len(i["total"]) - 1
                                            plvfmark = i["total"][2:lenth]
                                            decrypted_message = f_mark.decrypt(
                                                (str(plvfmark).encode())
                                            )

                                            new_data.append(
                                                {
                                                    "externalstatus": j[
                                                        "externalstatus"
                                                    ],
                                                    "final": j["final"],
                                                    "external_max": j.get(
                                                        "external_max"
                                                    ),
                                                    "external_min": j.get(
                                                        "external_min"
                                                    ),
                                                    "course_name": j["course_name"],
                                                    "course_code": j["coure"],  
                                                    "course_type": j["course_type"],
                                                    "gradestatus": i["grade_status"],
                                                    "total": decrypted_message.decode(),
                                                    "grade": i["grade"],
                                                    "intern": j["intern"],
                                                    "semesters":j["semesters"],
                                                    "semester_id":j["semester_id"],
                                                    "credit_point":i['credit_point'],
                                                    "grade_point":i['grade_point']
                                                }
                                            )
                                        course_codes.add(j["coure"])
                                    if j["course_type"] == 13:
                                        if j["coure"] not in course_codes:
                                            crs = (
                                                CourseParamsValue.objects.filter(
                                                    course__code=inte.get(
                                                        "course_code"
                                                    ),
                                                    course_parms_programme_type__course_parms__title="Internal Marks",
                                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                                )
                                                .values("course__code")
                                                .order_by("course__code")
                                                .annotate(
                                                    mrk_flt=Cast(
                                                        "course_parmas_value",
                                                        FloatField(),
                                                    )
                                                )
                                                .annotate(max_mark=Sum("mrk_flt"))
                                            )

                                            intern_max = "-"
                                            intern_min = "="
                                            if crs:
                                                intern_max = crs[0].get("max_mark")
                                            # f"{intern_max=}")

                                            new_data.append(
                                                {
                                                    "externalstatus": j[
                                                        "externalstatus"
                                                    ],
                                                    "final": j["final"],
                                                    "external_max": "-",
                                                    "external_min": "-",
                                                    "internal_max": intern_max,
                                                    "course_name": j["course_name"],
                                                    "course_code": j["coure"],
                                                    "course_type": j["course_type"],
                                                    "gradestatus": "PASS",
                                                    "total": j["total"],
                                                    "grade": "",
                                                    "intern": j["intern"],
                                                    "semesters":j["semesters"],
                                                    "semester_id":j["semester_id"],
                                                    "credit_point":i['credit_point'],
                                                    "grade_point":i['grade_point']
                                                }
                                            )
                                        course_codes.add(j["coure"])

                                for j in ungraded_courses:
                                
                                    if j["final"] == 0 :
                                        total_maark=0
                                    else :
                                        total_maark = decrypted_message.decode(),

                                    new_data.append(
                                        {
                                            "externalstatus": j["externalstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": j["course_name"],
                                            "course_code": j["coure"],
                                            "course_type": j["course_type"],
                                            "gradestatus": i["grade_status"],
                                            "total":total_maark,
                                            "grade": "FAIL",
                                            "intern": j["intern"],
                                            "semesters":j["semesters"],
                                            "semester_id":j["semester_id"],
                                            "credit_point":i['credit_point'],
                                            "grade_point":i['grade_point']
                                        }
                                    )
                                    course_codes.add(j["coure"])

                        else :
                            is_pass = False
                            is_with_hld = not (
                                all(
                                    map(
                                        lambda x: (x.get("externalstatus")),
                                        externalmark_list,
                                    )
                                )
                            )
                            # #f"{is_with_hld=}")
                            finalmarkdata.sort(key=lambda x: x.get("course_code"))
                            data = {
                                "candidate_name": fullname,
                                "candidate_code": candidate_code,
                                "user": candidate,
                                "programme_name": prgm_name,
                                "semester": current_semester,
                                "is_final_sem": is_final_sem,
                                "intern_mark": internalmark_list,
                                "internal_data": finalmarkdata,
                                "sgpa_list": mark_dict_list,
                                "internalmark_list2": internalmark_list2,
                                "exam_data": exam_datas,
                                "grade_list": grade_list,
                                "externalmark_list": externalmark_list,
                                "ca_awarded": 0,
                                "ca_max": 0,
                                "ca_min": 0,
                                "esa_awarded": 0,
                                "esa_max": 0,
                                "esa_min": 0,
                                "total_awarded": 0,
                                "total_max": 0,
                                "total_min": 0,
                                "result_status": "WITH HELD"
                                if is_with_hld
                                else "PASSED"
                                if is_pass
                                else (
                                    "FAILED"
                                    if (len(finalmarkdata) > 0)
                                    else "EXTERNL MARK ENTRY EMPTY"
                                ),
                                "semester_marks": sem_wise_mark,
                                "grand_total": 0,
                                "generation_status": generation_status,
                                "exam_reg": exam_reg.id,
                                "verify": encrypted_message,
                                "sign": sign,
                                "gen_date": date_gen,
                                "course_pass": "FAILED"
                                # "apprvl_date": signed_date,
                            }
                            # #f"{internalmark_list=}")
                            for inte in internalmark_list:
                                # (f"{inte=}")
                                # #"III")
                                external_data.append(
                                    {
                                        "externalstatus": "ABSENT",
                                        "course_name": inte["course_name"],
                                        "total": "-",
                                        "intern": inte["intern"],
                                        "intern_max": inte.get("max_mark"),
                                        "final": "-",
                                        "external_max": "-",
                                        "external_min": "-",
                                        "max_mark": "-",
                                        "coure": inte["course_code"],
                                        "course_type": inte["course_type"],
                                        "semesters":inte["semesters"]
                                    }
                                )
                            graderesultstatr = []
                            # f"{external_data=}")
                            for j in external_data:
                                # "herre...")
                                new_data.append(
                                    {
                                        "user": int(request.user.id),
                                        "externalstatus": j["externalstatus"],
                                        "final": j["final"],
                                        "external_max": j.get("external_max"),
                                        "external_min": j.get("external_min"),
                                        "course_name": j["course_name"],
                                        "course_code": j["coure"],
                                        "course_type": j["course_type"],
                                        "gradestatus": "ABSENT",
                                        "total": j["total"],
                                        "grade": "ABSENT",
                                        "intern": j["intern"],
                                        "semesters":j["semesters"],
                                        "semester_id":j["semester_id"],
                                    }
                                )

                        finalmarkdata = []
                        coursecodeslist = set()
                        # Course Pass Minimum
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="Course Pass Minimum",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(min_mark=Sum("mrk_flt"))
                        )
                        crs_prms_credits = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast(
                                "course_parmas_value", FloatField()
                            )
                        )
                        .annotate(credits=Sum("mrk_flt"))
                    )
                        # (f"{internalmark_list=}")
                        # f"{new_data=}")
                        for i in internalmark_list:
                            for j in new_data:
                                if i["course_code"] == j["course_code"]:
                                    # ("TTTT")
                                    crs_extrl_ = tuple(
                                        filter(
                                            lambda x: x.get("course__code")
                                            == i["course_code"],
                                            crs_prms_value,
                                        )
                                    )
                                    crs_min_mark = 0
                                    if crs_extrl_:
                                        crs_min_mark = crs_extrl_[0].get("min_mark")
                                    crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                    crs_credits = 0
                                    if crs_credits_extrl_:
                                        crs_credits = crs_credits_extrl_[0].get("credits")


                                    if i["course_code"] not in coursecodeslist:
                                        finalmarkdata.append(
                                            {
                                                "externalstatus": i["internstatus"],
                                                "final": j["final"],
                                                "external_max": j.get("external_max"),
                                                "external_min": j.get("external_min"),
                                                "course_name": i["course_name"],
                                                "course_code": i["course_code"],
                                                "course_type": i["course_type"],
                                                "gradestatus": j["gradestatus"],
                                                "credit_point":j['credit_point'],
                                                "semesters":i["semesters"],
                                                "semester_id":i["semester_id"],
                                                "grade_point":j['grade_point'],
                                                "total": j["total"],
                                                "grade": j["grade"],
                                                "intern": i["intern"],
                                                "intern_max": i.get("max_mark")
                                                if i.get("course_type") != 13
                                                else j.get("internal_max"),
                                                "course_min": crs_min_mark,
                                                "credits": crs_credits
                                                if i.get("course_type") != 13
                                                else i.get("credits")
                                            }
                                        )
                                        # print(finalmarkdata,'finalmark')
                                        coursecodeslist.add(i["course_code"])
                        for i in internalmark_list:
                            # print(i,'internamiiii')
                            for j in new_data:
                                # print(j,'newdaaataa')
                                if i["course_code"] != j["course_code"]:
                                    # ("TTTT")
                                    crs_extrl_ = tuple(
                                        filter(
                                            lambda x: x.get("course__code")
                                            == i["course_code"],
                                            crs_prms_value,
                                        )
                                    )
                                    crs_min_mark = 0
                                    if crs_extrl_:
                                        crs_min_mark = crs_extrl_[0].get("min_mark")

                                    crs_credits_extrl_ = tuple(
                                                    filter(
                                                        lambda x: x.get("course__code")
                                                        == i["course_code"],
                                                        crs_prms_credits,
                                                    )
                                                )
                                    crs_credits = 0
                                    if crs_credits_extrl_:
                                        crs_credits = crs_credits_extrl_[0].get("credits")

                                    if i["course_code"] not in coursecodeslist:
                                        finalmarkdata.append(
                                            {
                                                "externalstatus": i["internstatus"],
                                                "final": j["final"],
                                                "external_max": j.get("external_max"),
                                                "external_min": j.get("external_min"),
                                                "course_name": i["course_name"],
                                                "course_code": i["course_code"],
                                                "course_type": i["course_type"],
                                                "semesters":i["semesters"],
                                                "semester_id":i["semester_id"],
                                                "gradestatus": j["gradestatus"],
                                                "total": j["total"],
                                                "grade": j["grade"],
                                                "intern": i["intern"],
                                                "credit_point":j['credit_point'],
                                                "grade_point":j['grade_point'],
                                                "intern_max": i.get("max_mark")
                                                if i.get("course_type") != 13
                                                else j.get("internal_max"),
                                                "course_min": crs_min_mark,
                                                "credits": crs_credits
                                                if i.get("course_type") != 13
                                                else i.get("credits")

                                            }
                                        )
                                        coursecodeslist.add(i["course_code"])
                        for i in internalmark_list:
                            for j in new_data:
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == j["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")


                                if i["course_code"] not in coursecodeslist:
                                    if i["course_type"] == 13:
                                        grades = ""
                                        gradestatus = "PASS"
                                    else:
                                        percentage = (int(i["intern"]) / 100) * 100
                                        gpoints = percentage / 10

                                        if gpoints >= 9.0:
                                            grades = "A+"
                                        if gpoints >= 8.0 and gpoints < 9.0:
                                            grades = "A"
                                        if gpoints >= 7.0 and gpoints < 8.0:
                                            grades = "B"
                                        if gpoints >= 6.0 and gpoints < 7.0:
                                            grades = "C"
                                        if gpoints >= 5.0 and gpoints < 6.0:
                                            grades = "D"
                                        if gpoints >= 4.0 and gpoints < 5.0:
                                            grades = "E"
                                        if gpoints < 4.0:
                                            grades = "F"
                                        if (int(i["intern"]) / 100) * 100 >= 50:
                                            gradestatus = "PASS"
                                        else:
                                            gradestatus = "FAIL"

                                        finalmarkdata.append(
                                            {
                                                "externalstatus": i["internstatus"],
                                                "final": "-",
                                                "external_max": "-",
                                                "external_min": "-",
                                                "course_name": i["course_name"],
                                                "course_code": i["course_code"],
                                                "course_type": i["course_type"],
                                                "semesters":i["semesters"],
                                                "semester_id":i["semester_id"],
                                                "gradestatus": gradestatus,
                                                "total": i["intern"],
                                                "grade": grades,
                                                "intern": i["intern"],
                                                "intern_max": i.get("max_mark"),
                                                "course_min": crs_min_mark,
                                                "credits":i["credits"],
                                                "grade_point":j['grade_point'],
                                            }
                                        )
                                        coursecodeslist.add(i["course_code"])



                        ca_awarded = 0.0
                        ca_max=0.0
                        ca_min = 0.0

                        esa_awarded = 0.0
                        esa_max=0.0
                        esa_min=0.0 

                        total_awarded = 0.0
                        total_max=0.0
                        total_min=0.0
                        total_previous=0.0
                    

                        for mrk_ in sgpa_mark:
                            if mrk_.get("semester"):
                                if (mrk_.get("semester") != current_semester) and (
                                    mrk_.get("total") != ""
                                ):
                                    total_previous += float(mrk_.get("total"))
                        # f"{externalmark_list=}")

                        for digi in digis:
                            is_pass = False
                            digi_false = digi.id
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id):
                                cours_type=crs_type.course_type.id
                            # cours_type = (
                            #     digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                            # )

                            # f"{cours_type=}")
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_false
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0
                                # with open("pvt_key_me.pem", "r") as privatefile:
                                #     private_key = privatefile.read()

                                # f = Fernet(private_key.encode())

                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                                plvffinalmark_list = float(plvffinalmark_list) + float(
                                    stud_grc_value
                                )
                            # ------------------------------PLVF Mark Decryptions--------------------------#
                            cours_name = (
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                            )
                            # cours_type = (
                            #     digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                            # )
                            semesters=(
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.title
                                )
                            semester_id=(
                                digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id
                                )
                            for crs_type in ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__semester__id=digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.id):
                                
                                
                                # print(semester_id,crs_type.course_type_id.id)
                                cours_type=crs_type.course_type.id
                            # print(semester_id,cours_type,'sem_crs')

                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            plvf_value = 0.0  # plvf_mark_dict["plvf_mark"]
                            plvffinalmark_list = 0.0

                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark", 0.0)

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")

                            plvffinalmark_dict = {
                                "final": plvffinalmark_list,
                                "course_name": cours_name,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                                "semesters":semesters,
                                "semester_id":semester_id,
                                "grade_status": "ABSENT",
                            }
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=digi.id,
                                status_id=ACTIVE_STATE,
                            )
                            # f"plvf{wth_hld=}")
                            if wth_hld:
                                plvffinalmark_dict["externalstatus"] = False
                            else:
                                plvffinalmark_dict["externalstatus"] = True
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=digi.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    plvffinalmark_dict["externalstatus"] = "Absent"
                            externalmark_list.append(plvffinalmark_dict)
                        # "Y")
                        # f"{externalmark_list=}")

                        for extr_mrk in externalmark_list:
                            # f"{extr_mrk=}")
                            temp_ex = list(
                                filter(
                                    lambda x: x.get("course_code")
                                    == extr_mrk.get("course_code"),
                                    finalmarkdata,
                                )
                            )
                            # print(temp_ex,'temp_ex')
                            if temp_ex == []:
                                finalmarkdata.append(
                                    {
                                        "externalstatus": "True",
                                        "final": extr_mrk.get("final", "-"),
                                        "external_max": extr_mrk.get("max_mark", "-"),
                                        "external_min": extr_mrk.get("min_mark", "-"),
                                        "course_name": extr_mrk.get(
                                            "course_name", "-"
                                        ),
                                        "course_code": extr_mrk.get(
                                            "course_code", "-"
                                        ),
                                        "semesters" : extr_mrk.get(
                                            "semesters", "-"
                                        ),
                                        "semester_id" : extr_mrk.get(
                                            "semester_id", "-"
                                        ),
                                        "course_type": extr_mrk.get("course_type"),
                                        "gradestatus": "PASS"
                                        if extr_mrk.get("final", -1)
                                        >= extr_mrk.get("min_mark", "0")
                                        else "FAIL",
                                        "total": extr_mrk.get("final", "-"),
                                        "grade":extr_mrk.get("grade", "-"),
                                        "intern": extr_mrk.get("intern", "-"),
                                        "grade_point":extr_mrk.get("grade_point", "-"),
                                        "credit_point": extr_mrk.get("credit_point", "-"),
                                        "intern": extr_mrk.get("intern", "-"),
                                        "intern_max":extr_mrk.get("intern_max", "-"),
                                        "course_min": extr_mrk.get("min_mark", "-"),
                                        "credits": extr_mrk.get("credits", "-")
                                    }
                                )

                        plvf_course_types = {15,16}
                        plvf_courses_list = list(
                            filter(
                                lambda x: x.get("course_type") in plvf_course_types,
                                finalmarkdata,
                            )
                        )
                        plvf_pass = (
                            len(plvf_courses_list) > 0
                            and len(
                                list(
                                    filter(
                                        lambda x: (x.get("gradestatus") != "PASS"),
                                        plvf_courses_list,
                                    )
                                )
                            )
                            == 0
                        )

                        for mrk in finalmarkdata:
                            # (f"{is_pass=}")
                            # (f"{mrk.get('externalstatus')=}")
                            is_pass = is_pass and (mrk.get("gradestatus") == "PASS")
                            intern_ = mrk.get("intern", 0.0)
                            intern_max = mrk.get("intern_max", 0.0)
                            intern_min = mrk.get("intern_min", 0.0)
                            if intern_ != "-":
                                ca_awarded += intern_
                            if intern_max != "-":
                                # intern_max)
                                ca_max += intern_max
                            if intern_min != "-":
                                ca_min += intern_min

                            if mrk.get("final") == "-":
                                esa_awarded += 0.0
                                if mrk.get("grade") == "ABSENT":
                                    mrk["final"] = "AB"
                            else:
                                esa_awarded += mrk.get("final", 0.0)
                            if (
                                mrk.get("external_max", "-") == "-"
                                or mrk.get("external_max") is None
                            ):
                                esa_max += 0.0
                            else:
                                esa_max += mrk.get("external_max", 0)

                            if mrk.get("external_min") == "-":
                                esa_min += 0.0
                            else:
                                esa_min += mrk.get("external_min")

                            if mrk.get("total") == "-":
                                total_awarded += 0.0
                            else:
                                total_awarded +=0
                            if mrk.get("external_max") == "-":
                                if mrk.get("intern_max") == "-":
                                    total_max += 0.0
                                else:
                                    total_max += mrk.get("intern_max")
                            else:
                                if mrk.get("intern_max") == "-":
                                    if mrk.get("external_max") is None:
                                        total_max += 0
                                    else:
                                        total_max += mrk.get("external_max")
                                else:
                                    total_max += mrk.get("external_max") + mrk.get(
                                        "intern_max"
                                    )
                            if mrk.get("course_min") == "-":
                                total_min += 0.0
                            else:
                                total_min += mrk.get("course_min")

                            # #f"{total_min=}")
                            # #f"{mrk.get('intern_min')=}")
                            # #f"{mrk.get('external_min')=}")
                            if mrk.get("external_min") == 0.0:
                                mrk["external_min"] = "-"

                            if mrk.get("course_min") == 0.0:
                                mrk["course_min"] = "-"

                            if mrk.get("final") == 0.0:
                                mrk["final"] = "AB"

                            if mrk.get("external_max") == 0.0:
                                mrk["external_max"] = "-"
                            if mrk.get("total") == 0.0:
                                mrk["total"] = "-"
                            if mrk.get("total_min") == 0.0:
                                mrk["total_min"] = "-"
                            if mrk.get("total_max") == 0.0:
                                mrk["total_max"] = "-"

                        if (ca_min == 0.0) or (ca_min == 0):
                            ca_min = "-"
                        if (esa_min == 0.0) or (esa_min == 0):
                            esa_min = "-"

                        if course_pass == "PASSED":
                            grand_total = total_previous + total_awarded
                        else:
                            grand_total = total_awarded

                        # #f"{externalmark_list=}")

                        is_with_hld = not (
                            all(
                                map(
                                    lambda x: (x.get("externalstatus")),
                                    externalmark_list,
                                )
                            )
                        )
                        
                        finalmarkdata.sort(key=lambda x: x.get("course_code"))
                        data = {
                            "candidate_name": fullname,
                            "candidate_code": candidate_code,
                            "user": candidate,
                            "programme_name": prgm_name,
                            "programme_class":prg_class,
                            "semester": current_semester,
                            "is_final_sem": is_final_sem,
                            "intern_mark": internalmark_list,
                            "res_abs":res_abs,
                            "internal_data": sorted(finalmarkdata, key=lambda x: x['semester_id']),
                            "last_exam_year":last_exam_year,
                            "last_exam_month":last_exam_month,
                            "sgpa_list": mark_dict_list,
                            "internalmark_list2": internalmark_list2,

                            "exam_data": sorted(exam_datas, key=lambda x: x['semester_id']),
                            "grade_list": grade_list,
                            "externalmark_list": externalmark_list,
                            "ca_awarded": ca_awarded,
                            "ca_max": ca_max,
                            "ca_min": ca_min,
                            "esa_awarded": esa_awarded,
                            "esa_max": esa_max,
                            "esa_min": esa_min,
                            "total_awarded": total_awarded,
                            "total_max": total_max,
                            "total_min": total_min,
                            "result_status": "WITH HELD"
                            if is_with_hld
                            else "PASSED"
                            if is_pass
                            else "PASSED IN PRACTICAL ONLY"
                            if plvf_pass
                            else (
                                "FAILED"
                                if (len(finalmarkdata) > 0)
                                else "EXTERNL MARK ENTRY EMPTY"
                            ),
                            "semester_marks": sem_wise_mark,
                            "grand_total": int(grand_total+0.5)
                            if is_final_sem
                            else grand_total,
                            "generation_status": generation_status,
                            "exam_reg": exam_reg.id,
                            "verify": encrypted_message,
                            "sign": sign,
                            "gen_date": date_gen,
                            "course_pass": course_pass
                            # "apprvl_date": signed_date,
                        }
                        # print(data,'data')

                        # ("UUFGGFG")

                        # (f"{finalmarkdata=}")

                        # #json.dumps(data, indent=4))

                        complete_data.append(data)

                    complete_data = list(unique_everseen(complete_data))

            # complete_data = list(
            #     filter(
            #         lambda x: x.get("result_status") == "PASSED", complete_data
            #     )
            # )
            # print(complete_data,'completeddd')
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"candidates": complete_data},
                status_code=status.HTTP_200_OK,
                template_name="ug_generate_consolidate.html",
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

class UGConsolidate(APIView):
    def post(self, request):
        try:
            exam_reg_ids = set(request.data.getlist("exam_reg_ids[]"))
            if "" in exam_reg_ids:
                exam_reg_ids.remove("")
            exam_reg_ids = set(map(int, exam_reg_ids))
            prgm = request.data.get("prgm")
            sign = request.data.get("sign").encode()

            user = request.user
            created_on = timezone.now()
            student_mark_list = []

            # g = user.groups.first()

            # m_ = MarkListTypeMaster(
            #     name="CONSOLIDATED",
            #     code=101,
            #     description="",
            #     created_by=user,
            #     created_on=created_on,
            # )
            # m_.save()

            mark_list_type = MarkListTypeMaster.objects.filter(
                code=CONSOLIDATED_ORIGINAL
            ).first()

            if mark_list_type is None:
                return format_response(
                    False,
                    "Mark List Type master data does not exit.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="ug_generate_consolidate.html",
                )
            pending_state = State.objects.filter(label=PENDING).first()

            stud_cert_aprvl_det = []
         
            appr_auth = StudentCertificateApprovalHeirarchy.objects.filter(
                std_cert_appr__programme_id=prgm,
                std_cert_appr__mark_list_type=mark_list_type,
            ).first()
            # #f"{appr_auth.std_cert_appr.programme_id=}")

            if appr_auth is None:
                return format_response(
                    False,
                    "MarkList Approval Hirarchy not specified.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="ug_generate_consolidate.html",
                )

            exiting_mark_list = list(
                StudentMarkList.objects.filter(
                    exam_registration_id__in=exam_reg_ids,is_consolidated=True
                ).values_list("exam_registration_id", flat=True)
            )
            # #f"{exam_reg_ids=}")
            exam_reg_ids = set(exam_reg_ids) - set(exiting_mark_list)
            # #f"{exiting_mark_list=}")
            # #f"{exam_reg_ids=}")

            if exam_reg_ids == set():
                return format_response(
                    False,
                    "Already Generated",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="marklist_gen.html",
                )
            print("exam_reg_ids",exam_reg_ids)
            for exam_reg_id in exam_reg_ids:
                if exam_reg_id != "":
                    temp = StudentMarkList(
                        exam_registration_id=exam_reg_id,
                        mark_list_type=mark_list_type,
                        description="generated",
                        serial_num="",
                        ref_num="",
                        created_by=user,
                        created_on=created_on,
                        status=pending_state,
                        is_consolidated=True
                    )
                    student_mark_list.append(temp)
            created_ids = bulk_create_with_history(
                student_mark_list, StudentMarkList, batch_size=5000
            )
            for temp in created_ids:
                temp_cert = StudentCertificateApprovalDetails(
                    # mark_list_type=mark_list_type,
                    stud_mark_list=temp,
                    appr_auth=appr_auth,
                    appr_auth_sign=sign,
                    description="",
                    created_by=user,
                    created_on=created_on,
                    status=pending_state,
                )

                stud_cert_aprvl_det.append(temp_cert)
            # #student_mark_list)

            # #stud_cert_aprvl_det)
            created_aprvl_ids = bulk_create_with_history(
                stud_cert_aprvl_det,
                StudentCertificateApprovalDetails,
                batch_size=5000,
            )

            # #f"{created_ids=}")
            return format_response(
                True,
                MRK_GENERATE_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name="ug_generate_consolidate.html",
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




class UGConsolidate_Publish(APIView):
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
                template_name="ug_publish_consolidate.html",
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
            exam_data = request.data.get("exam")

            prgm_id = request.data.get("prgm")
            clg_id = request.data.get("clg")
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.name
            # candidate_code = request.user.username
            gen_time = datetime.timestamp
            random_data = random.randint(10000, 999999)
            exam_id = Examination.objects.filter(id=exam_data).first()
            # (f"{exam_id=}")
            active_status = State.objects.filter(label=ACTIVE).first()
            _ = StudentMarkList.objects.filter(
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                exam_registration__exam=exam_id,
                status__label=PENDING,
                is_consolidated=True

            ).update(status=active_status, updated_by=user)

            return format_response(
                True,
                MRK_PUBLISH_MSG,
                data={"": []},
                status_code=status.HTTP_200_OK,
                template_name="ug_publish_consolidate.html",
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



    





def config_uat2(filename=procedure_db, section='postgresql'):
    # create a parser
    parser = ConfigParser()
    # read config file
    parser.read(filename)

    # get section, default to postgresql
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, filename))

    return db


class SingleStudentDetails(APIView):
    

    def get(self, request,id):
        try:
            # user = request.user
            # exam_data = request.data.get("exam")
            # prgm_sem=request.data.get("prgm_sem")
            # prgm_id = request.data.get("prgm")
            # clg_id = request.data.get("clg")
            # programme = Programme.objects.filter(id=prgm_id).first()
            # prgm_type_id = programme.programme_type
            # prgm_type=programme.programme_type_id
            # prgm_name = programme.name
            # prgm_group_id=programme.programme_group_id
            # program_class_id=programme.programme_class_id
            # program_class=programme.programme_class.title
            # exam_id = Examination.objects.filter(id=exam_data).first()
            print(id)
            usernme = id

            print("hiiii",type(usernme))
            exam_data = 628
            prgm_id = 14
            # clg_id = 300
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type_id
            prgm_name = programme.name
            prgm_group_id=programme.programme_group_id
            program_class_id=programme.programme_class_id
            program_class=programme.programme_class.title
            exam_id = Examination.objects.filter(id=exam_data).first()
            # exam_id = Examination.objects.filter(id=exam_data).first()
            print("2222",exam_id)
            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).first()
            print(rslt_sts)
            if rslt_sts is None:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,
                )
            # print("user",user)
            user=User.objects.get(username=usernme).id
            # student=StudentDetail.objects.filter(student__user=User.objects.get(username=user)).all()
            # print(student,'student')
            examregs = ExamRegistration.objects.filter(
                student_semester__student_details__student__user=user,
                exam=45,
            ).all()
            print("kailasvs",examregs)

            complete_data = []

            student_semesters = examregs.values_list("student_semester")

            mark_list_type = MarkListTypeMaster.objects.filter(
                name="CONSOLIDATED"
            ).first()
            print("lllllllll",mark_list_type)

            with open("public_key_certificate.pem", "r") as privatefile:
                private_key_cert = privatefile.read()
            f_cert = Fernet(private_key_cert.encode())

            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()

            f_mark = Fernet(private_key.encode())
            for exam_reg in examregs:
                print(exam_reg.id)
               
                examreg = {exam_reg}
                std_mrk_obj = StudentMarkList.objects.filter(
                    exam_registration_id=exam_reg.id
                ).first()
                print("44444444",std_mrk_obj)
                if std_mrk_obj:
                    mark_list_id = std_mrk_obj.id
                    is_generated = True
                else:
                    # mark_list_id = 12
                    # is_generated = True
                    return format_response(
                        False,
                        "marklist is not published",
                        {},
                        status_code=status.HTTP_200_OK,
                    )
                verification_data = f"{mark_list_id}"

                encrypted_message = f_cert.encrypt(
                    str(verification_data).encode()
                ).decode()
                # #f"{std_mrk_obj=}")
                print("std_mrk_obj",std_mrk_obj)
                std_cert = StudentCertificateApprovalDetails.objects.filter(
                    stud_mark_list=std_mrk_obj
                ).first()
                print("std_cert",std_cert)
                # #f"{std_cert=}")
                date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                if std_cert:
                    sign = std_cert.appr_auth_sign.tobytes()
                    date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                else:
                    # sign = std_cert.appr_auth_sign.tobytes()
                    # date_gen = rslt_sts.date.strftime("%d-%m-%Y")
                    return format_response(
                        False,
                        "marklist is not published",
                        {},
                        status_code=status.HTTP_200_OK,
                    )
                sign = sign.decode()

                generation_status = "PENDING"
                if is_generated:
                    generation_status = "GENERATED"

                candidate = (
                    exam_reg.student_semester.student_details.student.user.id
                )
                

                usr_prfl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()

                if usr_prfl:
                    fullname = usr_prfl.full_name.upper()
                else:
                    fullname = (
                        exam_reg.student_semester.student_details.student.user.get_full_name().upper()
                    )
                # #f"{fullname=}")
                candidate_code = (
                    exam_reg.student_semester.student_details.student.user.username
                )

                if programme.programme_type_id == 7 and programme.programme_group_id == 3:
                    print(True)
                    examregcousr = ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in=examreg,
                    student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )

                    digitfalsenum = set(
                        DigitalFalseNumber.objects.filter(
                            exam_registration_course__in=examregcousr
                        ).values_list("id", flat=True)
                    )

                    internalmark_list = []
                    internalmark_list2 = []
                    exmprgmsemeters = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam_id
                    )
                    examsem = exmprgmsemeters.programme_semester.semester.id

                    internalmark = (
                        StudentSemesterCourseInternalMark.objects.select_related(
                            "student_semester_course",
                            "student_semester_course__prgm_sem_course",
                            "student_semester_course__prgm_sem_course__course",
                            "student_semester_course__prgm_sem_course__course__course_type",
                        )
                        .filter(
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                            student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                            student_semester_course__student_semester__in=student_semesters,
                        )
                        .all()
                        .order_by(
                            "student_semester_course__prgm_sem_course__course_order"
                        )
                    )

                    courses = set(
                        (
                            examregcousr.select_related(
                                "student_semester_course__prgm_sem_course"
                            )
                            .all()
                            .values_list(
                                "student_semester_course__prgm_sem_course__course__id",
                                flat=True,
                            )
                        )
                    )

                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Internal Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )

                    for intern in internalmark:
                        cours_name = (
                            intern.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            intern.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            intern.student_semester_course.prgm_sem_course.course.course_type.id
                        )
                        # (f"{cours_code=}")
                        intrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        # f"{cours_code=}")
                        # f"{intrl_=}")
                        max_mark = 0
                        if intrl_:
                            max_mark = intrl_[0].get("max_mark")

                        if intern:
                            # ("intern enteered")

                            lenth = len(intern.internal_mark) - 1
                            myStr = intern.internal_mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(myStr).encode())
                            )
                            internal_mark_dict = {
                                "internal_mark": decrypted_message.decode()
                            }

                            intrr_value = internal_mark_dict["internal_mark"]
                            inter = float(intrr_value)
                            intrr_vale = list(
                                filter(
                                    lambda x: x.get("course_code") == cours_code,
                                    internalmark_list,
                                )
                            )
                            if intrr_vale:
                                inter_value_dict = intrr_vale[0]
                                inter_value_dict["intern"] += inter

                            else:
                                internalmark_list.append(
                                    {
                                        "intern": inter,
                                        "course_name": cours_name,
                                        "course_code": cours_code,
                                        "course_type": cours_type,
                                        "internstatus": "True",
                                        "max_mark": max_mark,
                                    }
                                )
                                internalmark_list2.append(
                                    {
                                        "intern": inter,
                                        "course_name": cours_name,
                                        "course_code": cours_code,
                                        "course_type": cours_type,
                                        "internstatus": "True",
                                        "max_mark": max_mark,
                                    }
                                )

                        else:
                            intrr_value = {
                                "intrr_value": "NA",
                                "internstatus": "False",
                            }
                            internalmark_list.append(internal_mark_dict)

                    externalmark_list = []

                    # ==============PLVF Mark ===========================#
                    # f"{digitfalsenum=}")
                    plvfmarkentry = PLVFMarkEntry.objects.filter(
                        digital_false_no_id__in=digitfalsenum,
                        student_semester_course__student_semester__student_details__student__user_id=candidate,
                    )
                    attended_plvf = set()
                    if not plvfmarkentry:
                        plvfmarkentry = "NA"

                        ##################################

                    else:
                        crs_prms_value = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="External Marks",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(max_mark=Sum("mrk_flt"))
                        )

                        crs_prms_value_esa = (
                            CourseParamsValue.objects.filter(
                                course_id__in=courses,
                                course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                                course_parms_programme_type__programme_type_id=prgm_type_id,
                            )
                            .values("course__code")
                            .order_by("course__code")
                            .annotate(
                                mrk_flt=Cast("course_parmas_value", FloatField())
                            )
                            .annotate(min_mark=Sum("mrk_flt"))
                        )

                        for plvf in plvfmarkentry:
                            plvffinalmark_list = 0
                            digi_false = plvf.digital_false_no
                            attended_plvf.add(digi_false.id)
                            # =====================PLVF Student Grace Mark Decryptions =========================#
                            studgracemark = StudentGraceMark.objects.filter(
                                digital_false_no=digi_false
                            ).first()

                            if not studgracemark:
                                studgracemark = "NA"

                            else:
                                stud_grc_value = 0

                                lenth = len(studgracemark.mark) - 1
                                mystudgrace = studgracemark.mark[2:lenth]

                                decrypted_message = f_mark.decrypt(
                                    (str(mystudgrace).encode())
                                )
                                studgrace_mark_dict = {
                                    "studgrace_mark": decrypted_message.decode()
                                }

                                stud_grc_value = studgrace_mark_dict[
                                    "studgrace_mark"
                                ]
                                plvffinalmark_list = float(
                                    plvffinalmark_list
                                ) + float(stud_grc_value)
                            # ------------------------------PLVF Mark Decryptions--------------------------#
                            cours_name = (
                                plvf.student_semester_course.prgm_sem_course.course.title
                            )
                            cours_code = (
                                plvf.student_semester_course.prgm_sem_course.course.code
                            )
                            cours_type = (
                                plvf.student_semester_course.prgm_sem_course.course.course_type.id
                            )

                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(plvf.mark) - 1
                            plvfmark = plvf.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(plvfmark).encode())
                            )
                            plvf_mark_dict = {
                                "plvf_mark": decrypted_message.decode()
                            }

                            plvf_value = plvf_mark_dict["plvf_mark"]
                            plvffinalmark_list = float(plvffinalmark_list) + float(
                                plvf_value
                            )

                            extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value,
                                )
                            )
                            ext_max_mark = 0
                            if extrl_:
                                ext_max_mark = extrl_[0].get("max_mark")

                            m_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code") == cours_code,
                                    crs_prms_value_esa,
                                )
                            )
                            ext_min_mark = 0
                            if m_extrl_:
                                ext_min_mark = m_extrl_[0].get("min_mark")

                            plvffinalmark_dict = {
                                "final": plvffinalmark_list,
                                "course_name": cours_name,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                            }
                            wth_hld = WithHeldStudentsCourse.objects.filter(
                                digital_false_no=plvf.digital_false_no,
                                status_id=ACTIVE_STATE,
                            )
                            # f"plvf{wth_hld=}")
                            if wth_hld:
                                plvffinalmark_dict["externalstatus"] = "False"
                            else:
                                plvffinalmark_dict["externalstatus"] = "True"
                                abst = ExamRegistrationCourseMapper.objects.filter(
                                    student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                                ).first()
                                if abst.status_id == 25 or abst.status_id == 26:
                                    plvffinalmark_dict["externalstatus"] = "Absent"
                            externalmark_list.append(plvffinalmark_dict)

                    ############################################

                    ##################################

                    digis = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation ",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .exclude(id__in=attended_plvf)
                        .all()
                    )
                    is_pass = True

                    ###########################################
                    falsenumark = (
                        FalseNumberMark.objects.select_related(
                            "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(digital_false_no_id__in=digitfalsenum)
                        .all()
                    )

                    crs_prms_value_exr = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="External Marks",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )

                    crs_prms_value_esa = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="ESA Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )
                    # #f"{falsenumark=}")
                    attended_externals = set()
                    for mark in falsenumark:
                        attended_externals.add(mark.digital_false_no.id)
                        finalmark_list = 0
                        digi_mark = mark.digital_false_no

                        cours_nme = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )

                        cours_code = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_exr,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        if mark:
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(mark.mark) - 1
                            mymark = mark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mymark).encode())
                            )
                            external_mark_dict = {
                                "external_mark": decrypted_message.decode()
                            }
                            exnl_value = external_mark_dict["external_mark"]

                            finalmark_list = float(exnl_value)
                        else:
                            external_mark_dict = {"external_mark": "NA"}

                        # ==================Student Moderation Mark Decryptions=========================================#
                        studmodemark = StudentModerationMark.objects.filter(
                            digital_false_no=digi_mark
                        ).first()

                        if not studmodemark:
                            studmodemark = "NA"

                        else:
                            stud_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studmodemark.mark) - 1
                            mystudmark = studmodemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudmark).encode())
                            )
                            studmoder_mark_dict = {
                                "studexternal_mark": decrypted_message.decode()
                            }

                            stud_value = studmoder_mark_dict["studexternal_mark"]

                            finalmark_list = float(finalmark_list) + float(
                                stud_value
                            )

                        # =====================Student Grace Mark Decryptions =========================#
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_mark
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                            finalmark_list = float(finalmark_list) + float(
                                stud_grc_value
                            )

                        # ==================== plvfmarkentry ====================================#
                        plvfmarkentry = PLVFMarkEntry.objects.filter(
                            digital_false_no=digi_mark,
                            student_semester_course__student_semester__student_details__student__user_id=candidate,
                        ).first()
                        if not plvfmarkentry:
                            plvfmarkentry = "NA"
                        else:
                            plvf_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(plvfmarkentry.mark) - 1
                            plvfmark = plvfmarkentry.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(plvfmark).encode())
                            )
                            plvf_mark_dict = {
                                "plvf_mark": decrypted_message.decode()
                            }

                            plvf_value = plvf_mark_dict["plvf_mark"]
                            finalmark_list = float(finalmark_list) + float(
                                plvf_value
                            )
                        extre_vale = list(
                            filter(
                                lambda x: x.get("course_code") == cours_code,
                                externalmark_list,
                            )
                        )

                        if extre_vale:
                            extr_value_dict = extre_vale[0]
                            extr_value_dict["final"] += finalmark_list
                        else:
                            finalmark_dict = {
                                "final": finalmark_list,
                                "course_name": cours_nme,
                                "course_code": cours_code,
                                "course_type": cours_type,
                                "max_mark": ext_max_mark,
                                "min_mark": ext_min_mark,
                            }
                            # (f"{finalmark_dict=}")
                        d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=d_f_no.digital_false_no,
                            status_id=ACTIVE_STATE,
                        )
                        # #f"{wth_hld=}")
                        if wth_hld:
                            finalmark_dict["externalstatus"] = "False"
                        else:
                            finalmark_dict["externalstatus"] = "True"
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=mark.digital_false_no.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                finalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(finalmark_dict)
                        # externalmark_list.append(finalmark_dict)
                    # -------- Grade card fetching -----------------------------------

                    not_attended_externals = (
                        DigitalFalseNumber.objects.select_related(
                            "exam_registration_course__student_semester_course__prgm_sem_course__course__course_type"
                        )
                        .filter(
                            id__in=digitfalsenum,
                            exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                        )
                        .exclude(
                            id__in=attended_externals,
                        )
                        .exclude(
                            exam_registration_course__student_semester_course__prgm_sem_course__course__course_type__title__in=[
                                "Project/Dissertation ",
                                "Practical",
                                "Viva voce",
                                "Field Practicum",
                            ],
                        )
                        .all()
                    )
                    for mark in not_attended_externals:
                        finalmark_list = 0
                        cours_nme = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            mark.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_exr,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark")

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")
                        plvf_value = 0
                        finalmark_dict = {
                            "final": finalmark_list,
                            "course_name": cours_nme,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                            "externalstatus": "True",
                        }

                        externalmark_list.append(finalmark_dict)

                    digital_marks_list = []
                    falsenumbermark = FalseNumberMark.objects.filter(
                        digital_false_no_id__in=digitfalsenum
                    )
                    for false_mark in falsenumbermark:
                        # digi_mark=false_mark.digital_false_no
                        digital_marks_list.append(false_mark.digital_false_no)
                    if falsenumbermark:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digital_marks_list
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    else:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no_id__in=digitfalsenum
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    grade_list = []
                    gragdata = gradeserializer.data
                    for grd in gragdata:
                        grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "grade_point": grd["grade_point"],
                                "credit_point": grd["credit_point"],                               
                                "total": grd["description"],
                            }
                        )

                    # ================================PLVF Grade Card Fetching===========================#
                    plvf_marks_list = []
                    plvfmarks = PLVFMarkEntry.objects.filter(
                        digital_false_no__in=digitfalsenum
                    )

                    for plvfmark in plvfmarks:
                        # digi_mark=false_mark.digital_false_no
                        plvf_marks_list.append(plvfmark.digital_false_no)
                    if plvfmarks:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=plvf_marks_list
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    else:
                        gradecard = GradeCard.objects.filter(
                            digital_false_no__in=digitfalsenum
                        )
                        gradeserializer = GradeCardSerializer(gradecard, many=True)

                    plvf_gragdata = gradeserializer.data
                    
                    
                    for grd in plvf_gragdata:

                        grade_list.append(
                            {
                                "grade": grd["grade"],
                                "grade_status": grd["status"],
                                "grade_couser": grd["course_code"],
                                "grade_course_type": grd["course_type"],
                                "grade_point": grd["grade_point"],
                                "credit_point": grd["credit_point"],
                                "total": grd["description"],
                            }
                        )

                    # StudentSemesterCourseInternalMark
                    # ------------------------------------------------------------------------------
                    # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

                    # examprgmsem mapping to get semester

                    exmprgmsemeter = ExamProgrammeSemesterMapping.objects.get(
                        exam=exam_id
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
                    # condition checking current semester equal to final semester
                    sem_wise_mark = []
                    is_final_sem = "False"
                    sgpa_mark = []
                    course_pass = "PASSED"
                    if current_semester == final_sem:
                        cgpa_status = "True"
                        mark_dict_list = {"status": cgpa_status}

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                        ).all()

                        sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                        is_final_sem = "True"
                        sgpa_mark = json.loads(json.dumps(sgpaserilizer.data))

                        failed_sgpa = list(
                            filter(lambda x: x.get("status") != 48, sgpa_mark)
                        )
                        if failed_sgpa != []:
                            course_pass = "FAILED"

                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))

                        sem_wise_courses = list(
                            DigitalFalseNumber.objects.filter(
                                exam_registration_course__student_semester_course__student_semester__student_details__student__user_id=candidate,
                                exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            ).values(
                                course=F(
                                    "exam_registration_course__student_semester_course__prgm_sem_course__course"
                                ),
                                semester=F(
                                    "exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester__title"
                                ),
                            )
                        )

                        sem_dic = {}

                        for sem_wise_course in sem_wise_courses:
                            semester = sem_wise_course.get("semester")
                            course = sem_wise_course.get("course")

                            semester_courses = sem_dic.get(semester, [])

                            semester_courses.append(course)
                            sem_dic[semester] = semester_courses

                        for key, val in sem_dic.items():
                            crs_temp = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Internal Marks",
                                        "External Marks",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(max_mark=Sum("mrk_flt"))
                            )

                            # crs_temp["semester"] = key
                            # ((crs_temp))

                            course_temp_esa = (
                                CourseParamsValue.objects.filter(
                                    course_id__in=val,
                                    course_parms_programme_type__course_parms__title__in=[
                                        "Course Pass Minimum",
                                    ],
                                    course_parms_programme_type__programme_type_id=prgm_type_id,
                                )
                                .values("course__code")
                                .order_by("course__code")
                                .annotate(
                                    mrk_flt=Cast(
                                        "course_parmas_value", FloatField()
                                    )
                                )
                                .aggregate(min_mark=Sum("mrk_flt"))
                            )

                            tmp_dict = {}
                            tmp_lst = list(
                                filter(
                                    lambda x: x.get("semester") == key, sgpa_mark
                                )
                            )
                            if tmp_lst:
                                tmp_dict = tmp_lst[0]
                                tmp_dict["max_mark"] = crs_temp["max_mark"]
                                tmp_dict["min_mark"] = course_temp_esa["min_mark"]
                                mark_dict_list = {
                                    "status": cgpa_status,
                                    "sgpa_mark": sgpa_mark,
                                }
                    else:
                        cgpa_status = "False"

                        sgpa = SGPA.objects.filter(
                            student_semester__student_details__student__user_id=candidate,
                            student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem,
                        ).all()
                        sgpaserilizer = SGPASerializer(sgpa, many=True)
                        is_final_sem = "False"

                        sgpa_mark = json.loads(json.dumps(sgpaserilizer.data))

                        sgpa_mark.sort(key=lambda x: int(x.get("semester", 0)))
                        mark_dict_list = {
                            "status": cgpa_status,
                            "sgpa_mark": sgpa_mark,
                        }

                    external_data = []
                    new_data = []
                    finalmarkdata = []
                    exam_datas = {
                        "exam_name": exmprgmsemeter.exam.title,
                        "exam_code": exmprgmsemeter.exam.code,
                        "exam_year": exmprgmsemeter.exam.year,
                        "exam_month": exmprgmsemeter.exam.month,
                        "semester": current_semester,
                    }

                    if len(externalmark_list) > 0:
                        course_codes = set()
                        for ext in externalmark_list:
                            for inte in internalmark_list:
                                if ext["course_code"] == inte["course_code"]:
                                    # f"{ext['course_code']=}")
                                    # f"{ext=}")
                                    x = float(ext["final"]) + float(inte["intern"])
                                    external_data.append(
                                        {
                                            "externalstatus": ext[
                                                "externalstatus"
                                            ],
                                            "course_name": inte["course_name"],
                                            "total": x,
                                            "intern": inte["intern"],
                                            "intern_max": inte.get("max_mark"),
                                            "final": ext["final"],
                                            "external_max": ext.get("max_mark"),
                                            "external_min": ext.get("min_mark"),
                                            "coure": inte["course_code"],
                                            "course_type": inte["course_type"],
                                        }
                                    )
                                else:
                                    # "in else")
                                    if inte["course_type"] == 13:
                                        # f"{inte=}")
                                        # f"{ext=}")

                                        crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title="Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            )
                                            .annotate(max_mark=Sum("mrk_flt"))
                                        )

                                        intern_max = "-"
                                        intern_min = "="
                                        if crs:
                                            intern_max = crs[0].get("max_mark")
                                        # f"{intern_max=}")
                                        x = float(inte["intern"])
                                        external_data.append(
                                            {
                                                "externalstatus": "True",
                                                "course_name": inte["course_name"],
                                                "total": x,
                                                "intern": inte["intern"],
                                                "intern_max": intern_max,
                                                "final": "-",
                                                "external_max": "-",
                                                "external_min": "-",
                                                "coure": inte["course_code"],
                                                "course_type": inte["course_type"],
                                            }
                                        )
                        # f"{external_data=}")
                        graderesultstatr = []
                        # print(f"{grade_list=}")
                        graded_courses = set(
                            map(lambda x: x.get("grade_couser"), grade_list)
                        )
                        ungraded_courses = list(
                            filter(
                                lambda x: x.get("coure") not in graded_courses,
                                external_data,
                            )
                        )
                        # print(f"{ungraded_courses=}")
                        for i in grade_list:
                            for j in external_data:
                                if i["grade_couser"] == j["coure"]:
                                    graderesultstatr.append(i["grade_status"])
                                    if j["coure"] not in course_codes:
                                        lenth = len(i["total"]) - 1
                                        plvfmark = i["total"][2:lenth]
                                        decrypted_message = f_mark.decrypt(
                                            (str(plvfmark).encode())
                                        )

                                        new_data.append(
                                            {
                                                "externalstatus": j[
                                                    "externalstatus"
                                                ],
                                                "final": j["final"],
                                                "external_max": j.get(
                                                    "external_max"
                                                ),
                                                "external_min": j.get(
                                                    "external_min"
                                                ),
                                                "course_name": j["course_name"],
                                                "course_code": j["coure"],
                                                "course_type": j["course_type"],
                                                "gradestatus": i["grade_status"],
                                                "total": decrypted_message.decode(),
                                                "grade_point": i["grade_point"],
                                                "credit_point": i["credit_point"],
                                                "grade": i["grade"],
                                                "intern": j["intern"],
                                            }
                                        )
                                    course_codes.add(j["coure"])
                                if j["course_type"] == 13:
                                    if j["coure"] not in course_codes:
                                        crs = (
                                            CourseParamsValue.objects.filter(
                                                course__code=inte.get(
                                                    "course_code"
                                                ),
                                                course_parms_programme_type__course_parms__title="Internal Marks",
                                                course_parms_programme_type__programme_type_id=prgm_type_id,
                                            )
                                            .values("course__code")
                                            .order_by("course__code")
                                            .annotate(
                                                mrk_flt=Cast(
                                                    "course_parmas_value",
                                                    FloatField(),
                                                )
                                            )
                                            .annotate(max_mark=Sum("mrk_flt"))
                                        )

                                        intern_max = "-"
                                        intern_min = "="
                                        if crs:
                                            intern_max = crs[0].get("max_mark")
                                        # f"{intern_max=}")

                                        new_data.append(
                                            {
                                                "externalstatus": j[
                                                    "externalstatus"
                                                ],
                                                "final": j["final"],
                                                "external_max": "-",
                                                "external_min": "-",
                                                "internal_max": intern_max,
                                                "course_name": j["course_name"],
                                                "course_code": j["coure"],
                                                "course_type": j["course_type"],
                                                "gradestatus": "PASS",
                                                "total": j["total"],
                                                "grade": "",
                                                "intern": j["intern"],
                                            }
                                        )
                                    course_codes.add(j["coure"])

                        for j in ungraded_courses:
                            # graderesultstatr.append(i["grade_status"])
                            # if j["coure"] not in course_codes:
                            #     lenth = len(i["total"]) - 1
                            #     plvfmark = i["total"][2:lenth]
                            #     decrypted_message = f_mark.decrypt(
                            #         (str(plvfmark).encode())
                            #     )
                            if j["final"] == 0:
                                total_maark = 0
                            else:
                                total_maark = (decrypted_message.decode(),)
                            new_data.append(
                                {
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": i["grade_status"],
                                    "total": total_maark,
                                    "grade": "FAIL",
                                    "intern": j["intern"],
                                }
                            )
                            course_codes.add(j["coure"])

                    else:
                        is_pass = False
                        is_with_hld = not (
                            all(
                                map(
                                    lambda x: (x.get("externalstatus")),
                                    externalmark_list,
                                )
                            )
                        )
                        # #f"{is_with_hld=}")
                        _ = list(map(lambda x: x.pop("total", -1), grade_list))
                        finalmarkdata.sort(key=lambda x: x.get("course_code"))
                        data = {
                            "candidate_name": fullname,
                            "candidate_code": candidate_code,
                            "user": candidate,
                            "programme_name": prgm_name,
                            "semester": current_semester,
                            "is_final_sem": is_final_sem,
                            "intern_mark": internalmark_list,
                            "internal_data": finalmarkdata,
                            "sgpa_list": mark_dict_list,
                            "internalmark_list2": internalmark_list2,
                            "exam_data": exam_datas,
                            "grade_list": grade_list,
                            "externalmark_list": externalmark_list,
                            "ca_awarded": 0,
                            "ca_max": 0,
                            "ca_min": 0,
                            "esa_awarded": 0,
                            "esa_max": 0,
                            "esa_min": 0,
                            "total_awarded": 0,
                            "total_max": 0,
                            "total_min": 0,
                            "result_status": "WITH HELD"
                            if is_with_hld
                            else "PASSED"
                            if is_pass
                            else (
                                "FAILED"
                                if (len(finalmarkdata) > 0)
                                else "EXTERNL MARK ENTRY EMPTY"
                            ),
                            "semester_marks": sem_wise_mark,
                            "grand_total": 0,
                            "generation_status": generation_status,
                            "exam_reg": exam_reg.id,
                            "verify": encrypted_message,
                            "sign": sign,
                            "gen_date": date_gen,
                            "course_pass": "FAILED"
                            # "apprvl_date": signed_date,
                        }
                        # #f"{internalmark_list=}")
                        for inte in internalmark_list:
                            # (f"{inte=}")
                            # #"III")
                            external_data.append(
                                {
                                    "externalstatus": "ABSENT",
                                    "course_name": inte["course_name"],
                                    "total": "-",
                                    "intern": inte["intern"],
                                    "intern_max": inte.get("max_mark"),
                                    "final": "-",
                                    "external_max": "-",
                                    "external_min": "-",
                                    "max_mark": "-",
                                    "coure": inte["course_code"],
                                    "course_type": inte["course_type"],
                                }
                            )

                        graderesultstatr = []

                        for j in external_data:
                            # "herre...")
                            new_data.append(
                                {
                                    "user": int(request.user.id),
                                    "externalstatus": j["externalstatus"],
                                    "final": j["final"],
                                    "external_max": j.get("external_max"),
                                    "external_min": j.get("external_min"),
                                    "course_name": j["course_name"],
                                    "course_code": j["coure"],
                                    "course_type": j["course_type"],
                                    "gradestatus": "ABSENT",
                                    "total": j["total"],
                                    "grade": "ABSENT",
                                    "grade_point": j["grade_point"],
                                "   credit_point": j["credit_point"],
                                    "intern": j["intern"],
                                }
                            )

                    finalmarkdata = []
                    coursecodeslist = set()
                    # Course Pass Minimum
                    crs_prms_value = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Course Pass Minimum",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(min_mark=Sum("mrk_flt"))
                    )
                    crs_prms_credits = (
                        CourseParamsValue.objects.filter(
                            course_id__in=courses,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast(
                                "course_parmas_value", FloatField()
                            )
                        )
                        .annotate(credits=Sum("mrk_flt"))
                    )
                    # (f"{internalmark_list=}")
                    # f"{new_data=}")
                    for i in internalmark_list:
                        for j in new_data:
                            if i["course_code"] == j["course_code"]:
                                # ("TTTT")
                                crs_extrl_ = tuple(
                                    filter(
                                        lambda x: x.get("course__code")
                                        == i["course_code"],
                                        crs_prms_value,
                                    )
                                )
                                crs_min_mark = 0
                                if crs_extrl_:
                                    crs_min_mark = crs_extrl_[0].get("min_mark")
                                
                                crs_credits_extrl_ = tuple(
                                                filter(
                                                    lambda x: x.get("course__code")
                                                    == i["course_code"],
                                                    crs_prms_credits,
                                                )
                                            )
                                crs_credits = 0
                                if crs_credits_extrl_:
                                    crs_credits = crs_credits_extrl_[0].get("credits")

                                if i["course_code"] not in coursecodeslist:
                                    finalmarkdata.append(
                                        {
                                            "externalstatus": i["internstatus"],
                                            "final": j["final"],
                                            "external_max": j.get("external_max"),
                                            "external_min": j.get("external_min"),
                                            "course_name": i["course_name"],
                                            "course_code": i["course_code"],
                                            "course_type": i["course_type"],
                                            "gradestatus": j["gradestatus"],
                                            "total": j["total"],
                                            "grade_point": j["grade_point"],
                                            "credit_point": j["credit_point"],
                                            "grade": j["grade"],
                                            "intern": i["intern"],
                                            "intern_max": i.get("max_mark")
                                            if i.get("course_type") != 13
                                            else j.get("internal_max"),
                                            "course_min": crs_min_mark,
                                            "credits": crs_credits
                                        }
                                    )
                                    coursecodeslist.add(i["course_code"])

                    # f"{finalmarkdata=}")

                    for i in internalmark_list:
                        for j in new_data:
                            crs_extrl_ = tuple(
                                filter(
                                    lambda x: x.get("course__code")
                                    == j["course_code"],
                                    crs_prms_value,
                                )
                            )
                            crs_min_mark = 0
                            if crs_extrl_:
                                crs_min_mark = crs_extrl_[0].get("min_mark")

                            if i["course_code"] not in coursecodeslist:
                                if i["course_type"] == 13:
                                    grades = ""
                                    gradestatus = "PASS"
                                else:
                                    percentage = (int(i["intern"]) / 100) * 100
                                    gpoints = percentage / 10

                                    if gpoints >= 9.0:
                                        grades = "A+"
                                    if gpoints >= 8.0 and gpoints < 9.0:
                                        grades = "A"
                                    if gpoints >= 7.0 and gpoints < 8.0:
                                        grades = "B"
                                    if gpoints >= 6.0 and gpoints < 7.0:
                                        grades = "C"
                                    if gpoints >= 5.0 and gpoints < 6.0:
                                        grades = "D"
                                    if gpoints >= 4.0 and gpoints < 5.0:
                                        grades = "E"
                                    if gpoints < 4.0:
                                        grades = "F"
                                    if (int(i["intern"]) / 100) * 100 >= 50:
                                        gradestatus = "PASS"
                                    else:
                                        gradestatus = "FAIL"

                                    finalmarkdata.append(
                                        {
                                            "externalstatus": i["internstatus"],
                                            "final": "-",
                                            "external_max": "-",
                                            "external_min": "-",
                                            "course_name": i["course_name"],
                                            "course_code": i["course_code"],
                                            "course_type": i.get("course_type"),
                                            "gradestatus": gradestatus,
                                            "total": i["intern"],
                                            "grade": grades,
                                            "intern": i["intern"],
                                            "intern_max": i.get("max_mark"),
                                            "course_min": crs_min_mark,

                                        }
                                    )
                                    coursecodeslist.add(i["course_code"])

                    ca_awarded = 0.0
                    ca_max = 0.0
                    ca_min = 0.0

                    esa_awarded = 0.0
                    esa_max = 0.0
                    esa_min = 0.0

                    total_awarded = 0.0
                    total_max = 0.0
                    total_min = 0.0

                    total_previous = 0.0

                    for mrk_ in sgpa_mark:
                        if mrk_.get("semester"):
                            if (mrk_.get("semester") != current_semester) and (
                                mrk_.get("total") != ""
                            ):
                                total_previous += float(mrk_.get("total"))

                    for digi in digis:
                        is_pass = False
                        digi_false = digi.id
                        cours_type = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        # f"{cours_type=}")
                        studgracemark = StudentGraceMark.objects.filter(
                            digital_false_no=digi_false
                        ).first()

                        if not studgracemark:
                            studgracemark = "NA"

                        else:
                            stud_grc_value = 0
                            # with open("pvt_key_me.pem", "r") as privatefile:
                            #     private_key = privatefile.read()

                            # f = Fernet(private_key.encode())

                            lenth = len(studgracemark.mark) - 1
                            mystudgrace = studgracemark.mark[2:lenth]

                            decrypted_message = f_mark.decrypt(
                                (str(mystudgrace).encode())
                            )
                            studgrace_mark_dict = {
                                "studgrace_mark": decrypted_message.decode()
                            }

                            stud_grc_value = studgrace_mark_dict["studgrace_mark"]
                            plvffinalmark_list = float(plvffinalmark_list) + float(
                                stud_grc_value
                            )
                        # ------------------------------PLVF Mark Decryptions--------------------------#
                        cours_name = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                        )
                        cours_code = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                        )
                        cours_type = (
                            digi.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                        )

                        plvf_value = 0
                        # with open("pvt_key_me.pem", "r") as privatefile:
                        #     private_key = privatefile.read()

                        # f = Fernet(private_key.encode())

                        plvf_value = 0.0  # plvf_mark_dict["plvf_mark"]
                        plvffinalmark_list = 0.0

                        extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value,
                            )
                        )
                        ext_max_mark = 0
                        if extrl_:
                            ext_max_mark = extrl_[0].get("max_mark", 0.0)

                        m_extrl_ = tuple(
                            filter(
                                lambda x: x.get("course__code") == cours_code,
                                crs_prms_value_esa,
                            )
                        )
                        ext_min_mark = 0
                        if m_extrl_:
                            ext_min_mark = m_extrl_[0].get("min_mark")

                        plvffinalmark_dict = {
                            "final": plvffinalmark_list,
                            "course_name": cours_name,
                            "course_code": cours_code,
                            "course_type": cours_type,
                            "max_mark": ext_max_mark,
                            "min_mark": ext_min_mark,
                            "grade_status": "ABSENT",
                        }
                        wth_hld = WithHeldStudentsCourse.objects.filter(
                            digital_false_no=digi.id,
                            status_id=ACTIVE_STATE,
                        )
                        # f"plvf{wth_hld=}")
                        if wth_hld:
                            plvffinalmark_dict["externalstatus"] = "False"
                        else:
                            plvffinalmark_dict["externalstatus"] = "True"
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=digi.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                plvffinalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(plvffinalmark_dict)
                    for grade in grade_list:
                        print(type(grade['grade_course_type'] ))
                        if (grade['grade_course_type']) == '7':
                            credit_points = grade['credit_point']
                            grade_points = grade['grade_point']
                            grade = grade['grade']
                    for extr_mrk in externalmark_list:
                        # f"{extr_mrk=}")
                        temp_ex = list(
                            filter(
                                lambda x: x.get("course_code")
                                == extr_mrk.get("course_code"),
                                finalmarkdata,
                            )
                        )
                        
                        if extr_mrk.get("course_type") == 7:
                            crs_prms_credits = CourseParamsValue.objects.filter(
                            course_id__in=courses,course__course_type__id =7,
                            course_parms_programme_type__course_parms__title="Credits",
                            course_parms_programme_type__programme_type_id=prgm_type_id,).values("course_parmas_value")
                            for crs_val in crs_prms_credits:
                                crsval=crs_val['course_parmas_value']

                               
                            
                        if temp_ex == []:
                            finalmarkdata.append(
                                {
                                    "externalstatus": "True",
                                    "final": extr_mrk.get("final", "-"),
                                    "external_max": extr_mrk.get("max_mark", "-"),
                                    "external_min": extr_mrk.get("min_mark", "-"),
                                    "course_name": extr_mrk.get(
                                        "course_name", "-"
                                    ),
                                    "course_code": extr_mrk.get(
                                        "course_code", "-"
                                    ),
                                    "course_type": extr_mrk.get("course_type"),
                                    "gradestatus": "PASS"
                                    if extr_mrk.get("final", -1)
                                    >= extr_mrk.get("min_mark", "0")
                                    else "FAIL",
                                    "total": extr_mrk.get("final", "-"),
                                    "grade": "",
                                    "intern": "-",
                                    "intern_max": "-",
                                    "course_min": extr_mrk.get("min_mark", "-"),
                                    "credits": crsval if extr_mrk.get("course_type")  == 7 else "" , # need to add here
                                    "credit_point":credit_points if extr_mrk.get("course_type")  == 7 else "",
                                    "grade_point":grade_points if extr_mrk.get("course_type")  == 7 else "",
                                    "grade":grade if extr_mrk.get("course_type")  == 7 else "",
                                    
                                 
                                }
                            )
                            

                    plvf_course_types = {8, 9, 19}
                    plvf_courses_list = list(
                        filter(
                            lambda x: x.get("course_type") in plvf_course_types,
                            finalmarkdata,
                        )
                    )
                    plvf_pass = (
                        len(plvf_courses_list) > 0
                        and len(
                            list(
                                filter(
                                    lambda x: (x.get("gradestatus") != "PASS"),
                                    plvf_courses_list,
                                )
                            )
                        )
                        == 0
                    )
                    for mrk in finalmarkdata:
                        # (f"{is_pass=}")
                        # (f"{mrk.get('externalstatus')=}")
                        is_pass = is_pass and (mrk.get("gradestatus") == "PASS")
                        intern_ = mrk.get("intern", 0.0)
                        intern_max = mrk.get("intern_max", 0.0)
                        intern_min = mrk.get("intern_min", 0.0)
                        if intern_ != "-":
                            ca_awarded += intern_
                        if intern_max != "-":
                            # intern_max)
                            ca_max += intern_max
                        if intern_min != "-":
                            ca_min += intern_min

                        if mrk.get("final") == "-":
                            esa_awarded += 0.0
                            if mrk.get("grade") == "ABSENT":
                                mrk["final"] = "AB"
                        else:
                            esa_awarded += mrk.get("final", 0.0)
                        if (
                            mrk.get("external_max", "-") == "-"
                            or mrk.get("external_max") is None
                        ):
                            esa_max += 0.0
                        else:
                            esa_max += mrk.get("external_max", 0)

                        if mrk.get("external_min") == "-":
                            esa_min += 0.0
                        else:
                            esa_min += mrk.get("external_min")

                        if mrk.get("total") == "-":
                            total_awarded += 0.0
                        else:
                            total_awarded += float(mrk.get("total", 0.0))
                        if mrk.get("external_max") == "-":
                            if mrk.get("intern_max") == "-":
                                total_max += 0.0
                            else:
                                total_max += mrk.get("intern_max")
                        else:
                            if mrk.get("intern_max") == "-":
                                if mrk.get("external_max") is None:
                                    total_max += 0
                                else:
                                    total_max += mrk.get("external_max")
                            else:
                                total_max += mrk.get("external_max") + mrk.get(
                                    "intern_max"
                                )
                        if mrk.get("course_min") == "-":
                            total_min += 0.0
                        else:
                            total_min += mrk.get("course_min")

                        # #f"{total_min=}")
                        # #f"{mrk.get('intern_min')=}")
                        # #f"{mrk.get('external_min')=}")
                        if mrk.get("external_min") == 0.0:
                            mrk["external_min"] = "-"

                        if mrk.get("course_min") == 0.0:
                            mrk["course_min"] = "-"

                        if mrk.get("final") == 0.0:
                            mrk["final"] = "AB"

                        if mrk.get("external_max") == 0.0:
                            mrk["external_max"] = "-"
                        if mrk.get("total") == 0.0:
                            mrk["total"] = "-"
                        if mrk.get("total_min") == 0.0:
                            mrk["total_min"] = "-"
                        if mrk.get("total_max") == 0.0:
                            mrk["total_max"] = "-"

                    if (ca_min == 0.0) or (ca_min == 0):
                        ca_min = "-"
                    if (esa_min == 0.0) or (esa_min == 0):
                        esa_min = "-"

                    if course_pass == "PASSED":
                        grand_total = total_previous + total_awarded
                    else:
                        grand_total = total_awarded

                    # #f"{externalmark_list=}")

                    is_with_hld = not (
                        all(
                            map(
                                lambda x: (x.get("externalstatus")),
                                externalmark_list,
                            )
                        )
                    )
                    # #f"{is_with_hld=}")
                    # #f"{externalmark_list=}")
                    _ = list(map(lambda x: x.pop("total", -1), grade_list))
                    finalmarkdata.sort(key=lambda x: x.get("course_code"))
                    
                    data = {
                        "candidate_name": fullname,
                        "candidate_code": candidate_code,
                        "user": candidate,
                        "programme_name": prgm_name,
                        "prgm_group_id":prgm_group_id,
                        "prgm_type_id":prgm_type_id,
                        "program_class_id":program_class_id,
                        "program_class":program_class,
                        "semester": current_semester,
                        "is_final_sem": is_final_sem,
                        "intern_mark": internalmark_list,
                        "internal_data": finalmarkdata,
                        "sgpa_list": mark_dict_list,
                        "internalmark_list2": internalmark_list2,
                        "exam_data": exam_datas,
                        "grade_list": grade_list,
                        "externalmark_list": externalmark_list,
                        "ca_awarded": ca_awarded,
                        "ca_max": ca_max,
                        "ca_min": ca_min,
                        "esa_awarded": esa_awarded,
                        "esa_max": esa_max,
                        "esa_min": esa_min,
                        "total_awarded": total_awarded,
                        "total_max": total_max,
                        "total_min": total_min,
                        "result_status": "WITH HELD"
                        if is_with_hld
                        else "PASSED"
                        if is_pass
                        else "PASSED IN PRACTICAL ONLY"
                        if plvf_pass
                        else (
                            "FAILED"
                            if (len(finalmarkdata) > 0)
                            else "EXTERNL MARK ENTRY EMPTY"
                        ),
                        "semester_marks": sem_wise_mark,
                        "grand_total": int(grand_total+0.5),
                        "generation_status": generation_status,
                        "exam_reg": exam_reg.id,
                        "verify": encrypted_message,
                        "sign": sign,
                        "gen_date": date_gen,
                        "course_pass": course_pass
                        # "apprvl_date": signed_date,
                    }

                  
                    print(data)
                    complete_data.append(data)

                
                    complete_data = list(unique_everseen(complete_data))

                    return Response(
                      
                        data={"candidates": complete_data[0]},
                        # status_code=status.HTTP_200_OK,
                        )

        except Exception as e:
            logger.error(e, exc_info=True)
            print(e)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )


class SingleStudentView(APIView):
    def get(self, request):
        print("ppppppppppppp")
        other_api_url = 'http://erp:8000/certificates/single-student-details/22120137001/' 

        api_key = 'a205ce2c1554fb6f3d905805c99c8078d41d5a01'

        
         # Replace with the actual login API endpoint URL
        try:
            
            response = requests.get(other_api_url,headers={
                'Authorization': f'Token {api_key}'
            })
            if response.status_code == 401:
                print("Authentication failed. Check your credentials.")
            
            elif response.status_code == 200:
                data = response.json()
                print("Success! Received data:", data)
                
            # Assuming the response is in JSON
        # Process the response data from the other API
        # ...
        except requests.exceptions.RequestException as e:
        # Handle any request exceptions
            return HttpResponse('Error: Unable to make the API request', status=500)