import logging
import json
import datetime
from django.utils import timezone
from django.shortcuts import get_object_or_404, render
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from rest_framework.generics import ListAPIView
from rest_framework.exceptions import APIException
from django.contrib.auth.models import User
from django.db.models import Q
from django.db import transaction  


# Import other required models and constants
from util.models import *
from util.constants import *
from util.serializers import *
logger = logging.getLogger(__name__)





def txt_encrypt(message):
    message = str(message)

    with open("public_key_notional.pem", "rb") as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(), backend=default_backend()
        )
    msg_in_bytes = str.encode(message)  # string to byte conversion

    try:
        encrypted = public_key.encrypt(
            msg_in_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        txt_in_str = base64.b64encode(encrypted).decode(
            "utf-8"
        )  # byte to string & encode string using Base64
        return txt_in_str

    except Exception as e:
        logger.error(e, exc_info=True)
class OfflineExamRegistration(APIView):
    def get(self,request):
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={},
            status_code=status.HTTP_200_OK,
            template_name="offlineexmreg.html",
        )
   


class OfflineExamRegistartionStudentDetails(APIView):
    def post(self, request):
        try:
            candidate_code=request.data.get('c_code')
            stud_sem=request.data.get('stud_sem')
            stud_deatil_obj=User.objects.filter(username=candidate_code).first()
            student_details = {
                "candidate_code": stud_deatil_obj.username,
                "candidate_name": f"{stud_deatil_obj.first_name}_{stud_deatil_obj.last_name}",
                "email": stud_deatil_obj.email,
            }
            stud_sem_detal_fetch=(StudentSemester.objects.filter(student_details__candidate_code=candidate_code,
             colg_batch_prgm_sem__prgm_semester__semester__title=stud_sem).first()
            )
            print("stud_sem_detal_fetchstud_sem_detal_fetch",stud_sem_detal_fetch)
            sem_check_reg=SemesterRegistrationStatus.objects.filter(student_semester=stud_sem_detal_fetch,status_id=ACTIVE_STATE).first()
            print("sem_check_regsem_check_reg",sem_check_reg)
            if sem_check_reg:
                student_details['sem_registered']=True
                exm_reg = ExamRegistration.objects.filter(
                    student_semester=stud_sem_detal_fetch
                ).exclude(status_id__in=[13,5])
                print("exm_regexm_reg//",exm_reg)
                if exm_reg:
                    student_details['exm_registered']=True
                else:
                    student_details['exm_registered']=False

            else:
                student_details['sem_registered']=False
                student_details['exm_registered']=True
            print("std/////",student_details)
            return format_response(
                success=True,
                message="success",
                data=student_details,
                status_code=status.HTTP_201_CREATED,
                template_name="offlineexmreg.html",
            )
        except Exception as e:
            logger.error("Error fetching re-admission template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
       
            )
class OfllineExamRegSemesterCoursesFetch(APIView):
    def post(self, request):
        try:
            # Extract candidate, semester, and readmission batch from request data
                candid = request.data.get("candid")
                sem = request.data.get("sem")
               
                # Fetch student details and construct the student name
                stu_name = StudentDetail.objects.filter(candidate_code=candid).last()
                student_name = stu_name.student.user.first_name + ' ' + stu_name.student.user.last_name
                stud_sem_detal_fetch=(StudentSemester.objects.filter(student_details__candidate_code=candid,
                    colg_batch_prgm_sem__prgm_semester__semester__title=sem).first()
                )
                courses=CollegeProgrammeCourse.objects.select_related('prgm_cors_sem','prgm_cors_sem__course').filter(colg_batch_prgm_sem=stud_sem_detal_fetch.colg_batch_prgm_sem,prgm_cors_sem__course__status__label=ACTIVE).order_by('prgm_cors_sem__course_order').all()
                # Construct a list of courses with their IDs, codes, and names
                crs_lis = [{'stusemcrsid': i.prgm_cors_sem.id,'code': i.prgm_cors_sem.course.code,'name': f"{i.prgm_cors_sem.course.name} ({i.prgm_cors_sem.sub_course.name})" if i.prgm_cors_sem.sub_course else i.prgm_cors_sem.course.name} 
                for i in courses]
           
                # Return the formatted response with the student name and courses list
                return format_response(
                    success=True,
                    message=FETCH_SUCCESS_MSG,
                    data={'studentname': student_name, 'course': crs_lis},
                    status_code=status.HTTP_200_OK,
                    template_name="offlineexmreg.html"
                )
        except Exception as e:
            logger.error("Error fetching offlineexmreg template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
       
            )
