import datetime
import json
import logging
import traceback
from datetime import datetime
from re import template
from datetime import timedelta
from django.db import transaction


import cryptography
from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import transaction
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

#Mark encryption function
def mark_encryption(mark):
    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
        f = Fernet(private_key.encode())
    encrypted_mark = f.encrypt(mark.encode())
    return encrypted_mark

def mark_decrypt(data):
    try:
        with open("pvt_key_me.pem", "rb") as key_file:
            key = key_file.read()
        f = Fernet(key)
        decrypted_mark = f.decrypt(data).decode()
        return float(decrypted_mark)
    except Exception as e:
        return 0.0

    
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
    
class CaSupplementaryscheme(ListAPIView):

    def get(self, request):
        try:
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="casuppcorrected.html",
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
            candidatecode = request.data.get("candcode")
            
            prg_code = candidatecode[0:3]
            prgm_id=Programme.objects.filter(code=str(prg_code)).first().id
            obj_data = UniversityRegulationSchemeProgramme.objects.filter(
                programme=prgm_id
            ).all()
            scheme_list = []
            for i in obj_data:
                if i.scheme_id not in scheme_list:
                    scheme_list.append(i.scheme_id)
            schemesyallabus = SchemeSyllabusYear.objects.filter(
                scheme_id__in=scheme_list
            ).distinct("admission_year")
            admissionyearlist = []
            for adm in schemesyallabus:
                admser = AdmissionYearSerializer(adm.admission_year)
                admissionyearlist.append(admser.data)
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"adm_list": admissionyearlist},
                status_code=status.HTTP_201_CREATED,
                template_name="casuppcorrected.html",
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
        
class CaSupplementaryList(ListAPIView):


    def post(self, request):
        try:
            
        
            candidatecode = request.data.get("candidatecode")
            semester = request.data.get("semester")
            course = request.data.get("course")
            stud_det = StudentDetail.objects.filter(
                candidate_code = candidatecode
            ).first()
            candname = stud_det.student.user.first_name + ' ' + stud_det.student.user.last_name

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"candname" : candname},
                status_code=status.HTTP_201_CREATED,
                template_name="casuppcorrected.html",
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

class Casupplesem(APIView):
    def post(self, request):
        try:
            jsondata = request.POST.get
            candidatecode = request.POST.get("candcode")
            
            prg_code = candidatecode[0:3]
            prgm_id=Programme.objects.filter(code=str(prg_code)).first().id
            prgmsem = ProgrammeSemester.objects.filter(
                Q(programme=prgm_id)
                & Q(status=State.objects.get(label="ACTIVE"))
            )
            prgm_serializer = ProgrammeSemesterListSerializers(prgmsem, many=True)
            return format_response(
                True,
                STUDENT_LIST_FETCH_MSG,
                data={"progm_semester": prgm_serializer.data},
                status_code=status.HTTP_201_CREATED,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="casupplementary.html",
            )
