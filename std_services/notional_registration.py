import json
from rest_framework import status
from util.constants import *
from datetime import datetime
from re import T, template
from cryptography.fernet import Fernet
from django.contrib.auth.models import User
from django.db import connection
# import datetime
from util.models import *
from django.http import Http404, HttpResponse  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from django.shortcuts import redirect, render
from django.utils import timezone
# from iteration_utilities import unique_everseen  # for remove dict
from rest_framework import status  # basically sent back status
from rest_framework import generics, permissions
from rest_framework.exceptions import APIException
from rest_framework.generics import ListAPIView
from rest_framework.response import (
    Response,
)  # get a particular response every thing is ok then give 200 response
from rest_framework.views import APIView  # normal view can written API data
from util.constants import *
from river.models import State
from river.utils.exceptions import RiverException
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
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
    FAIL_STATE,
    ABSENT_STATE,
    NOTIONAL_REG,
    EXAM_TYPE_SUPPLEMENTARY,
    FAIL,
    NOTIONALREGISTRATION,
    format_response,
    logger,
)
from util.models import (
    StudentSemesterCourse,
    CourseParamsValue,
    DigitalFalseNumber,
    Examination,
    ExamRegistration,
    ExamRegistrationCourseMapper,
    ProgrammeCourseSemester,
    ProgrammeSemester,
    StudentSemester,
    StudentSemesterCourseInternalMark,
    StudentDetail,
    ExamRegistrationCourseMapper,   
    ExamRegistrationTypeMaster,
    CollegeBatchProgrammeSemester,
    CollegeBatchProgramme,
    ExamRegistrationCentreMapper,
    ExaminationCenter,  
)


#Mark encryption function
def mark_encryption(mark):
    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
        f = Fernet(private_key.encode())
    encrypted_mark = f.encrypt(mark.encode())
    return encrypted_mark
    
# Encrypt function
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

# ------------------> Notional registration module start <------------------

#Fetching semesters of the course for notional registration 
class NotionalSemesterFetch(APIView):
    def get(self,request):
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={},
            status_code=status.HTTP_200_OK,
            template_name="notional.html",
        )
        
    def post(self,request):
        try:
            candid = request.data.get("candid")
           
            #taking whole semester list of the programme
            sem_list=StudentSemester.objects.filter(
                student_details__candidate_code=candid,  
            ).order_by('id')
            
            pgm=[i.colg_batch_prgm_sem.prgm_semester.programme for i in sem_list] 
            for i in pgm:
                sem=ProgrammeSemester.objects.filter(programme=i)
                sem_lis=[i.semester.title for i in sem]
                                
        except Exception as e:
            logger.error(e,exc_info=True)
    
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'sem':sem_lis},
            status_code=status.HTTP_200_OK,
            template_name="notional.html"
        )
    
# --------> Checking whether sem registration is done on notional sem <-----------
class NotionalSemesterRegistrationCheck(ListAPIView):

    def post(self,request):
        try:
            candid=request.data.get("candid")
            sem=request.data.get("sem")
        
            
            #Taking value of semesters registered by student 
            stu_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candid
            ).exclude(status_id=2)
            
            reg_sem_lis=[i.colg_batch_prgm_sem.prgm_semester.semester.title for i in stu_sem]
            flag=1
            #Checking whether sem registration is done on notional sem
            if sem in reg_sem_lis:
                msg='Semester Registered.Proceed To Notional Registration'
                flag=True
            else:
                msg='Semester Not Registered'
                flag=False
          
        except Exception as e:
            logger.error(e,exc_info=True)
        
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'msg':msg,'flag':flag},
            status_code=status.HTTP_200_OK,
            template_name='notional.html'
        )



# --------> Semester not registered in notional semester <------------

#For taking semester courses if semester not registered in notional registration
class NotionalSemesterCoursesFetch(ListAPIView):

    
    def post(self,request):
        try:
            candid = request.data.get("candid")
            sem=request.data.get("sem")

            #Taking student name
            stu_name=StudentDetail.objects.filter(candidate_code=candid).last()
            student_name=stu_name.student.user.first_name+' '+stu_name.student.user.last_name
            
            #To take course code and course name
            
            #Getting programme from student details
            stu_sem_crs=StudentSemesterCourse.objects.filter(
            student_semester__student_details__candidate_code=candid,
            ).first()
            prgm=stu_sem_crs.prgm_sem_course.programme_semester.programme

        
            crs=ProgrammeCourseSemester.objects.filter(
                programme_semester__programme=prgm,
                programme_semester__semester__title=sem
            ).order_by('id')
            
            crs_lis=[{'stusemcrsid':i.id, 'code':i.course.code , 'name':i.course.name} for i in crs]
           
                               
        except Exception as e:
            logger.error(e,exc_info=True)
    
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'studentname':student_name,'course':crs_lis},
            status_code=status.HTTP_200_OK,
            template_name="notional.html"
        )


