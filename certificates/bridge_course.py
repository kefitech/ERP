# from util.pagination import *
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

from cryptography.fernet import Fernet
from django.contrib import auth, messages
from django.contrib.auth.models import User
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
from rest_framework.response import \
    Response  # get a perticular response every thing is okey then give 200 response
from rest_framework.serializers import Serializer
from rest_framework.views import APIView  # normal view can written API data
# from util.constants import *
from river.models import State
from river.utils.exceptions import RiverException
from simple_history.utils import (bulk_create_with_history,
                                  bulk_update_with_history)

import result
from camp_mgmt.assignexaminer import ExminersApproval
from certificates.serializers import (AllSemSGPASerializer, CollegeSerializer,
                                      GradeCardSerializer,
                                      ProgrammeSemesterListSerializers,
                                      SGPASerializer,
                                      SubsectionProgramGroupSerializer,
                                      SubsectionProgramSerializer,
                                      SubsectionProgramTypeSerializer)
from util.constants import (ACTIVE, ACTIVE_STATE, BAD_GATEWAY,
                            BAD_GATEWAY_ERROR_CODE, DELETE, FETCH_SUCCESS_MSG,
                            MRK_GENERATE_MSG, MRK_PUBLISH_MSG, PENDING,
                            PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                            SCHEME_FETCH_MSG, SEMESTER_FETCH_SUCCESS_MSG,
                            format_response, logger)
from util.models import (SGPA, CollegeProgramme, CourseMaster,
                         CourseParamsValue, DigitalFalseNumber, Examination,
                         ExamProgrammeSemesterMapping, ExamRegistration,
                         ExamRegistrationCourseMapper, FalseNumberMark,
                         GradeCard, MarkListTypeMaster, PLVFMarkEntry,
                         Programme, ProgrammeCourseSemester, ProgrammeSemester,
                         ResultPublish, StudentCertificateApproval,
                         StudentCertificateApprovalDetails,
                         StudentCertificateApprovalHeirarchy, StudentGraceMark,
                         StudentMarkList, StudentModerationMark,
                         StudentSemester, StudentSemesterCourseInternalMark,
                         SubsectionCollege, SubsectionProgramme,
                         UniversityRegulationSchemeProgramme, UserProfiles,
                         WithHeldStudentsCourse)
from util.serializers import (CollegeProgrammeSerializer,
                              ExaminationSerializer,
                              UniversityRegulationSchemeProgrammeNewSerializer)