class CasuppleCourseList(APIView):
    def post(self, request):
        try:
            jsondata = request.POST.get
            candidatecode = request.POST.get("candcode")
            college_code=candidatecode[5:8]
            collegeid=AffiliatedCollege.objects.filter(code=str(college_code)).first().id
            studet=StudentDetail.objects.filter(candidate_code=candidatecode).last()
            studentname=studet.student.user.first_name + ' ' + studet.student.user.last_name

            prg_code = candidatecode[0:3]
            prg=Programme.objects.filter(code=str(prg_code)).first().id
            sem = jsondata("sem")
            acadamicyear = jsondata("acadamicyear")
            ProgrammeSemesterobj = ProgrammeSemester.objects.filter(
                programme_id=prg, semester_id=sem
            ).first()
            course = ProgrammeCourseSemester.objects.filter(
                programme_semester=ProgrammeSemesterobj
            ).order_by("-course__code")
            cors_dta = []
            srzlr_data = []
            for x in course:
                cors_dta.append(x.course.name)
                # if cors_dta.count(x.course.name) == 1: #commented b'coz dont know the purpose of this line of code .
                srzlr_data.append(TeacherProgramCourseListSerializers(x).data)
            # serializer_data = TeacherProgramCourseListSerializers(course,many=True)
            
            batchobj = Batch.objects.filter(
                academic_year_id=acadamicyear
            ).first()
            
            CollegeDepartmentobj = CollegeDepartment.objects.filter(
                college_id=collegeid
            ).all()

            colldeptid=[]
            for CollegeDepart in CollegeDepartmentobj:
                colldept=CollegeDepart.id
                colldeptid.append(colldept)
            CollegeProgrammeobj = CollegeProgramme.objects.filter(
                programme_id=prg, college_department__in=colldeptid
            ).first()


            CollegeBatchProgrammeobj = CollegeBatchProgramme.objects.filter(
                college_programm=CollegeProgrammeobj, batch=batchobj
            ).first()

            #taking examcode from studentsemester. 
            check_can_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candidatecode,
            ).first()
            pgm_code=check_can_sem.colg_batch_prgm_sem.prgm_semester.programme.code 
            exam_prgm_sem=ExamProgrammeSemesterMapping.objects.filter(
                programme_semester__programme__code = pgm_code,
                programme_semester__semester__title = sem,
            )

            examcode=[]

            for i in exam_prgm_sem:
                examcode.append(i.exam.code)

            return format_response(
                True,
                EXAM_FETCH_SUCCESS_MSG,
                data={
                    "course": srzlr_data,
                    "colg_batch_prgm": CollegeBatchProgrammeobj.id,
                    "prgmsem_id": ProgrammeSemesterobj.id,
                    "studname": studentname,
                    "examcode": examcode
                },
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            logger.error(request.data)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class CasupplenternalMarkView(APIView):
    def post(self, request):
        try:
            jsondata = request.POST.get
            candidatecode = request.POST.get("candcode")
            course_id=request.POST.get("courseid")
            prg_code = candidatecode[0:3]
            college_code=candidatecode[5:8]
            prg=Programme.objects.filter(code=str(prg_code)).first().id
            collegeid=AffiliatedCollege.objects.filter(code=str(college_code)).first().id

            sem = jsondata("sem")
            adm_id = jsondata("adm_id")
            user = request.user
            user_designation = Group.objects.filter(user=user).all()
            desig = []
            for i in user_designation:
                desig.append(i.name)

            flag = False
            ProgrammeSemesterobj = ProgrammeSemester.objects.filter(
                programme_id=prg, semester_id=sem
            ).first()

            ProgrammeSemesterid = ProgrammeSemesterobj.id
            ProgrammeCourseSemesterobj = (
                ProgrammeCourseSemester.objects.filter(
                    programme_semester_id=ProgrammeSemesterid,
                    course_id=course_id
                ).first()
            )
            
            
            batchobj = Batch.objects.filter(academic_year_id=adm_id).first()

            
            CollegeDepartmentobj = CollegeDepartment.objects.filter(
                college_id=collegeid
            ).all()

            colldeptid=[]
            for CollegeDepart in CollegeDepartmentobj:
                colldept=CollegeDepart.id
                colldeptid.append(colldept)
            ProgrammeSemesterobj = ProgrammeSemester.objects.filter(
                id=ProgrammeSemesterid
            ).first()
            CollegeProgrammeobj = CollegeProgramme.objects.filter(
                programme_id=prg, college_department__in=colldeptid
            ).first()

            CollegeBatchProgrammeobj = CollegeBatchProgramme.objects.filter(
                college_programm=CollegeProgrammeobj, batch=batchobj
            ).first()

            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(
                prgm_semester_id=ProgrammeSemesterid,
                college_batch_prgm=CollegeBatchProgrammeobj,
            ).all()

           
           
            batchobj = Batch.objects.filter(academic_year_id=adm_id).first()

            
           
            ProgrammeSemesterobj = ProgrammeSemester.objects.filter(
                programme_id=prg, semester_id=sem
            ).first()

            studentlist = []
            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(
                prgm_semester_id=ProgrammeSemesterobj.id,
                college_batch_prgm=CollegeBatchProgrammeobj,
            ).all()
            for clgbatchprgmsem in colg_batch_prgm_sem:
                studentlist.append(clgbatchprgmsem.id)
            stateid = State.objects.filter(
                label__in=[ACTIVE, PASS_STATE, FAIL_STATE]
            ).all()
            user_id=User.objects.filter(username=str(candidatecode)).first()
            student_id=StudentBase.objects.filter(user_id=user_id.id).first().id
            student_details_id=StudentDetail.objects.filter(student_id=student_id).first().id
            student_semesters = StudentSemester.objects.filter(
                colg_batch_prgm_sem__in=studentlist, status__in=stateid,student_details_id=student_details_id
            ).first()
            studsem_id=student_semesters.id
            candicode=user_id.username
            UserProfilesobj=UserProfiles.objects.filter(user=user_id).first()
            fullname=UserProfilesobj.full_name
            programme_semester=student_semesters.colg_batch_prgm_sem.prgm_semester
            progm_cours_sem=ProgrammeCourseSemester.objects.filter(programme_semester=programme_semester,course_id=course_id).first()
            studcours=StudentSemesterCourse.objects.filter(student_semester_id=student_semesters.id,prgm_sem_course=progm_cours_sem.id).first()
            intmarkdetails=[]
            if studcours:
                internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course=studcours).first()
                if internalmark:

                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()

                    f = Fernet(private_key.encode())

                    lenth=len(internalmark.internal_mark) - 1
                    myStr=internalmark.internal_mark[2:lenth]

                    decrypted_message = f.decrypt((str(myStr).encode()))
                    student_semester_courseid=internalmark.student_semester_course.id
                    StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(id=student_semester_courseid).first()
                    ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=StudentSemesterCourseobj.prgm_sem_course.id).first()


                    # subcourse=internalmark.student_semester_course.prgm_sem_course.sub_course.id
                    if ProgrammeCourseSemesterobj.sub_course:

                        coursename=internalmark.student_semester_course.prgm_sem_course.course.name +" ("+ internalmark.student_semester_course.prgm_sem_course.sub_course.name +")"
                    else:

                        coursename= internalmark.student_semester_course.prgm_sem_course.course.name
                    internal_mark_dict= {'internal_mark': decrypted_message.decode(),"course_name":coursename,"student_sem_course_int_mark":internalmark.id,'candicode':candicode,'cadiname':fullname,'studsemid':studsem_id}
                    intmarkdetails.append(internal_mark_dict)

            return format_response(
                True,
                "",
                data={
                    "studentmarks": intmarkdetails,
                   
                    "colg_batch_prgm": CollegeBatchProgrammeobj.id,
                    "prgm_sem_id": ProgrammeSemesterid,
                    
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
class CasuppleInternalMarkEditView(APIView):
    def post(self, request):
        try:
            jsondata = request.POST.get
            stud_sem_id = jsondata("student_semester_id")
            course_id=jsondata("courseid")
            student_semesters = StudentSemester.objects.filter(
                id=stud_sem_id
            ).first()
            stud_sem_id=request.data.get("student_semester_id")
            user=User.objects.filter(id=student_semesters.student_details.student.user_id).first()
            candicode=user.username
            UserProfilesobj=UserProfiles.objects.filter(user=user).first()
            fullname=UserProfilesobj.full_name
            programme_semester=student_semesters.colg_batch_prgm_sem.prgm_semester
            progm_cours_sem=ProgrammeCourseSemester.objects.filter(programme_semester=programme_semester,course_id=course_id).first()
            studcours=StudentSemesterCourse.objects.filter(student_semester_id=stud_sem_id,prgm_sem_course=progm_cours_sem.id).first()
            intmarkdetails=[]

            if studcours:
                internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course=studcours).first()
                if internalmark:

                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()

                    f = Fernet(private_key.encode())

                    lenth=len(internalmark.internal_mark) - 1
                    myStr=internalmark.internal_mark[2:lenth]

                    decrypted_message = f.decrypt((str(myStr).encode()))
                    student_semester_courseid=internalmark.student_semester_course.id
                    StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(id=student_semester_courseid).first()
                    ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=StudentSemesterCourseobj.prgm_sem_course.id).first()


                    # subcourse=internalmark.student_semester_course.prgm_sem_course.sub_course.id
                    if ProgrammeCourseSemesterobj.sub_course:

                        coursename=internalmark.student_semester_course.prgm_sem_course.course.name +" ("+ internalmark.student_semester_course.prgm_sem_course.sub_course.name +")"
                    else:

                        coursename= internalmark.student_semester_course.prgm_sem_course.course.name
                    internal_mark_dict= {'internal_mark': decrypted_message.decode(),"course_name":coursename,"student_sem_course_int_mark":internalmark.id,'candicode':candicode,'cadiname':fullname}
                    intmarkdetails.append(internal_mark_dict)

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"studentmarks":intmarkdetails},
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="casupplementary.html",
            )