#API for semester registration and semester course registration for notional registration
class NotionalSemesterRegistration(ListAPIView):
    
    def post(self,request):
        try:
            candid=request.data.get('candid')
            sem=request.data.get('sem')
            semcourse=request.data.get('semestercourse')
            msg=0 #for setting alert messages
            
           # ---------> Registering semester <---------
            #Mapping CollegeBatchProgrammeSemester
            
            stu_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candid,
                colg_batch_prgm_sem__prgm_semester__semester__title=sem
                ).last()
            
            pgm=stu_sem.colg_batch_prgm_sem.prgm_semester.programme
            
            connectcbps=stu_sem.colg_batch_prgm_sem.college_batch_prgm
            
            pgmsem=ProgrammeSemester.objects.get(
                programme=pgm,
                semester__title=sem)
            

            clg_bch_pgm= CollegeBatchProgramme.objects.get(batch=connectcbps.batch,college_programm=connectcbps.college_programm)
            
            cbps=CollegeBatchProgrammeSemester.objects.get(
                prgm_semester=pgmsem,
                college_batch_prgm=clg_bch_pgm                                   
                )
    
            
            studet=StudentDetail.objects.filter(candidate_code=candid).last()
            

            #Updating student semester status_id 
            semreg=StudentSemester.objects.get(                    
                    student_details=studet,
                    colg_batch_prgm_sem=cbps,)
            semreg.updated_on=timezone.now()
            semreg.updated_by=request.user 
            semreg.status_id=FAIL
            semreg.save()

                    
            exm_typ=ExamRegistrationTypeMaster.objects.get(code=EXAM_TYPE_SUPPLEMENTARY)

            #Registering semester courses
                        
            for i in semcourse: 
                crs=ProgrammeCourseSemester.objects.get(id=i['courseid'])
                StudentSemesterCourse.objects.create(
                    student_semester=semreg,
                    prgm_sem_course=crs,
                    no_of_attempts=1,
                    status_id=FAIL,
                    exam_reg_typ=exm_typ,
                    created_on=timezone.now(),
                    created_by=request.user,
                )
            msg=1

        except Exception as e:
            logger.error(e,exc_info=True)
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'msg':msg},
            status_code=status.HTTP_200_OK,
            template_name="notional.html"
        )

# ------>Semester already registered for notional semester<--------- 

#API for displaying notional exam code
class NotionalExamCodeFetch(ListAPIView):

    def post(self,request):
        try:
            candid = request.data.get("candid")
            sem=request.data.get("sem")
        
            studet=StudentDetail.objects.filter(candidate_code=candid).last()
            

            #taking examcode from studentsemester. 
            check_can_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candid,
                colg_batch_prgm_sem__prgm_semester__semester__title=sem
            )
            pgm_sem=[i.colg_batch_prgm_sem.prgm_semester for i in check_can_sem]
            for i in pgm_sem:
                exm=Examination.objects.filter(prgm_sem=i)
                examcode=[i.code for i in exm ]

                     
        except Exception as e:
            logger.error(e,exc_info=True)
    
        return format_response(
            True,
            FETCH_SUCCESS_MSG,

            data={'examcode':examcode},
            status_code=status.HTTP_200_OK,
            template_name="notional.html"
        )

