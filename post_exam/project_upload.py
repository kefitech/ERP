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
from .serializers import*
logger=logging.getLogger(__name__)

#####Project Report Approval######
class ProjectReportDetails(ListAPIView):
    def get(self, request):
        try:
            jsondata=request.data
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                # print(subsectprg)
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)

            programme_type_serializer=ExamProgrammeTypeSerializer(prgm_type,many=True)

            return format_response(True,"success",{"prgtype":programme_type_serializer.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="dissertation_project_list.html")


class ProgrammeGroupList(ListAPIView):
    def post(self, request):
        try:
            prgmtype= request.data.get('prgmtype')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgmtype).order_by('programme__title')
            (subsectionprg.query)
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data

            prgm_type=request.data.get('prgmtype')
            prgm_group=request.data.get('prgmgroup')

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id__in=prgm_group,programme__programme_type_id__in=prgm_type).order_by('programme__title')

            prgm_cls=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_cls:
                    prgm_cls.append(subsectprg.programme.programme_class)
            programme_class_serializer=ExamProgrammeClassSerializer(prgm_cls,many=True)

            return format_response(True,"success",{"prgcls":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProgrammeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data

            prgm_type=request.data.get('prgmtype')
            prgm_group=request.data.get('prgmgroup')
            prgm_cls=request.data.get('prgmclass')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id__in=prgm_group,programme__programme_type_id__in=prgm_type,programme__programme_class_id__in=prgm_cls).order_by('programme__title')

            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm:
                    prgm.append(subsectprg.programme)
            programme=ProgrammeListSerializers(prgm,many=True)
            return format_response(True,"success",{"prgm":programme.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class CollegePrgm(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm=request.data.get('prgm')
            colgdata=CollegeProgramme.objects.filter(programme__id=prgm).order_by('college_department__college')
            college=ProgrammeWiseCollegeSerializer(colgdata,many=True)
            return format_response(True,"success",{"college":college.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProgrammeWiseSchemes(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('prgm')
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data

            data={
                "schemes":schemes,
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


class SemesterList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm=request.data.get('prgm')
            sem=ProgrammeSemester.objects.filter(programme__id=prgm).order_by('semester')
            semdata=ProgrammeSemesterExamSerializer(sem,many=True)
            return format_response(True,"success",{"semester":semdata.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')


class SchemeWiseExam(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm=jsondata.get('prgm')
            sem=jsondata.get('sem')
            scheme=jsondata.get('scheme')
            examdet=ExamProgrammeSemesterMapping.objects.filter(scheme__id=scheme,programme_semester__programme__id=prgm,programme_semester__semester__id=sem).order_by('exam')
            exam=ProgrammeSemesterSchemeExamSerializer(examdet,many=True)
            return format_response(True,"success",{"exam":exam.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProjectUploadStudentList(APIView):
    def post(self, request):
        try:
            user = request.user
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')
            exam_id= request.data.get('exam_id')
            college= request.data.get('college')
            coll=AffiliatedCollege.objects.filter(id=college).first()

            student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(exam_registration__exam_id=exam_id).all()#,
            student_details=[]
            for student_prjct in student_project_upload_list:
                student_semester=student_prjct.exam_registration.student_semester
                student_detail = student_semester.student_details
                full_name = UserProfiles.objects.filter(user=student_detail.student.user).first().full_name
                student_name=full_name
                candidate_code = student_detail.candidate_code
                upload_status=student_prjct.status.label
                project_url=student_prjct.file_url
                upload_date=student_prjct.created_on.strftime("%d-%m-%Y")
                upl_comments=student_prjct.comments if student_prjct.comments else "NA"


                student_details.append({'student_semester_id': student_semester.id, 'student_name': student_name, 'candidate_code': candidate_code,"status":upload_status,"file_path":project_url,'upload_id':student_prjct.id,"date_of_upload":upload_date,'remarks':upl_comments})
            student_details.sort(key=lambda x:str(x.get("candidate_code")))
            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectStudentDetailsView(APIView):
    def post(self, request):
        try:
            user = request.user
            upload_id = request.data.get('upload_id')
            prgm = request.data.get('prgm')
            sem = request.data.get('sem')
            exam = request.data.get('exam')


            student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(id=upload_id).all()
            prgrmme=Programme.objects.filter(id=prgm).first()
            examination=Examination.objects.filter(id=exam).first()
            semester=SemesterMaster.objects.filter(id=sem).first()
            ctype=CourseTypeMaster.objects.filter(code__in=PROJECT_COURSE_CODE).first()
            cour=ProgrammeCourseSemester.objects.filter(programme_semester__programme__id=prgm,programme_semester__semester__id=sem,course__course_type__id=ctype.id).last()
            course_code=cour.course.code
            course_title=cour.course.title

            student_details=[]
            for std_prjct in student_project_upload_list:
                student_semester=std_prjct.exam_registration.student_semester
                student_detail = student_semester.student_details
                user_prof= UserProfiles.objects.filter(user=student_detail.student.user).first()
                student_name=user_prof.full_name
                photo=user_prof.photo_url
                candidate_code = student_detail.candidate_code
                student_details.append({ 'student_name': student_name, 'candidate_code': candidate_code,'upload_id':std_prjct.id,"prgm_code":prgrmme.code,"sem":semester.title,"prgm_name":prgrmme.title,"exam_name":examination.title,"course_code":course_code,"course_title":course_title,"exam_code":examination.code})#"course":cou.course.title,

            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')

        except Exception as e:
            #print(e)
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectReportEndorsementUniversity(APIView):
    def post(self, request):
        try:
            user = request.user
            upload_id = request.data.get('upload_id')
            type=request.data.get('action')
            upl_comments=request.data.get('comments')

            if type=="A":
                student_project_upload_list=DissertationUploadStatus.objects.filter(id=upload_id).first()

                student_project_upload_list.updated_on=timezone.now()
                student_project_upload_list.comments=upl_comments
                student_project_upload_list.updated_by=user
                student_project_upload_list.status_id=ACTIVE_STATE

                student_project_upload_list.save()
                return format_response(True,PROJECT_REPORT_APPR_MSG,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')
            elif type=="R":
                student_project_upload_list=DissertationUploadStatus.objects.filter(id=upload_id).first()
                student_project_upload_list.updated_on=timezone.now()
                student_project_upload_list.comments=upl_comments
                student_project_upload_list.updated_by=user
                student_project_upload_list.status_id=REVERT_STATE
                student_project_upload_list.save()
                return format_response(True,PROJECT_REPORT_RJCT_MSG,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')
            return format_response(False,BAD_GATEWAY,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectStudentDetailsViewUni(APIView):
    def post(self, request):
        try:
            user = request.user
            upload_id = request.data.get('upload_id')


            student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(id=upload_id).all()


            student_details=[]
            for std_prjct in student_project_upload_list:

                student_semester=std_prjct.exam_registration.student_semester
                student_detail = student_semester.student_details
                full_name = UserProfiles.objects.filter(user=student_detail.student.user).first().full_name
                student_name=full_name
                candidate_code = student_detail.candidate_code
                upload_status=std_prjct.status.label
                #project_url="http://portal2.uat:8000"+std_prjct.file_url
                project_url=base_url_portal+std_prjct.file_url
                upload_date=std_prjct.created_on.strftime("%d-%m-%Y")
                upl_comments=std_prjct.comments if std_prjct.comments else "NA"

                student_details.append({'student_semester_id': student_semester.id, 'student_name': student_name, 'candidate_code': candidate_code,"status":upload_status,"file_path":project_url,'upload_id':std_prjct.id,"date_of_upload":upload_date,'remarks':upl_comments})


            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details},status_code=status.HTTP_200_OK, template_name='diss_project_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)
