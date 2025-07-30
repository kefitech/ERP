from util.models import *
from util.serializers import *
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from util.constants import *
from util.pagination import *
from .serializers import *
from django.db.models import Subquery
from django.db.models import Sum
from django.core.exceptions import ValidationError
import logging
from django.db import transaction
import psycopg2
from psycopg2.extras import Json
from tabulation.moderation import config_uat2
from datetime import timedelta
from django.utils import timezone
import pytz
from itertools import chain

logger=logging.getLogger(__name__)

def mark_decryption(encryp_mark):
    """
    Returns decrypted mark
    """

    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()

    f = Fernet(private_key.encode())
    lenth=len(encryp_mark) - 1
    mymark=encryp_mark[2:lenth]
    decrypted_message = f.decrypt((str(mymark).encode()))
    decry_mark = decrypted_message.decode()

    return decry_mark


class OfflineRevaluationCandidate(APIView):
    def get(self,request):
        try:
            return format_response(True,"success",{},status_code=status.HTTP_200_OK,template_name='offline_revaluation.html')
        
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
    def post(self,request):
        try:
            cand_code = request.data['c_code']
            sem_id = request.data['sem']
            reval = request.data['val']
            today = timezone.now().date()
            end_limit = today - timedelta(days=30)
            start_limit = today - timedelta(days=10)
            stud_sem = StudentSemester.objects.filter(id = sem_id).first()
            print("\nstud_sem",stud_sem)
            exam_ids = ExamRegistration.objects.filter(student_semester = stud_sem).values_list('exam_id',flat = True)
            res_exms = ResultPublish.objects.filter(exam_id__in = exam_ids, date__lt = start_limit, date__gte = end_limit).values_list('exam_id',flat=True)
            rev_regs = ExamRegistration.objects.filter(student_semester = stud_sem, exam_id__in = res_exms).all()

            ser_data = OfflineRevaluationScrutinyExamSerializer(rev_regs, many=True, context = {'reval':reval}).data

            return format_response(True,"success",data = {'reval_details':ser_data},status_code=status.HTTP_200_OK)

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

        
class OfflineRevaluationSemester(APIView):
    def post(self, request):
        try:
            cand_code = request.data['c_code']
            reval = request.data['val']
            
            c_code = str(cand_code)
            stud_det = StudentDetail.objects.filter(candidate_code = c_code).first()

            sam_sem = StudentSemester.objects.filter(student_details = stud_det).first()
            prg_type = sam_sem.colg_batch_prgm_sem.prgm_semester.programme.programme_type.id

            if prg_type == 11 and reval == "2":
                return format_response(False,PROGRAM_INELIGIBLE,{},status_code=status.HTTP_403_FORBIDDEN)
            
            stud_sems = StudentSemester.objects.filter(student_details = stud_det, status_id__in = [PASSED, FAIL]).only('id').order_by('id')
            
            semesters = []
            for sem in stud_sems:
                semesters.append({"sem_id":sem.id, "sem":sem.colg_batch_prgm_sem.prgm_semester.semester.title})

            semester = list(unique_everseen(semesters))

            return format_response(True,"success",data={'semesters':semester},status_code=status.HTTP_200_OK)
        
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class OfflineRevaluationApplicationDetails(APIView):
    def post(self,request):
        try:
            cand_code = request.data['c_code']
            sem_id = request.data['sem']
            reval = int(request.data['val'])
            exam_id = request.data['exam_id']
            c_code = str(cand_code)

            user = User.objects.filter(username=c_code).first()
            user_name = UserProfiles.objects.filter(user = user).first().full_name

            stud_sem = StudentSemester.objects.filter(id = sem_id).first().colg_batch_prgm_sem.prgm_semester.semester.id

            reval_name = RevaluationApplicationTypeMaster.objects.filter(id = reval).first().name

            exam = Examination.objects.filter(id = exam_id).first()
            exam_name = exam.title
            exam_code = exam.code

            month_year = exam.month+', '+exam.year

            fee_param = None
            
            if reval == SCRUTINY_APPLN:
                fee_param = FeeParameters.objects.filter(code = "105").first()
            elif reval == REVALUATION_APPLN:
                fee_param = FeeParameters.objects.filter(code = "104").first()


            exam_reg = ExamRegistration.objects.filter(exam_id = exam_id, student_semester_id = sem_id).values_list('id')
            exm_reg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration_id__in = exam_reg).only('id')
            
            rev_appln = RevaluationApplication.objects.filter(exam_registration_id__in = exam_reg, revaluation_application_type_id = reval).first()
            exm_crs = []
            rev_crs = []
            crs = ExamRegistrationCourseMapper.objects.filter(exam_registration_id__in = exam_reg).first()
            penalty_param = FeeParameters.objects.filter(code = "110").first()
            penalty_fee = FeeDefinition.objects.filter(fee_category_id = crs.exam_type.id, fee_parameter = penalty_param, programme_semester = crs.student_semester_course.prgm_sem_course.programme_semester).first().amount
            practical = PLVFMarkEntry.objects.filter(digital_false_no__exam_registration_course__in = exm_reg_crs).all()
            plvf_crs = [prc.digital_false_no.exam_registration_course.id for prc in practical]
            
            exm_reg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration_id__in = exam_reg).only('id').exclude(Q(id__in = plvf_crs) | Q(student_semester_course__prgm_sem_course__course__course_type__id__in = [5,8,9,13,24,25]))
            

            if rev_appln: 
                rev_crs = RevaluationCourse.objects.filter(revaluation_application = rev_appln).all()
                rev_exm_crs_id = list(DigitalFalseNumber.objects.filter(pk__in = rev_crs.values_list('digital_false_no',flat=True)).values_list('exam_registration_course',flat=True))

                for crs in rev_crs:
                    crs_type = ExamRegistrationCourseMapper.objects.filter(id = crs.digital_false_no.exam_registration_course.id).first().exam_type.id
                    exm_crs.append({"course_name":crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name, "course_code":crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code, "flag":True, "fee":FeeDefinition.objects.filter(fee_category_id = crs_type, fee_parameter = fee_param, programme_semester = crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester).first().amount, "digi_id":crs.digital_false_no.id})

                combined_ids = list(map(int, chain(rev_exm_crs_id or [], plvf_crs or [])))

                rem_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration_id__in = exam_reg).only('id').exclude(Q(id__in = combined_ids) | Q(student_semester_course__prgm_sem_course__course__course_type__id__in = [5,8,9,13,24,25]))

                for crs in rem_crs:
                    crs_type = crs.exam_type.id
                    exm_crs.append({"course_name":crs.student_semester_course.prgm_sem_course.course.name, "course_code":crs.student_semester_course.prgm_sem_course.course.code, "flag":False, "fee":FeeDefinition.objects.filter(fee_category_id = crs_type, fee_parameter = fee_param, programme_semester = crs.student_semester_course.prgm_sem_course.programme_semester).first().amount, "digi_id":DigitalFalseNumber.objects.filter(exam_registration_course = crs).first().id})

            else:
                for i in exm_reg_crs:
                    crs_type = i.exam_type.id
                    
                    exm_crs.append({"course_name":i.student_semester_course.prgm_sem_course.course.name, "course_code":i.student_semester_course.prgm_sem_course.course.code, "flag":False, "fee":FeeDefinition.objects.filter(fee_category_id = crs_type, fee_parameter = fee_param, programme_semester = i.student_semester_course.prgm_sem_course.programme_semester).first().amount, "digi_id":DigitalFalseNumber.objects.filter(exam_registration_course = i).first().id})

            

            req_crss = unique_everseen(exm_crs)

            return format_response(True,"success",data={'cand_code':c_code,'cand_name':user_name,'reval_type':reval_name,'semester':stud_sem,'exam':exam_name,'exam_code':exam_code,'exam_time':month_year,'rev_crs':req_crss, 'penalty_fee':penalty_fee},status_code=status.HTTP_200_OK)

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class GetOPAmount(APIView):
    def post(self,request):
        try:
            op_number = request.data['op']
            kucash = kucash_receipt_master.objects.filter(rcpt_num = op_number).first()
            if not kucash:
                return format_response(False, "Invalid OP Number", {}, status_code=status.HTTP_400_BAD_REQUEST)
            
            amount = kucash.amount
            if kucash.revaluation_application_id or kucash.exam_registration_id:
                return format_response(False,OP_ALREADY_IN_USE,{},status_code=status.HTTP_405_METHOD_NOT_ALLOWED)
            elif RevaluationPaymentStatus.objects.filter(system_unique_id = op_number).exists():
                return format_response(False,OP_ALREADY_IN_USE,{},status_code=status.HTTP_405_METHOD_NOT_ALLOWED)
            else:
                return format_response(True,"success",data={'op_amount':amount},status_code=status.HTTP_200_OK)

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class LateRevaluationApplication(APIView):
    def post(self,request):
        try:
            stud_sem = request.data.get('sem')
            dfms = json.loads(request.data.get('dfms'))
            dfm_ids=dfms.get('id')
            exam_id = request.data.get('exam_id')
            reval = int(request.data['val'])
            op_number = request.data['op']

            desc="NA"

            if reval == SCRUTINY_APPLN:
                desc = "Scrutiny application"
            else:
                desc = "Revaluation application"

            exam_reg = ExamRegistration.objects.filter(student_semester_id = stud_sem, exam_id = exam_id).first()
            kucash = kucash_receipt_master.objects.filter(rcpt_num = op_number).first()
            creator = exam_reg.created_by

            if exam_reg:
                if RevaluationApplication.objects.filter(revaluation_application_type_id = reval, exam_registration = exam_reg).exists():
                    reval_appn = RevaluationApplication.objects.filter(revaluation_application_type_id = reval, exam_registration = exam_reg).first()
                    reval_dfm = RevaluationCourse.objects.filter(revaluation_application = reval_appn).values_list('digital_false_no',flat=True)

                    reval_dfm_set = set(map(str, reval_dfm))
                    dfm_set = set(dfm_ids)
                    req_dfm = list(dfm_set-reval_dfm_set)
                    
                    for dfm in req_dfm:
                        dfm_mark = FalseNumberMark.objects.filter(digital_false_no_id = int(dfm)).first().mark
                        RevaluationCourse.objects.create(revaluation_application = reval_appn,
                                                         actual_mark = dfm_mark,
                                                         digital_false_no_id = dfm,
                                                         status_id = PENDING_STATE,
                                                         new_mark = "NA",
                                                         description = desc,
                                                         created_by = request.user,
                                                         created_on = timezone.now())
                        
                    RevaluationPaymentStatus.objects.create(created_by = request.user,
                                                            created_on = timezone.now(),
                                                            revaluation_application = reval_appn,
                                                            system_unique_id = kucash.rcpt_num,
                                                            comments = "Online Payment",
                                                            amount_to_paid = kucash.amount,
                                                            payment_type_id = 2,
                                                            status_id = SUCCESS_STATE)
                    
                    kucash_receipt_master.objects.filter(rcpt_num = op_number).update(created_by = creator, revaluation_application = reval_appn, payment_status_id = SUCCESS_STATE)

                    RevaluationApplication.objects.filter(revaluation_application_type_id = reval, exam_registration = exam_reg).update(status_id = ACTIVE_STATE, updated_by = request.user, updated_on = timezone.now())
                    
                else:
                    rev_appn = RevaluationApplication.objects.create(exam_registration = exam_reg,
                                                          created_by = request.user,
                                                          created_on = timezone.now(),
                                                          revaluation_application_type_id = reval,
                                                          status_id = ACTIVE_STATE)
                    
                    for dfm in dfm_ids:
                        dfm_mark = FalseNumberMark.objects.filter(digital_false_no_id = int(dfm)).first().mark
                        RevaluationCourse.objects.create(revaluation_application = rev_appn,
                                                         actual_mark = dfm_mark,
                                                         digital_false_no_id = dfm,
                                                         status_id = PENDING_STATE,
                                                         new_mark = "NA",
                                                         description = desc,
                                                         created_by = request.user,
                                                         created_on = timezone.now())
                        
                    RevaluationPaymentStatus.objects.create(created_by = request.user,
                                                            created_on = timezone.now(),
                                                            revaluation_application = rev_appn,
                                                            system_unique_id = kucash.rcpt_num,
                                                            comments = "Online Payment",
                                                            amount_to_paid = kucash.amount,
                                                            payment_type_id = 2,
                                                            status_id = SUCCESS_STATE)
                    
                    kucash_receipt_master.objects.filter(rcpt_num = op_number).update(created_by = creator, revaluation_application = rev_appn, payment_status_id = SUCCESS_STATE)
                    
            return format_response(True,REG_SUCCESSFUL,{},status_code=status.HTTP_200_OK)

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class RevaluationApplicationView(APIView):
    def post(self,request):
        try:
            cand_code = request.data['c_code']
            sem_id = request.data['sem']
            reval = int(request.data['val'])
            exam_id = request.data['exam_id']
            c_code = str(cand_code)

            user = User.objects.filter(username=c_code).first()
            user_name = UserProfiles.objects.filter(user = user).first().full_name

            stud_sem = StudentSemester.objects.filter(id = sem_id).first().colg_batch_prgm_sem.prgm_semester.semester.id

            reval_name = RevaluationApplicationTypeMaster.objects.filter(id = reval).first().name

            exam = Examination.objects.filter(id = exam_id).first()
            exam_name = exam.title
            exam_code = exam.code

            month_year = exam.month+', '+exam.year

            exam_reg = ExamRegistration.objects.filter(student_semester_id = sem_id, exam = exam).first()
            
            rev_appn = RevaluationApplication.objects.filter(revaluation_application_type_id = reval, exam_registration = exam_reg).first()

            rev_payment = RevaluationPaymentStatus.objects.filter(revaluation_application = rev_appn, status_id = SUCCESS_STATE).first()

            payment_type = rev_payment.payment_type.name
            payment_amount = rev_payment.amount_to_paid

            rev_crs = RevaluationCourse.objects.filter(revaluation_application = rev_appn).all()
            rev_crsdet = []

            for crs in rev_crs:
                rev_crsdet.append({"cors_code":crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code, "cors_name":crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name})

            req_crss = unique_everseen(rev_crsdet)

            return format_response(True,"success",data={'cand_code':c_code,'cand_name':user_name,'reval_type':reval_name,'semester':stud_sem,'exam':exam_name,'exam_code':exam_code,'exam_time':month_year,'rev_crs':req_crss, 'payment_type':payment_type, 'payment_amount':payment_amount},status_code=status.HTTP_200_OK)

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)