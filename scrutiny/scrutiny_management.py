
# from traceback import print_tb
import ast

from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import  *
from datetime import timedelta
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone

import psycopg2
from psycopg2.extras import Json
from tabulation.moderation import config_uat2
import pytz

from django.db.models import Q, Prefetch
from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
logger=logging.getLogger(__name__)
from django.contrib import messages
cache=TTLCache(1024,86400)
from .serializers import (

    EmailOTPSerializer,
    ExamScheduleNewSerializer,
    CampExmPrgmSemSerializer,
    ExaminationScheduleCourseSerializer,
    ExaminationScheduleCampSerializer,
    ScrutinyApplicationSerializer,
    CollegewiseScrutinyApplicationSerializer,
    PaymentStatusSerializerNew,
    StuedSectionSerializer,
    QpCodeSerializer,
    ScrutinyApplicationPrintSerializer,
    ScrutinyApplicationPrintMinSerializer,
    ScrutinyDFMSerializer,
    ScruitinyMemoDetailsSerializer,
    CollegewiseScrutinyCourseSerializer,
    ProgramCourseListSerializersNew,
    CourseNumberSerializer


    )
logger=logging.getLogger(__name__)
import re
from qr_map.exam_mobile_app import qr_validator_api_call
from river.models import State
import base64
from django.db.models import Count

def sort_final_data(data_set,order_bundle):
    try:
        if order_bundle == 'true':
            data_set.sort(key=lambda x:str(x.get("bundle_code")))
        else:
            data_set.sort(key=lambda x:str(x.get("candidate_code")))
        return data_set
    except Exception as e:
        logger.error(e,exc_info=True)
        return None


def authenticate_user(prg_id, user):
    ### Check User authentication For Mark Entry ###
    # Note: Below are the sub_section codes of --
        # "SUPR","EG XI","EG XI A","EG XI B","EG XI C","EG III","ES X","EG I A","EG I B","EE II B","EG II","ES III","EE II C"
    # subsect_list = ["999","100","101","102","103","104","107","110","111","114","122","141","112",]
    subsect_list = ["100","101","102","103","104","107","110","111","114","122","141","112","121","113","117"]
    try:
        stf_section = StaffSection.objects.filter(staff__user=user,sub_section__code__in = subsect_list).all()
        user_subsects = [stf.sub_section for stf in stf_section]

        sub_sect_prg = SubsectionProgramme.objects.filter(sub_section__in=user_subsects)
        prgm_list = [x.programme.id for x in sub_sect_prg]
        if prg_id in prgm_list:
            return True
        else:
            return False
    except:
        return False
def course_camp_list_gen(course,camp_id,programme_id,semester_id):
            """
            Takes course,camp,programme,semester and returns --> courselist and camplist
            """
            progrm_sem_crs = ProgrammeCourseSemester.objects.filter(programme_semester__programme_id = programme_id,programme_semester__semester_id=semester_id)
            # print(f"\n{len(progrm_sem_crs)=}")
            # for item in progrm_sem_crs:
            #     print(item.course.name)

            coursecodelist = []
            if course == 'All':
                for i in progrm_sem_crs:
                    coursecodelist.append(str(i.course.id))
            else:
                coursecodelist.append(course)

            camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            ).distinct('camp_schedule__sub_camp__id')

            ### Fetch all camp codes if 'All' is selected in camp ###
            camplist = []
            # if camp_id == 'All':
            if True:
                camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            else:
                camplist.append(camp_id)
            # print(f"\n{len(coursecodelist)=}----{len(camplist)=}")
            return coursecodelist,camplist

def scrutiny_application_filter(data_set):
    """
    Returns the filtered RevaluationApplication scrutiny objects.
    Arguments required: data_set={
                            "programme_id": <type 'int'>,
                            "semester_id": <type 'int'>,
                           "exam_id": <type 'int'>,
                           "course_list": <type 'list'>,
                           "camp_list": <type 'list'>
                           },
                           revaluation_type: <type 'str'>.
                        
    """
    try:
        exam=Examination.objects.filter(id=data_set["exam_id"]).first()

        ex_rg = ExamRegistration.objects.filter(exam=exam,student_semester__colg_batch_prgm_sem__prgm_semester__programme__id = data_set["programme_id"], student_semester__colg_batch_prgm_sem__prgm_semester__semester__id = data_set["semester_id"] )
        ex_rg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = ex_rg)
        dfm_tab = DigitalFalseNumber.objects.filter(exam_registration_course__in = ex_rg_crs )
        
        rev_crs = RevaluationCourse.objects.filter(revaluation_application__revaluation_application_type__code='03', digital_false_no__in = dfm_tab,digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=data_set["course_list"],digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in=data_set["camp_list"])

        rev_appln_lst = [x.revaluation_application.id for x in rev_crs]

        rev_appliction = RevaluationApplication.objects.filter(id__in=rev_appln_lst)


        # This section of code is required for fixing an issue at the time being ###
        revalupayed_lst = []
        set_date_reval = datetime.datetime.strptime('2024-05-13 00:00:00', '%Y-%m-%d %H:%M:%S').replace(tzinfo=pytz.UTC)
        for rev in rev_appliction:
            if rev.created_on >= set_date_reval:
                revalupayed=RevaluationPaymentStatus.objects.filter(
                    revaluation_application_id=rev,
                    status__label="SUCCESS"
                ).first()
                if revalupayed:
                    revalupayed_lst.append(revalupayed.revaluation_application.id)
            else:
                revalupayed_lst.append(rev.id)

        # revalupayed_lst=RevaluationPaymentStatus.objects.filter(
        #     revaluation_application_id__in=rev_appln_lst,
        #     status__label="SUCCESS"
        # ).values_list('revaluation_application_id',flat=True)

        rev_appliction = RevaluationApplication.objects.filter(id__in=revalupayed_lst)
        return rev_appliction
    
    except Exception as e:
        logger.error(e,exc_info=True)


def round_off(digit):
  res = digit
  if "." in digit:
    digi = digit.split(".")
    res = digi[0]+"."+digi[1][0]
    if res.split(".")[1] in ["1", "2", "3", "4"]:
      res = res.split(".")[0]+"."+"5"
    if res.split(".")[1] in ["6", "7", "8", "9"]:
      res = str(round(float(res)))
  if "." not in res:
    res = str(float(res))
  return res


def mark_encrpt(data):
  with open("pvt_key_me.pem", "r") as privatefile:
    private_key = privatefile.read()
  f = Fernet(private_key.encode())
  encrypted_mark = f.encrypt(round_off(data).encode())
  return encrypted_mark

def passmark_encrpt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
    f = Fernet(private_key.encode())
    encrypted_mark = f.encrypt(data.encode())
    return encrypted_mark

