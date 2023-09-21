import ast
#from asyncio.windows_events import NULL
import string
#from tkinter import Label
from venv import create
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
from datetime import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
import json
import pandas
from rest_framework.parsers import MultiPartParser
import csv, io
from django.shortcuts import render
from django import forms
from django.contrib.auth.models import User,Group

from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
from .serializers import *
from academic.serializers import *
from user_mnt.serializers import *
logger=logging.getLogger(__name__)

def mark_decrypt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
    f = Fernet(private_key.encode())
    decrypted_mark = f.decrypt(
        (str(data[2 : len(data) - 1]).encode())
    ).decode()
    return decrypted_mark

#####Open_Course-mark-list######

##########################################################################################################################
#--------------------------API to list prgm type and group in open course list view--------------------------------------#
##########################################################################################################################

class OpenCourseMarkListView(ListAPIView):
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
            subsectionprg1=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgm_type).order_by('programme__id')
            prgm_grp=[]
            for subsectprg in subsectionprg1:
                prgm_grp.append(subsectprg.programme)
            program_group_data =  ProgrammeTypeGroupMasterSerializers(prgm_grp,many=True).data
            program_group_data  = list(unique_everseen(program_group_data))
            return format_response(True,FETCH_SUCCESS_MSG,data={"prgmgrouptype":program_group_data},status_code=status.HTTP_201_CREATED,template_name='open_course_mark_list_view.html')
           
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')

##########################################################################################################################
#-------------------------------------API to list prgm in open course list view------------------------------------------#
##########################################################################################################################

class OpenCourseMarkListProgrammeView(APIView):
    def post(self,request):
        try:
            prgm_type_id=request.data.get('prgm_type_id')
            prgm_grp_id=request.data.get('prgm_grp_id')
            prgm=Programme.objects.filter(programme_type_id=prgm_type_id,programme_group_id=prgm_grp_id).all().order_by('programme_class__title')
            programme=ProgrammeandclassMasterSerializer(prgm,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={"programme":programme.data},status_code=status.HTTP_200_OK,
            template_name='open_course_mark_list_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')
        
##########################################################################################################################
#-------------------------------------API to list admission year in open course list view--------------------------------#
##########################################################################################################################