class CasuppleInternalMarkEdit(APIView):
    def post(self, request):
        try:
            marklist = request.data["marklist"]
            puposeid=request.data["purposeid"]

            for i in marklist:
                markid = i.get("student_sem_course_int_mark")
                newinternalmark = i.get("internal_mark")
                
                with open("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                f = Fernet(private_key.encode())
                encrypted_mark = f.encrypt(str(newinternalmark).encode())
                decrypted_message = f.decrypt(encrypted_mark)

                studmarklist = []
                StudentSemesterCourseInternalMarkobj = (
                    StudentSemesterCourseInternalMark.objects.filter(
                        id=markid
                    ).first()
                )
                oldmark=StudentSemesterCourseInternalMarkobj.internal_mark
                StudentSemesterCourseInternalMarkobj.old_internal= (
                    oldmark
                )
                StudentSemesterCourseInternalMarkobj.internal_mark = (
                    encrypted_mark
                )
                StudentSemesterCourseInternalMarkobj.updated_by = request.user
                StudentSemesterCourseInternalMarkobj.updated_on = (
                    timezone.now()
                )
                StudentSemesterCourseInternalMarkobj.internal_mark_type_id=(
                    puposeid)
                StudentSemesterCourseInternalMarkobj.save()

            return format_response(
                True,
                INTERNALMARK_UPDATE,
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="casupplementary.html",
            )

class CasupplyExamCodeFetch(ListAPIView):

    def post(self,request):
        try:
            candid = request.data.get("candid")
            sem=request.data.get("sem")
            studet=StudentDetail.objects.filter(candidate_code=candid).last()
            studentname=studet.student.user.first_name + ' ' + studet.student.user.last_name 
            coursename = request.data.get("coursename")
            
            #To fetch coursename and coursecode from CourseMaster
            courseid = CourseMaster.objects.filter(id = coursename).first()
            course = {'coursename' :courseid.name , 
                    'coursecode' :courseid.code }
             

            #taking examcode from studentsemester. 
            check_can_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candid,
            ).first()
            pgm_code=check_can_sem.colg_batch_prgm_sem.prgm_semester.programme.code 
            exam_prgm_sem=ExamProgrammeSemesterMapping.objects.filter(
                programme_semester__programme__code = pgm_code,
                programme_semester__semester__title = sem,
            )

            examcode=[]

            for i in exam_prgm_sem:
                examcode.append(i.exam.code)
            return format_response(
            True,
            FETCH_SUCCESS_MSG,

            data={'examcode':examcode,
                  'studname':studentname,
                  'course' :course},
            status_code=status.HTTP_200_OK,
            template_name="casupplementary.html"
        )
                     
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="casupplementary.html",
            )
        