class OfflineExamRegSemesterRegistration(APIView):
    def post(self, request):
        try:
            candid = request.data.get('candid')
            sem = request.data.get('sem')
            semcourse = request.data.get('semestercourse')
            stud_sem_detal_fetch=(StudentSemester.objects.filter(student_details__candidate_code=candid,
                    colg_batch_prgm_sem__prgm_semester__semester__title=sem).first()
            )
            if stud_sem_detal_fetch:
                stud_sem_detal_fetch.status_id=ACTIVE_STATE
                stud_sem_detal_fetch.save()
             # Fetch exam registration type (assuming ID 1 corresponds to a certain type)
            exm_typ = ExamRegistrationTypeMaster.objects.get(id=1)
            
            # Register semester courses
            for i in semcourse: 
                crs = ProgrammeCourseSemester.objects.get(id=i['courseid'])
                StudentSemesterCourse.objects.create(
                    student_semester=stud_sem_detal_fetch,
                    prgm_sem_course=crs,
                    no_of_attempts=1,
                    status_id=ACTIVE_STATE,
                    exam_reg_typ=exm_typ,
                    created_on=timezone.now(),
                    created_by=request.user,
                )
             # Update semester registration status
            SemesterRegistrationStatus.objects.create(
                student_semester=stud_sem_detal_fetch,
                description="OfflineExamRegistarion-Semester registration",
                status_id=ACTIVE_STATE,
                created_by=request.user
            )
            return format_response(
                    success=True,
                    message=FETCH_SUCCESS_MSG,
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
            )
        except Exception as e:
            logger.error("Error fetching offlineexmreg template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
       
            )
class OfllineExamRegCoursesFetch(APIView):
    def post(self, request):
        try:
            # Extract candidate, semester, and readmission batch from request data
                candid = request.data.get("candid")
                sem = request.data.get("sem")
                # Fetch student details and construct the student name
                stu_name = StudentDetail.objects.filter(candidate_code=candid).last()
                student_name = stu_name.student.user.first_name + ' ' + stu_name.student.user.last_name
                stud_sem_detal_fetch=(StudentSemester.objects.filter(student_details__candidate_code=candid,
                    colg_batch_prgm_sem__prgm_semester__semester__title=sem).first()
                )
                exm=Examination.objects.filter(prgm_sem=stud_sem_detal_fetch.colg_batch_prgm_sem.prgm_semester)
                examcode=[{"id":i.id,"examcode":f'{i.title}--{i.code}'} for i in exm ]

                 #To take course code and course name and internal marks
                crs=StudentSemesterCourse.objects.filter(
                    student_semester__student_details__candidate_code=candid,
                    prgm_sem_course__programme_semester__semester__title=sem
                    ).exclude(
                    prgm_sem_course__course__course_type_id=13
                    ).order_by('id')
                
                crs_lis=[]
                # Construct a list of courses with their IDs, codes, and names
                crs_lis = [{'stusemcrsid': i.id,'studcorsstatus_id':i.status_id,'code': i.prgm_sem_course.course.code,'name': f"{i.prgm_sem_course.course.name} ({i.prgm_sem_course.sub_course.name})--{i.prgm_sem_course.course.code}" if i.prgm_sem_course.sub_course else f'{i.prgm_sem_course.course.name}--{i.prgm_sem_course.course.code}'} 
                for i in crs]
                print("crs_liscrs_liscrs_liscrs_lis////",crs_lis)
           
                # Return the formatted response with the student name and courses list
                return format_response(
                    success=True,
                    message=FETCH_SUCCESS_MSG,
                    data={'studentname': student_name, 'course': crs_lis,'examcode':examcode},
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
                )
        except Exception as e:
            logger.error("Error fetching offlineexmreg template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
       
            )
class OfllineExamRegPaymentDetails(APIView):
    def post(self, request):
        try:
            canop_paymnt_id = request.data.get("op_paymnt_id")
            receipt_nme=kucash_receipt_master.objects.filter(rcpt_num=canop_paymnt_id).first()
            print("receipt_nmereceipt_nme////",receipt_nme)
            receipt_details = {
                'receipt_date': receipt_nme.rcpt_date_time.strftime('%Y-%m-%d'),  # Format datetime as a string
                'amount': float(receipt_nme.amount)  # Convert Decimal to float
            }
            # Save the data in the session
            return format_response(
                    success=True,
                    data=receipt_details,
                    message=FETCH_SUCCESS_MSG,
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
                )
        except Exception as e:
            logger.error("Error fetching offlineexmreg template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
       
            )