#taking course id, name and code for notional exam
class NotionalExamCoursesFetch(ListAPIView):
    
    def post(self,request):
        try:
            candid = request.data.get("candid")
            sem=request.data.get("sem")
            
            #Taking student name
            stu_name=StudentDetail.objects.filter(candidate_code=candid).last()
            student_name=stu_name.student.user.first_name+' '+stu_name.student.user.last_name
            
            #To take course code and course name and internal marks
            crs=StudentSemesterCourse.objects.filter(
                student_semester__student_details__candidate_code=candid,
                prgm_sem_course__programme_semester__semester__title=sem
            ).order_by('id')
            crs_lis=[]

            #Taking internal marks if already entered
            for i in crs:
                cmarks=StudentSemesterCourseInternalMark.objects.filter(
                    student_semester_course=i
                ).last()
                if cmarks:
                    internal_mark=cmarks.internal_mark
                    intmark=mark_decrypt(internal_mark)
                    
                else:
                    intmark=None
                crs_lis.append({
                'stusemcrsid': i.id,
                'code': i.prgm_sem_course.course.code,
                'name': i.prgm_sem_course.course.name,
                'intmarks': intmark
                })
                        
            #taking maximum limit values for internal or and external marks depending on course 
            
            sel_mark=[i.prgm_sem_course.course for i in crs]
            crs_type=[i.prgm_sem_course.course.course_type.id for i in crs]
            max_mark=[]
            for i in crs_type:
                markindex=crs_type.index(i)
                if i == 7: #course id 7(Project and related courses)
                    get_mark=CourseParamsValue.objects.filter(course=sel_mark[markindex],course_parms_programme_type__course_parms__name='External Marks')
                    max_mark.append([i.course_parmas_value for i in get_mark])
            
                else:
                    get_mark=CourseParamsValue.objects.filter(course=sel_mark[markindex],course_parms_programme_type__course_parms__name='Internal Marks')
                    max_mark.append([i.course_parmas_value for i in get_mark])
                     
        except Exception as e:
            logger.error(e,exc_info=True)
    
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'studentname':student_name,'courses':crs_lis,'maxmark':max_mark},
            status_code=status.HTTP_200_OK,
            template_name="notional.html"
        )