class MarkEntry(ListAPIView):
    def get(self,request):
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data ={},
            
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_entry.html'
            )

    def post(self,request):
        try:

            base64val=request.data.get('qrdata')
            mark=request.data.get('mark')
            mark_re_entry=request.data.get("mark_reentry")
            # otp=request.data.get("otp")
            lvl1_mrk = request.data.get('marklvl1')
            lvl2_mrk = request.data.get('marklvl2')
            lvl3_mrk = request.data.get('marklvl3')
            user=request.user
            # emailid=user.email

            ##_________________ OTP check _________________##
            # otp_send=cache_code(emailid)
            
            # future_time = dt.now() + timedelta(minutes=5)
            # try:
            #     rvr_state = State.objects.get(id=ACTIVE_STATE)
            #     user_otp = UserOTP.objects.create(
            #         user = user,
            #         email = emailid,
            #         otp = otp_send,
            #         expire_time = future_time,
            #         created_by = user,
            #         status = rvr_state
            #     )
                
            # except:
            #     user_otp = UserOTP.objects.filter(user=request.user).last()


            # if int(otp)!=int(user_otp.otp):
            #     return format_response(False,USR_OTP_INVALID,{},status_code=status.HTTP_200_OK)
            ##_____________________________________________##


            # if int(otp)!=int(otp_send):
            #     return format_response(False,USR_OTP_INVALID,{},status_code=status.HTTP_200_OK)
            
            if float(mark)!=float(mark_re_entry):
                return format_response(False,SCRUTINY_MARK_INVALID,{},status_code=status.HTTP_200_OK)
            
            pending_state = State.objects.get(label=PENDING)
            active_state = State.objects.get(label=ACTIVE)

            with open ("fernet_key.pem", "r") as hfile:
                private_key = hfile.read()
            f = Fernet(private_key)

            myStr=ast.literal_eval(str(base64val))
            decrypted_message = f.decrypt(myStr)
            message=decrypted_message.decode()
            course_id = message.split("|")[0]
            
            digital_false_no=DigitalFalseNumber.objects.filter(exam_registration_course=course_id).first() #

            # scrutiny_exists=ScrutinyMark.objects.filter(digital_false_no=digital_false_no).exclude(status__label=DELETE).exists()
            
            # if scrutiny_exists:
            #     return format_response(False,SCRUTINY_MARK_EXISTS,{},status_code=status.HTTP_200_OK)
            
            bundle_candidate=BundleCandidateMapper.objects.filter(status_id=ACTIVE_STATE, digital_false_no=digital_false_no).last()#.bundle
            if bundle_candidate:
                prg_cors_sem=bundle_candidate.bundle
            else:
                return format_response(False,INVALID_QRCODE,{},status_code=status.HTTP_200_OK)
            
            course=prg_cors_sem.programme_course_semester.course
            prg_type=prg_cors_sem.programme_course_semester.programme_semester.programme.programme_type


            course_params=CourseParamsValue.objects.filter(course_parms_programme_type__programme_type=prg_type, status_id=ACTIVE_STATE,course=course, course_parms_programme_type__course_parms__title=ESA_PASS_MINIMUM).last()#.course_parmas_value
            pass_mark=0

            if course_params:
                pass_mark=course_params.course_parmas_value
            else:
                return format_response(False,ESA_PASS_MINIMUM_NOT_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
                    
            pass_min_diff=float(pass_mark)-float(mark)

            result_status=False if pass_min_diff>0 else True
            encryped_mark = mark_encrpt(mark)
            mark_entry=ScrutinyMark(digital_false_no=digital_false_no,mark=encryped_mark,result_status=result_status,is_locked=False,description=SCRUTINY_MARK_UPDATED,status=pending_state,created_by=user,created_on=timezone.now())
            # scrt_mark = bulk_create_with_history(mark_entry, ScrutinyMark, batch_size=500)
            mark_entry.save()
            ScrutinyMarkObj = ScrutinyMark.objects.filter(digital_false_no=digital_false_no).first()
            
            if lvl1_mrk !='':
                mark_level1=mark_encrpt(lvl1_mrk)
            else:
                mark_level1="NA"
            if lvl2_mrk !='':
                mark_level2=mark_encrpt(lvl2_mrk)
            else:
                mark_level2="NA"
            if lvl3_mrk !='':
                mark_level3=mark_encrpt(lvl3_mrk)
            else:
                mark_level3="NA"

            state = State.objects.filter(label=PENDING).first()
            rev_cors = RevaluationCourse.objects.filter(digital_false_no= digital_false_no,revaluation_application__revaluation_application_type__code=REV_APPLN_TYPE_SCRUTINY).first()
            if rev_cors:
                rev_cors.status = state
                rev_cors.save()
            
            ScrutinyLevelWiseMark(
                digital_false_no = digital_false_no,
                level1_mark = mark_level1,
                level2_mark = mark_level2,
                level3_mark = mark_level3,
                scrutiny_mark = ScrutinyMarkObj,
                created_by=user,
                created_on=timezone.now(),
                status=active_state
            ).save()

            # Revaluation course status Update to Result published
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data ={},
                status_code=status.HTTP_200_OK,
                template_name='scrutiny_mark_entry.html'
                )
        except Exception as e:

                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class Decryptcandidatecode(ListAPIView):
    def post(self,request):
        try:

            base64val=request.data.get('qrdata')

            with open ("fernet_key.pem", "r") as hfile:
                private_key = hfile.read()
            f = Fernet(private_key)
            
            try:
                myStr=ast.literal_eval(str(base64val))

            except Exception as x:
                logger.error(x,exc_info=True)
                return format_response(True,INVALID_QRCODE,data={'is_valid':False},status_code=status.HTTP_201_CREATED,template_name='scrutiny_mark_entry.html')
            decrypted_message = f.decrypt(myStr)
            message=decrypted_message.decode()


            ###--- QR Validation and Data Fetch. ---###
            if re.match(OLD_STUD_QR_RE_PATTERN, message):
                course_id = message.split("|")[0]
            else:
                qr_validator_resp = qr_validator_api_call(base64val)

                if qr_validator_resp["data"]["valid"] == True:
                    course_id = qr_validator_resp["data"]["data"]["examRegCrsId"]
                    qp_code = qr_validator_resp["data"]["data"]["qpCode"]
                else:
                    return format_response(False, qr_validator_resp["message"], {}, status_code=status.HTTP_200_OK) 
            ###--- QR Validation and Data Fetch. -END- ---###


            digi=DigitalFalseNumber.objects.filter(exam_registration_course=course_id).first()
            # lvl1_mrk = lvl2_mrk = lvl3_mrk = 'NA'
            # ExaminerFalseNumberObjFstLvl=ExaminerFalseNumber.objects.filter(digital_false_no=digi,evaluation_type_id=FIRST_LEVEL).first()
            # ExaminerFalseNumberObjScndLvl=ExaminerFalseNumber.objects.filter(digital_false_no=digi,evaluation_type_id=SECOND_LEVEL).first()
            # ExaminerFalseNumberObjThrdLvl=ExaminerFalseNumber.objects.filter(digital_false_no=digi,evaluation_type_id=THIRD_LEVEL).first()
            # if ExaminerFalseNumberObjFstLvl:
            #     ExaminerFalseNumberMarkObj=ExaminerFalseNumberMark.objects.filter(examiner_false_number=ExaminerFalseNumberObjFstLvl).first()
            #     lvl1_mrk=mark_decrypt(ExaminerFalseNumberMarkObj.mark)
            # if ExaminerFalseNumberObjScndLvl:
            #     ExaminerFalseNumberMarkObj=ExaminerFalseNumberMark.objects.filter(examiner_false_number=ExaminerFalseNumberObjScndLvl).first()
            #     lvl2_mrk=mark_decrypt(ExaminerFalseNumberMarkObj.mark)
            # if ExaminerFalseNumberObjThrdLvl:
            #     ExaminerFalseNumberMarkObj=ExaminerFalseNumberMark.objects.filter(examiner_false_number=ExaminerFalseNumberObjThrdLvl).first()
            #     lvl3_mrk=mark_decrypt(ExaminerFalseNumberMarkObj.mark)

            ### Check User authentication For Mark Entry ###
            programme_id = digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            programme_grp = digi.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.code
            
            if programme_grp==PGM_GRP_CODE_UG:
                pgm_grp = "UG"
            else:
                pgm_grp = "PG"
            
            user_auth = authenticate_user(programme_id,request.user)
            ### Check if scanned programme is assigned to staff ###
            if not user_auth:
                return format_response(False,UNAUTHORIZED_USER,{},status_code=status.HTTP_200_OK)
        
            ###################################################


            #scurinty_application=RevaluationCourse.objects.filter(revaluation_application__revaluation_application_type__name=SCRUTNY,digital_false_no__exam_registration_course=course_id).first()

            ### Check for Scrutiny application ###
            scurinty_application=RevaluationCourse.objects.filter(revaluation_application__revaluation_application_type__code='03',digital_false_no__exam_registration_course=course_id).first()
            ### Check if student status is Abscent or SMP ###
            exam_reg_crs_map = ExamRegistrationCourseMapper.objects.filter(id= course_id,student_semester_course__student_semester = scurinty_application.revaluation_application.exam_registration.student_semester).first()
            ### Get max mark of Scanned course ###
            crs_prm = CourseParamsValue.objects.filter(course=exam_reg_crs_map.student_semester_course.prgm_sem_course.course, course_parms_programme_type__course_parms__code = COURSE_PARAM_TOTAL_ESA).first()

            max_mark = crs_prm.course_parmas_value

            valid=False

            scrutiny_exists=ScrutinyMark.objects.filter(digital_false_no=digi).exclude(status__label=DELETE).exists()
            if scrutiny_exists:
                return format_response(False,SCRUTINY_MARK_EXISTS,{},status_code=status.HTTP_200_OK)

            rev_crs = RevaluationCourse.objects.filter(digital_false_no=digi,status__in=[SCURUTINY_MEMO_SEND,REJECTED]).exists()
            if not rev_crs:
                return format_response(True,MEMO_NOT_GENERATED,data={'is_valid':valid,'pgm_grp':pgm_grp},status_code=status.HTTP_201_CREATED,template_name='scrutiny_mark_entry.html')

            if exam_reg_crs_map.status.id == SMP_STATE or exam_reg_crs_map.status.id == ABSENT_STATE:
                return format_response(True,SCRUTINY_SMP_OR_ABSENT,data={'is_valid':valid,'pgm_grp':pgm_grp},status_code=status.HTTP_201_CREATED,template_name='scrutiny_mark_entry.html')
            
            if scurinty_application:
                valid=True
                return format_response(True,VALID_QRCODE,data={'is_valid':valid,'max_mark':max_mark,'pgm_grp':pgm_grp},status_code=status.HTTP_201_CREATED,template_name='scrutiny_mark_entry.html')
            else:
                return format_response(True,SCRUTINY_NOT_APPLIED,data={'is_valid':valid,'pgm_grp':pgm_grp},status_code=status.HTTP_201_CREATED,template_name='scrutiny_mark_entry.html')
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



class SendOTP(ListAPIView):
    def post(self, request):
        try:
            user=request.user
            emailid = user.email
            # print(f"\n{emailid=}")
            if user!=None:
                number=cache_code(emailid)
                email_body = "Hi,\n\n YOUR OTP IS {id}".format(id=number)
                data = {'email_body': email_body, 'to_email':emailid,
                    'email_subject': 'OTP Send'}
                Util.send_email(data)
                return format_response(True,OTP_SENT_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED)
            else:
                return format_response(True,EMAIL_SENT_FAILURE_MSG,{},status_code=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,OTP_SEND_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT)



@cached(cache=TTLCache(maxsize=1024, ttl=600))
def cache_code(email_id):
    range_start = 10**(5-1)
    range_end = (10**5)-1
    return randint(range_start, range_end)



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
            subject=data['email_subject'], body=data['email_body'], to=[data['to_email']])
        EmailThread(email).start()



class ExaminersList(ListAPIView):
    def get(self,request):
        try:
            program_groups_obj=ProgrammeGroupMaster.objects.filter(status__label=ACTIVE).all()
            program_group_data=ProgrammeGroupMasterSerializers(program_groups_obj,many=True).data

            program_types_oj=ProgrammeTypeMaster.objects.filter(status__label=ACTIVE).all()
            program_type_data=ProgrammeTypeMasterSerializers(program_types_oj,many=True).data

            data={
                "pgm_groups":program_group_data,
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='list_of_examiners.html'
            )

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='list_of_examiners.html')

