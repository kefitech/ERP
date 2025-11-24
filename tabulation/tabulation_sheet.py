import datetime
import json
import logging
import traceback
from datetime import date, datetime
from re import template

from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db.models import F, Q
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
from river.utils.exceptions import RiverException
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
)

from util.constants import *
from util.models import *
from util.pagination import *
from util.serializers import *

from .serializers import *

logger = logging.getLogger(__name__)
from configparser import ConfigParser

import psycopg2
from cryptography.fernet import Fernet
from django.db.models import Q
from iteration_utilities import unique_everseen
from psycopg2.extras import Json

from .moderation import config_uat2


# green sheet  #extended tabulation sheet
class ExtendedTabulationSheet(ListAPIView):
    def get(self, request):
        try:
            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = [subsect.sub_section for subsect in staffsection]
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection
            )
            prgm_type = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser = ProgrammeTypeMasterSerializer(prgm_type, many=True)
            return format_response(
                True,
                "success",
                data={"prg_type_ser": prg_type_ser.data},
                status_code=status.HTTP_200_OK,
                template_name="extended_tabulation_sheet.html",
            )
        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="extended_tabulation_sheet.html",
            )

    def post(self, request):
        try:
            input_data = request.data["data_col_list"]
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute(
                "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                [Json(input_data), "first", "second"],
            )
            curfirst = conn.cursor("first")
            cursecond = conn.cursor("second")
            result1 = curfirst.fetchall()
            result2 = cursecond.fetchall()
            res2 = [x[0] for x in result2]
            res1 = [x[0] for x in result1]
            return format_response(
                True,
                "success",
                {"stdlist": res1, "courses": res2},
                status_code=status.HTTP_200_OK,
                template_name="pass_percentage_analysis.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="exam-registration_view/programmes.html",
            )

# green sheetprint =  #extended tabulation sheet print
class ExtendedTabulationSheetPrint(ListAPIView):
    def post(self, request):
        try:
            print("\nExtendedTabulationSheet....")
            input_data = request.POST.get("data_col_list")
            input_json = json.loads(input_data)

            if input_json["programme_class"] == ["6"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for i in students_splited_list:

                    for index, courseids in enumerate(course_splitted_id_list):
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_second.append(defdict2)
                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="extended_tab_sheet_print_btech.html",
                )
            #-------------------------------- Professional PG MPES ----------------------------------------#
            elif input_json["programme_class"] == ["18"] :
                
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                template_html = "extended_tab_sheet_print_pro_MPES.html"

                currentdate = datetime.now().strftime("%d/%m/%Y")
                if input_json["semester"] == ["4"]:
                    template_html = "extended_tab_sheet_mpes_final_print.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )
                """ return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="extended_tab_sheet_print_pro_MPES.html",
                ) """
            elif input_json["programme_class"] == ["17"]:
                
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="extended_tab_sheet_print_pro_BPED.html",
                )


####Regular PG MA #############
            elif input_json["programme_type"] == ["11"] and input_json["programme_group"] == ["4"]:
                
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                # moderation_mark = list(unique_everseen({v["gen_mod"]: v for v in res1}))
                
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                    # "moderation_mark":moderation_mark
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        # "moderation_mark":moderation_mark
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        # "moderation_mark":""
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "extended_tab_sheet_print.html"
                if input_json["semester"] == ["4"]:
                    template_html = "extended_tab_sheet_newgenpg_s4_print.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )
#------------------------------------------------CSS---------------------------------------------#
            elif input_json["programme_type"] == ["5"] and input_json["programme_group"] == ["4"]:
                
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                # moderation_mark = list(unique_everseen({v["gen_mod"]: v for v in res1}))
                
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                    # "moderation_mark":moderation_mark
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        # "moderation_mark":moderation_mark
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        # "moderation_mark":""
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="extended_tab_sheet_print_css.html",
                )
            
            ###### new gen ug green sheet print #####
            elif input_json["programme_type"][0] in ["7","12"] and input_json["programme_group"] == ["3"]:
                print("HONORSSSSSSSS....................")
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="extended_tab_sheet_print_newgenug.html",
                )
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["14"]:

                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                # print(student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "extended_tab_sheet_print.html"
                if input_json["semester"] == ["4"] and input_json["programme"] != ["79"]:
                    template_html = "extended_tab_sheet_MCA_final.html"
                if input_json["semester"] == ["10"] and input_json["programme"] == ["79"]:
                    template_html = "extended_tab_sheet_MCA_final.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )
                
            # elif input_json["programme_type"] == ["7"] and input_json["programme_group"] == ["4"]:

            #     params = config_uat2()
            #     conn = psycopg2.connect(**params)
            #     cur = conn.cursor()
            #     cur.execute(
            #         "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
            #         [Json(input_json), "first", "second"],
            #     )
            #     curfirst = conn.cursor("first")
            #     cursecond = conn.cursor("second")
            #     result1 = curfirst.fetchall()

            #     result2 = cursecond.fetchall()
            #     res2 = [x[0] for x in result2]
            #     res1 = [x[0] for x in result1]
            #     # print(res1)
            #     # print(res2)
            #     student_list = []
            #     splitedSize = 10
            #     students_splited_list = [
            #         res1[x : x + splitedSize]
            #         for x in range(0, len(res1), splitedSize)
            #     ]
            #     courselist = list({v["courseid"]: v for v in res2}.values())
            #     course_splitted = [
            #         courselist[x : x + 2] for x in range(0, len(courselist), 2)
            #     ]
            #     # print(course_splitted)
            #     course_splitted_id_list = []
            #     for i in course_splitted:
            #         course_splitted_id_sub_list = []
            #         for j in i:
            #             course_splitted_id_sub_list.append(j["courseid"])
            #         course_splitted_id_list.append(course_splitted_id_sub_list)

            #     for index, courseids in enumerate(course_splitted_id_list):
            #         for i in students_splited_list:
            #             stdlist = []
            #             for idx, j in enumerate(i):

            #                 coursedetails_first = [
            #                     i
            #                     for i in res2
            #                     if j["std_sem_id"] == i["std_sem_id"]
            #                     and i["courseid"] == courseids[0]
            #                 ]
            #                 if len(courseids) > 1:
            #                     coursedetails_second = [
            #                         i
            #                         for i in res2
            #                         if j["std_sem_id"] == i["std_sem_id"]
            #                         and i["courseid"] == courseids[1]
            #                     ]
            #                 else:
            #                     coursedetails_second = []
            #                 if not coursedetails_first:
            #                     corsed = [
            #                         i
            #                         for i in courselist
            #                         if i["courseid"] == courseids[0]
            #                     ]
            #                     defdict1 = {
            #                         "stdSemId": j["std_sem_id"],
            #                         "prgmid": corsed[0]["prgmid"],
            #                         "prgmname": corsed[0]["prgmname"],
            #                         "prgmcode": corsed[0]["prgmcode"],
            #                         "collegeid": corsed[0]["collegeid"],
            #                         "collegecode": corsed[0]["collegecode"],
            #                         "collegename": corsed[0]["collegename"],
            #                         "candidateCode": "",
            #                         "courseorder": corsed[0]["coursecode"],
            #                         "prgmClass": corsed[0]["coursecode"],
            #                         "courseid": corsed[0]["courseid"],
            #                         "coursename": corsed[0]["coursename"],
            #                         "coursecode": corsed[0]["coursecode"],
            #                         "courseTypeId": "",
            #                         "statusId": "",
            #                         "max_ca": corsed[0]["max_ca"],
            #                         "max_ese": corsed[0]["max_ese"],
            #                         "registeredCount": "",
            #                         "esaMark": corsed[0]["esa_mark"],
            #                         "caMark": corsed[0]["ca_mark"],
            #                         "actualEsaMark": "",
            #                         "epassmin": "",
            #                         "crsPassMin": "",
            #                         "plvfStatus": "",
            #                         "plvfMarks": "",
            #                         "totalMark": "",
            #                         "firstEvalMark": "",
            #                         "secondEvalMark": "",
            #                         "thirdEvalMark": "",
            #                         "gp": "",
            #                         "cp": "",
            #                         "isPassed": "",
            #                     }

            #                     coursedetails_first.append(defdict1)
            #                 if not coursedetails_second:
            #                     if len(courseids) > 1:
            #                         corsed = [
            #                             i
            #                             for i in courselist
            #                             if i["courseid"] == courseids[1]
            #                         ]
            #                         defdict2 = {
            #                             "stdSemId": j["std_sem_id"],
            #                             "prgmid": corsed[0]["prgmid"],
            #                             "prgmname": corsed[0]["prgmname"],
            #                             "prgmcode": corsed[0]["prgmcode"],
            #                             "collegeid": corsed[0]["collegeid"],
            #                             "collegecode": corsed[0][
            #                                 "collegecode"
            #                             ],
            #                             "collegename": corsed[0][
            #                                 "collegename"
            #                             ],
            #                             "candidateCode": "",
            #                             "courseorder": corsed[0]["coursecode"],
            #                             "prgmClass": corsed[0]["coursecode"],
            #                             "courseid": corsed[0]["courseid"],
            #                             "coursename": corsed[0]["coursename"],
            #                             "coursecode": corsed[0]["coursecode"],
            #                             "courseTypeId": "",
            #                             "statusId": "",
            #                             "max_ca": corsed[0]["max_ca"],
            #                             "max_ese": corsed[0]["max_ese"],
            #                             "registeredCount": "",
            #                             "esaMark": corsed[0]["esa_mark"],
            #                             "caMark": corsed[0]["ca_mark"],
            #                             "actualEsaMark": "",
            #                             "epassmin": "",
            #                             "crsPassMin": "",
            #                             "plvfStatus": "",
            #                             "plvfMarks": "",
            #                             "totalMark": "",
            #                             "firstEvalMark": "",
            #                             "secondEvalMark": "",
            #                             "thirdEvalMark": "",
            #                             "gp": "",
            #                             "cp": "",
            #                             "isPassed": "",
            #                         }

            #                     else:
            #                         defdict2 = {
            #                             "stdSemId": "",
            #                             "prgmid": "",
            #                             "prgmname": "",
            #                             "prgmcode": "",
            #                             "collegeid": "",
            #                             "collegecode": "",
            #                             "collegename": "",
            #                             "candidateCode": "",
            #                             "courseorder": "",
            #                             "prgmClass": "",
            #                             "courseid": "",
            #                             "coursename": "",
            #                             "coursecode": "",
            #                             "courseTypeId": "",
            #                             "statusId": "",
            #                             "max_ca": "",
            #                             "max_ese": "",
            #                             "registeredCount": "",
            #                             "esaMark": "",
            #                             "caMark": "",
            #                             "actualEsaMark": "",
            #                             "epassmin": "",
            #                             "crsPassMin": "",
            #                             "plvfStatus": "",
            #                             "plvfMarks": "",
            #                             "totalMark": "",
            #                             "firstEvalMark": "",
            #                             "secondEvalMark": "",
            #                             "thirdEvalMark": "",
            #                             "gp": "",
            #                             "cp": "",
            #                             "isPassed": "",
            #                         }

            #                     coursedetails_second.append(defdict2)
            #                 coursedetails = (
            #                     coursedetails_first + coursedetails_second
            #                 )
            #                 dict_copy = dict(j)
            #                 dict_copy["coursedetails"] = coursedetails
            #                 if index == (len(course_splitted_id_list) - 1):
            #                     dict_copy["is_last"] = True
            #                 else:
            #                     dict_copy["is_last"] = False
            #                 stdlist.append(dict_copy)
            #                 # print(stdlist)
            #             student_list.append(stdlist)
            #     # print(student_list)
            #     currentdate = datetime.now().strftime("%d/%m/%Y")
            #     return format_response(
            #         True,
            #         "success",
            #         {"startdate": currentdate, "student_list": student_list},
            #         status_code=status.HTTP_200_OK,
            #         template_name="extended_tab_sheet_print.html",
            #     )
            elif input_json["programme_type"] == ["7"] and input_json["programme_group"] == ["4"]:

                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)

                currentdate = datetime.now().strftime("%d/%m/%Y")
                
                # print(student_list[0][1])

                ### Template change for S4 ###
                template_html = "extended_tab_sheet_print.html"
                if input_json["semester"] == ["4"]:
                    template_html = "extended_tab_sheet_newgenpg_s4_print.html"
                
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )
            

                ###### new gen ug green sheet print #####
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["15"]:
                if input_json["programme"] == ["362"]:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()

                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]
                    # print(res1)
                    # print(res2)
                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    courselist.sort(key=lambda x: x["courseorder"])
                    moderation_mark = list(unique_everseen({v["gen_mod"]: v for v in res1}))
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)

                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        "moderation_mark":moderation_mark
                                    }

                                    coursedetails_first.append(defdict1)
                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "max_ca": corsed[0]["max_ca"],
                                            "max_ese": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                            "moderation_mark":moderation_mark
                                        }

                                    else:
                                        defdict2 = {
                                            "stdSemId": "",
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "max_ca": "",
                                            "max_ese": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                            "moderation_mark":""
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                                # print(stdlist)
                            student_list.append(stdlist)
                    # print(student_list)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list},
                        status_code=status.HTTP_200_OK,
                        # template_name="extended_tab_sheet_print_bed.html",
                        template_name="extended_tab_sheet_print_bed_spleducatn.html",
                    )
                else:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()

                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]
                    # print(res1)
                    # print(res2)
                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    moderation_mark = list(unique_everseen({v["gen_mod"]: v for v in res1}))
                    
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)

                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        "moderation_mark":moderation_mark
                                    }

                                    coursedetails_first.append(defdict1)
                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "max_ca": corsed[0]["max_ca"],
                                            "max_ese": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                            "moderation_mark":moderation_mark
                                        }

                                    else:
                                        defdict2 = {
                                            "stdSemId": "",
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "max_ca": "",
                                            "max_ese": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                            "moderation_mark":""
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                                # print(stdlist)
                            student_list.append(stdlist)
                    # print(student_list)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list},
                        status_code=status.HTTP_200_OK,
                        template_name="extended_tab_sheet_print_bed.html",
                    )
                ###### BED green sheet print #####
