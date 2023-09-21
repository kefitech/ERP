from django.shortcuts import render
from util.models import *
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
import random
from river.models import State
from river.utils.exceptions import RiverException   
import logging,traceback
from logging import *
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django_filters.rest_framework import DjangoFilterBackend
# from django.filters import rest_framework as filters

from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from iteration_utilities import unique_everseen #for remove dict
logger=logging.getLogger(__name__)
from datetime import datetime
from .serializers import *

class AbsenteeStatementView(ListAPIView):
    permission_classes = (AllowAny,)
    def get(self, request):
        # collgetype=CollegeTypeMaster.objects.all()
        staffbase=StaffBase.objects.filter(user=request.user).first()   
        staffsection=StaffSection.objects.filter(staff=staffbase)
        subsection=[]
        for  subsect in staffsection:
            subsection.append(subsect.sub_section)
        collegetype_list = []
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
        for subsectprg in subsectionprg:
            prgm_obj = subsectprg.programme
            colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
            for colg_dept in colg_prgm:
                colg = colg_dept.college_department.college
                # colg_addr = CollegeAddress.objects.filter(college=colg).first()
                collegetype_list.append(colg.college_type.id)

            
            final_list = list(dict.fromkeys(collegetype_list))
            
            collegetype = CollegeTypeMaster.objects.filter(id__in=final_list).order_by('id')

        return format_response(True,"success",data={'collgetype':collegetype},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')

    def post(self,request):
      try:
        stud_id_list = []
        exam_id = request.data['exam_id']        
        exam_center_id = request.data['college']
        prg_sem_cours = request.data['programme_semester_course_id']
        collgetype=CollegeTypeMaster.objects.all()
        exam_reg = ExamRegistration.objects.filter(exam_id = exam_id,status_id=HALLTICKET_PUBLISH_STATE)        
        exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=exam_center_id).order_by('exam_registration__student_semester__student_details__candidate_code')
        stud_cour_sem = StudentSemesterCourse.objects.filter(prgm_sem_course = prg_sem_cours).exclude(exam_reg_typ_id=NOTATIONAL_REGISTRATION).all()
        for i in exam_cener:
            reg_id = i.exam_registration.id
            exam_centr_cours = ExamRegistrationCourseMapper.objects.filter(exam_registration =reg_id,student_semester_course__in = stud_cour_sem)
            for j in exam_centr_cours:
                reg = j.exam_registration.id
                serialized_data = AbsenteeStmntExamRegistrationSerializerNew(j)
                stud_id_list.append({"stud_data":serialized_data.data})
        return format_response(True,{},data={"stud":stud_id_list},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')
      except Exception as e:
        collgetype=CollegeTypeMaster.objects.all()
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{'collgetype':collgetype},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class ExamcenterList(ListAPIView):
  def get(self,request):        
        jsondata = request.GET.get
        collgetype_id = jsondata('collegetype')
        staffbase=StaffBase.objects.filter(user=request.user).first()   
        staffsection=StaffSection.objects.filter(staff=staffbase)
        subsection=[]
        for  subsect in staffsection:
            subsection.append(subsect.sub_section)
        colg_list = []
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
        for subsectprg in subsectionprg:
            prgm_obj = subsectprg.programme
            colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
            for colg_dept in colg_prgm:
                colg = colg_dept.college_department.college.id
                colg_list.append(colg)
        college_list=AffiliatedCollege.objects.filter(id__in=colg_list,college_type=collgetype_id).all()   
        exam_center=ExaminationCenter.objects.filter(College__in=college_list).all()
        # exam_center=ExaminationCenter.objects.filter(College_id__in=AffiliatedCollege.objects.filter(college_type=collgetype_id).all()).all()
        examcenterser=ExaminationCenterListSerializer(exam_center,many=True)
        return format_response(True,"success",data={'exam_center':examcenterser.data},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')

        
class Examinationlist(ListAPIView):
      def get(self,request):
          flag=False
          jsondata = request.GET.get
          examcenter_id = jsondata('examcenterid')
          exam_list=[]
          exam_cent_maping = ExaminationCenterExamMapping.objects.filter(exam_center=examcenter_id).distinct('exam')
          for abs in exam_cent_maping:
                exam=Examination.objects.filter(id=abs.exam_id,status_id=ACTIVE_STATE)
                examser=ExaminationSerializer(exam,many=True)
                exam_list.append(examser.data)
          if not exam_list:
                flag=True
          return format_response(True,"success",data={'exam':exam_list,'flag':flag},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')

class CourseList(ListAPIView):
  def get(self,request):          
      flag=False
      jsondata = request.GET.get
      exam_id = jsondata('examination')
      course=[]
      absreport=AbsenteeStatementReport.objects.filter(exam_id=exam_id).first()
      if absreport:
        flag=True
      absreport=AbsenteeStatementReport.objects.filter(exam=exam_id).distinct('programme_course_semester')
      for abs in absreport:
        prgsem=ProgrammeCourseSemester.objects.filter(id=abs.programme_course_semester_id)
        prgsemserializer=PrgramCourseSerializers(prgsem,many=True)
        course.append(prgsemserializer.data)            
      return format_response(True,"success",data={'course':course,'flag':flag},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')

class AbsenteeList(ListAPIView):
      def get(self,request):          
        return format_response(True,"success",data={},status_code=status.HTTP_201_CREATED,template_name='absentee_list.html')
      def post(self,request):
        date = request.POST.get('exam_date')      
        exam_schedule=ExaminationSchedule.objects.filter(start_date__contains=date)
        programme_semester_course_list=[]
        for i in exam_schedule:
              programme_semester_course_list.append(i.programme_semester_course.id)
        abs_report=AbsenteeStatementReport.objects.filter(programme_course_semester_id__in=programme_semester_course_list).order_by('exam_center__code')
        abs_ser=AbsenteeListSerializer(abs_report,many=True)
        return format_response(True,"success",data={'abslist':abs_ser.data},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')


class AbsenteeStatementListNew(ListAPIView):
    def get(self,request):  
        prg_type_obj=ProgrammeTypeMaster.objects.all()
        prg_type_ser=ProgrammeTypeMasterSerializer(prg_type_obj,many=True)
        return format_response(True,"success",data={"prg_type_ser":prg_type_ser.data,},status_code=status.HTTP_201_CREATED,template_name='absentee_statement_erp.html')
    def post(self,request):
      try:
          exam_id = request.POST.get('exam_id')      
          exam_schedule=ExaminationSchedule.objects.filter(exam_id=exam_id)
          programme_semester_course_list=[]
          for i in exam_schedule:
                programme_semester_course_list.append(i.programme_semester_course.id)
          abs_report=AbsenteeStatementReport.objects.filter(programme_course_semester_id__in=programme_semester_course_list,exam_id=exam_id).order_by('exam_center__code')
          abs_ser=AbsenteeReportListSerializer(abs_report,many=True)
          return format_response(True,"success",data={'abslist':abs_ser.data},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class ExaminationlistNew(ListAPIView):
    def get(self,request):
        flag=False
        jsondata = request.GET.get
        prg = jsondata('prg')
        sem = jsondata('sem')
        exam_list=[]
        exam_id = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=prg,programme_semester__semester_id=sem).values_list('exam_id',flat=True)
        absentee_stmt=AbsenteeStatementReport.objects.filter(exam_id__in=exam_id).distinct('exam')
        for abs in absentee_stmt:
              exam=Examination.objects.filter(id=abs.exam_id,status_id=ACTIVE_STATE).first()
              examser=ExaminationSerializer(exam)
              exam_list.append(examser.data)
        return format_response(True,"success",data={'exam':exam_list},status_code=status.HTTP_201_CREATED,template_name='absentee_statement.html')