class ExaminerListView(ListAPIView):
    def post(self,request):
        try:
            pgm_type_id=request.data.get('pgm_type_id')
            pgm_grp_id=request.data.get('pgm_grp_id')
            monyear=request.data.get('monyear')

            monthyea = datetime.datetime.strptime(monyear, '%Y-%m')
            first=datetime.datetime(monthyea.year,monthyea.month, 1).date()
            month_name=datetime.date(monthyea.year,monthyea.month, 1).strftime('%B')
            clgcrspgmteacher=CampScheduleCourse.objects.filter(camp_schedule__month=month_name,camp_schedule__year=first.year,camp_schedule__campscheduleprogramme__program__programme_type=pgm_type_id,camp_schedule__campscheduleprogramme__program__programme_group=pgm_grp_id).all()
            clgcrspgmteacherserializer=ExamScheduleNewSerializer(clgcrspgmteacher,many=True).data #new serializer
            data={
                "examiner_list":clgcrspgmteacherserializer
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='list_of_examiners.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='list_of_examiners.html')

class ExaminerListPrint(ListAPIView):
    def post(self,request):
        try:
            pgm_type_id=request.data.get('pgm_type_id')
            pgm_grp_id=request.data.get('pgm_grp_id')
            pgm_type_name=request.data.get('pgm_type_name')
            pgm_group_name=request.data.get('pgm_group_name')
            monyear=request.data.get('monyear')

            monthyea = datetime.datetime.strptime(monyear, '%Y-%m')
            first=datetime.datetime(monthyea.year,monthyea.month, 1).date()
            month_name=datetime.date(monthyea.year,monthyea.month, 1).strftime('%B')


            clgcrspgmteacher=CampScheduleCourse.objects.filter(camp_schedule__month=month_name,camp_schedule__year=first.year,camp_schedule__campscheduleprogramme__program__programme_type=pgm_type_id,camp_schedule__campscheduleprogramme__program__programme_group=pgm_grp_id).all()
            clgcrspgmteacherserializer=ExamScheduleNewSerializer(clgcrspgmteacher,many=True).data #new serializer

            data={
                "examiner_list":clgcrspgmteacherserializer,
                "monthnameshort":month_name,
                "year":first.year,
                "pgmtypename" :pgm_type_name,
                "pgmgrpname":pgm_group_name
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='list_of_examiners_print.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='list_of_examiners_print.html')




def mark_decrypt(data):

    with open("pvt_key_me.pem", "r") as privatefile:
        private_key=privatefile.read()
    f=Fernet(private_key.encode())
    decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()
    return decrypted_mark

class ScrutinyMarkApproval(ListAPIView):
    def get(self,request):

        try:
            # k= ScrutinyMark.objects.all()
            # scrutiny_applications = []

            # for i in k:

            #     sc = {"candidate_code": i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.candidate_code,
            #         "candidate":i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.first_name,
            #         "college_code":i.digital_false_no.exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code,
            #         "status":i.status.label,

            #         }
            #     scrutiny_applications.append(sc)

            program_groups_obj=ProgrammeGroupMaster.objects.filter(status__label=ACTIVE).all()
            program_group_data=ProgrammeGroupMasterSerializers(program_groups_obj,many=True).data


            program_types_oj=ProgrammeTypeMaster.objects.filter(status__label=ACTIVE).all()
            program_type_data=ProgrammeTypeMasterSerializers(program_types_oj,many=True).data

            program_classes_obj=ProgrammeClassMaster.objects.filter(status__label=ACTIVE).all()
            program_class_data=ProgrammeTypeMasterSerializers(program_classes_obj,many=True).data



            data={
            "pgm_groups":program_group_data,
            "pgm_types":program_type_data,
            "pgm_classes":program_class_data
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')


    def post(self,request):
        try:
            exm_id = request.data['exam_id']
            candid = []
            scrutiny_applications = []
            scrutinyobj = ScrutinyMark.objects.filter(digital_false_no__exam_registration_course__exam_registration__exam = exm_id).exclude(status__label=DELETE).all()
            for i in scrutinyobj:
                candid.append(i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.candidate_code)

            candset = set(candid)
            candidateids = list(candset)


            for i in scrutinyobj:
                revcourse_obj = RevaluationCourse.objects.filter(digital_false_no=i.digital_false_no,revaluation_application__revaluation_application_type__code=REV_APPLN_TYPE_SCRUTINY).first()
                # ,revaluation_application__revaluation_application_type = REV_APPLN_TYPE_SCRUTINY).first()
                sc = {"candidate_code": i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.candidate_code,
                    "cnd_id": i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.id,
                    "candidate":i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.first_name,
                    "college_code":i.digital_false_no.exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code,
                    # "status":i.status.label,
                    "status":revcourse_obj.status.label,
                    "digitalfalseno":i.digital_false_no.false_number,
                    "scrid":i.id,

                    }
                scrutiny_applications.append(sc)
            data={
                    "scrutiny_applications":scrutiny_applications
                }


            # scrutiny_applications=[{
            #        "candidate_code":"001",
            #        "candidate":"test_bundle",
            #        "college_code":"123656324",
            #        "status":"sample_name",

            #    }]

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')


class CandidateScrutinyView(ListAPIView):
    def post(self,request):
        try:
            scrmrk = request.data.get('candidate_code')

            scrutinyobj = ScrutinyMark.objects.filter(id= scrmrk)
            # revc = RevaluationCourse.objects.filter(digital_false_no__false_number = candcode).last()
            
            candidate_obj = []
            for i in scrutinyobj:

                userprofiles = UserProfiles.objects.get(user = i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user)
                print("userprofilesuserprofilesuserprofiles//",userprofiles)
                
                
                useraddress = UserAddress.objects.get(user_profile = userprofiles)
                

                falsemark = FalseNumberMark.objects.get(digital_false_no = i.digital_false_no)

                scrmark = mark_decrypt(i.mark),
                actmark = mark_decrypt(falsemark.mark),

                ### To Display mark difference +ve or -ve ###
                if float(scrmark[0]) >= float(actmark[0]):
                    diff = float(scrmark[0])-float(actmark[0])
                    opr = ''

                if float(scrmark[0]) < float(actmark[0]):
                    diff = float(actmark[0])-float(scrmark[0])
                    opr ='(-)'
                if userprofiles.profile_pic:
                    profile_pic = base64.b64encode(base64.b64decode(userprofiles.profile_pic)).decode()
                else:
                    with open("pegado/static/assets/img/default-avatar-profile.jpg", "rb") as imagefile:
                        profile_pic = base64.b64encode(imagefile.read()).decode()

                cs = {
                    "candidate":userprofiles.full_name,
                    "profilepic": profile_pic, 
                    "collegename":i.digital_false_no.exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name,
                    "course":i.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name,
                    "coursecode":i.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code,
                    "dateofbirth":userprofiles.date_of_birth.strftime("%m/%d/%Y"),
                    "mobileno":userprofiles.mobile_number,
                    "gender":f"{userprofiles.gender.name})" if userprofiles.gender else "NA",
                    "religion":f"{userprofiles.caste.religion.name})" if userprofiles.caste else "NA",
                    "caste":f"{userprofiles.caste.name})" if userprofiles.caste else "NA",
                    "community":i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.community.name if i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.community else "NA",
                    "feecocessionstatus":i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.fee_concession_status,
                    # "subcaste":userprofiles.sub_caste.name,
                    "address":useraddress.address_line_1,
                    "scrid":i.id,
                    "scrmark":mark_decrypt(i.mark),
                    "actmark":mark_decrypt(falsemark.mark),
                    "markdiff":diff,
                    "opr":opr
                }
                candidate_obj.append(cs)



            data = {
                "candidate_obj":candidate_obj,

            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')


def scr_mark_memo_send(revc, prog_id,approved_by,mark_change):
    try:

        stud_details = ScruitinyMemoDetailsSerializer(revc).data

        staff_base = StaffBase.objects.filter(user=approved_by).first()
        staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data
        sub_sect_list = [x.sub_section for x in staff_section]
        sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
        sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()

        current_date = datetime.date.today()
        year = datetime.date.today().strftime("%Y")

        exam = stud_details["exam_title"] + "(" + stud_details["exam_code"] + ")"
        c_name = stud_details["candidate_name"]
        c_code = stud_details["candidate_code"]
        course = f"{stud_details['course_name']}({stud_details['course_code']})"

        section_id = f"{sub_sect.name}/ {year}"

        if mark_change:
            mark_status = "HAS CHANGED"
        else:
            mark_status = "DID NOT CHANGE"

        stud_user_obj = User.objects.filter(pk = revc.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()
        emailid = stud_user_obj.email
        
        email_subject = f"{exam}-Scrutiny."
        email_content = f"Shri./Smt,\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that his/her ESA mark of course {course} {mark_status}.\n\nRegards,\nTeam SLCM."
        data = {'to_email':emailid,
                'email_body': email_content, 
                'email_subject': f'{email_subject}'}
        
    
        memo_type_obj = MemoTypeMaster.objects.filter(code=SCRUTINY_STATUS_MEMO).first()

        memo_template = MemoTemplateMaster.objects.create(
            memo_type=memo_type_obj,
            start_date=current_date,
            subject=email_subject,
            content=email_content,
            created_by = approved_by,
            comments = section_id
        )

        stud_id = User.objects.filter(username=c_code).first()
        mem_gen_sts = MemoGenerationStatus.objects.create(
            memo_template = memo_template,
            user = stud_id,
            revaluation_course=revc,
            created_by = approved_by
        )

        ### Send Mail ###
        Util.send_email(data)

        return True

    except Exception as e:
        logger.error(e,exc_info=True)
        return False
    

class ApproveScrutiny(ListAPIView):
    def post(self,request):
        try:

            approved_by = request.user
            scrid = request.data.get('scrutinyid')
            prog_id = request.data.get("programme_id")

            scr = ScrutinyMark.objects.get(pk = scrid)

            ### Check User authentication For Mark Entry ###
            programme_id = scr.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            user_auth = authenticate_user(programme_id,request.user)
            ### Check if scanned programme is assigned to staff ###
            if not user_auth:
                return format_response(False,UNAUTHORIZED_USER,{},status_code=status.HTTP_200_OK)
            verified_state = State.objects.get(id=VERIFIED_STATE)
            active_state = State.objects.get(id=ACTIVE_STATE)
            if scr.status.label == PENDING:
                try:
                    # scr.river.status.approve(as_user = approved_by, next_state = State.objects.get(id= VERIFIED_STATE ))
                    scr.status=active_state
                    scr.updated_by = approved_by
                except Exception as e:
                    logger.error(e,exc_info=True)
                    return format_response(False,NO_APPROVAL_AVAILABLE_FOR_USER,{},status_code=status.HTTP_200_OK)

            elif scr.status.label == VERIFIED:
                try:
                    # scr.river.status.approve(as_user = approved_by, next_state = State.objects.get(id = ACTIVE_STATE))
                    scr.status=active_state
                    scr.updated_by = approved_by

                except Exception as e:
                    logger.error(e,exc_info=True)
                    return format_response(False,NO_APPROVAL_AVAILABLE_FOR_USER,{},status_code=status.HTTP_200_OK)
            
            scr.save()
            
            ### On scrutiny mark status is ACTIVE ###

            if scr.status.label == ACTIVE:
            # if scr.status.label == PENDING:
                scrmark = float(mark_decrypt(scr.mark))

                falsenumbermark = FalseNumberMark.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number).last()

                actmark = mark_decrypt(falsenumbermark.mark),
                # pass_min_diff =   passmark_encrpt(str(float(pass_min_diff)))
            
                ### Only change actual mark if scrutiny mark is greater than actual mark ###

                rev_crs = RevaluationCourse.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY ).first()

                if scrmark > float(actmark[0]):
                    mark_change = True
                    ### Update mark in RevaluationCourse ###
                    rev_crs.new_mark = mark_encrpt(str(scrmark))
                    rev_crs.status = State.objects.filter(id = REVALUATION_MARK_CHANGE).first()

                else:
                    rev_crs.status = State.objects.filter(id = REVALUATION_MARK_NO_CHANGE).first()
                    mark_change = False
                

                ### Send MEMEO ###
                # snd_mem_sts = scr_mark_memo_send(rev_crs,prog_id,approved_by,mark_change)

                # if snd_mem_sts == False:
                #     return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')
                rev_crs.save()


            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')


class ScrutinyResultGenerateAndSendMemo(ListAPIView):
    def post(self,request):
        try:

            approved_by = request.user
            scrid = request.data.get('scrutinyid')
            prog_id = request.data.get("programme_id")
            scr = ScrutinyMark.objects.get(pk = scrid)
            print("scrscrscre",scr)


            ### Check User authentication For Mark Entry ###
            programme_id = scr.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            print("programme_idprogramme_id//////",programme_id)
            programme_class = scr.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id

            user_auth = authenticate_user(programme_id,request.user)
            ### Check if scanned programme is assigned to staff ###
            if not user_auth:
                return format_response(False,UNAUTHORIZED_USER,{},status_code=status.HTTP_200_OK)
         
            ### On scrutiny mark status is ACTIVE ###

            if scr.status.label == ACTIVE:
                rev_crs = RevaluationCourse.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY ).first()
                #-------------allow result generation of selected program students only - start-------------------------

                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs.digital_false_no.id).last()

                # if programme_id not in [92,79,357,358,359,360,77,78,23,24,21,20,22,27,28,29,56,57,58,59,60,61,63,64,65,66,67,68,70,36,49,30,40,41,42,52,43,44,45,46,51,53,55,48,50,62,69,54,75,33,39,37,31,32,34,38,74,72,73,71,76,35,47,96,80,87]:
                # # if programme_id not in [10,11]: commmented on :31/1/2025
                #     return format_response(False,"Sorry! Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')

                #----------allow result generation of selected program students only - end-------------------------------------------------

                RevaluationCourse_tot_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs.revaluation_application).count()
                RevaluationCourse_cmpltd_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs.revaluation_application,status_id__in=[SCRUTINY_MARK_CHANGE,SCRUTINY_MARK_NO_CHANGE]).count()

                if(RevaluationCourse_tot_cnt != RevaluationCourse_cmpltd_cnt):
                    return format_response(False,SCRUTINY_COMPLETION_ERROR_MSG,data={},status_code=status.HTTP_200_OK, template_name='scrutiny_mark_approval.html')

                else:
                    #------------------------------ Memo Generation - Start ----------------------------------------------------#
                    
                    RevaluationCourse_object=RevaluationCourse.objects.filter(revaluation_application=rev_crs.revaluation_application).all()
                    for revaluation_course_obj in RevaluationCourse_object:
                        rev_crs = RevaluationCourse.objects.filter(pk = revaluation_course_obj.id).first()

                        if (rev_crs.new_mark != "NA" or rev_crs.new_mark is not None or rev_crs.new_mark != 0):
                            mark_change = True
                        else:
                            mark_change = False
                        ### Send MEMEO ###
                        snd_mem_sts = scr_mark_memo_send(rev_crs,prog_id,approved_by,mark_change)

                        if snd_mem_sts == False:
                            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')
                   
                    #------------------------------Memo Generation - End -------------------------------------------------------#
                    
                    #------------------------------To Generate Result - Start ----------------------------------------------------#
                    rev_crs_obj=rev_crs
                    if programme_class != MCA and programme_class != MBA:
                        #-------------To call procedure for deleting moderation if modderation already exist - start-------------------#
                        comment_text = '& deleted for Scrutiny res generation'
                        rev_crs_obj = rev_crs
                        exam_reg_id= rev_crs_obj.revaluation_application.exam_registration.id
                        input_data={"exam_reg_id":exam_reg_id}
                        params = config_uat2()
                        conn = psycopg2.connect(**params)
                        cur=conn.cursor()
                        cur.execute("CALL uok.moderation_delete_proc(%s, %s)", (Json(input_data), comment_text))
                        # cur.execute("CALL uok.moderation_delete_proc(%s)", (Json(input_data),))
                        conn.commit()
                        conn.close()

                        #-------------To call procedure for deleting moderation if modderation already exist - end-------------------#

                    #-------------To call procedure for apply moderation - start-------------------#
                    DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
                    programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                    programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                    programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                    programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
                    student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
                    exam_obj=rev_crs_obj.revaluation_application.exam_registration.exam
                    moderation_definition_obj=ModerationDefinition.objects.filter(exam=exam_obj).first()
                    moderation_definition_id=moderation_definition_obj.id
                    moderation_status_id=ModerationStatus.objects.filter(moderation_definition=moderation_definition_obj).first().id
                    user_id = request.user.id


                    moderation_id_array=[]
                    moderation_id_array.append(moderation_definition_id)
                    mod_status_id_list=[]
                    mod_status_id_list.append(moderation_status_id)
                    programme_type_list =[]
                    programme_type_list.append(programme_type_id)
                    programme_group_list = []
                    programme_group_list.append(programme_group_id)
                    programme_class_list = []
                    programme_class_list.append(programme_class_id)
                    programme_id_list = []
                    programme_id_list.append(programme_id)
                    student_semester_id_list = []
                    student_semester_id_list.append(student_semester_id)
                    effected_by_list = []
                    effected_by_list.append(user_id)
                


                    input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"moderation_definition":moderation_id_array,"moderation_status":mod_status_id_list,"student_semester":student_semester_id_list,"effected_by":effected_by_list}
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("call uok.moderation_effect_proc(%s,%s)",(Json(input_data),'res'))
                    conn.commit()
                    result = cur.fetchone()
                    conn.close()

                    print("AFTER MODERATION : ",result[0])

                    #-------------To call procedure for apply moderation - end-------------------#

                    #-------------To call procedure for generate result - start-------------------#
                    result_generation_status_id=ResultGenerationStatus.objects.filter(exam=exam_obj).first().id
                    eval_type=1
                    result_generation_status_id_list = []
                    result_generation_status_id_list.append(result_generation_status_id)
                    eval_type_id_list = []
                    eval_type_id_list.append(eval_type)

                    print("result_generation_status_id_list : ",result_generation_status_id_list)
                    
                    input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"res_gen_status":result_generation_status_id_list,"student_semester":student_semester_id_list,"eval_type":eval_type_id_list}

                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur=conn.cursor()
                    cur.execute("call uok.result_generate_proc(%s,%s)",(Json(input_data),'res'))
                    conn.commit()
                    result = cur.fetchone()
                    conn.close()

                    print("AFTER RESULT GENERATION : ",result[0])

                    #-------------To call procedure for generate result - end-------------------#


                    #------------------------------To Generate Result - End ----------------------------------------------------#

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')



