import datetime
import json
import logging
import traceback
from datetime import datetime
from re import template
from datetime import timedelta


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
class CaSupplementaryscheme(ListAPIView):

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
            print("////////",admissionyearlist)
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"adm_list": admissionyearlist},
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
            return format_response(
                True,
                EXAM_FETCH_SUCCESS_MSG,
                data={
                    "course": srzlr_data,
                    "colg_batch_prgm": CollegeBatchProgrammeobj.id,
                    "prgmsem_id": ProgrammeSemesterobj.id,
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
            print("///////",course_id)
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
            print("////////",stud_sem_id)
            course_id=jsondata("courseid")
            student_semesters = StudentSemester.objects.filter(
                id=stud_sem_id
            ).first()
            user=User.objects.filter(id=student_semesters.student_details.student.user_id).first()
            candicode=user.username
            UserProfilesobj=UserProfiles.objects.filter(user=user).first()
            fullname=UserProfilesobj.full_name
            programme_semester=student_semesters.colg_batch_prgm_sem.prgm_semester
            print("222222222",programme_semester)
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
            print("/////////",puposeid)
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