#API for Notional registration.
#Taking internal marks and studentcourseid for notional registration,encrypting the marks & registering encrypted marks and studentcourseid
class NotionalExamRegistration(ListAPIView):
    
    def post(self,request):
        try:
            candid=request.data.get('candid')
            sem=request.data.get('sem')
            examcode=request.data.get('examcode')
            crsidmark = request.data.get('crsidmark')
            msg=0 #for setting alert message

            # ---------> Updating student semester status id to fail and student semester courses to supplementary<---------
            #---------->  Start <-----------
            #Mapping CollegeBatchProgrammeSemester
            
            stu_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candid,
                colg_batch_prgm_sem__prgm_semester__semester__title=sem
                ).last()
            
            pgm=stu_sem.colg_batch_prgm_sem.prgm_semester.programme
            
            connectcbps=stu_sem.colg_batch_prgm_sem.college_batch_prgm
            
            pgmsem=ProgrammeSemester.objects.get(
                programme=pgm,
                semester__title=sem)
            

            clg_bch_pgm= CollegeBatchProgramme.objects.get(batch=connectcbps.batch,college_programm=connectcbps.college_programm)
            
            cbps=CollegeBatchProgrammeSemester.objects.get(
                prgm_semester=pgmsem,
                college_batch_prgm=clg_bch_pgm                                   
                )
    
            
            studet=StudentDetail.objects.filter(candidate_code=candid).last()
            

            #Updating student semester status_id 
            semreg=StudentSemester.objects.get(                    
                    student_details=studet,
                    colg_batch_prgm_sem=cbps,)
            semreg.updated_on=timezone.now()
            semreg.updated_by=request.user 
            semreg.status_id=FAIL
            semreg.save()

            #updating student semester courses 
            semcrs=StudentSemesterCourse.objects.filter(student_semester=semreg)
            semcourse=[crsid.prgm_sem_course.id for crsid in semcrs]

            exm_type=ExamRegistrationTypeMaster.objects.get(code=EXAM_TYPE_SUPPLEMENTARY)

            #Registering semester courses
                        
            for i in semcourse: 
                crs=ProgrammeCourseSemester.objects.get(id=i)
                stu_sem_crs=StudentSemesterCourse.objects.filter(
                    prgm_sem_course=crs,
                    student_semester=semreg
                )
                for crs in stu_sem_crs:
                    crs.exam_reg_typ=exm_type
                    crs.no_of_attempts=crs.no_of_attempts+1
                    crs.updated_on=timezone.now()
                    crs.updated_by=request.user
                    crs.status_id=FAIL
                    crs.save()

            #-----------> End of semester registration <-------------
                            
            #Taking student id for registering creratedbyid in examregistration table
            student=User.objects.get(username=candid)
            stuid=student.id
            
            #registering semester in exam registration
            can_sem=StudentSemester.objects.get(
                student_details__candidate_code=candid,
                colg_batch_prgm_sem__prgm_semester__semester__title=sem

            )
           
            
            #encrypting marks & saving it both, in model and historicalmodel together.
            #If marks already exist updating it ,else creating new entry

            regmark=[]            

            for i in crsidmark:
        
                cmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course_id=i['courseid'])
                if cmark:
                    for cmark in cmark:
                        cmark.student_semester_course_id=i['courseid']
                        cmark.internal_mark=mark_encryption(i['cmark'])
                        cmark.updated_on=timezone.now()
                        cmark.updated_by=request.user
                        cmark.save()
                else:
                    reg_c_mark=StudentSemesterCourseInternalMark(
                        student_semester_course_id=i['courseid'],
                        internal_mark=mark_encryption(i['cmark']),
                        created_on=timezone.now(),
                        created_by=request.user)
                    regmark.append(reg_c_mark)
            if regmark:
                regcmarkbulk= bulk_create_with_history(regmark, StudentSemesterCourseInternalMark , batch_size=500)

            #registering semester in exam registration
            exam_code=Examination.objects.get(code=examcode)

            exm_reg_exist=ExamRegistration.objects.filter(exam=exam_code,student_semester=can_sem)
            if exm_reg_exist.exists():
                msg=2
            else:            
                exm_reg=ExamRegistration.objects.create(
                    exam=exam_code,
                    student_semester=can_sem,
                    created_on=timezone.now(), 
                    created_by=student,
                    status_id=NOTIONALREGISTRATION 
                )

            
                #registering exam courses of candidate as notional and digital false number
                reg_sem_id=ExamRegistration.objects.get(id=exm_reg.id)
                exm_typ=ExamRegistrationTypeMaster.objects.get(id=NOTIONAL_REG) #Notional Registration

                #Taking data needed for digital false number encryption registration
                reg_date_string = datetime.now().strftime("%Y%m%d%H%M%S")
                

                student_semesters = StudentSemester.objects.filter(student_details__candidate_code=candid).last()
                student_programme = student_semesters.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme

                student_colg_batch_prgm_sem=student_semesters.colg_batch_prgm_sem
                student_semester = StudentSemester.objects.filter(
                    student_details__candidate_code=candid,
                    colg_batch_prgm_sem=student_colg_batch_prgm_sem
                    ).last()


                exam_center = ExaminationCenter.objects.get(
                    College=student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college
                    )

                examcenter=exam_center.College.name

                #Registering Exam Centre 
                exam_registration_centre = ExamRegistrationCentreMapper(
                    exam_registration=reg_sem_id, 
                    exam_center=exam_center, 
                    priority=1,
                    status_id=11,        #centreallocated 
                    created_by=request.user,
                    created_on=timezone.now()
                    )
                exam_registration_centre.save()

                userid=User.objects.get(username=candid)
                #Registering exam courses and digital false number
                for i in crsidmark:
                    stu_sem_crs=StudentSemesterCourse.objects.get(id=i['courseid'])
                    
                    exm_crs_reg=ExamRegistrationCourseMapper.objects.create(
                    exam_registration=reg_sem_id,
                    exam_type=exm_typ,
                    student_semester_course=stu_sem_crs,
                    status_id=NOTIONALREGISTRATION,
                    created_on=timezone.now(),
                    created_by=userid,
                    )

                    dfn_data = { "ccode":candid, "ecode":examcode, "cencode":exam_center.code, 
                            "crscode":i['coursecode'], "pgmcode":student_programme.code, "datetime":reg_date_string }

                    false_num = txt_encrypt(json.dumps(dfn_data))
                    digital_false_num = DigitalFalseNumber(
                        exam_registration_course=exm_crs_reg, 
                        false_number=false_num, 
                        description="NA", 
                        comments='Notional Registration',
                        created_on=timezone.now(),
                        created_by=request.user)
                    digital_false_num.save()
                                
                msg=1
        except Exception as e:
            logger.error(e,exc_info=True)
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'msg':msg},
            status_code=status.HTTP_200_OK,
            template_name='notional.html',
        )