class ApproveMultipleScrutiny(ListAPIView):
    def post(self,request):
        try:
            approved_by = request.user
            scrutinies = request.data.get('scrutinies')
            prog_id = request.data.get("programme_id")
            
            scrarr = scrutinies.split(',')

            for scrid in scrarr:
                
                scr = ScrutinyMark.objects.get(pk = scrid)

                ### Check User authentication For Mark Entry ###
                programme_id = scr.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                user_auth = authenticate_user(programme_id,request.user)
                ### Check if scanned programme is assigned to staff ###
                if not user_auth:
                    return format_response(False,UNAUTHORIZED_USER,{},status_code=status.HTTP_200_OK)

                if scr.status.label == PENDING:
                    try:
                        scr.river.status.approve(as_user = approved_by, next_state = State.objects.get(id= VERIFIED_STATE ))
                        scr.updated_by = approved_by
                    except Exception as e:
                        logger.error(e,exc_info=True)
                        return format_response(False,NO_APPROVAL_AVAILABLE_FOR_USER,{},status_code=status.HTTP_200_OK)

                elif scr.status.label == VERIFIED:
                    try:
                        # TEST
                        scr.river.status.approve(as_user = approved_by, next_state = State.objects.get(id = ACTIVE_STATE))
                        scr.updated_by = approved_by
  
                    except Exception as e:

                        logger.error(e,exc_info=True)
                        return format_response(False,NO_APPROVAL_AVAILABLE_FOR_USER,{},status_code=status.HTTP_200_OK)
                
                scr.save()
                
                ### On scrutiny mark status is ACTIVE ###
                if scr.status.label == ACTIVE:
                # if scr.status.label == VERIFIED:
                    scrmark = float(mark_decrypt(scr.mark))

                    falsenumbermark = FalseNumberMark.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number).last()

                    actmark = mark_decrypt(falsenumbermark.mark),
                    # pass_min_diff =   passmark_encrpt(str(float(pass_min_diff)))
                
                    ### Only change actual mark if scrutiny mark is greater than actual mark ###
                    rev_crs = RevaluationCourse.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY ).first()

                    if scrmark > float(actmark[0]):
                        mark_change = True
                        # TEST
                        rev_crs.new_mark = mark_encrpt(str(scrmark))
                        rev_crs.status = State.objects.filter(id = REVALUATION_MARK_CHANGE).first()

                    else:
                        rev_crs.status = State.objects.filter(id = REVALUATION_MARK_NO_CHANGE).first()
                        mark_change = False
                    ### Update mark in RevaluationCourse ###

                    ### Send MEMEO ###
                    scr_mark_memo_send(rev_crs,prog_id,approved_by,mark_change)
                    if not scr_mark_memo_send:
                        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')
                    rev_crs.save()
                
                

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')