#----------------------------MCA----------------------------------------#
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["16"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)
               
                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "extended_tab_sheet_MCA_print.html"
                if input_json["semester"] == ["4"]:
                    template_html = "extended_tab_sheet_MCA_final.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )

            # LLB Green Sheet Section
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["10"] or input_json["programme_class"] == ["11"] or input_json["programme_class"] == ["12"] or input_json["programme_class"] == ["13"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)

                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "extended_tab_sheet_LLB_print.html"
                if input_json["semester"]==['6'] and input_json["programme_class"] == ["13"]:    
                    template_html = "extended_tab_sheet_LLB_final_print.html"

                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                    )
            
            else:
                print("ppppppppppppp")
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.extended_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = [
                    i for i in res2 if i["std_sem_id"] == res1[0]["std_sem_id"]
                ]
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):
                            coursedetails = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] in courseids
                            ]
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="extended_tab_sheet_print.html",
                )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="exam-registration_view/programmes.html",
            )


class ExamList(ListAPIView):
    def post(self, request):
        try:
            jsondata = request.POST.get
            prg_id = jsondata("prg_id")
            sem_id = jsondata("sem_id")
            scheme_id = jsondata("scheme_id")
            if scheme_id:
                examprgsem = ExamProgrammeSemesterMapping.objects.filter(
                    programme_semester__programme_id=prg_id,
                    programme_semester__semester_id=sem_id,
                    scheme_id=scheme_id,
                )
            else:
                examprgsem = ExamProgrammeSemesterMapping.objects.filter(
                    programme_semester__programme_id=prg_id,
                    programme_semester__semester_id=sem_id,
                )
            examprgsemser = ExamProgrammeSemMappingSerializer(
                examprgsem, many=True
            )
            print(examprgsemser.data)
            return format_response(
                True,
                "success",
                data={"prg_type_ser": examprgsemser.data},
                status_code=status.HTTP_200_OK,
                template_name="extended_tabulation_sheet.html",
            )
        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="extended_tabulation_sheet.html",
            )


