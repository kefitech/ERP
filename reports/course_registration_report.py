from django.shortcuts import render
from util.models import *
from django.shortcuts import redirect, render
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
from river.utils.exceptions import RiverException  
from rest_framework import permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)


# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)

class CoursewiseStudentlist(ListAPIView):
    def get(self,request):
        colleges=AffiliatedCollege.objects.all()
        return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'college':colleges},status_code=status.HTTP_200_OK, template_name='exam-notification/notification.html') 
    def post(self,request):
        college_id=request.data.get('college_id')
        admission_year_id=request.data.get('admission_year')
        programme_id=request.data.get('programme_id')
        semester_id=request.data.get('semester_id')        
        course_id=request.data.get('course_id')
        prosem=ProgrammeSemester.objects.filter(programme=programme_id,semester=semester_id).first()
        collegedept=CollegeDepartment.objects.filter(college_id=college_id)
        collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
        batch=Batch.objects.filter(academic_year_id=admission_year_id)
        collbatch=CollegeBatchProgramme.objects.filter(batch__in=batch,college_programm__in=collegeprg)
        collbatchprgsem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__in=collbatch)
        procourssem=ProgrammeCourseSemester.objects.filter(programme_semester=prosem,course_id=course_id)
        stdsem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=collbatchprgsem)
        stdsemcours=StudentSemesterCourse.objects.filter(student_semester__in=stdsem,prgm_sem_course__in=procourssem)
        examregcours=ExamRegistrationCourseMapper.objects.filter(student_semester_course__in=stdsemcours)
        studentlist=[]
        for examreg in examregcours:
            userprofile=UserProfiles.objects.filter(user=examreg.student_semester_course.student_semester.student_details.student.user).first()
            studentdic={'candidate_code':examreg.student_semester_course.student_semester.student_details.candidate_code,'name':userprofile.full_name}
            studentlist.append(studentdic)
        return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'studentdetail':studentlist},status_code=status.HTTP_200_OK, template_name='exam-notification/notification.html')

class CollegewiseAdmissionyear(ListAPIView):
    def get(self, request):
        college_id=request.data.get('college_id')
        collegedept=CollegeDepartment.objects.filter(college_id=college_id)
        collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
        collegebatchprg=CollegeBatchProgramme.objects.filter(college_programm__in=collegeprg)
        admissionyearlist=[]
        for collbatch in collegebatchprg:
            admissionser=AdmissionYearSerializer(collbatch.batch.academic_year)
            admissionyearlist.append(admissionser.data)
        return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'admissionyear':admissionyearlist},status_code=status.HTTP_200_OK, template_name='exam-notification/notification.html')
    
class CollegewiseProgrammeList(ListAPIView):
    def get(self, request):
        college_id=request.data.get('college_id')
        admission_year_id=request.data.get('admission_year_id')
        collegedept=CollegeDepartment.objects.filter(college_id=college_id)
        collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
        collegebatchprg=CollegeBatchProgramme.objects.filter(college_programm__in=collegeprg,batch__in=Batch.objects.filter(academic_year_id=admission_year_id))
        Programmelist=[]
        for collbatch in collegebatchprg:
            programmeser=ProgrammeSerializers(collbatch.college_programm.programme)
            Programmelist.append(programmeser.data)
        return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'Programmelist':Programmelist},status_code=status.HTTP_200_OK, template_name='exam-notification/notification.html')
                    
class Semesterselect(ListAPIView):
    def get(self, request):
        try:
            programme_id = request.data.get('programme_id')
            scheme_id = request.data.get('scheme_id')
            sem_list=[]
            sem=ProgrammeSemester.objects.filter(programme=programme_id)
            for sem in sem:
                semester=SemesterMaster.objects.filter(id=sem.semester_id)
                for semester in semester:
                    sem_list.append(semester)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'semesters':sem_list},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')                
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class Programmesemwisecourselist(ListAPIView):
    def get(self, request):
        try:
            programme_id = request.data.get('programme_id')        
            semester_id=request.data.get('semester_id')        
            programme_semester_id=ProgrammeSemester.objects.filter(programme=programme_id,semester=semester_id).first()
            cours_list=[]
            prgsemcours=ProgrammeCourseSemester.objects.filter(programme_semester=programme_semester_id)
            for cours in prgsemcours:                
                cours_list.append(CourseMasterSerializer(cours.course).data)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'cours_list':cours_list},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')                
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
