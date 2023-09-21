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

class ExamRegistrationReport(ListAPIView):  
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
                    # colg_addr = CollegeAddress.objects.filter(college=colg).first()
                    # print(colg_addr)
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='college_wise_exam_reg_report.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    def post(self, request):
        try:
            jsondata=request.data
            college_id=jsondata['college_id']
            exam_prg_sem=ExaminationCenterExamMapping.objects.filter(exam_center__College_id=college_id)
            exam_prg_em_ser=ExamRegistrationReportSerializer(exam_prg_sem,many=True)
            return format_response(True,"success",{"exam_prg_sem_ser":exam_prg_em_ser.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    


class DisExamCenter(ListAPIView):   
    def post(self,request):
        try:            
            jsondata = request.data
            distinct_id = jsondata['district_id']       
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

            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district_id=distinct_id).order_by('code')
     
            # college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
            college = CollegeSerializer(college_list,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'college_list':college.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