class RejectScrutiny(ListAPIView):
    def post(self,request):
        try:
            approved_by = request.user
            scrid = request.data.get('scrutinyid')

            scr = ScrutinyMark.objects.get(pk = scrid)

            ### Check User authentication For Mark Entry ###
            programme_id = scr.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            user_auth = authenticate_user(programme_id,request.user)
            if not user_auth:
                return format_response(False,UNAUTHORIZED_USER,{},status_code=status.HTTP_200_OK)
            
            # scr.river.status.approve(as_user = approved_by, next_state = State.objects.get(id = DELETE_STATE))
            scr.status = State.objects.filter(id = DELETE_STATE).first()
            scr.updated_by = approved_by
            scr.updated_on = timezone.now()
            scr.save()

            rev_crs = RevaluationCourse.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY ).first()
            rev_crs.status = State.objects.filter(id = REJECTED).first()
            rev_crs.updated_by = approved_by
            rev_crs.updated_on = timezone.now()
            rev_crs.save()

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')

class RejectMultipleScrutiny(ListAPIView):
    def post(self,request):
        try:
            approved_by = request.user
            scrutinies = request.data.get('scrutinies')

            scrarr = scrutinies.split(',')

            for scrid in scrarr:
                scr = ScrutinyMark.objects.get(pk = scrid)

                ### Check User authentication For Mark Entry ###
                programme_id = scr.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                user_auth = authenticate_user(programme_id,request.user)
                if not user_auth:
                    return format_response(False,UNAUTHORIZED_USER,{},status_code=status.HTTP_200_OK)
                

                scr.river.status.approve(as_user = approved_by, next_state = State.objects.get(id = DELETE_STATE))
                scr.updated_by = approved_by
                scr.updated_on = timezone.now()
                scr.save()

                rev_crs = RevaluationCourse.objects.filter(digital_false_no__false_number = scr.digital_false_no.false_number,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY ).first()
                rev_crs.status = State.objects.filter(id = REJECTED).first()
                rev_crs.updated_by = approved_by
                rev_crs.updated_on = timezone.now()
                rev_crs.save()
                
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_mark_approval.html'
                        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_mark_approval.html')

