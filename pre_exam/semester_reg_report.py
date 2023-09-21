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
from river.models import State
from river.utils.exceptions import RiverException   
import logging,traceback
from logging import *
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
# from django.filters import rest_framework as filters

from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from iteration_utilities import unique_everseen #for remove dict
logger=logging.getLogger(__name__)
from datetime import datetime
from .serializers import *




class DistrictsListView(APIView):
     def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()  
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college
                    district_list.append(colg.district.id)
            final_list = list(dict.fromkeys(district_list))
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='college_wise_sem_reg_count.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='college_wise_sem_reg_count_erp.html')


class DistrictCollegeMapping(APIView):
    def get(self,request):
      try:
        distict_id= request.GET['district_id']
        staffbase=StaffBase.objects.filter(user=request.user).first()   
        staffsection=StaffSection.objects.filter(staff=staffbase)
        subsection=[]
        for  subsect in staffsection:
            subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college.id
                    district_list.append(colg)       
            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district=distict_id).order_by('code')
            college = CollegeSerializer(college_list,many=True)      
        return format_response(True,FETCH_SUCCESS_MSG,data={"clglist":college.data},status_code=status.HTTP_201_CREATED,template_name='college_wise_sem_reg_count_erp.html')
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='college_wise_sem_reg_count_erp.html')
                

class CollegeProgrammeMapping(APIView):
    def get(self,request):
      try:
        college_id= request.GET['college_id']
        collegedept=CollegeDepartment.objects.filter(college_id=college_id)
        collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
        collegebatchprg=CollegeBatchProgramme.objects.filter(college_programm__in=collegeprg)
        Programmelist=[]
        for collbatch in collegebatchprg:
            programmeser=ProgrammeClassSerializers(collbatch.college_programm.programme)
            Programmelist.append(programmeser.data)
        return format_response(True,FETCH_SUCCESS_MSG,data={"prglist":Programmelist},status_code=status.HTTP_201_CREATED,template_name='college_wise_sem_reg_count_erp.html')
      except Exception as e:
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='college_wise_sem_reg_count_erp.html')


class ProgrammeYearSemesterMapping(APIView):
  def post(self,request):
      try:
        jsondata = request.data
        college_id = jsondata['collegeid']
        prgm_id = jsondata['programme_id']
        clgprogramme=CollegeBatchProgramme.objects.filter(college_programm__college_department__college_id=college_id ,college_programm__programme__id=prgm_id)
        admissionyearlist=[]
        for collbatch in clgprogramme:
            admissionser=AdmissionYearSerializer(collbatch.batch.academic_year)
            admissionyearlist.append(admissionser.data)
        sem=ProgrammeSemester.objects.filter(programme=prgm_id)
        sem_list=[i.semester for i in sem]
        sem_ser=SemesterMasterSerializer(sem_list,many=True)
        return format_response(True,FETCH_SUCCESS_MSG,data={"adm_list":admissionyearlist,'semesters':sem_ser.data},status_code=status.HTTP_201_CREATED,template_name='college_wise_sem_reg_count_erp.html')
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='college_wise_sem_reg_count_erp.html')
                


class CollegeWiseSemesterRegistrationCount(APIView):
  def post(self, request):
        try:
            jsondata=request.data
            college_id = jsondata['clg_id']
            prg_id=jsondata['prg_id']
            semester_id=jsondata['sem_id']
            admission_year=jsondata['year_id']
            semregenabled=StudentSemester.objects.filter(colg_batch_prgm_sem__prgm_semester__programme_id=prg_id,
            colg_batch_prgm_sem__prgm_semester__semester_id=semester_id, student_details__admission_year_id=admission_year,
            colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id= college_id).count()
            principalapproved=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id= college_id,
            student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prg_id,
            student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester_id,
            student_semester__student_details__admission_year_id=admission_year,status_id=STATE_ACTIVE).count()
            hodapproved=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id= college_id,student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prg_id,student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester_id, student_semester__student_details__admission_year_id=admission_year,status_id__in=(STATE_ACTIVE,HOD_APPROVED)).count()
            lectureapproved=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id= college_id,student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prg_id,student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester_id, student_semester__student_details__admission_year_id=admission_year,status_id__in=(LECTURE_APPROVED,HOD_APPROVED,STATE_ACTIVE)).count()
            registrationintiated=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id= college_id,student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prg_id,student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester_id, student_semester__student_details__admission_year_id=admission_year).count()
            return format_response(True,"success",data={'principalapproved':principalapproved,'hodapproved':hodapproved,'lectureapproved':lectureapproved,'registrationinitiated':registrationintiated,'semregcompleted':principalapproved,'semesterenabled':semregenabled},status_code=status.HTTP_201_CREATED,template_name='college_wise_sem_reg_count_erp.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='college_wise_sem_reg_count_erp.html')    