class BridgeCourseMarkListGenerate(APIView):
    def get(self, request):
        # print("get")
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
                template_name="bridge_course_gen.html",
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
            pgsem_id = request.data.get("sem")
            # print(pgsem_id)
            programme = Programme.objects.filter(id=prgm_id).first()
            prgm_type_id = programme.programme_type
            prgm_name = programme.name

            pgmsemid=ProgrammeSemester.objects.filter(programme=prgm_id,course_list__course_type__id=21).values('course_list__name','semester__id')
            exam_id = Examination.objects.filter(id=exam_data).first()
            rslt_sts = ResultPublish.objects.filter(
                exam_id=exam_data, status__label="RESULT PUBLISHED"
            ).exists()
            if not rslt_sts:
                return format_response(
                    False,
                    "Result is not published",
                    {},
                    status_code=status.HTTP_200_OK,
                )
            examregcourse = (
                ExamRegistrationCourseMapper.objects.select_related("student_semester_course__student_semester")
                .filter(
                    student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    student_semester_course__prgm_sem_course__course__course_type__id=21,
                    exam_registration__exam=exam_id,

                )
                .distinct()
            )
            # print(typeof(examregcourse))
            complete_data = []

            student_semesters = set(examregcourse.values_list("student_semester_course__student_semester"))
            exam_regs=set(examregcourse.values_list("exam_registration__id"))

            mark_list_type = MarkListTypeMaster.objects.filter(
                name="BRIDGECOURSE"
            ).first()

            with open("public_key_certificate.pem", "r") as privatefile:
                private_key_cert = privatefile.read()
            f_cert = Fernet(private_key_cert.encode())

            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()

            f_mark = Fernet(private_key.encode())

            for exam_reg in exam_regs:
                examreg = {exam_reg}
                std_mrk_obj = StudentMarkList.objects.filter(
                    exam_registration_id=exam_reg,
                    mark_list_type=mark_list_type,
                ).first()
                # print(std_mrk_obj,'std')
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
                # print(std_cert,'certrt')
                date_gen = "Date of Generation."
                if std_cert:
                    # sign = std_cert.appr_auth_sign.tobytes()
                    date_gen = std_cert.created_on.strftime("%d-%m-%Y")
                # else:
                #     sign = b""
                # sign = sign.decode()
                # print(sign,'sign')
                generation_status = "PENDING"
                if is_generated:
                    generation_status = "GENERATED"
                    if std_mrk_obj.status.label == ACTIVE:
                        generation_status = "PUBLISHED"
                exam_reg_id=ExamRegistration.objects.filter(id__in=exam_reg).first()
                # print(exam_reg_id,'examregid')
                candidate = (
                    exam_reg_id.student_semester.student_details.student.user.id
                )
                # print(candidate)

                usr_prfl = UserProfiles.objects.filter(
                    user_id=candidate
                ).first()

                if usr_prfl:
                    fullname = usr_prfl.full_name.upper()
                else:
                    fullname = (
                        exam_reg_id.student_semester.student_details.student.user.get_full_name().upper()
                    )
                # print(fullname)
                # #f"{fullname=}")
                candidate_code = (
                    exam_reg_id.student_semester.student_details.student.user.username
                )
                # print(candidate_code)
                examregcousr = ExamRegistrationCourseMapper.objects.filter(
                    student_semester_course__prgm_sem_course__course__course_type__id=21,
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
                        student_semester_course__prgm_sem_course__course__course_type__id=21
                    )
                    .all()
                    .order_by(
                        "student_semester_course__prgm_sem_course__course_order"
                    )
                )
                # print(internalmark)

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
                            plvffinalmark_dict["externalstatus"] = False
                        else:
                            plvffinalmark_dict["externalstatus"] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course=plvf.digital_false_no.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                plvffinalmark_dict["externalstatus"] = "Absent"
                        externalmark_list.append(plvffinalmark_dict)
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
                grade_list = []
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
                sem_wise_mark = []
                is_final_sem = False
                external_data = []
                new_data = []
                finalmarkdata = []
                exam_datas = {
                    "exam_name": exmprgmsemeter.exam.title,
                    "exam_code": exmprgmsemeter.exam.code,
                    "exam_year": exmprgmsemeter.exam.year,
                    "exam_month": exmprgmsemeter.exam.month,
                    
                }
                # print(exam_datas,'exam_datas')
                # with open("pvt_key_me.pem", "r") as privatefile:
                #     private_key = privatefile.read()
                # f = Fernet(private_key.encode())

                # #(f"{externalmark_list=}")

                if len(externalmark_list) > 0:
                    # print('extern')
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
                    graderesultstatr = []
                    # f"{external_data=}")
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

                        data = {
                            "candidate_name": fullname,
                            "candidate_code": candidate_code,
                            "user": candidate,
                            "programme_name": prgm_name,
                            "semester": current_semester,
                            "is_final_sem": is_final_sem,
                            "intern_mark": internalmark_list,
                            "internal_data": finalmarkdata,
                            # "sgpa_list": mark_dict_list,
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
                            "exam_reg": exam_reg,
                            "verify": encrypted_message,
                            # "sign": sign,
                            "gen_date": date_gen
                            # "apprvl_date": signed_date,
                        }
                        # print(f"{internalmark_list=}")
                        for inte in internalmark_list:
                            # (f"{inte=}")
                            # print("III")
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
                    is_pass = True  # and (len(finalmarkdata) > 0)

                    total_previous = 0.0

                    # for mrk_ in sgpa_mark:
                    #     if mrk_.get("semester"):
                    #         if (mrk_.get("semester") != current_semester) and (
                    #             mrk_.get("total") != ""
                    #         ):
                    #             total_previous += float(mrk_.get("total"))
                    # #f"{externalmark_list=}")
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
                                    "externalstatus": True,
                                    "final": extr_mrk.get("final", "-"),
                                    "external_max": extr_mrk.get("max_mark", "-"),
                                    "external_min": extr_mrk.get("min_mark", "-"),
                                    "course_name": extr_mrk.get(
                                        "course_name", "-"
                                    ),
                                    "course_code": extr_mrk.get(
                                        "course_code", "-"
                                    ),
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
                        if mrk.get("external_max") == "-":
                            esa_max += 0.0
                        else:
                            esa_max += mrk.get("external_max")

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
                                total_max += mrk.get("external_max")
                            else:
                                total_max += mrk.get("external_max") + mrk.get(
                                    "intern_max"
                                )
                        if mrk.get("external_min") == "-":
                            if mrk.get("intern_min") == "-":
                                total_min += 0.0
                            else:
                                total_min += mrk.get("intern_min", 0.0)
                        else:
                            if mrk.get("intern_min") == "-":
                                total_min += mrk.get("external_min")
                            else:
                                total_min += mrk.get("external_min") + mrk.get(
                                    "intern_min", 0.0
                                )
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

                    if is_pass:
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
                    data = {
                        "candidate_name": fullname,
                        "candidate_code": candidate_code,
                        "user": candidate,
                        "programme_name": prgm_name+"(Bridge Course)",
                        "semester": current_semester,
                        "is_final_sem": is_final_sem,
                        "intern_mark": internalmark_list,
                        "internal_data": finalmarkdata,
                        # "sgpa_list": mark_dict_list,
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
                        else (
                            "FAILED"
                            if (len(finalmarkdata) > 0)
                            else "EXTERNL MARK ENTRY EMPTY"
                        ),
                        "semester_marks": sem_wise_mark,
                        "grand_total": grand_total,
                        "generation_status": generation_status,
                        "exam_reg": exam_reg,
                        "verify": encrypted_message,
                        # "sign": sign,
                        "gen_date": date_gen
                        # "apprvl_date": signed_date,
                    }

                    complete_data.append(data)
                complete_data = list(unique_everseen(complete_data))

            # (f"{complete_data=}")
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"candidates": complete_data},
                status_code=status.HTTP_200_OK,
                template_name="bridge_course_gen#.html",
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



