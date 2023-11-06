import logging
from logging import *

from django.contrib import auth
from django.contrib.auth import authenticate
from django.contrib.auth import login as lg
from django.contrib.auth import logout
from django.shortcuts import redirect, render
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.serializers import Serializer

from util.constants import *
from util.serializers import *

logger = logging.getLogger(__name__)
import datetime
import ssl
import threading
from datetime import datetime
from random import randint

from cachetools import LRUCache, TTLCache, cached
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.core.mail import EmailMessage
from django.db.models import Q
from django.db.models.query_utils import Q

logger = logging.getLogger(__name__)
from django.contrib import messages

cache = TTLCache(1024, 86400)
import base64

from django.utils import timezone
from rest_framework.exceptions import APIException  # for api exception
from rest_framework.exceptions import ValidationError

from .serializers import *

#######################################################################
#                   SMP LOGIN                                         #
#######################################################################


class SMPLogin(ListAPIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        try:
            user = request.user
            smp_check = User.objects.filter(
                groups__name=SMP_GROUP_NAME
            ).first()
            if smp_check != None:
                serializer = AuthTokenSerializer(data=request.data)
                username = request.data.get("username")
                password = request.data.get("password")
                user = authenticate(username=username, password=password)

                if serializer.is_valid(raise_exception=True):
                    user = serializer.validated_data["user"]
                    if user.last_login is None:
                        lg(request, user)
                        token, created = Token.objects.get_or_create(user=user)
                        username = User.objects.get(username=user)
                        email = username.email
                        image = UserProfiles.objects.get(
                            user=username
                        ).photo_url
                        mobile = UserProfiles.objects.get(
                            user=username
                        ).mobile_number
                        isFirstLogin = True
                        dict = {}
                        dict["token"] = str(token)
                        dict["isFirstLogin"] = isFirstLogin
                        dict["image"] = image
                        dict["username"] = str(username)
                        dict["mobile"] = mobile
                        dict["email"] = email
                        return format_response(
                            True,
                            USER_LOGIN_SUCCESS_MSG,
                            data=dict,
                            status_code=status.HTTP_201_CREATED,
                        )
                    else:
                        if user:

                            lg(request, user)
                            token, created = Token.objects.get_or_create(
                                user=user
                            )
                            username = User.objects.get(username=user)
                            email = username.email
                            image = UserProfiles.objects.get(
                                user=username
                            ).photo_url
                            mobile = UserProfiles.objects.get(
                                user=username
                            ).mobile_number
                            isFirstLogin = False
                            dict = {}
                            dict["token"] = str(token)
                            dict["isFirstLogin"] = isFirstLogin
                            dict["image"] = image
                            dict["username"] = str(username)
                            dict["mobile"] = mobile
                            dict["email"] = email
                            return format_response(
                                True,
                                USER_LOGIN_SUCCESS_MSG,
                                data=dict,
                                status_code=status.HTTP_201_CREATED,
                            )
                else:
                    return format_response(
                        True,
                        USR_LOGIN_FAILURE_MSG,
                        {},
                        status_code=status.HTTP_200_OK,
                    )

            else:
                return format_response(
                    True,
                    USR_LOGIN_FAILURE_MSG,
                    {},
                    status_code=status.HTTP_200_OK,
                )

        except ValidationError as err:
            logger.error(err, exc_info=True)
            return format_response(
                False,
                USR_LOGIN_FAILURE_MSG,
                {},
                VALIDATION_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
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


###########################################################################
#                       SMP LOGOUT                                        #
###########################################################################


class SMPLogout(ListAPIView):

    permission_classes = (IsAuthenticated,)

    def get(self, request):
        try:
            logout(request)
            messages.success(
                request, USR_LOGOUT_SUCCESS_MSG, extra_tags="success"
            )

            return format_response(
                True,
                USER_LOGOUT_SUCCESS_MSG,
                {},
                status_code=status.HTTP_201_CREATED,
                template_name=None,
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                USR_LOGOUT_FAILURE_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


###########################################################################
#                       SMP CHANGE PASSWORD                               #
###########################################################################


class SMPChangePassword(ListAPIView):
    permission_classes = (AllowAny,)

    def get_object(self, queryset=None):
        return self.request.user

    def post(self, request):
        self.object = self.get_object()
        try:
            serializer = ChangePasswordSerializer(data=request.data)
            if serializer.is_valid(raise_exception=True):
                old_password = serializer.data.get("old_password")
                if not self.object.check_password(old_password):
                    messages.error(
                        request, "Old Password Incorrect", extra_tags="error"
                    )
                    return format_response(
                        False,
                        USR_PASSWORD_UPDATE_FAILURE_MSG,
                        {},
                        status_code=status.HTTP_200_OK,
                        template_name=None,
                    )
                self.object.set_password(serializer.data.get("new_password"))
                self.object.save()
                return format_response(
                    True,
                    USER_PASSWORD_UPDATE_SUCCESS_MSG,
                    {},
                    status_code=status.HTTP_200_OK,
                    template_name=None,
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(
                request, "Password Reset Failed", extra_tags="error"
            )
            return format_response(
                False,
                USR_PASSWORD_UPDATE_FAILURE_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


###########################################################################
#                      RESET PASSWORD AND OTP                              #
###########################################################################

# Caching the verification code
@cached(cache=TTLCache(maxsize=1024, ttl=600))
def cache_code(email_id):
    range_start = 10 ** (4 - 1)
    range_end = (10**4) - 1
    return randint(range_start, range_end)


class SMPSendOTP(ListAPIView):
    serializer_class = ResetPasswordEmailRequestSerializer

    def post(self, request):
        try:
            serializer = self.serializer_class(data=request.data)
            emailid = request.data.get("emailid")
            user = User.objects.get(email=emailid)
            if user != None:
                number = cache_code(emailid)
                email_body = "Hi,\n\n YOUR OTP IS {id}".format(id=number)
                data = {
                    "email_body": email_body,
                    "to_email": emailid,
                    "email_subject": "OTP Send",
                }
                Util.send_email(data)
                return format_response(
                    True,
                    OTP_SENT_SUCCESS_MSG,
                    {},
                    status_code=status.HTTP_201_CREATED,
                )
            else:
                return format_response(
                    True,
                    EMAIL_SENT_FAILURE_MSG,
                    {},
                    status_code=status.HTTP_200_OK,
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, OTP_SEND_FAILURE_MSG, {}, status_code=status.HTTP_200_OK
            )


class SMPResetPassword(ListAPIView):
    def post(self, request):
        try:
            userid = request.user.id
            code = request.data["code"]
            emailid = request.data["emailid"]
            number = cache_code(emailid)

            if number == code:
                password = User.objects.make_random_password(length=8)
                usr = User.objects.get(id=userid)
                usr.set_password(password)
                usr.save()

                email_body = "Hi,\n\n Your new password is {id}".format(
                    id=password
                )
                data = {
                    "email_body": email_body,
                    "to_email": emailid,
                    "email_subject": "Reset Password",
                }
                Util.send_email(data)
                return format_response(
                    True,
                    USR_PASSWORD_SEND_AND_RESET_SUCCESS_MSG,
                    {},
                    status_code=status.HTTP_201_CREATED,
                )
            else:
                return format_response(
                    True, USR_OTP_INVALID, {}, status_code=status.HTTP_200_OK
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                USR_PASSWORD_RESET_FAILURE_MSG,
                {},
                status_code=status.HTTP_200_OK,
            )


class EmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)

    def run(self):
        self.email.send()


class Util:
    @staticmethod
    def send_email(data):
        email = EmailMessage(
            subject=data["email_subject"],
            body=data["email_body"],
            to=[data["to_email"]],
        )
        EmailThread(email).start()


###########################################################################
#                       SMP PROFILE VIEW   STARTS                         #
###########################################################################


class SMPProfileView(ListAPIView):
    permission_classes = (AllowAny,)

    def get(self, request):
        try:
            user = request.user

            if user.groups.filter(Q(name=SMP_GROUP_NAME)).exists():

                serialized = UserBaseSerializer(user)
                group = (
                    Group.objects.filter(user=user)
                    .filter(name=SMP_GROUP_NAME)
                    .values("name")
                    .first()
                )

                clg_serialized = CollegeUserSerializer(user)
                clg_data = clg_serialized.data

                designation = group["name"]
                user_data = serialized.data
                userName = user_data["student_image"][0].get("full_name")
                mobileNo = user_data["student_image"][0].get("mobile_number")
                phno = user_data["student_image"][0].get("land_number")
                image = user_data["student_image"][0].get("photo_urls")

                collegeName = (
                    clg_data["teacher_user_id_set"][0]
                    .get("teacher_name")[0]
                    .get("college_name")
                )

            return format_response(
                True,
                SMP_PROFILE_SUCCESS_MSG,
                {
                    "collegeName": collegeName,
                    "designation": designation,
                    "userName": userName,
                    "mobileNo": mobileNo,
                    "phno": phno,
                    "image": image,
                },
                status_code=status.HTTP_200_OK,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(
                request, "Password Reset Failed", extra_tags="error"
            )
            return format_response(
                False,
                USR_PASSWORD_UPDATE_FAILURE_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


###########################################################################
#                       SMP PROFILE VIEW  ENDS                            #
###########################################################################


#######################################################################
#             ** SMP Route List Api STARTS                            #
#######################################################################


class SMPRouteList(ListAPIView):
    permission_classes = (AllowAny,)

    def get(self, request):
        try:
            user = request.user
            current_date = datetime.now().date()

            pnl_mbr_exm_cntr = PanelMemberExamCentre.objects.filter(
                panel_membr__user=user, inspection_start_date=current_date
            ).all()
            serialized = PanelMemberExamCentreCollegeSerializer(
                pnl_mbr_exm_cntr, many=True
            )
            datalist = {
                "date": current_date,
                "collegeDetails": serialized.data,
            }
            return format_response(
                True,
                ROUTE_LIST_SUCCESS_MSG,
                datalist,
                status_code=status.HTTP_200_OK,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(request, "NoData", extra_tags="error")
            return format_response(
                False,
                ROUTE_LIST_FAILED_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


#######################################################################
#                SMP Route List Api ENDS                              #
#######################################################################

#######################################################################
#                SMP REASON LIST STARTS                               #
#######################################################################


class SMPReasonList(ListAPIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        try:
            user = request.user
            data = SmpReasonMaster.objects.all()

            serialized = SmpReasonMasterSerializer(data, many=True)
            return format_response(
                True,
                REASON_LIST_SUCCESS_MSG,
                {"reasonList": serialized.data},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(request, "Failed", extra_tags="error")
            return format_response(
                False,
                REASON_LIST_FAILED_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


#######################################################################
#                SMP REASON LIST ENDS                                 #
#######################################################################


#######################################################################
#                    SMP SUBMIT API STARTS                            #
#######################################################################


class SMPSubmission(ListAPIView):
    permission_classes = (IsAuthenticated,)

    def put(self, request):
        try:
            user = request.user
            dfm_data = request.data["dfm_id"]
            smpreason = request.data.get("smp_reason")
            final_decision = request.data.get("_comments")
            dfm_no = (
                DigitalFalseNumber.objects.filter(id=dfm_data)
                .values("id")
                .first()
            )
            dfm = dfm_no["id"]
            smp_data = SmpReport.objects.filter(digital_false_no=dfm).first()
            serialized = SmpReportSerializer(smp_data, data=request.data)
            if serialized.is_valid():
                serialized.save(
                    created_by=user,
                    smp_reason=smpreason,
                    final_decision=final_decision,
                )
            return format_response(
                True,
                SMP_SUBMIT_SUCCESS_MSG,
                {},
                status_code=status.HTTP_201_CREATED,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                SMP_SUBMIT_FAILED_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


#######################################################################
#                    SMP FILTER  API STARTS                           #
#######################################################################


class SMPFilter(ListAPIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        try:
            user = request.user
            pnl_membr = PanelMember.objects.filter(user=user).first()
            pnl_mbr_exm_cntr = PanelMemberExamCentre.objects.filter(
                panel_membr=pnl_membr
            ).all()
            serialized = PanelMemberExamCentreFilterSerializer(
                pnl_mbr_exm_cntr, many=True
            )
            serialized_data = PanelMemberExamCentreFilterDateSerializer(
                pnl_mbr_exm_cntr, many=True
            )
            datalist = {
                COLLEGE_DETAILS: serialized.data,
                DATES: serialized_data.data,
            }

            return format_response(
                True,
                SMP_FILTER_SUCCESS_MSG,
                datalist,
                status_code=status.HTTP_200_OK,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                SMP_FILTER_FAILED_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


#######################################################################
#                    SMP FILE UPLOAD  API STARTS                      #
#######################################################################


def smp_uploads(doc_file, prg_code, clg_code, dep_code, start_date):
    if dep_code == None:
        fs = FileSystemStorage(
            location=f"{SMP_IMG_STORAGE}{prg_code}/{clg_code}/{start_date}",
            base_url=f"{SMP_IMG_STORAGE}{prg_code}/{clg_code}/{start_date}",
        )
        name = fs.save(doc_file.name, doc_file)
        urls = f"/{fs.url(name)}"
    else:
        fs = FileSystemStorage(
            location=f"{SMP_IMG_STORAGE}{prg_code}/{dep_code}/{start_date}",
            base_url=f"{SMP_IMG_STORAGE}{prg_code}/{dep_code}/{start_date}",
        )
        name = fs.save(doc_file.name, doc_file)
        urls = f"/{fs.url(name)}"
    return urls


class SMPFileUpload(ListAPIView):
    # permission_classes = (AllowAny,)
    def post(self, request):
        try:
            if not user.groups.filter(name="SMP").exists():
                return format_response(
                    False,
                    PERMISSION_DENIED,
                    {},
                    BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_401_UNAUTHORIZED,
                )
            user = request.user
            dfm = request.data.get("dfm_id")
            file_list = request.FILES.getlist("imge")
            dep = None
            clg = None
            clg_code = None
            dep_code = None
            pending_status = State.objects.get(id=PENDING_STATE)
            report_type = SmpReportType.objects.filter(
                name=DURING_EXAMINATION
            ).first()
            digital_Data = DigitalFalseNumber.objects.filter(
                id=dfm,
                exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__isnull=True,
            ).first()
            clg_deptmt = (
                DigitalFalseNumber.objects.filter(id=dfm)
                .first()
                .exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department
            )
            exam = (
                DigitalFalseNumber.objects.filter(id=dfm)
                .first()
                .exam_registration_course.exam_registration.exam
            )
            start_date = (
                ExaminationSchedule.objects.filter(exam=exam)
                .first()
                .start_date.strftime("%d-%m-%Y")
            )
            prg_code = (
                ExamProgrammeSemesterMapping.objects.filter(exam=exam)
                .first()
                .programme_semester.programme.code
            )
            if digital_Data == None:
                clg = clg_deptmt.college
                clg_code = clg_deptmt.college.code
            else:
                dep = clg_deptmt.department
                dep_code = clg_deptmt.department.code
            smp_rprt = SmpReport.objects.create(
                college=clg,
                department=dep,
                digital_false_no_id=dfm,
                report_type=report_type,
                created_by=user,
                status=pending_status,
            )
            smp_rprt.save()
            list(
                map(
                    lambda doc_file: SmpEvidence.objects.create(
                        smp_report=smp_rprt,
                        smp_image=base64.b64encode(doc_file.read()),
                        created_by=user,
                        status=pending_status,
                    ).save,
                    file_list,
                )
            )
            return format_response(
                True,
                FILE_UPLOAD_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(request, "File Upload Failed", extra_tags="error")
            return format_response(
                False,
                FILE_UPLOAD_FAILED_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


#######################################################################
#                    SMP FILE UPLOAD  API ENDS                        #
#######################################################################


# ========================================== ** SMP Report  Api  Starts**====================================#


class SMPReport(ListAPIView):
    def post(self, request):
        try:
            user = request.user
            clg_id = request.data.get("collegeid")
            input_date = request.data.get("date")
            if input_date:
                if "/" in input_date:
                    created_date = datetime.strptime(
                        input_date.replace("/", "-").lstrip(), "%d-%m-%Y"
                    )
                else:
                    created_date = datetime.strptime(
                        input_date.lstrip(), "%d-%m-%Y"
                    )
            if not clg_id and not input_date:
                query_set = SmpReport.objects.filter(created_by=user).all()
                smp_report = SmpReportGetSerializer(query_set, many=True)
            elif not clg_id and input_date:
                query_set = SmpReport.objects.filter(
                    created_by=user, created_on__date=created_date.date()
                ).all()
                smp_report = SmpReportGetSerializer(query_set, many=True)
            elif clg_id and not input_date:
                query_set = SmpReport.objects.filter(
                    created_by=user, college_id=clg_id
                ).all()
                smp_report = SmpReportGetSerializer(query_set, many=True)
            elif clg_id and input_date:
                query_set = SmpReport.objects.filter(
                    college_id=clg_id,
                    created_by=user,
                    created_on__date=created_date.date(),
                ).all()
                smp_report = SmpReportGetSerializer(query_set, many=True)
            noOfCollege = len(
                SmpReport.objects.filter(created_by=user)
                .values("college")
                .distinct()
            )
            smpCount = len(SmpReport.objects.filter(created_by=user).all())

            return format_response(
                True,
                SMP_FETCH_SUCCESS_MSG,
                data={
                    "smpDetails": smp_report.data,
                    "smpCount": smpCount,
                    "noOfCollege": noOfCollege,
                },
                status_code=status.HTTP_200_OK,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(request, SMP_FETCH_FAILED_MSG, extra_tags="error")
            return format_response(
                SMP_FETCH_FAILED_MSG,
                {},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )


# ========================================== ** SMP Report  Api  Ends**====================================#


# =========================================SMP  File Upload  Web Starts ====================================#
class SMPStudentDetalis(ListAPIView):
    def post(self, request, format=None):
        try:
            candidate_code = request.data.get("candidate_code")
            digital_obj = DigitalFalseNumber.objects.filter(
                exam_registration_course__student_semester_course__student_semester__student_details__candidate_code=candidate_code
            ).first()
            stud_details = SMPStudentDetalisSerilaizer(digital_obj)
            if not candidate_code or not digital_obj:
                return format_response(
                    False,
                    CANDIDATE_CODE_ERROR,
                    {},
                    BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
            return format_response(
                True,
                STUD_DETAIL_FETCH_SUCCESS,
                data={
                    "stud_details": stud_details.data,
                    "candidate_code": candidate_code,
                },
                status_code=status.HTTP_200_OK,
                template_name=None,
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )


class SMPFileUploadWeb(ListAPIView):
    def get(self, request):
        try:
            return format_response(
                True,
                SPM_REPORT_PAGE_LOAD_MSG,
                data={},
                template_name="smp/mark_smp_invi.html",
                status_code=status.HTTP_200_OK,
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
            apprvd_status = State.objects.get(id=APPROVED_STATE)
            file_list = request.FILES.getlist("files")
            digital_id = request.data["digital_id"]
            report_type = SmpReportType.objects.filter(
                name=DURING_EXAMINATION
            ).first()
            smp_reason = request.data["smp_reason"]
            digital_Data = DigitalFalseNumber.objects.filter(
                id=digital_id,
                exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__isnull=True,
            ).first()
            clg_deptmt = (
                DigitalFalseNumber.objects.filter(id=digital_id)
                .first()
                .exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department
            )
            dep = None
            clg = None
            if digital_Data == None:
                clg = clg_deptmt.college
            else:
                dep = clg_deptmt.department
            smp_rprt = SmpReport.objects.create(
                smp_reason=smp_reason,
                college=clg,
                department=dep,
                digital_false_no_id=digital_id,
                report_type=report_type,
                created_by=user,
                status=apprvd_status,
            )
            smp_rprt.save()
            list(
                map(
                    lambda doc_file: SmpEvidence.objects.create(
                        smp_report=smp_rprt,
                        smp_image=base64.b64encode(doc_file.read()),
                        created_by=user,
                        status=apprvd_status,
                    ).save,
                    file_list,
                )
            )
            return format_response(
                True,
                SMP_REPORT_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(request, SMP_REPORT_FAILED, extra_tags="error")
            return format_response(
                False,
                SMP_REPORT_FAILED,
                {},
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )


# =========================================SMP  File Upload  Web Ends ======================================#


# =========================================SMP  LISTING STARTS ======================================#


class SMPDetalis(ListAPIView):
    def post(self, request, format=None):
        try:

            exam_id = request.data.get("exam_id")
            smprprt_obj = SmpReport.objects.filter(
                status__pk__in=[
                    HEARING_SHEDULED,
                    APPROVED_STATE,
                    SECOND_HEARING,
                ],
                # digital_false_no__exam_registration_course__exam_registration__exam_id=exam_id,
            )
            if not smprprt_obj:
                return format_response(
                    True,
                    STUD_DETAIL_EMPTY_MSG,
                    data={"student_details": ""},
                    status_code=status.HTTP_200_OK,
                    template_name=None,
                )
            smp_details = SmpStudentDetailslistingSerializer(
                smprprt_obj, many=True
            )
            return format_response(
                True,
                STUD_DETAIL_FETCH_SUCCESS,
                data={"student_details": smp_details.data},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )


class SMPListing(ListAPIView):
    def get(self, request):
        try:

            user = request.user

            if not user.groups.filter(name="SDC").exists():
                permission = "false"
                return format_response(
                    True,
                    SPM_REPORT_PAGE_LOAD_MSG,
                    data={"permission": permission},
                    template_name="smp/smp_list_erp.html",
                    status_code=status.HTTP_200_OK,
                )
            permission = "true"
            # exam = Examination.objects.filter(status_id = ACTIVE_STATE).only("code","id")
            staffsection = (
                StaffSection.objects.filter(
                    staff__user=user, status_id=ACTIVE_STATE
                )
                .values("sub_section")
                .distinct()
            )
            subsectionprggrp = (
                SubsectionProgramme.objects.filter(
                    sub_section_id__in=staffsection, status_id=ACTIVE_STATE
                )
                .distinct("programme")
                .values_list("programme")
            )
            exam = (
                ExaminationSchedule.objects.filter(
                    programme_semester_course__programme_semester__programme__pk__in=subsectionprggrp,
                    status_id=ACTIVE_STATE,
                )
                .values("exam__code", "exam_id")
                .distinct("exam")
            )
            print(f"{exam=}")
            return format_response(
                True,
                SPM_REPORT_PAGE_LOAD_MSG,
                data={"permission": permission, "exams": exam},
                template_name="smp_list_erp.html",
                status_code=status.HTTP_200_OK,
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
            if not request.user.groups.filter(name="SDC").exists():
                return format_response(
                    False,
                    PERMISSION_DENIED,
                    {},
                    BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_401_UNAUTHORIZED,
                )

            # print(f"{request.data=}")
            updated_on = timezone.now()
            approved_by = request.user
            hearing_status = State.objects.filter(
                label=APPROVE
            ).first()  # State.objects.get(id=HEARING_SHEDULED)
            second_hearing_status = State.objects.filter(label=APPROVE)
            not_attended_status = State.objects.get(id=NOT_ATTENDED)
            first_shedule = request.data.getlist("first_shedule[]")
            print(f"{first_shedule=}")
            second_shedule = first_shedule
            # second_shedule = request.data["second_shedule"]
            hearing_comment = request.data["hearing_comment"]
            hearing_date = request.data["hearing_date"]
            if first_shedule:
                rprt_query = SmpReport.objects.filter(
                    pk__in=first_shedule
                ).all()
                for rprt in rprt_query:
                    # rprt.river.status.approve(
                    #     as_user=approved_by, next_state=hearing_status
                    # )
                    rprt.status = hearing_status
                    rprt.updated_by = approved_by
                    rprt.updated_on = updated_on
                    rprt.save()
                rprtevd_query = SmpEvidence.objects.filter(
                    smp_report__pk__in=first_shedule
                ).all()
                for rprtevd in rprtevd_query:
                    # rprtevd.river.status.approve(
                    #     as_user=approved_by, next_state=hearing_status
                    # )
                    rprtevd.status = hearing_status
                    rprtevd.updated_by = approved_by
                    rprtevd.updated_on = updated_on
                    rprtevd.save()
                for rprt_id in first_shedule:
                    smp_rprt = SmpHearingDates.objects.create(
                        smp_rprt_id=rprt_id,
                        date_of_hearing=hearing_date,
                        description=hearing_comment,
                        decision=hearing_comment,
                        created_by=approved_by,
                    )
                    smp_rprt.save()
            # if second_shedule:
            #     rprt_querys = SmpReport.objects.filter(
            #         pk__in=second_shedule
            #     ).all()
            #     for rprt_obj in rprt_querys:
            #         rprt_obj.river.status.approve(
            #             as_user=approved_by, next_state=second_hearing_status
            #         )
            #         rprt_obj.updated_by = approved_by
            #         rprt_obj.updated_on = updated_on
            #         rprt_obj.save()
            #     rprtevd_querys = SmpEvidence.objects.filter(
            #         smp_report__pk__in=second_shedule
            #     ).all()
            #     for rprtevd_obj in rprtevd_querys:
            #         rprtevd_obj.river.status.approve(
            #             as_user=approved_by, next_state=second_hearing_status
            #         )
            #         rprtevd_obj.updated_by = approved_by
            #         rprtevd_obj.updated_on = updated_on
            #         rprtevd_obj.save()
            #     hearngdate_querys = SmpHearingDates.objects.filter(
            #         smp_rprt__pk__in=second_shedule
            #     ).all()
            #     for rhear_obj in hearngdate_querys:
            #         rhear_obj.river.status.approve(
            #             as_user=approved_by, next_state=not_attended_status
            #         )
            #         rhear_obj.updated_by = approved_by
            #         rhear_obj.updated_on = updated_on
            #         rhear_obj.save()
            #     for rprt_id in second_shedule:
            #         smp_rprt = SmpHearingDates.objects.create(
            #             smp_rprt_id=rprt_id,
            #             date_of_hearing=hearing_date,
            #             description=hearing_comment,
            #             decision=hearing_comment,
            #             created_by=approved_by,
            #             status=second_hearing_status,
            #         )
            #         smp_rprt.save()

            return format_response(
                True,
                HEARING_SHEDULE_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name=None,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            messages.error(
                request, HEARING_SHEDULE_FAIL_MSG, extra_tags="error"
            )
            return format_response(
                False,
                HEARING_SHEDULE_FAIL_MSG,
                {},
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )


class SMPUpdate(ListAPIView):
    def post(self, request):
        try:
            rpt_id = request.data.getlist("rpt_id")

            user = request.user
            comment = request.data.get("comment")
            to_status = request.data.get("status")

            next_status = State.objects.filter(label=to_status).first()

            SmpReport.objects.filter(id__in=rpt_id).update(
                updated_by=user,
                updated_on=timezone.now(),
                comments=comment,
                status=next_status,
            )

            return format_response(
                True,
                SMP_REPORT_SUCCESS_MSG,
                data={},
                status_code=status.HTTP_201_CREATED,
                template_name="smp_list_cs.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )


class SMPcandidateview(ListAPIView):
    def post(self, request):
        try:
            rprt_id = request.data["rprt_id"]
            rprt_ob = SmpReport.objects.get(id=rprt_id)
            smp_details = SmpStudentsinglefetchSerializer(rprt_ob)
            return format_response(
                True,
                STUD_DETAIL_FETCH_SUCCESS,
                data={"candidate_data": smp_details.data},
                template_name=None,
                status_code=status.HTTP_200_OK,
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


class SMPDebar(ListAPIView):
    def post(self, request):
        try:

            if not request.user.groups.filter(name="SDC").exists():
                return format_response(
                    False,
                    PERMISSION_DENIED,
                    {},
                    BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_401_UNAUTHORIZED,
                )
            logged_user = request.user
            rprt_id = request.data["report_id"]
            # print("DFDFDF")
            # print(SmpReport.objects.get(id=rprt_id).final_decision)
            # if SmpReport.objects.get(id=rprt_id).final_decision != None:
            #     return format_response(
            #         False,
            #         FINAL_DECISION_FAIL_MSG,
            #         {},
            #         BAD_GATEWAY_ERROR_CODE,
            #         status_code=status.HTTP_400_BAD_REQUEST,
            #     )
            debar_status = bool(request.data["debar_status"])
            # print(f"{debar_status=}")
            final_comment = request.data["hearing_comment"]
            debarfrm_date = request.data["debarfrm_date"]
            debarto_date = request.data["debarto_date"]
            rprt_ob = SmpReport.objects.get(id=rprt_id)
            # print("FDFDF")
            if SmpReport.objects.filter(id=rprt_id).first().smp_reason == None:
                sm_reason = "NA"
            else:
                sm_reason = rprt_ob.smp_reason
            if debar_status == True:
                # print("UYUFU")
                user = SmpReport.objects.get(
                    id=rprt_id
                ).digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
                ab_user = DebarredUsers.objects.create(
                    created_by=logged_user,
                    user=user,
                    debarred_form=debarfrm_date,
                    debarred_to=debarto_date,
                    reason=sm_reason,
                )
                ab_user.save()
            rprt_ob.final_decision = final_comment
            rprt_ob.save()

            return format_response(
                True,
                SPM_FINAL_DECISION_SUCCESS_MSG,
                data={},
                template_name=None,
                status_code=status.HTTP_200_OK,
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


class SMPMalpractice(ListAPIView):
    def get(self, request):
        try:

            user = request.user

            if not user.groups.filter(name="SDC").exists():
                permission = "false"
                return format_response(
                    True,
                    SPM_REPORT_PAGE_LOAD_MSG,
                    data={"permission": permission},
                    template_name="smp/smp_list.html",
                    status_code=status.HTTP_200_OK,
                )
            permission = "true"
            # exam = Examination.objects.filter(status_id = ACTIVE_STATE).only("code","id")
            staffsection = (
                StaffSection.objects.filter(
                    staff__user=user, status_id=ACTIVE_STATE
                )
                .values("sub_section")
                .distinct()
            )
            subsections = (
                SubsectionProgramme.objects.filter(
                    sub_section_id__in=staffsection, status_id=ACTIVE_STATE
                )
                .distinct("programme")
                .values_list("sub_section_id")
            )
            sub_section_college_obj = SubsectionCollege.objects.filter(
                sub_section_id__in=subsections
            ).all()
            print(f"{sub_section_college_obj=}")
            colleges = SubSectionCollegeSerializer(
                sub_section_college_obj, many=True
            ).data

            # colleges_obj = AffiliatedCollege.objects.filter().all()
            # colleges = CollegeSerializer(colleges_obj, many=True).data
            # print(f"{colleges=}")
            # exam = (
            #     ExaminationSchedule.objects.filter(
            #         programme_semester_course__programme_semester__programme__pk__in=subsectionprggrp,
            #         status_id=ACTIVE_STATE,
            #     )
            #     .values("exam__code", "exam_id")
            #     .distinct("exam")
            # )
            # print(f"{exam=}")
            return format_response(
                True,
                SPM_REPORT_PAGE_LOAD_MSG,
                data={"permission": permission, "colleges": colleges},
                template_name="smp_list.html",
                status_code=status.HTTP_200_OK,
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


# =========================================SMP  LISTING ENDS ======================================#


class CollegeCourseList(ListAPIView):
    def post(self, request):
        try:

            user = request.user
            college_id = request.data.get("college")
            clg_prgm_crs_obj = (
                CollegeProgrammeCourse.objects.filter()
                .select_related(
                    "colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college",
                    "prgm_cors_sem__course",
                )
                .filter(
                    colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id=college_id
                )
                .all()
            )
            print(f"{clg_prgm_crs_obj=}")
            clg_prgm_crs = CollegeCourseSerializers(
                clg_prgm_crs_obj, many=True
            ).data
            print(f"{clg_prgm_crs=}")
            return format_response(
                True,
                SPM_REPORT_PAGE_LOAD_MSG,
                data={"courses": clg_prgm_crs},
                template_name="smp_list.html",
                status_code=status.HTTP_200_OK,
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


class SMPDetalisCollegewise(ListAPIView):
    def post(self, request, format=None):
        try:

            college_id = request.data.get("collge")
            course_id = request.data.get("course")
            rpt_date = request.data.get("rptdate")
            smprprt_obj = SmpReport.objects.filter(
                status__pk__in=[
                    HEARING_SHEDULED,
                    APPROVED_STATE,
                    SECOND_HEARING,
                ],
                # college_id=college_id,
                # digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course_id=course_id,
                # created_on=rpt_date,
            )
            if not smprprt_obj:
                return format_response(
                    True,
                    STUD_DETAIL_EMPTY_MSG,
                    data={"student_details": ""},
                    status_code=status.HTTP_200_OK,
                    template_name=None,
                )
            smp_details = SmpStudentDetailslistingSerializer(
                smprprt_obj, many=True
            ).data

            print(json.dumps(smp_details, indent=True))
            return format_response(
                True,
                STUD_DETAIL_FETCH_SUCCESS,
                data={"student_details": smp_details},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )


class SMPGenerateDemo(ListAPIView):
    def post(self, request, format=None):
        try:

            rpt_id = request.data.get("report")
            user = request.user
            created_on = timezone.now()
            # course_id = request.data.get("course")
            # rpt_date = request.data.get("rptdate")
            smprprt_obj = (
                SmpReport.objects.select_related(
                    "digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__student__user",
                )
                .filter(
                    status__pk__in=[
                        HEARING_SHEDULED,
                        APPROVED_STATE,
                        SECOND_HEARING,
                    ],
                    id=rpt_id
                    # college_id=college_id,
                    # digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course_id=course_id
                    #    created_on=rpt_date
                )
                .first()
            )

            student = (
                smprprt_obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
            )
            print(f"{student=}")
            description = smprprt_obj.smp_reason
            memo_type = MemoTypeMaster.objects.filter(name=SMPMEMO).first()
            if memo_type is None:
                return format_response(
                    False,
                    BAD_GATEWAY,
                    {},
                    BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_400_BAD_REQUEST,
                    template_name=None,
                )

            MemoGenerationStatus.objects.create(
                user=student,
                memo_type=memo_type,
                description=description,
                created_by=user,
                created_on=created_on,
            )
            memo_type.save()
            if not smprprt_obj:
                return format_response(
                    True,
                    STUD_DETAIL_EMPTY_MSG,
                    data={"student_details": ""},
                    status_code=status.HTTP_200_OK,
                    template_name=None,
                )
            smp_details = SmpStudentDetailslistingSerializer(
                smprprt_obj, many=True
            ).data
            return format_response(
                True,
                STUD_DETAIL_FETCH_SUCCESS,
                data={"student_details": smp_details},
                status_code=status.HTTP_200_OK,
                template_name=None,
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name=None,
            )
