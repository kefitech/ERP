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
from certificates.serializers import *
from util.constants import *
from util.models import *
from util.serializers import *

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
    per = float(gnd_total) / float(agr_total) * 100
    if per >= 60.0:
        return "FIRST CLASS"
    elif per >= 59 and per <= 50:
        return "SECOND CLASS"
    else:
        return "THIRD CLASS"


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
            exam_id = request.data.get("exam")
            clg_id = request.data.get("clg")
            schm_id = request.data.get("scheme")
            
            examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam=exam_id,
                )
                .all()
            )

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

                sgpa_mark = []
                if current_semester == final_sem:

                    sgpa = SGPA.objects.filter(
                        student_semester__student_details__student__user_id=candidate,
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    ).all()

                    # (f"{sgpa=}")
                    sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                    sgpa_mark = list(sgpaserilizer.data)

                    failed_sgpa = list(
                        filter(lambda x: x.get("status") != 48, sgpa_mark)
                    )
                    if failed_sgpa == []:

                        stud_det = exam_reg.student_semester.student_details
                        sum_mrk = SGPA.objects.filter(
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            student_semester__student_details=stud_det,
                        ).values_list("description", flat=True)

                        gnd_total = sum(map(mark_decrypt, sum_mrk))

                        reg_obj = (
                            UniversityRegulationSchemeProgrammeParams.objects.filter(
                                regulation_scheme_pgm__programme__id=prgm_id,
                                regulation_scheme_pgm__scheme_id=schm_id,
                                parameter__title="Aggregate Marks",
                            ).first()
                        )

                        if reg_obj:
                            aggr_mark = reg_obj.parameter_value
                        else:
                            return format_response(False,"Aggregate Mark Not Available",{},status_code=status.HTTP_200_OK,)

                
                        grade_class = find_class(aggr_mark, gnd_total)
                        # print(f"{grade_class=}")
                        cert_appln = StudentCertificateApplication.objects.filter(stud_base = exam_reg.student_semester.student_details.student)
                        if cert_appln.exists():
                            cert_appln_lst.append({
                                        "cert_appln_id":cert_appln.first().id,
                                        "candidate_code":candidate_code,
                                        "candidate_name":fullname,
                                        "class":"I"
                                        if grade_class == "FIRST CLASS"
                                        else "II"
                                        if grade_class == "SECOND CLASS"
                                        else "III"
                                        if grade_class == "THIRD CLASS"
                                        else "--"
                                        })
                            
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

            # prgm_id = request.data.get("prgm")
            # exam_id = request.data.get("exam")
            # clg_id = request.data.get("clg")
            # schm_id = request.data.get("scheme")


            prgm_id= request.data.get("programme_id")
            exam_id=request.data.get("examid")
            schm_id=request.data.get("scheme")
            clg_id = request.data.get("clg")
            group_id =request.data.get("group_id")

            examregs = (
                ExamRegistration.objects.select_related("student_semester")
                .filter(
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=clg_id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=prgm_id,
                    exam=exam_id,
                )
                .all()
            )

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

                sgpa_mark = []
                if current_semester == final_sem:

                    sgpa = SGPA.objects.filter(
                        student_semester__student_details__student__user_id=candidate,
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                    ).all()

                    # (f"{sgpa=}")
                    sgpaserilizer = AllSemSGPASerializer(sgpa, many=True)
                    sgpa_mark = list(sgpaserilizer.data)

                    failed_sgpa = list(
                        filter(lambda x: x.get("status") != 48, sgpa_mark)
                    )
                    if failed_sgpa == []:

                        stud_det = exam_reg.student_semester.student_details
                        sum_mrk = SGPA.objects.filter(
                            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_id,
                            student_semester__student_details=stud_det,
                        ).values_list("description", flat=True)

                        gnd_total = sum(map(mark_decrypt, sum_mrk))

                        reg_obj = (
                            UniversityRegulationSchemeProgrammeParams.objects.filter(
                                regulation_scheme_pgm__programme__id=prgm_id,
                                regulation_scheme_pgm__scheme_id=schm_id,
                                parameter__title="Aggregate Marks",
                            ).first()
                        )

                        if reg_obj:
                            aggr_mark = reg_obj.parameter_value
                        else:
                            return format_response(False,"Aggregate Mark Not Available",{},status_code=status.HTTP_200_OK,)

                
                        grade_class = find_class(aggr_mark, gnd_total)
                        # print(f"{grade_class=}")
                        cert_appln = StudentCertificateApplication.objects.filter(stud_base = exam_reg.student_semester.student_details.student)
                        if cert_appln.exists():
                            cert_appln_lst.append({
                                        "cert_appln_id":cert_appln.first().id,
                                        "candidate_code":candidate_code,
                                        "candidate_name":fullname,
                                        "class":"I"
                                        if grade_class == "FIRST CLASS"
                                        else "II"
                                        if grade_class == "SECOND CLASS"
                                        else "III"
                                        if grade_class == "THIRD CLASS"
                                        else "--"
                                        })

            programme=Programme.objects.filter(id=prgm_id).first()
            exam=Examination.objects.filter(id=exam_id).first()

            data = {
                "certificate_application": cert_appln_lst,
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.programme_class.title} {programme.title} ({programme.code})" if programme else "",
                # "date":date.today(),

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