class ExamDetails(ListAPIView):
    def post(self, request):
        try:
            jsondata = request.POST.get
            exam_id = jsondata("exam_id")
            exam = Examination.objects.get(id=exam_id)
            examser = ExaminationSerializer(exam)
            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = []
            for subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection
            ).order_by("-programme__title")
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college
                    # colg_addr = CollegeAddress.objects.filter(college=colg).first()
                    # print(colg_addr)
                    district_list.append(colg.district.id)

            final_list = list(dict.fromkeys(district_list))
            examcenter = ExaminationCenterExamMapping.objects.filter(
                exam_id=exam_id
            )
            collegelist = [
                i.exam_center.College.district.id for i in examcenter
            ]
            college_id_newlist = list(set(district_list) & set(collegelist))

            district = District.objects.filter(
                id__in=college_id_newlist
            ).order_by("id")

            serializer_class = DistrictSerializers(district, many=True)

            return format_response(
                True,
                "success",
                data={
                    "exam": examser.data,
                    "districts": serializer_class.data,
                },
                status_code=status.HTTP_200_OK,
                template_name="extended_tabulation_sheet.html",
            )
        except Exception as e:
            print(e)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="extended_tabulation_sheet.html",
            )


class TabulationSheet(ListAPIView):
    def get(self, request):
        try:
            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = [subsect.sub_section for subsect in staffsection]
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection
            )
            prgm_type = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser = ProgrammeTypeMasterSerializer(prgm_type, many=True)
            return format_response(
                True,
                "success",
                data={"prg_type_ser": prg_type_ser.data},
                status_code=status.HTTP_200_OK,
                template_name="white_sheet.html",
            )
        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="extended_tabulation_sheet.html",
            )

    def post(self, request):
        try:
            input_data = request.data["data_col_list"]
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute(
                "CALL uok.white_sheet_proc(%s,%s,%s);",
                [Json(input_data), "first", "second"],
            )
            curfirst = conn.cursor("first")
            cursecond = conn.cursor("second")
            result1 = curfirst.fetchall()
            result2 = cursecond.fetchall()
            res2 = [x[0] for x in result2]
            res1 = [x[0] for x in result1]
            return format_response(
                True,
                "success",
                {"stdlist": res1, "courses": res2},
                status_code=status.HTTP_200_OK,
                template_name="pass_percentage_analysis.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="exam-registration_view/programmes.html",
            )


class TabulationSheetPrint(ListAPIView):
    def post(self, request):
        try:
            input_data = request.POST.get("data_col_list")
            input_json = json.loads(input_data)
            # print(input_json)
            pt = input_json["programme_type"]
            
            # iff
            if input_json["programme_class"] == ["6"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 12
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["coursecode"],
                                    "maxEse": corsed[0]["coursecode"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["coursecode"],
                                        "maxEse": corsed[0]["coursecode"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="white_sheet_ug_btech_print.html",
                )
            
            # iff
            #-------------------------------- Professional PG MPES ----------------------------------------#
            elif input_json["programme_class"] == ["18"] :
                print("\nMPES whitesheet")
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")

                result1 = curfirst.fetchall()
                result2 = cursecond.fetchall()

                # print(result2,'result')
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)
               
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="white_sheet_pro_PG_mpes.html",
                )
            # iff
            elif input_json["programme_class"] == ["17"]:
                print("\nBPES whitesheet")
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")

                result1 = curfirst.fetchall()
                result2 = cursecond.fetchall()

                # print(result2,'result')
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)
               
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="white_sheet_pro_PG_Bped.html",
                )
            elif input_json["programme_type"][0] in ["7","12"] and input_json["programme_group"] == ["3"]:
                ##### new gen ug #######
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")

                result1 = curfirst.fetchall()
                result2 = cursecond.fetchall()

                # print(result2,'result')
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)
               
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="white_sheet_newgen_ug_print.html",
                )
            
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["14"]:
               ##### MBA #######
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 12
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "white_sheet_print.html"
                if input_json["semester"] == ["4"] and input_json["programme"] != ["79"]:
                    template_html = "white_sheet_MCA_final.html"
                if input_json["semester"] == ["10"] and input_json["programme"] == ["79"]:
                    template_html = "white_sheet_MCA_final.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )
                
#--------------------------------B-ed----------------------------------------#
            # iff
            elif input_json["programme_class"] == ["15"]:
                if input_json["programme"] == ["362"]:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()
                    # print(result1)
                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]
                    student_list = []
                    splitedSize = 12
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    courselist.sort(key=lambda x: x["courseorder"])
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["coursecode"],
                                        "maxEse": corsed[0]["coursecode"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)
                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["coursecode"],
                                            "maxEse": corsed[0]["coursecode"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_bed_spcleducation_print.html",
                    )
                else:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()
                    # print(result1)
                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]

                    student_list = []
                    splitedSize = 12
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["coursecode"],
                                        "maxEse": corsed[0]["coursecode"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)
                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["coursecode"],
                                            "maxEse": corsed[0]["coursecode"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_bed_print.html",
                    )
#-------------------------------------CSS-----------------------------------#
            # iff
            elif input_json["programme_type"] == ["5"] and input_json["programme_group"] == ["4"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 12
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                    status_code=status.HTTP_200_OK,
                    template_name="white_sheet_css_print.html",
                )
            