class OfflineStudExamRegistration(APIView):
    @transaction.atomic
    def post(self,request):
        try:
            crsidmark=request.data.get("crsidmark")
            canop_paymnt_id = request.data.get("op_paymnt_id")
            exam_id=request.data.get("exam_code")
            candid = request.data.get("candid")
            sem = request.data.get("sem")
            student=User.objects.filter(username=candid).last()
            stud_sem_detal_fetch=(StudentSemester.objects.filter(student_details__candidate_code=candid,
                colg_batch_prgm_sem__prgm_semester__semester__title=sem).first()
            )
            prog_code=stud_sem_detal_fetch.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.code
            exam_code=Examination.objects.get(id=exam_id)
            receipt_nme=kucash_receipt_master.objects.filter(rcpt_num=canop_paymnt_id,comments="OfflineExamRegistration").first()
            if receipt_nme:
                return format_response(
                    success=True,
                    data=4,
                    message=FETCH_SUCCESS_MSG,
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
                )
            smp_obj=Smpstatushistory.objects.filter(candidate_code=candid,status_id=ACTIVE_STATE).exists()
            if smp_obj:
                return format_response(
                    success=True,
                    data=3,
                    message=FETCH_SUCCESS_MSG,
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
                )
            exm_reg_exist=ExamRegistration.objects.filter(exam=exam_code,student_semester=stud_sem_detal_fetch).all()
            if exm_reg_exist.exists():
                return format_response(
                    success=True,
                    data=1,
                    message=FETCH_SUCCESS_MSG,
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
                )
            
            else:            
                    exm_reg=ExamRegistration.objects.create(
                        exam=exam_code,
                        student_semester=stud_sem_detal_fetch,
                        created_on=timezone.now(), 
                        created_by=student,
                        updated_on=timezone.now(),
                        status_id=ACTIVE_STATE 
                    )
            reg_sem_id=ExamRegistration.objects.get(id=exm_reg.id)
            
            reg_date_string = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            exam_center = ExaminationCenter.objects.get(
                    College=stud_sem_detal_fetch.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college
            )
            #Registering Exam Centre 
            exam_registration_centre = ExamRegistrationCentreMapper(
                exam_registration=reg_sem_id, 
                exam_center=exam_center, 
                priority=1,
                status_id=11,        #centreallocated 
                created_by=student,
                created_on=timezone.now()
            )
            exam_registration_centre.save()
            #Registering exam courses and digital false number
            exam_type_mapping = {
                48: "102",
                49: "103",
            }
                            
            for i in crsidmark:
                stu_sem_crs=StudentSemesterCourse.objects.get(id=i)
                exm_typ_code = exam_type_mapping.get(stu_sem_crs.status_id, "101")  # Default to "101"
                exm_typ = ExamRegistrationTypeMaster.objects.get(code=exm_typ_code)
                exm_crs_reg=ExamRegistrationCourseMapper.objects.create(
                        exam_registration=reg_sem_id,
                        exam_type=exm_typ,
                        student_semester_course=stu_sem_crs,
                        status_id=ACTIVE_STATE,
                        created_on=timezone.now(),
                        created_by=student,
                )

                dfn_data = { "ccode":candid, "ecode":exam_code.code, "cencode":exam_center.code, 
                                "crscode":stu_sem_crs.prgm_sem_course.course.code, "pgmcode":prog_code, "datetime":reg_date_string }

                false_num = txt_encrypt(json.dumps(dfn_data))
                digital_false_num = DigitalFalseNumber(
                    exam_registration_course=exm_crs_reg, 
                    false_number=false_num, 
                    description="NA", 
                    comments='OfflineExamRegistration',
                    created_on=timezone.now(),
                    created_by=student)
                digital_false_num.save()
            kucash_receipt_obj=kucash_receipt_master.objects.filter(rcpt_num=canop_paymnt_id).first()
            if kucash_receipt_obj:
                kucash_receipt_obj.created_by=student
                kucash_receipt_obj.exam_registration=reg_sem_id
                kucash_receipt_obj.payment_status_id=SUCCESS_STATUS
                kucash_receipt_obj.comments="OfflineExamRegistration"
                kucash_receipt_obj.save()
            exm_reg_payment=ExamRegistrationPaymentType.objects.create(
                exam_registration=reg_sem_id,
                payment_type_id=2,
                amount_to_paid=kucash_receipt_obj.amount,
                status_id=22,
                created_by=student
            )
            return format_response(
                    success=True,
                    data=2,
                    message=FETCH_SUCCESS_MSG,
                    status_code=status.HTTP_200_OK,
                    template_name="offineexmreg.html"
            )
        except Exception as e:
            logger.error("Error fetching offlineexmreg template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
       
            )
        
                          
        




        
        