class CasupplyExamRegCheck(ListAPIView):

    def post(self,request):
        try:
            candid = request.data.get("candid")
            examcode=request.data.get("examcode")
            coursename = request.data.get("coursename")
            
            #taking examcode from studentsemester. 
           
            check_exam_reg=ExamRegistration.objects.filter(
                   exam__code = examcode,
                    student_semester__student_details__candidate_code=candid
                 
                ).exists()
            
            examregstatus=False
            course_name = ''
            semester = ''
            if check_exam_reg:
                examregstatus=True

            return format_response( 
            True,
            FETCH_SUCCESS_MSG,

            data={"examregstatus":examregstatus,
                    "coursename": course_name,
                    "semester": semester
                    },
            status_code=status.HTTP_200_OK,
            template_name="casupplementary.html"
            )
                     
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="casupplementary.html",
            )   
          
# API for Allocating CA_ESA_ Mark ....
    
class CasupplyMarkAllocation(ListAPIView):
    @transaction.atomic    
    def post(self,request):
        try:
            candid = request.data.get("candidatecode")
            examcode=request.data.get("examcode")
            courseid = request.data.get("course")
            camarkorginal = request.data.get("ca_mark")
            esamarkorginal = request.data.get("esa_mark")
            semester = request.data.get("semester")
            pgmcode = candid[:3]
            exam = Examination.objects.filter(code=examcode).first()
            new_internal_mark = mark_encryption(camarkorginal)
            esamark = mark_encryption(esamarkorginal)
            decrypted_mark = mark_decrypt(new_internal_mark)

        # Check if the exam registration exists
            exam_reg=ExamRegistration.objects.filter(
                exam__code = examcode,
                student_semester__student_details__candidate_code=candid
                
                ).first()
            
            # Fetch the StudentSemesterCourse object (assumed based on course name)
            student_semester_course = StudentSemesterCourse.objects.filter(
                prgm_sem_course__course_id=courseid,
                prgm_sem_course__programme_semester__programme__code=pgmcode,
                prgm_sem_course__programme_semester__semester__title=semester,
                student_semester__student_details__candidate_code=candid
            ).first()

            internal_mark_type = ExamRegistrationTypeMaster.objects.filter(code=103).first()

            #For internal courses
            if student_semester_course.prgm_sem_course.course.course_type.id == 13 and camarkorginal != '':   
                stud_sem_int_mrk = StudentSemesterCourseInternalMark.objects.filter(student_semester_course=student_semester_course).first()
                stud_sem_int_mrk.old_internal = stud_sem_int_mrk.internal_mark
                stud_sem_int_mrk.internal_mark = new_internal_mark
                stud_sem_int_mrk.internal_mark_type = internal_mark_type
                stud_sem_int_mrk.updated_on = timezone.now()
                stud_sem_int_mrk.exam = exam
                stud_sem_int_mrk.save()

                exam_reg_course_mapper = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg,
                    exam_type = internal_mark_type,
                    student_semester_course = student_semester_course).first()
                
                if exam_reg_course_mapper:
                    exam_reg_course_mapper.status_id = PRESENT_STATE
                    exam_reg_course_mapper.updated_on=timezone.now()
                else :  
                    exam_reg_course_mapper = ExamRegistrationCourseMapper.objects.create(
                    exam_registration = exam_reg,
                    exam_type = internal_mark_type,
                    student_semester_course = student_semester_course,
                    comments="CA Supplementary Registration",
                    status_id = PRESENT_STATE,
                    created_on=timezone.now(),
                    created_by=request.user) 

                msg = 1
                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'msg':msg},
                status_code=status.HTTP_200_OK,
                template_name="casuppcorrected.html"
                )
            
            #Condition for checking whether ca or esa mark are empty
            elif camarkorginal == '' or esamarkorginal == '':
                msg = 2
                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'msg':msg},
                status_code=status.HTTP_200_OK,
                template_name="casuppcorrected.html"
                )

            #For other courses
            else:                                                 
                exam_center = ExaminationCenter.objects.get(
                        College=student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college
                        )


                coursecode = CourseMaster.objects.filter(
                    id=courseid,
                ).first()

                stud_sem_int_mrk = StudentSemesterCourseInternalMark.objects.filter(student_semester_course=student_semester_course).first()
                stud_sem_int_mrk.old_internal = stud_sem_int_mrk.internal_mark
                stud_sem_int_mrk.internal_mark = new_internal_mark
                stud_sem_int_mrk.internal_mark_type = internal_mark_type
                stud_sem_int_mrk.updated_on = timezone.now()
                stud_sem_int_mrk.exam = exam
                stud_sem_int_mrk.save()

                exam_reg_course_mapper = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg,
                    exam_type = internal_mark_type,
                    student_semester_course = student_semester_course).first()
                
                if exam_reg_course_mapper:
                    exam_reg_course_mapper.status_id = PRESENT_STATE
                    exam_reg_course_mapper.updated_on=timezone.now()
                else :  
                    exam_reg_course_mapper = ExamRegistrationCourseMapper.objects.create(
                    exam_registration = exam_reg,
                    exam_type = internal_mark_type,
                    student_semester_course = student_semester_course,
                    comments="CA Supplementary Registration",
                    status_id = PRESENT_STATE,
                    created_on=timezone.now(),
                    created_by=request.user)  
                
                student_programme = student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme
                
                reg_date_string = datetime.now().strftime("%Y%m%d%H%M%S")
                dfn_data = { "ccode":candid, "ecode":examcode, "cencode":exam_center.code, 
                                "crscode":coursecode.code, "pgmcode":student_programme.code, "datetime":reg_date_string }

                false_num = txt_encrypt(json.dumps(dfn_data))
                digital_false_num = DigitalFalseNumber.objects.filter(
                    exam_registration_course=exam_reg_course_mapper, 
                    ).first()
                
                if not digital_false_num:
                    digital_false_num = DigitalFalseNumber(
                        exam_registration_course=exam_reg_course_mapper, 
                        false_number=false_num, 
                        description="NA", 
                        comments='CA Supplementary',
                        created_on=timezone.now(),
                        created_by=request.user)
                    digital_false_num.save()
                
                stud_sem_int_mrk = StudentSemesterCourseInternalMark.objects.filter(student_semester_course=student_semester_course).first()
                stud_sem_int_mrk.old_internal = stud_sem_int_mrk.internal_mark
                stud_sem_int_mrk.internal_mark = new_internal_mark
                stud_sem_int_mrk.internal_mark_type = internal_mark_type
                stud_sem_int_mrk.updated_on = timezone.now()
                stud_sem_int_mrk.exam = exam
                stud_sem_int_mrk.save()
                
                false_number_mark = FalseNumberMark.objects.filter(
                    digital_false_no = digital_false_num,
                ).first()

                if false_number_mark:                

                    mark_copy = OldFalseNumberMarkCopy.objects.create(
                        digital_false_no = false_number_mark.digital_false_no,
                        pass_min_diff = false_number_mark.pass_min_diff,
                        qp_code = false_number_mark.qp_code,
                        mark = false_number_mark.mark,
                        result_status = false_number_mark.result_status,
                        student_semester_course = student_semester_course.id,
                        is_locked = false_number_mark.is_locked,
                        comments='CA Supplementary mark edit',
                        created_on=timezone.now(),
                        created_by=request.user)
                    mark_copy.save()

                    false_number_mark.mark = esamark
                    false_number_mark.save() 
                    # is_mark_copy_exist = FalseNumberMark.objects.filter(
                    #     digital_false_no = false_number_mark.digital_false_no).exists()
                
                    
                else :
                    false_number_mark = FalseNumberMark.objects.create(
                            digital_false_no = digital_false_num,
                            mark = esamark,
                            result_status = False,
                            is_locked = False,
                            comments='CA Supplementary mark edit',
                            created_on=timezone.now(),
                            created_by=request.user )
                

                
                msg=1


                
                return format_response(
                    True,
                    FETCH_SUCCESS_MSG,
                    data={'msg':msg},
                    status_code=status.HTTP_200_OK,
                    template_name="casupplementary.html"
                )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                "An error occurred while saving the mark.",
                {},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="casupplementary.html"
            )
              