#-------------------------------------MCA-----------------------------------#
            # iff
            
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["16"] and input_json["scheme"] == ["15"] :
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "white_sheet_new_scheme_mca.html"
                if input_json["semester"] == ["4"]:
                    template_html = "white_sheet_MCA_final.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                )      
            # iff  
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["16"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                # print(result1)
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)
                # print('course_splitted_id_list',course_splitted_id_list)
                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            # print(i['std_sem_id'])
                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            # print(courseids[1])
                            # print(len(courseids))
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "maxCa": corsed[0]["max_ca"],
                                    "maxEse": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                }

                                coursedetails_first.append(defdict1)

                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                else:
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": "",
                                        "maxEse": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                # print('coursedetails_first',coursedetails_first)
                # print('coursedetails_second',coursedetails_second)
                # print('student_list',student_list)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                template_html = "white_sheet_MCA_print.html"
                if input_json["semester"] == ["4"]:
                    template_html = "white_sheet_MCA_final.html"
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name=template_html,
                ) 
            elif input_json["programme_type"] == ["7"] and input_json["programme_group"] == ["4"]:
                if input_json["semester"]==['4']:
                    
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                   
                    cursecond = conn.cursor("second")
                
                    result1 = curfirst.fetchall()
            
                    result2 = cursecond.fetchall()
                   
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]

                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 5] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                # print(i['std_sem_id'])
                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                # print(courseids[1])
                                # print(len(courseids))
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)

                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["max_ca"],
                                            "maxEse": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)

                    currentdate = datetime.now().strftime("%d/%m/%Y")
                  
                     
                    
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_newgenpg_sem4.html",
                    )  
                else :
                    print("\nConditionhere")
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()
                    # print(result1)
                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]

                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                # print(i['std_sem_id'])
                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]

                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)

                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["max_ca"],
                                            "maxEse": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)

                    print("\nStudent details: ",student_list)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_print.html",
                    )  
            # iff
            elif input_json["programme_type"] == ["11"] and input_json["programme_group"] == ["4"]:
                # print("code new ")
                if input_json["semester"]==['4']:               
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                   
                    cursecond = conn.cursor("second")
                
                    result1 = curfirst.fetchall()
            
                    result2 = cursecond.fetchall()
                   
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]

                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 5] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                # print(i['std_sem_id'])
                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                # print(courseids[1])
                                # print(len(courseids))
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)

                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["max_ca"],
                                            "maxEse": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)

                    currentdate = datetime.now().strftime("%d/%m/%Y")
                  
                     
                    
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_newgenpg_sem4.html",
                    )
                else :
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()
                    # print(result1)
                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]
                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):
                                # print(i['std_sem_id'])
                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                # print(courseids[1])
                                # print(len(courseids))
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }
                                    coursedetails_first.append(defdict1)
                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["max_ca"],
                                            "maxEse": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)

                    currentdate = datetime.now().strftime("%d/%m/%Y")

                    # template_html = "white_sheet_print.html"
                    # if input_json["semester"]==['4']:
                    #     template_html = "white_sheet_newgenpg_sem4.html"

                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list},
                        status_code=status.HTTP_200_OK,
                        template_name= "white_sheet_print.html",
                    )
            # iff
            elif input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["10"] or input_json["programme_class"] == ["11"] or input_json["programme_class"] == ["12"] or input_json["programme_class"] == ["13"]:
                if input_json["semester"]==['6'] and input_json["programme_class"] == ["13"]:    
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                   
                    cursecond = conn.cursor("second")
                
                    result1 = curfirst.fetchall()
            
                    result2 = cursecond.fetchall()
                   
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]

                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 5] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                # print(i['std_sem_id'])
                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                # print(courseids[1])
                                # print(len(courseids))
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)

                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["max_ca"],
                                            "maxEse": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)

                    currentdate = datetime.now().strftime("%d/%m/%Y")
                  
                     
                    
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_llb_final_print.html",
                    )  
                else:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute(
                        "CALL uok.white_sheet_proc(%s,%s,%s);",
                        [Json(input_json), "first", "second"],
                    )
                    curfirst = conn.cursor("first")
                    cursecond = conn.cursor("second")
                    result1 = curfirst.fetchall()
                    # print(result1)
                    result2 = cursecond.fetchall()
                    res2 = [x[0] for x in result2]
                    res1 = [x[0] for x in result1]

                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    courselist = list({v["courseid"]: v for v in res2}.values())
                    course_splitted = [
                        courselist[x : x + 2] for x in range(0, len(courselist), 2)
                    ]
                    # print(course_splitted)
                    course_splitted_id_list = []
                    for i in course_splitted:
                        course_splitted_id_sub_list = []
                        for j in i:
                            course_splitted_id_sub_list.append(j["courseid"])
                        course_splitted_id_list.append(course_splitted_id_sub_list)
                    # print('course_splitted_id_list',course_splitted_id_list)
                    for index, courseids in enumerate(course_splitted_id_list):
                        for i in students_splited_list:
                            stdlist = []
                            for idx, j in enumerate(i):

                                # print(i['std_sem_id'])
                                coursedetails_first = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[0]
                                ]
                                # print(courseids[1])
                                # print(len(courseids))
                                if len(courseids) > 1:
                                    coursedetails_second = [
                                        i
                                        for i in res2
                                        if j["std_sem_id"] == i["std_sem_id"]
                                        and i["courseid"] == courseids[1]
                                    ]
                                else:
                                    coursedetails_second = []
                                if not coursedetails_first:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[0]
                                    ]
                                    defdict1 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0]["collegecode"],
                                        "collegename": corsed[0]["collegename"],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "maxCa": corsed[0]["max_ca"],
                                        "maxEse": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                    }

                                    coursedetails_first.append(defdict1)

                                if not coursedetails_second:
                                    if len(courseids) > 1:
                                        corsed = [
                                            i
                                            for i in courselist
                                            if i["courseid"] == courseids[1]
                                        ]
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": corsed[0]["prgmid"],
                                            "prgmname": corsed[0]["prgmname"],
                                            "prgmcode": corsed[0]["prgmcode"],
                                            "collegeid": corsed[0]["collegeid"],
                                            "collegecode": corsed[0][
                                                "collegecode"
                                            ],
                                            "collegename": corsed[0][
                                                "collegename"
                                            ],
                                            "candidateCode": "",
                                            "courseorder": corsed[0]["coursecode"],
                                            "prgmClass": corsed[0]["coursecode"],
                                            "courseid": corsed[0]["courseid"],
                                            "coursename": corsed[0]["coursename"],
                                            "coursecode": corsed[0]["coursecode"],
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": corsed[0]["max_ca"],
                                            "maxEse": corsed[0]["max_ese"],
                                            "registeredCount": "",
                                            "esaMark": corsed[0]["esa_mark"],
                                            "caMark": corsed[0]["ca_mark"],
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }
                                    else:
                                        defdict2 = {
                                            "stdSemId": j["std_sem_id"],
                                            "prgmid": "",
                                            "prgmname": "",
                                            "prgmcode": "",
                                            "collegeid": "",
                                            "collegecode": "",
                                            "collegename": "",
                                            "candidateCode": "",
                                            "courseorder": "",
                                            "prgmClass": "",
                                            "courseid": "",
                                            "coursename": "",
                                            "coursecode": "",
                                            "courseTypeId": "",
                                            "statusId": "",
                                            "maxCa": "",
                                            "maxEse": "",
                                            "registeredCount": "",
                                            "esaMark": "",
                                            "caMark": "",
                                            "actualEsaMark": "",
                                            "epassmin": "",
                                            "crsPassMin": "",
                                            "plvfStatus": "",
                                            "plvfMarks": "",
                                            "totalMark": "",
                                            "firstEvalMark": "",
                                            "secondEvalMark": "",
                                            "thirdEvalMark": "",
                                            "gp": "",
                                            "cp": "",
                                            "isPassed": "",
                                        }

                                    coursedetails_second.append(defdict2)
                                coursedetails = (
                                    coursedetails_first + coursedetails_second
                                )
                                dict_copy = dict(j)
                                dict_copy["coursedetails"] = coursedetails
                                if index == (len(course_splitted_id_list) - 1):
                                    dict_copy["is_last"] = True
                                else:
                                    dict_copy["is_last"] = False
                                stdlist.append(dict_copy)
                            student_list.append(stdlist)
                    # print('coursedetails_first',coursedetails_first)
                    # print('coursedetails_second',coursedetails_second)
                    # print('student_list',student_list)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    return format_response(
                        True,
                        "success",
                        {"startdate": currentdate, "student_list": student_list,"courses":courselist},
                        status_code=status.HTTP_200_OK,
                        template_name="white_sheet_LLB_print.html",
                    )  
            # iff
            else:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.white_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()
                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]

                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = [
                    i for i in res2 if i["std_sem_id"] == res1[0]["std_sem_id"]
                ]
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):
                            coursedetails = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] in courseids
                            ]
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                        student_list.append(stdlist)
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="white_sheet_print.html",
                )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="exam-registration_view/programmes.html",
            )