class OpenCourseMarkListAdmissionYearView(APIView):
    def post(self,request):
        try:
            prgm_id= request.data['prgm_id']
            obj_data = UniversityRegulationSchemeProgramme.objects.filter(programme = prgm_id).all()  
            scheme_list=[]  
            for i in obj_data:
                if i.scheme_id not in scheme_list:
                    scheme_list.append(i.scheme_id)
            schemesyallabus=SchemeSyllabusYear.objects.filter(scheme_id__in=scheme_list).distinct('admission_year')
            admissionyearlist=[]
            for adm in schemesyallabus:
                admser=AdmissionYearSerializer(adm.admission_year)
                admissionyearlist.append(admser.data)
            return format_response(True,FETCH_SUCCESS_MSG,data={"adm_list":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='open_course_mark_list_view.html')
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')

##########################################################################################################################
#-------------------------------------API to list semester in open course list view--------------------------------#
##########################################################################################################################
   
class OpenCourseMarkListSemesterView(APIView):
    def post(self,request):
        try:
            prgm_id= request.data['prgm_id']
            prgm_sem = ProgrammeSemester.objects.filter(programme=prgm_id).all().order_by('semester')
            serialized_data = ProgrammeSemesterExamAddSerializer(prgm_sem,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={"sem_list":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='open_course_mark_list_view.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')
        

##########################################################################################################################
#-------------------------------------API to list exam in open course list view--------------------------------#
##########################################################################################################################

class OpenCourseMarkListExamView(APIView):
    def post(self,request):
        try:
            prgm_id= request.data['prgm_id']
            sem_id = request.data['sem_id']
            prgm_sem = ProgrammeSemester.objects.filter(programme__id=prgm_id,semester__id=sem_id).first()
            prgm_sem_exam=ExamProgrammeSemesterMapping.objects.filter(programme_semester=prgm_sem).all()
            examid_list=[]
            for i in prgm_sem_exam:
                examid_list.append(i.exam.id)
            exams=Examination.objects.filter(id__in=(examid_list)).all().values('id','title','code')
            return format_response(True,FETCH_SUCCESS_MSG,data={"exams":exams},status_code=status.HTTP_201_CREATED,template_name='open_course_mark_list_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')


##########################################################################################################################
#---------------------------------API to list colleges in open course list view------------------------------------------#
##########################################################################################################################

class OpenCourseMarkListCollegeView(APIView):
    def post(self,request):
        try:
            exam_id= request.data['exam_id']
            examcentermap=ExaminationCenterExamMapping.objects.filter(exam__id=exam_id).all()
            prgm_id= request.data['prgm_id']
            adm_year=request.data['adm_year']
            semester=request.data['semester']
            collegedetails=[]
            examcenterlist=[]
            for obj in examcentermap:
                examcenterlist.append(obj.exam_center.id)
            examcenters=ExaminationCenter.objects.filter(id__in=examcenterlist).all()
            serialized_data = ExaminationCenterDateSerializer(examcenters,many=True)
            data= serialized_data.data 
            for i in data:
                id=i["id"]
                name=i["name"]
                code=i["code"]
                college_id=i["collegeid"]
                collegename=i["collegename"]
                clgcourse=CollegeProgrammeCourse.objects.filter(colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=college_id,prgm_cors_sem__course__course_type__code=OPEN_COURSE_CODE).all().values_list('id')
                scheduledateobj=OpenCourseMarkEntryScheduleDate.objects.filter(colg_batch_cors__id__in=clgcourse).all()
                scheduledateidlist=[]
                for i in scheduledateobj:
                    scheduledateidlist.append(i.id)
                dateobj=OpenCourseMarkEntryStatus.objects.filter(open_crs_sch_date__id__in=scheduledateidlist).first()
                if dateobj:
                    date=dateobj.updated_on
                    date_string = date.date().isoformat()
                else:
                    date_string="NA"
                
                
                collegedetails.append({"id":id,"name":name,"code":code,"college_id":college_id,"collegename":collegename,"date":date_string})
            
            
            return format_response(True,FETCH_SUCCESS_MSG,data={"college":collegedetails},status_code=status.HTTP_201_CREATED,template_name='open_course_mark_list_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')
        
##########################################################################################################################
#----------------------------------API to list students and marks in open course list view-------------------------------#
##########################################################################################################################


class OpenCourseMarkListStudentView(APIView):
    def post(self,request):
        try:
            flag=True
            prgm_id= request.data['prgm_id']
            adm_year=request.data['adm_year']
            semester=request.data['semester']
            clg_id=request.data['clg_id']
            college=AffiliatedCollege.objects.filter(id=clg_id).first()
            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(
                college_batch_prgm__college_programm__programme__id=prgm_id,
                college_batch_prgm__college_programm__college_department__college=college,
                prgm_semester__semester__id=semester,
                college_batch_prgm__batch__academic_year__id =adm_year
            ).first()
            student_semesters_registrations=SemesterRegistrationStatus.objects.select_related('student_semester','student_semester__colg_batch_prgm_sem','student_semester__student_details','student_semester__student_details__student','student_semester__student_details__student__user').filter(student_semester__colg_batch_prgm_sem=colg_batch_prgm_sem,student_semester__student_details__admission_year__id = adm_year).all()
            student_details=[]
            for student_semesters_registration in student_semesters_registrations:
                student_semester=student_semesters_registration.student_semester
                student_detail = student_semester.student_details
                student_name=student_detail.student.user.student_image.first().full_name
                candidate_code = student_detail.candidate_code
                std_sem_courses = StudentSemesterCourse.objects.filter(student_semester=student_semester,prgm_sem_course__course__course_type__code=OPEN_COURSE_CODE)
                if std_sem_courses:
                    for std_sem_course in std_sem_courses:
                        std_sem_course_id=std_sem_course.id
                        course_id = std_sem_course.prgm_sem_course.course.id
                        coursemaxvalobj = CourseParamsValue.objects.filter(course__id=course_id,course_parms_programme_type__course_parms__code=MAX_ESA_COURSE_PARAM_CODE).first()

                        maxvalue=coursemaxvalobj.course_parmas_value
                                              
                        markobj = StudentOpenCourseMark.objects.filter(student_semester_course__id = std_sem_course_id).first()
                        if markobj:
                            mark = markobj.mark
                            with open ("pvt_key_me.pem", "r") as privatefile:
                                private_key = privatefile.read()
                            f = Fernet(private_key.encode())
                            mark = f.decrypt((str(mark[2:len(mark)-1]).encode())).decode()
                        else:
                            mark = 'NA'
                        course_id = std_sem_course.prgm_sem_course.course.id
                        course_name = std_sem_course.prgm_sem_course.course.name
                        course_code = std_sem_course.prgm_sem_course.course.code
                    student_details.append({'student_semester_id': student_semester.id, 'student_name': student_name, 'candidate_code': candidate_code, 'course_id': course_id, 'course_name': course_name,'std_sem_course_id':std_sem_course_id,'course_code':course_code,'mark':mark,'maximum_mark':maxvalue})
                    
                else:
                    flag=False
            if flag==False:
                print("NO data")    
            student_details.sort(key=lambda x:str(x.get("candidate_code")))
            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details, 'programme_id': prgm_id, 'semester_id': semester, 'admissionyear_id': adm_year},status_code=status.HTTP_200_OK, template_name='open_course_mark_hod_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='open_course_mark_list_view.html')
        
    