class BridgeCourseMarkList(APIView):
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
                name="BRIDGECOURSE"
            ).first()

            if mark_list_type is None:
                return format_response(
                    False,
                    "Mark List Type master data does not exit.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="bridge_course_gen.html",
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
                    "MarkList Approval Hierarchy not specified.",
                    data={"examinations": []},
                    status_code=status.HTTP_200_OK,
                    template_name="bridge_course_gen.html",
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
                    template_name="bridge_course_gen.html",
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
                    # appr_auth_sign=sign,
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
                template_name="bridge_course_gen.html",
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



class BridgeCourseConsolidatedPublish(APIView):
    # print('publish')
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
                template_name="bridge_course_publish.html",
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
        # print('post')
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
            # print(exam_id,'ess')
            examregcourse = (
                ExamRegistrationCourseMapper.objects.select_related("student_semester_course__student_semester")
                .filter(
                    student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    student_semester_course__prgm_sem_course__course__course_type__id=21,
                    exam_registration__exam=exam_id,

                )
                .distinct())
            exam_regs=set(examregcourse.values_list("exam_registration__id"))
            # print(exam_regs,'exa,')
            active_status = State.objects.filter(label=ACTIVE).first()
          
            mark_list_type = MarkListTypeMaster.objects.filter(
                name="BRIDGECOURSE"
            ).first()

            for examreg in exam_regs :
                exam_reg_id=ExamRegistration.objects.filter(id__in=examreg).first()
                    
                _ = StudentMarkList.objects.filter(
                    exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam_registration__exam=exam_reg_id.exam,
                    status__label=PENDING,
                    mark_list_type=mark_list_type,
                ).update(status=active_status, updated_by=user)


            return format_response(
                True,
                MRK_PUBLISH_MSG,
                data={"": []},
                status_code=status.HTTP_200_OK,
                template_name="bridge_course_publish.html",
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