class CasupplyExamRegistration(ListAPIView):
    @transaction.atomic    
    def post(self,request):
        try: 

            examcode=request.data.get("examcode")
            candid=request.data.get("candid")
            sem=request.data.get("sem")
            crsidmark=request.data.get("crsidmark")    
            student=User.objects.filter(username=candid).first() 
            #registering semester in exam registration
            exam_code=Examination.objects.get(code=examcode)
            #registering semester in exam registration
            can_sem=StudentSemester.objects.get(
                student_details__candidate_code=candid,
                colg_batch_prgm_sem__prgm_semester__semester__title=sem

            )

            exm_reg_exist=ExamRegistration.objects.filter(exam=exam_code,student_semester=can_sem)
            if exm_reg_exist.exists():
                msg=2
            else:            
                exm_reg=ExamRegistration.objects.create(
                    exam=exam_code,
                    student_semester=can_sem,
                    created_on=timezone.now(), 
                    created_by=student,
                    updated_on=timezone.now(),
                    status_id=HALLTICKET_PUBLISH_STATE 
                )

            
                #registering exam courses of candidate as notional and digital false number
                reg_sem_id=ExamRegistration.objects.get(id=exm_reg.id)
                exm_typ=ExamRegistrationTypeMaster.objects.get(id=3) #Supplementary Registration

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
                    created_by=student,
                    created_on=timezone.now()
                    )
                exam_registration_centre.save()

                #Registering exam courses and digital false number
                for i in crsidmark:
                    stu_sem_crs=StudentSemesterCourse.objects.get(
                        student_semester__student_details__candidate_code=candid,
                        prgm_sem_course__programme_semester__semester__title=sem,
                        prgm_sem_course_id=i['courseid']
                    )
                    # stu_sem_crs=StudentSemesterCourse.objects.get(prgm_sem_course_id=i['courseid'])
                    
                    course_code = stu_sem_crs.prgm_sem_course.course.code
                    exm_crs_reg=ExamRegistrationCourseMapper.objects.create(
                    exam_registration=reg_sem_id,
                    exam_type=exm_typ,
                    student_semester_course=stu_sem_crs,
                    status_id=PRESENT_STATE,
                    created_on=timezone.now(),
                    created_by=student,
                    )

                    dfn_data = { "ccode":candid, "ecode":examcode, "cencode":exam_center.code, 
                            "crscode":course_code, "pgmcode":student_programme.code, "datetime":reg_date_string }
                    false_num = txt_encrypt(json.dumps(dfn_data))
                    digital_false_num = DigitalFalseNumber(
                        exam_registration_course=exm_crs_reg, 
                        false_number=false_num, 
                        description="NA", 
                        comments='CA Supplementary Registration',
                        created_on=timezone.now(),
                        created_by=student)
                    digital_false_num.save()
                                
                msg=1
        except Exception as e:
            logger.error(e,exc_info=True)
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'msg':msg},
            status_code=status.HTTP_200_OK,
            template_name='casuppcorrected.html',
        )

class CaImprovement(ListAPIView):

    def get(self, request):
        try:
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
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