class CampWiseScrutinyApplication(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data

            data={
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class CollegeWiseScrutinyApplicationProgrammes(ListAPIView):
    def post(self,request):
        try:

            pgm_grp_id=request.data.get('programme_group_id')
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_class_id=request.data.get('programme_class_id')
            programme_obj=Programme.objects.filter(programme_class_id=pgm_class_id,programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).all()
            programmes=ProgrammeSerializers(programme_obj,many=True).data

            data={
                "programmes":programmes
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_college_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class CampWiseScrutinyApplicationSchemes(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data
            programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
            semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data
            data={
                "schemes":schemes,
                "semesters":semesters
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class CampWiseScrutinyApplicationExaminations(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')


            scheme_id=request.data.get('scheme_id')
            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).all()
            exams=CampExmPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data
            data={
                "exams":exams
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class CollegeWiseScrutinyApplication(ListAPIView):
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True).data
            data={
                "pgm_types":programmetypes,
            }

        except:
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,)


class CampwiseScrutinyprogrammestypes(ListAPIView):
     def post(self, request):
         try:

             jsondata=request.data

             prgtype=jsondata['programme_type_id']

             #prg_type=jsondata['prg_typ_id']

             staffbase=StaffBase.objects.filter(user=request.user).first()
             staffsection=StaffSection.objects.filter(staff=staffbase)
             subsection=[subsect.sub_section for  subsect in staffsection]
             subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prgtype)

             prgm_group=[]
             for subsectprg in subsectionprg:
                 if subsectprg.programme.programme_group not in prgm_group:
                     prgm_group.append(subsectprg.programme.programme_group)
             programme_grp_serializer=ProgrammeGroupMasterSerializers(prgm_group,many=True)

             return format_response(True,"success",{"prggrp":programme_grp_serializer.data},status_code=status.HTTP_200_OK,template_name="Fee_details_university_view_college_wise.html")
         except Exception as e:
             logger.error(e,exc_info=True)
             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')

class CampwiseScrutinyprogrammesclasses(ListAPIView):
     def post(self, request):
         try:

             jsondata=request.data

             prggrp=jsondata['programme_group_id']
             prgtype=jsondata['programme_type_id']
             #prg_type=jsondata['prg_typ_id']

             staffbase=StaffBase.objects.filter(user=request.user).first()
             staffsection=StaffSection.objects.filter(staff=staffbase)
             subsection=[subsect.sub_section for  subsect in staffsection]
             subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prgtype)

             prgm_class=[]
             for subsectprg in subsectionprg:
                 if subsectprg.programme.programme_class not in prgm_class:
                     prgm_class.append(subsectprg.programme.programme_class)
             programme_class_serializer=ProgrammeClassMasterSerializers(prgm_class,many=True)

             return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="Fee_details_university_view_college_wise.html")
         except Exception as e:
             logger.error(e,exc_info=True)
             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')


class CampWiseScrutinyApplicationProgrammes(ListAPIView):
    def post(self,request):
        try:
            pgm_grp_id=request.data.get('programme_group_id')
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_class_id=request.data.get('programme_class_id')
            programme_obj=Programme.objects.filter(programme_class_id=pgm_class_id,programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).all() #
            programmes=ProgrammeSerializers(programme_obj,many=True).data

            data={
                "programmes":programmes
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class CampWiseScrutinyApplicationSchemes(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data
            programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
            semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data
            data={
                "schemes":schemes,
                "semesters":semesters
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')



class CampWiseScrutinyApplicationCourses(ListAPIView):
    def post(self,request):
        try:
            exam_id=request.data.get('exam_id')
            programme_id=request.data.get('programme_id')
            semester_id=request.data.get('semester_id')

            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")

            courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data

            progrm_sem_crs = ProgrammeCourseSemester.objects.filter(programme_semester__programme_id = programme_id,programme_semester__semester_id=semester_id)
            # course_id=serializers.CharField(source='programme_semester_course.id',default='NA')
            # course_new_id=serializers.CharField(source='programme_semester_course.course.id',default='NA')
            # course_name=serializers.SerializerMethodField()
            # course_code=serializers.CharField(source='programme_semester_course.course.code',default='NA')
            # course_num = serializers.CharField(source='programme_semester_course.course_num')
            # coursecodelist = []
            # if course == 'All':
            #     for i in progrm_sem_crs:
            #         coursecodelist.append(str(i.course.id))
            # else:
            #     coursecodelist.append(course)
            courses=[]
            for item in progrm_sem_crs:
                if item.sub_course:
                    course_name =  item.course.name +" ("+ item.sub_course.name +")"
                else:
                    course_name =  item.course.name
                courses.append({
                        "course_id":item.id,
                        "course_new_id":item.course.id,
                        "course_name":course_name,
                        "course_code":item.course.code,
                        "course_num":item.course_num,

                })
            # print(f"\nFilterCode: {courses=}")
            data={
                "courses":courses
            }

            
                
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class CampWiseScrutinyApplicationCamps(ListAPIView):
    def post(self,request):
        try:
            examid=request.data.get('examid')
            coursesid=request.data.get('courses')
            programme_id=request.data.get('programme_id')
            semester_id=request.data.get('semester_id')

            coursecodelist = []
            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=examid,programme_semester_course__programme_semester__programme__id=programme_id,programme_semester_course__programme_semester__semester__id=semester_id).all()
            
            ### Fetch all course codes if 'All' is selected in course ###
            if coursesid == 'All':
                for i in examination_schedule_obj:
                    coursecodelist.append(i.programme_semester_course.course.id)
            else:
                coursecodelist.append(coursesid)
            

            camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            ).distinct('camp_schedule__sub_camp__id')


            camps=ExaminationScheduleCampSerializer(camp_schedule_obj,many=True).data
            
            data={
                "camps":camps
            }


            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)  
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')





# onsubmit
class CampWiseScrutinyApplicationBundles(ListAPIView):
    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            course=request.data.get('course')
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semeseter_id')

            exam=Examination.objects.filter(id=exam_id).first()

            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")
            ### Get all courses of program for displaying in the COURSE INDEX ###
            courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data
            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)

            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)
            # # print(f"\n{camplist=} \n{coursecodelist=}")

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)

            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            rev_application = scrutiny_application_filter(data_set)
            scrutiny_applications=ScrutinyApplicationSerializer(rev_application,many=True).data
            scrutiny_data = []
            for scrt in scrutiny_applications:
                    for crs_data in scrt["course_data"]:
                        # if crs_data["course_id"] in coursecodelist and crs_data["camp_id"] in camplist: 
                        scrutiny_data.append({
                                            "examination":exam.title,
                                            "rev_cors_id":crs_data["rev_course_id"],
                                            "candidate_code":scrt["candidate_code"],
                                            "candidate_name":scrt["candidate_name"],
                                            "course_num":crs_data["course_num"],
                                            "course_cde":crs_data["course_code"],
                                            "rev_appln_status":crs_data["rev_status"]
                                        })

            scrutiny_data.sort(key=lambda x:str(x.get("candidate_code")))
            data={
                "scrutiny_applications":scrutiny_data,
                "courses":courses
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class ScrutinyMemoDetails(ListAPIView):
    def post(self,request):
        try:

            rev_crs_id = request.data.get("rev_crs_id")
            prog_id = request.data.get("programme_id")

            rev_crs_obj = RevaluationCourse.objects.filter(id=rev_crs_id).first()

            stud_details = ScruitinyMemoDetailsSerializer(rev_crs_obj).data

            user = request.user
            staff_base = StaffBase.objects.filter(user=user).first()
            staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data

            sub_sect_list = [x.sub_section for x in staff_section]
   
            sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
            sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()


            current_date = datetime.date.today().strftime("%d-%m-%Y")
            year = datetime.date.today().strftime("%Y")


            data={
                "stud_details":stud_details,
                "staff_section":f"{sub_sect.name}/ {year}",
                "curnt_date":current_date,
                "qr":"Student Memo ID Here.",
                }
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

            


class ScrutinySendMemo(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_course_id")
            start_date = request.data.get("memo_date")
            end_date = request.data.get("end_date")
            exam = request.data.get("exam")
            c_code = request.data.get("c_code")
            c_name = request.data.get("c_name")
            section_id = request.data.get("section_id")

            ### Create a datetime obj with given string date ###
            str_to_date1 = datetime.datetime.strptime(start_date,'%Y-%m-%d')
            str_to_date2 = datetime.datetime.strptime(end_date,'%Y-%m-%d')


            ### Converts datetime obj to formatted string date ###
            # formatted_startdate = datetime.datetime.strftime(str_to_date1,'%d-%m-%Y')
            formatted_enddate = datetime.datetime.strftime(str_to_date2,'%d-%m-%Y')

            rev_crs = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
            course_name = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
            course_code = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
   
            # std_det_obj = StudentDetail.objects.filter(candidate_code = rev_crs.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()
            stud_user_obj = User.objects.filter(pk = rev_crs.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()

            emailid = stud_user_obj.email
            email_subject = f"{exam}-Scrutiny of Answer Books."
            email_content = f"Shri./Smt,\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that if he/she desires to identify his/her answer papers for {course_code}({course_name}), he/she is directed to report to the University during Office hours on any working day before {formatted_enddate}.\n\nRegards,\nTeam SLCM."

            # print(f"{emailid=}")
            data = {'to_email':emailid,
                    'email_body': email_content, 
                    'email_subject': f'{email_subject}'}
            
            memo_type_obj = MemoTypeMaster.objects.filter(code=SCRUTINY_INITIAL_MEMO).first() #Scrutiny

            start_date_db = datetime.datetime.strftime(str_to_date1,'%Y-%m-%d')
            end_date_db = datetime.datetime.strftime(str_to_date2,'%Y-%m-%d')

            memo_template = MemoTemplateMaster.objects.create(
                memo_type=memo_type_obj,
                start_date=start_date_db, # OldDB does not have this field
                end_date=end_date_db,
                subject=email_subject,
                content=email_content,
                created_by = request.user,
                comments = section_id
            )

            stud_id = User.objects.filter(username=c_code).first()
            mem_gen_sts = MemoGenerationStatus.objects.create(
                memo_template = memo_template,
                user = stud_id,
                revaluation_course=rev_crs,
                created_by = request.user
            )

            ### Change RevaluationCourse Status ###
            rev_crs.status = State.objects.get(id=MEMO_GENERATED_STATE)
            rev_crs.save()
            
            ### Send Mail ###
            Util.send_email(data)
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            # data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class ScrutinyMemoView(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_crs_id")
            prog_id = request.data.get("programme_id")
            
            rev_crs_obj = RevaluationCourse.objects.filter(id=rev_crs_id).first()

            stud_details = ScruitinyMemoDetailsSerializer(rev_crs_obj).data
            
            user = request.user
            staff_base = StaffBase.objects.filter(user=user).first()
            staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data
            
            sub_sect_list = [x.sub_section for x in staff_section]
   
            sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
            sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()
            
            # get date form memogenstatus

            # Get data from memogenstatus require a ref to a common data
                    #UserId
            # mem_sts_obj = stud_details["memo_gen_sts"] #Encrypt this and use as qr code.

            std_cc = StudentDetail.objects.values_list("candidate_code").filter(candidate_code = rev_crs_obj.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()[0]
            mem_sts_obj = MemoGenerationStatus.objects.filter(revaluation_course = rev_crs_obj, user__username=std_cc,memo_template__memo_type__code = SCRUTINY_INITIAL_MEMO)
            mem_sts_obj = mem_sts_obj.first()

            with open("memo_gen.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            memo_std_id = str(mem_sts_obj.id)

            encrypted_id = f.encrypt(bytes(memo_std_id, 'utf-8'))

            # decrypt = f.decrypt(encrypted_id)
            # print("Ecrypted_id: ",str(encrypted_id))
            # print("Decrypted_id:",decrypt.decode('ascii'))

            # print("Mem_Temp: ",mem_sts_obj)
            # memo_gen = MemoGenerationStatus.objects.filter(revaluation_course= rev_crs_obj,user= )
            mem_temp_obj = MemoTemplateMaster.objects.filter(pk=mem_sts_obj.memo_template.id).first()

            # print("\nTemplate OBJ")
            # print(type(mem_temp_obj.start_date))
            # print(type(mem_temp_obj.end_date))

            # str_to_date1 = datetime.datetime.strptime(mem_temp_obj.start_date,'%Y-%m-%d')
            # str_to_date2 = datetime.datetime.strptime(mem_temp_obj.end_date,'%Y-%m-%d')

            start_date = datetime.datetime.strftime(mem_temp_obj.start_date,'%d-%m-%Y')
            end_date = datetime.datetime.strftime(mem_temp_obj.end_date,'%d-%m-%Y')



            # year = datetime.date.today().strftime("%Y")
            staff_sect = mem_temp_obj.comments 

            data={
                "stud_details":stud_details,
                "staff_section":staff_sect,
                "start_date":start_date,
                "end_date":end_date,
                "qr":str(encrypted_id),
                }
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')

class ScrutinyNoChangeMemoSend(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_course_id")
            start_date = request.data.get("memo_date")
            exam = request.data.get("exam")
            c_code = request.data.get("c_code")
            c_name = request.data.get("c_name")
            section_id = request.data.get("section_id")
            
            ### Create a datetime obj with given string date ###
            str_to_date1 = datetime.datetime.strptime(start_date,'%Y-%m-%d')



            rev_crs = RevaluationCourse.objects.filter(pk = rev_crs_id).first()

            crs_name = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
            crs_code = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            course = f"{crs_name}({crs_code})"


            stud_user_obj = User.objects.filter(pk = rev_crs.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()

            emailid = stud_user_obj.email
            # print("\nemail: ",emailid)
            email_subject = f"{exam}-Scrutiny Mark Status."
            email_content = f"Shri./Smt,\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that his/her ESA mark of {course} has NOT CHANGED.\n\nRegards,\nTeam SLCM."

            data = {'to_email':emailid,
                    'email_body': email_content, 
                    'email_subject': f'{email_subject}'}
            
        
            memo_type_obj = MemoTypeMaster.objects.filter(code=SCRUTINY_STATUS_MEMO).first()

            start_date_db = datetime.datetime.strftime(str_to_date1,'%Y-%m-%d')


            memo_template = MemoTemplateMaster.objects.create(
                memo_type=memo_type_obj,
                start_date=start_date_db, # OldDB does not have this field
                subject=email_subject,
                content=email_content,
                created_by = request.user,
                comments = section_id
            )

            stud_id = User.objects.filter(username=c_code).first()
            mem_gen_sts = MemoGenerationStatus.objects.create(
                memo_template = memo_template,
                user = stud_id,
                revaluation_course=rev_crs,
                created_by = request.user
            )

            ### Change RevaluationCourse Status ###
            rev_crs.status = State.objects.get(id = REVALUATION_MARK_NO_CHANGE)
            rev_crs.save()
            
            ### Send Mail ###
            Util.send_email(data)
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            # data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')


# here
class ScrutinyResultMemoView(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_crs_id")
            prog_id = request.data.get("programme_id")

            rev_crs_obj = RevaluationCourse.objects.filter(id=rev_crs_id).first()
            stud_details = ScruitinyMemoDetailsSerializer(rev_crs_obj).data

            if rev_crs_obj.new_mark == "NA":
                mark_status = "NOT CHANGED"
            else:
                mark_status = "CHANGED"

            user = request.user
            staff_base = StaffBase.objects.filter(user=user).first()
            staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data
            sub_sect_list = [x.sub_section for x in staff_section]
            sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
            sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()
            

            std_cc = StudentDetail.objects.values_list("candidate_code").filter(candidate_code = rev_crs_obj.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()[0]
            mem_sts_obj = MemoGenerationStatus.objects.filter(revaluation_course = rev_crs_obj, user__username=std_cc,memo_template__memo_type__code = SCRUTINY_STATUS_MEMO).first()

            with open("memo_gen.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            
            memo_std_id = str(mem_sts_obj.id)

            encrypted_id = f.encrypt(bytes(memo_std_id, 'utf-8'))

            # decrypt = f.decrypt(encrypted_id)
            # print("Ecrypted_id: ",str(encrypted_id))
            # print("Decrypted_id:",decrypt.decode('ascii'))

            # print("Mem_Temp: ",mem_sts_obj)
            # memo_gen = MemoGenerationStatus.objects.filter(revaluation_course= rev_crs_obj,user= )
            mem_temp_obj = MemoTemplateMaster.objects.filter(pk=mem_sts_obj.memo_template.id).first()

            # print("\nTemplate OBJ")
            # print(type(mem_temp_obj.start_date))
            # print(type(mem_temp_obj.end_date))

            # str_to_date1 = datetime.datetime.strptime(mem_temp_obj.start_date,'%Y-%m-%d')
            # str_to_date2 = datetime.datetime.strptime(mem_temp_obj.end_date,'%Y-%m-%d')

            start_date = datetime.datetime.strftime(mem_temp_obj.start_date,'%d-%m-%Y')

            year = datetime.date.today().strftime("%Y")


            # get applicationcourse id encrypt it with memo_gen.pem pass encrypted id to html

            crs_name = rev_crs_obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
            crs_code = rev_crs_obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            course = f"{crs_name}({crs_code})"

            data={
                "stud_details":stud_details,
                "staff_section":f"{sub_sect.name}/ {year}",
                "start_date":start_date,
                "mark_status":mark_status,
                "qr":str(encrypted_id),
                "course":course
                }
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')





class CampWiseScrutinyApplicationBundlesPrint(ListAPIView):
    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            # semester=request.data.get('semester')
            # course=request.data.get('course') #Course name
            camp_name=request.data.get('camp')
            # scheme=request.data.get('scheme')
            sem_id=request.data.get('sem_id')
            cou_id=request.data.get('cou_id')
            # cls=request.data.get('cls')
            # group_id=request.data.get('group_id')
            # type_id=request.data.get('type_id')
            # class_id=request.data.get('class_id')
            order_bundle = request.data.get('order_bundle')

            exam=Examination.objects.filter(id=exam_id).first()
            
            
            ### Get all courses of program for displaying in the COURSE INDEX ###
            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=sem_id).distinct("programme_semester_course__course__id")
            course_index=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data
    
            
            # Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if cou_id == 'All':
            #     examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=sem_id).distinct("programme_semester_course__course__id")
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(cou_id)
            

            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=sem_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)


            # qpdet=QuestionPaperExamMapper.objects.filter(exam=exam_id,exam__programme_semester_course__course__in=coursecodelist,exam__programme_semester_course__programme_semester__programme=programme_id,exam__programme_semester_course__programme_semester__semester=sem_id)
            # qpcode=QpCodeSerializer(qpdet,many=True).data
            coursecodelist,camplist = course_camp_list_gen(cou_id,camp_id,programme_id,sem_id)

            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data
            print("LOLOLOLOLOLOLOOLOL9090909090909090")

            data_set={
                    "programme_id": programme_id,
                    "semester_id": sem_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = scrutiny_application_filter(data_set)

            scrutiny_applications=ScrutinyApplicationPrintSerializer(rev_application,many=True).data

            final_dataset = []
            for scrt in scrutiny_applications:
                for crs_det in scrt['course_data']:
                    data_subset = {}
                    data_subset["candidate_code"] = scrt["candidate_code"]
                    data_subset["candidate_name"] = scrt["candidate_name"]
                    data_subset["course_code"] = crs_det["course_code"]

                    data_subset["bundle_code1"] = crs_det["bundle_code_list"]["eval1"]
                    data_subset["sequence_number1"] = crs_det["sequece_number_list"]["eval1"]
                    data_subset["mark1"] = crs_det["marks_list"]["eval1"]
                    data_subset["examiner_det1"] = crs_det["examiner_details_list"]["eval1"]

                    data_subset["bundle_code2"] = crs_det["bundle_code_list"]["eval2"]
                    data_subset["sequence_number2"] = crs_det["sequece_number_list"]["eval2"]
                    data_subset["examiner_det2"] = crs_det["examiner_details_list"]["eval2"]
                    data_subset["mark2"] = crs_det["marks_list"]["eval2"]
                    

                    data_subset["bundle_code3"] = crs_det["bundle_code_list"]["eval3"]
                    data_subset["sequence_number3"] = crs_det["sequece_number_list"]["eval3"]
                    data_subset["examiner_det3"] = crs_det["examiner_details_list"]["eval3"]
                    data_subset["mark3"] = crs_det["marks_list"]["eval3"]

                    data_subset["final_mark"] = crs_det["final_mark"]
                    ### Course and Camp Filter ###
                    if crs_det['course_id'] in coursecodelist and crs_det['camp_id']  in camplist:
                        final_dataset.append(data_subset)


            sorted_data = sort_final_data(final_dataset,order_bundle)

            data={
                "scrutiny_applications":sorted_data,
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                # "programme":f"{programme.title} ({programme.code})" if programme else "",
                # "semester": semester,
                # "course": f"{course}" if course != 'All' else "--" ,
                "course_index":course_index,
                "camp":camp_name,
                # "qpcode":qpcode[0],
                "ao":ao,
                # "cls":cls,
                # "scheme":scheme,
                # "group_id":group_id,
                # "type_id":type_id,
                # "class_id":class_id
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_revaluation_application_report_print.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')


class CampWiseScrutinyApplicationBundlesPrintMin(ListAPIView):
    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            semester=request.data.get('semester')
            course=request.data.get('course') #Course name
            camp_name=request.data.get('camp')
            scheme=request.data.get('scheme')
            sem_id=request.data.get('sem_id')
            cou_id=request.data.get('cou_id')
            cls=request.data.get('cls')
            group_id=request.data.get('group_id')
            type_id=request.data.get('type_id')
            class_id=request.data.get('class_id')
            order_bundle = request.data.get('order_bundle')
            print("order_bundleorder_bundle/////",order_bundle)

            exam=Examination.objects.filter(id=exam_id).first()
            programme=Programme.objects.filter(id=programme_id).first()
            print("KKkkkkkkkkkkkkkkkkkkkkk")

            ### Get all courses of program for displaying in the COURSE INDEX ###
            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=sem_id).distinct("programme_semester_course__course__id")

            # ## Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if cou_id == 'All':
            #     examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=sem_id).distinct("programme_semester_course__course__id")
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(cou_id)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=sem_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)
                
            coursecodelist,camplist = course_camp_list_gen(cou_id,camp_id,programme_id,sem_id)

            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data

            qpdet=QuestionPaperExamMapper.objects.filter(exam=exam_id,exam__programme_semester_course__course__in=coursecodelist,exam__programme_semester_course__programme_semester__programme=programme_id,exam__programme_semester_course__programme_semester__semester=sem_id)
            qpcode=QpCodeSerializer(qpdet,many=True).data

            data_set={
                    "programme_id": programme_id,
                    "semester_id": sem_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = scrutiny_application_filter(data_set)

            scrutiny_applications=ScrutinyApplicationPrintMinSerializer(rev_application,many=True).data

            final_dataset = []
            for scrt in scrutiny_applications:
                for crs_det in scrt["course_data"]:
                    data_subset = {}
                    data_subset["candidate_code"] = scrt["candidate_code"]
                    data_subset["candidate_name"] = scrt["candidate_name"]
                    data_subset["bundle_code"] = crs_det["bundle_code_list"]
                    data_subset["sequence_number"] = crs_det["sequece_number_list"]
                    data_subset["marks_list"] = crs_det["marks_list"]
                    data_subset["dfm"] = crs_det["digitalfalseno"]
                    data_subset["camp_name"] = crs_det["camp_name"]


                    ### Course and Camp Filter ###
                    # if crs_det["course_id"] in coursecodelist and crs_det["camp_id"] in camplist:
                    final_dataset.append(data_subset)
                    
            sorted_data = sort_final_data(final_dataset,order_bundle)

            data={
                "scrutiny_applications":sorted_data,
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.title} ({programme.code})" if programme else "",
                "semester": semester,
                "course": course,
                "camp":camp_name,
                "qpcode":qpcode[0],
                "ao":ao,
                "cls":cls,
                "scheme":scheme,
                "group_id":group_id,
                "type_id":type_id,
                "class_id":class_id
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise_print.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')



class CollegeWiseScrutinyApplication(ListAPIView):
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True).data
            data={

                "pgm_types":programmetypes,

            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_college_wise.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_college_wise.html')

class CollegeWiseScrutinyApplicationList(ListAPIView):
    def post(self,request):
        try:
            exam_id=request.data.get('exam_id')
            prg=request.data.get('prg')
            sem=request.data.get('sem')

            scrobj=RevaluationCourse.objects.select_related('revaluation_application','digital_false_no').filter    (digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__programme_semester__programme=prg,digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__programme_semester__semester=sem,revaluation_application__revaluation_application_type__code='03',digital_false_no__exam_registration_course__exam_registration__exam=exam_id,revaluation_application__status_id=1).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
            #.values('revaluation_application.exam_registration.student_semester.student_details.candidate_code')
            scrutiny_applications=CollegewiseScrutinyCourseSerializer(scrobj,many=True).data


            for scr in scrutiny_applications:
                coursenn=RevaluationCourse.objects.filter(revaluation_application=scr['revid'])
                courrr=CourseNumberSerializer(coursenn,many=True).data
                tem=""
                for co in courrr:
                    tem+=co["course_num"]+","

                scr['cou']=tem
            lab=State.objects.get(id=1)
            cou=ProgrammeCourseSemester.objects.filter(programme_semester__programme=prg,programme_semester__semester=sem)
            coudata=ProgramCourseListSerializersNew(cou,many=True).data

            data={
                "scrutiny_applications":scrutiny_applications,
                "status":str(lab),
                "coudata":coudata
                 }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_college_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_college_wise.html')

class CollegeWiseScrutinyApplicationListView(ListAPIView):
    def post(self,request):
        cadidatecode=request.data['modeid']
        prg=request.data.get('prg')
        sem=request.data.get('sem')
        exam=request.data.get('exam')

        ################### Student Details ###################
        studentdet=StudentDetail.objects.get(candidate_code=cadidatecode)
        user=studentdet.student.user

        studdetails=StudentSemester.objects.filter(student_details=studentdet.id,colg_batch_prgm_sem__prgm_semester__semester=sem,colg_batch_prgm_sem__prgm_semester__programme=prg).last()

        examrege=ExamRegistration.objects.filter(student_semester=studdetails.id).last()
        examreg = ExamRegistration.objects.filter(student_semester__student_details__student__user=user,exam=exam)
        candidate_details=[]
        qusdata=[]
        data=StuedSectionSerializer(studdetails)
        qusdata.append(data.data)
        for qus in qusdata:
            candidate_details.append({"student_id":qus["student_id"],"candidate_code":qus["candidate_code"],"stud_sem_id":qus["id"],"programme":qus["programme"],"gender":qus["gender"],"caste":qus["caste"],"dateofbirth":qus["dateofbirth"],"photo_url":qus["photo_url"],"address":qus["address"],"subcaste":qus["subcaste"],"community":qus["community"],"college":qus["college"],"fee":qus["fee"],"studetname":qus["student_full_name"],"phone":qus["phone"],"semester":qus["semester"],"programme_code":qus["programme_code"],"religion":qus["religion"],"email":qus["email"],"collegecode":qus["collegecode"]})
        
        ################### Exam course and payment details ###################
        examregcousr= ExamRegistrationCourseMapper.objects.filter(exam_registration__in = examreg,student_semester_course__student_semester__student_details__student__user=user,exam_registration__exam=exam).order_by('student_semester_course__prgm_sem_course__course_order')
        digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr).values_list('id',flat=True)
        digilist=list(digitfalsenum)
        
        scrutinycourse=RevaluationCourse.objects.select_related('digital_false_no','digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course').filter(digital_false_no_id__in=digilist,revaluation_application__revaluation_application_type__code='03')

        py=RevaluationPaymentStatus.objects.select_related('revaluation_application').filter(revaluation_application__revaluation_application_type__code='03',revaluation_application__exam_registration__in = examreg,status_id='22').first()
        sys= str(py.system_unique_id)

        paymentdetail=tbl_payment_details.objects.filter(system_unique_id=sys).last()

        paymentserializer= PaymentStatusSerializerNew(paymentdetail).data
        revcourse=[]
        revapplid = []
        revcorsid = []
        paymentgateway=[]

        for i in scrutinycourse:
            cour=i.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
            revcourse.append(cour)
            revapplid.append(i.revaluation_application.id)
            revcorsid.append(i.id)
            
            paymentype=RevaluationPaymentStatus.objects.filter(revaluation_application=i.revaluation_application).last()
            paymentgateway.append(paymentype.payment_type.name)

        revapplidval=list(unique_everseen(revapplid))
        revcorsval=list(unique_everseen(revcorsid))
        
        ################### Marks fetch and decrypt ###################
        internalmark_list=[]
        internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course__student_semester__student_details__student__user=user).all().order_by('student_semester_course__prgm_sem_course__course_order')

        for intern in internalmark:
                course_type_id = [13,8]
                if intern.student_semester_course.prgm_sem_course.sub_course:
                    cours_name= intern.student_semester_course.prgm_sem_course.course.name + '(' + intern.student_semester_course.prgm_sem_course.sub_course.name +')'
                    # cours_name = intern.student_semester_course.prgm_sem_course.sub_course.title
                    cours_code = intern.student_semester_course.prgm_sem_course.sub_course.code
                else:
                    cours_name = intern.student_semester_course.prgm_sem_course.course.title
                    cours_code = intern.student_semester_course.prgm_sem_course.course.code

                cours_namee = CourseMaster.objects.filter(code=cours_code).filter(~Q(course_type__in=course_type_id)).values_list('title',flat=True)

                if cours_namee:
                    if intern:

                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        f = Fernet(private_key.encode())
                        lenth=len(intern.internal_mark) - 1
                        myStr=intern.internal_mark[2:lenth]
                        decrypted_message = f.decrypt((str(myStr).encode()))
                        internal_mark_dict= {'internal_mark': decrypted_message.decode()}
                        intrr_value =internal_mark_dict['internal_mark']
                        inter = float(intrr_value)
                        internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                    else:
                        intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                        internalmark_list.append(internal_mark_dict)

        externalmark_list=[]

        falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)

        newdata=[]
        for mark in falsenumark:
            finalmark_list = 0
            digi_mark = mark.digital_false_no

            if intern.student_semester_course.prgm_sem_course.sub_course:
                cours_name= mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name + '(' + mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.name +')'
                # cours_name = intern.student_semester_course.prgm_sem_course.sub_course.title
                cours_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.code
            else:
                cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                cors_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            if mark:
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                f = Fernet(private_key.encode())
                lenth=len(mark.mark) - 1
                mymark=mark.mark[2:lenth]
                decrypted_message = f.decrypt((str(mymark).encode()))
                external_mark_dict= {'external_mark': decrypted_message.decode()}
                exnl_value = external_mark_dict['external_mark']
                finalmark_list=float(exnl_value)
            else:
                external_mark_dict= {'external_mark': 'NA'}

            studmodemark = StudentModerationMark.objects.filter(digital_false_no=digi_mark).first()
            if not studmodemark:
                    studmodemark="NA"
            else:
                stud_value=0
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                f = Fernet(private_key.encode())
                lenth=len(studmodemark.mark) - 1
                mystudmark=studmodemark.mark[2:lenth]
                decrypted_message = f.decrypt((str(mystudmark).encode()))
                studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}
                stud_value =studmoder_mark_dict['studexternal_mark']
                finalmark_list = float(finalmark_list) + float(stud_value)
            studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_mark).first()

            if not studgracemark:
                    studgracemark = 'NA'
            else:
                stud_grc_value=0
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                f = Fernet(private_key.encode())
                lenth=len(studgracemark.mark) - 1
                mystudgrace=studgracemark.mark[2:lenth]
                decrypted_message = f.decrypt((str(mystudgrace).encode()))
                studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                stud_grc_value =studgrace_mark_dict['studgrace_mark']
                finalmark_list = float(finalmark_list) + float(stud_grc_value)
            plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no=digi_mark,student_semester_course__student_semester__student_details__student__user=user)
            
            if not plvfmarkentry:
                    plvfmarkentry = 'NA'
            else:
                plvf_value=0
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                f = Fernet(private_key.encode())
                lenth=len(plvfmarkentry.mark) - 1
                plvfmark=plvfmarkentry.mark[2:lenth]
                decrypted_message = f.decrypt((str(plvfmark).encode()))
                plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                plvf_value =plvf_mark_dict['plvf_mark']
                finalmark_list = float(finalmark_list) + float(plvf_value)
            finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code,'externalstatus':'True'}
            externalmark_list.append(finalmark_dict)
            external_data=[]
            for ext in externalmark_list:
                for inte in internalmark_list:
                    if ext['course_code'] == inte['course_code']:
                        x=int(ext['final'])+int(inte['inern'])
                        external_data.append({"course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":ext['final'],"coure":inte['course_code']})

        revcoursdata=list(unique_everseen(revcourse))

        nd={}
        for ext in external_data:
            for j in revcoursdata:
                if ext['course_name']==j:
                    nd={"course_name":ext['course_name'],"total":ext['total'],"intern":ext['intern'],"final":ext['final'],"coure":ext['coure']}
                    newdata.append(nd)

        seen = set()
        new_l = []
        for d in newdata:
            t = tuple(d.items())
            if t not in seen:
                seen.add(t)
                new_l.append(d)

        
        paymentgateway=list(unique_everseen(paymentgateway))

        return format_response(True,  FETCH_SUCCESS_MSG,
                            data ={
                                "payment_details":paymentserializer, 
                                "candidate_details":candidate_details, 
                                "external_data":new_l,
                                "paymentgateway":paymentgateway,
                                "revapplidval":revapplidval,
                                "revcorsval":revcorsval}, 
                        status_code=status.HTTP_200_OK, template_name='scrutiny_application_list_college_wise.html')
    

class CollegeWiseScrutinyApplicationUpdate(ListAPIView):
    def post(self,request):
        try:
            revaluationid=request.data.get('scrapplicationid')
            revaluationcourseid=request.data.get('scrutinycourseid')
            comment=request.data.get('scrutinycomments')
            revalapplication = RevaluationApplication.objects.get(id = revaluationid)
            revalapplication.comments = comment
            revalapplication.updated_by = request.user
            revalapplication.updated_on = timezone.now() 
            revalapplication.save()
            
            reavalcourse = RevaluationCourse.objects.get(id = revaluationcourseid)
            reavalcourse.comments = comment
            reavalcourse.updated_by = request.user
            reavalcourse.updated_on = timezone.now() 
            reavalcourse.save()
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data ={},
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_college_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_college_wise.html')

class CampwiseProgrammesgrp(ListAPIView):
    def post(self,request):
        try:
            pgm_type=request.data.get('programme_type_id')

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=pgm_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:

                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            program_group_data =  ProgrammeGroupMasterSerializers(prgm_grp,many=True).data

            data={
                "pgm_groups":program_group_data,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_college_wise.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_college_wise.html')

class CollegewisePrgcls(ListAPIView):
    def post(self,request):
        try:
            pgm_grp_id=request.data.get('programme_group_id')
            pgm_typ_id=request.data.get('programme_type_id')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=pgm_typ_id,programme__programme_group_id=pgm_grp_id).order_by('-programme__title')
            prgm_class=[]
            for subsectprg in subsectionprg:
                 if subsectprg.programme.programme_class not in prgm_class:
                     prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassMasterSerializers(prgm_class,many=True).data

            data={
                "pgm_classes":programme_class_serializer,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_college_wise.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_college_wise.html')