#----------------------------Consolidated New Gen UG and Bed Tabulation-------------------------------------------#
class ConsolidatedTabulationSheet(ListAPIView):
    def get(self, request):
        try:
            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = [subsect.sub_section for subsect in staffsection]
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection
            )
            prgm_type = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser = ProgrammeTypeMasterSerializer(prgm_type, many=True)
            return format_response(
                True,
                "success",
                data={"prg_type_ser": prg_type_ser.data},
                status_code=status.HTTP_200_OK,
                template_name="consolidated_tabulation_sheet.html",
            )
        except Exception as e:
            print(e)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="consolidated_tabulation_sheet.html",
            )

    def post(self, request):
        try:
            input_data = request.data["data_col_list"]
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            if input_data['programme_type']== ['7'] and input_data['programme_group']== ['3']:
                cur.execute(
                    "CALL uok.consolidated_tabulation_proc(%s,%s);",
                    [Json(input_data), "first"],
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
            elif input_data['programme_type']== ['8'] and input_data['programme_class']== ['6']:
                cur.execute(
                    "CALL uok.consolidated_tabulation_btech_proc(%s,%s);",
                    [Json(input_data), "first"],
                )  
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
            elif input_data['programme_type']== ['8'] and input_data['programme_group']== ['3']:
                cur.execute(
                    "CALL uok.consolidated_tabulation_bed_proc(%s,%s);",
                    [Json(input_data), "first"],
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
            elif input_data['programme_type']== ['5'] and input_data['programme_group']== ['4']:
                cur.execute(
                    "CALL uok.consolidated_tabulation_css_proc(%s,%s);",
                    [Json(input_data), "first"],
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]


            else:
                cur.execute(
                    "CALL uok.consolidated_tabulation_proc(%s,%s);",
                    [Json(input_data), "first"],
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
            return format_response(
                True,
                "success",
                {"stdlist": res1},
                status_code=status.HTTP_200_OK,
                template_name="consolidated_tabulation_sheet.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="consolidated_tabulation_sheet.html",
            )
class ConsolidatedTabulationSheetPrint(ListAPIView):
    def post(self, request):
        try:
            input_data = request.POST.get("data_col_list")
            input_json = json.loads(input_data)
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            if input_json["programme_type"]== ["7"] and input_data["programme_group"]== ["3"]:
                cur.execute(
                    "CALL uok.consolidated_tabulation_proc(%s,%s);",
                    [Json(input_json), "first"]
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                return format_response(
                True,
                "success",
                {"student_list": students_splited_list},
                status_code=status.HTTP_200_OK,
                template_name="consolidated_tab_new_gen_ug_print.html")
            elif input_json["programme_type"]== ["8"] and input_json["programme_class"]== ["6"]:
                cur.execute(
                    "CALL uok.consolidated_tabulation_btech_proc(%s,%s);",
                    [Json(input_json), "first"],
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                return format_response(
                True,
                "success",
                {"student_list": students_splited_list},
                status_code=status.HTTP_200_OK,
                template_name="consolidated_student_view_btech.html")
            elif input_json["programme_type"]== ["8"] and input_json["programme_group"]== ["3"]:
                if input_json["programme"]== ["362"]:
                    cur.execute(
                        "CALL uok.consolidated_tabulation_bed_proc(%s,%s);",
                        [Json(input_json), "first"],
                    )
                    curfirst = conn.cursor("first")
                    result1 = curfirst.fetchall()
                    res1 = [x[0] for x in result1]
                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    return format_response(
                    True,
                    "success",
                    {"student_list": students_splited_list},
                    status_code=status.HTTP_200_OK,
                    template_name="consolidated_tab_bed_special_print.html")
                else:
                    cur.execute(
                        "CALL uok.consolidated_tabulation_bed_proc(%s,%s);",
                        [Json(input_json), "first"],
                    )
                    curfirst = conn.cursor("first")
                    result1 = curfirst.fetchall()
                    res1 = [x[0] for x in result1]
                    student_list = []
                    splitedSize = 10
                    students_splited_list = [
                        res1[x : x + splitedSize]
                        for x in range(0, len(res1), splitedSize)
                    ]
                    return format_response(
                    True,
                    "success",
                    {"student_list": students_splited_list},
                    status_code=status.HTTP_200_OK,
                    template_name="consolidated_tab_bed_print.html")

            elif input_json["programme_type"]== ["5"] and input_json["programme_group"]== ["4"]:
                cur.execute(
                    "CALL uok.consolidated_tabulation_css_proc(%s,%s);",
                    [Json(input_json), "first"],
                )
                curfirst = conn.cursor("first")
                result1 = curfirst.fetchall()
                res1 = [x[0] for x in result1]
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                return format_response(
                True,
                "success",
                {"student_list": students_splited_list},
                status_code=status.HTTP_200_OK,
                template_name="consolidated_student_view_css.html")

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="consolidated_tabulation_sheet.html",
            )

class RevaluationRevisedSheet(ListAPIView):
    def get(self, request):
        try:
            staffbase = StaffBase.objects.filter(user=request.user).first()
            staffsection = StaffSection.objects.filter(staff=staffbase)
            subsection = [subsect.sub_section for subsect in staffsection]
            subsectionprg = SubsectionProgramme.objects.filter(
                sub_section_id__in=subsection
            )
            prgm_type = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser = ProgrammeTypeMasterSerializer(prgm_type, many=True)
            return format_response(
                True,
                "success",
                data={"prg_type_ser": prg_type_ser.data},
                status_code=status.HTTP_200_OK,
                template_name="revaluation_revised.html",
            )
        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="revaluation_revised.html",
            )

    def post(self, request):
        try:
            input_data = request.data["data_col_list"]
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute(
                "CALL uok.revaluation_tab_sheet_proc(%s,%s,%s);",
                [Json(input_data), "first", "second"],
            )
            curfirst = conn.cursor("first")
            cursecond = conn.cursor("second")
            result1 = curfirst.fetchall()
            result2 = cursecond.fetchall()
            res2 = [x[0] for x in result2]
            res1 = [x[0] for x in result1]
            return format_response(
                True,
                "success",
                {"stdlist": res1, "courses": res2},
                status_code=status.HTTP_200_OK,
                template_name="revaluation_revised.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="exam-registration_view/programmes.html",
            )

class RevisedTabulationSheetPrint(ListAPIView):
    def post(self, request):
        try:
            print("\nExtendedTabulationSheet....")
            input_data = request.POST.get("data_col_list")
            input_json = json.loads(input_data)
           
            if input_json["programme_type"] == ["8"] and input_json["programme_class"] == ["15"]:   
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute(
                    "CALL uok.revaluation_tab_sheet_proc(%s,%s,%s);",
                    [Json(input_json), "first", "second"],
                )
                curfirst = conn.cursor("first")
                cursecond = conn.cursor("second")
                result1 = curfirst.fetchall()

                result2 = cursecond.fetchall()
                res2 = [x[0] for x in result2]
                res1 = [x[0] for x in result1]
                # print(res1)
                # print(res2)
                student_list = []
                splitedSize = 10
                students_splited_list = [
                    res1[x : x + splitedSize]
                    for x in range(0, len(res1), splitedSize)
                ]
                courselist = list({v["courseid"]: v for v in res2}.values())
                moderation_mark = list(unique_everseen({v["gen_mod"]: v for v in res1}))
                
                course_splitted = [
                    courselist[x : x + 2] for x in range(0, len(courselist), 2)
                ]
                # print(course_splitted)
                course_splitted_id_list = []
                for i in course_splitted:
                    course_splitted_id_sub_list = []
                    for j in i:
                        course_splitted_id_sub_list.append(j["courseid"])
                    course_splitted_id_list.append(course_splitted_id_sub_list)

                for index, courseids in enumerate(course_splitted_id_list):
                    for i in students_splited_list:
                        stdlist = []
                        for idx, j in enumerate(i):

                            coursedetails_first = [
                                i
                                for i in res2
                                if j["std_sem_id"] == i["std_sem_id"]
                                and i["courseid"] == courseids[0]
                            ]
                            if len(courseids) > 1:
                                coursedetails_second = [
                                    i
                                    for i in res2
                                    if j["std_sem_id"] == i["std_sem_id"]
                                    and i["courseid"] == courseids[1]
                                ]
                            else:
                                coursedetails_second = []
                            if not coursedetails_first:
                                corsed = [
                                    i
                                    for i in courselist
                                    if i["courseid"] == courseids[0]
                                ]
                                defdict1 = {
                                    "stdSemId": j["std_sem_id"],
                                    "prgmid": corsed[0]["prgmid"],
                                    "prgmname": corsed[0]["prgmname"],
                                    "prgmcode": corsed[0]["prgmcode"],
                                    "collegeid": corsed[0]["collegeid"],
                                    "collegecode": corsed[0]["collegecode"],
                                    "collegename": corsed[0]["collegename"],
                                    "candidateCode": "",
                                    "courseorder": corsed[0]["coursecode"],
                                    "prgmClass": corsed[0]["coursecode"],
                                    "courseid": corsed[0]["courseid"],
                                    "coursename": corsed[0]["coursename"],
                                    "coursecode": corsed[0]["coursecode"],
                                    "courseTypeId": "",
                                    "statusId": "",
                                    "max_ca": corsed[0]["max_ca"],
                                    "max_ese": corsed[0]["max_ese"],
                                    "registeredCount": "",
                                    "esaMark": corsed[0]["esa_mark"],
                                    "caMark": corsed[0]["ca_mark"],
                                    "actualEsaMark": "",
                                    "epassmin": "",
                                    "crsPassMin": "",
                                    "plvfStatus": "",
                                    "plvfMarks": "",
                                    "totalMark": "",
                                    "firstEvalMark": "",
                                    "secondEvalMark": "",
                                    "thirdEvalMark": "",
                                    "gp": "",
                                    "cp": "",
                                    "isPassed": "",
                                    "moderation_mark":moderation_mark
                                }

                                coursedetails_first.append(defdict1)
                            if not coursedetails_second:
                                if len(courseids) > 1:
                                    corsed = [
                                        i
                                        for i in courselist
                                        if i["courseid"] == courseids[1]
                                    ]
                                    defdict2 = {
                                        "stdSemId": j["std_sem_id"],
                                        "prgmid": corsed[0]["prgmid"],
                                        "prgmname": corsed[0]["prgmname"],
                                        "prgmcode": corsed[0]["prgmcode"],
                                        "collegeid": corsed[0]["collegeid"],
                                        "collegecode": corsed[0][
                                            "collegecode"
                                        ],
                                        "collegename": corsed[0][
                                            "collegename"
                                        ],
                                        "candidateCode": "",
                                        "courseorder": corsed[0]["coursecode"],
                                        "prgmClass": corsed[0]["coursecode"],
                                        "courseid": corsed[0]["courseid"],
                                        "coursename": corsed[0]["coursename"],
                                        "coursecode": corsed[0]["coursecode"],
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": corsed[0]["max_ca"],
                                        "max_ese": corsed[0]["max_ese"],
                                        "registeredCount": "",
                                        "esaMark": corsed[0]["esa_mark"],
                                        "caMark": corsed[0]["ca_mark"],
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        "moderation_mark":moderation_mark
                                    }

                                else:
                                    defdict2 = {
                                        "stdSemId": "",
                                        "prgmid": "",
                                        "prgmname": "",
                                        "prgmcode": "",
                                        "collegeid": "",
                                        "collegecode": "",
                                        "collegename": "",
                                        "candidateCode": "",
                                        "courseorder": "",
                                        "prgmClass": "",
                                        "courseid": "",
                                        "coursename": "",
                                        "coursecode": "",
                                        "courseTypeId": "",
                                        "statusId": "",
                                        "max_ca": "",
                                        "max_ese": "",
                                        "registeredCount": "",
                                        "esaMark": "",
                                        "caMark": "",
                                        "actualEsaMark": "",
                                        "epassmin": "",
                                        "crsPassMin": "",
                                        "plvfStatus": "",
                                        "plvfMarks": "",
                                        "totalMark": "",
                                        "firstEvalMark": "",
                                        "secondEvalMark": "",
                                        "thirdEvalMark": "",
                                        "gp": "",
                                        "cp": "",
                                        "isPassed": "",
                                        "moderation_mark":""
                                    }

                                coursedetails_second.append(defdict2)
                            coursedetails = (
                                coursedetails_first + coursedetails_second
                            )
                            dict_copy = dict(j)
                            dict_copy["coursedetails"] = coursedetails
                            if index == (len(course_splitted_id_list) - 1):
                                dict_copy["is_last"] = True
                            else:
                                dict_copy["is_last"] = False
                            stdlist.append(dict_copy)
                            # print(stdlist)
                        student_list.append(stdlist)
                print(student_list,"<==student_list")
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(
                    True,
                    "success",
                    {"startdate": currentdate, "student_list": student_list},
                    status_code=status.HTTP_200_OK,
                    template_name="revaluation_revised_print_bed.html",
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="exam-registration_view/programmes.html",
            )