from multiprocessing import managers
from django.shortcuts import render
from util.models import *
from django.shortcuts import redirect, render
from util.serializers import *
from .serializers import *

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



class ClgwiseExamRegApprovalCount(ListAPIView):
    def get(self,request):
        try:
            staffobj=StaffBase.objects.filter(user=request.user).first()
            stfsecobj=StaffSection.objects.filter(staff=staffobj)
            for st in stfsecobj:
                sspgmobj=SubsectionProgramme.objects.filter(sub_section=st.sub_section)
            district_list = []
            for pgm in  sspgmobj:
                clgpgmobj=CollegeProgramme.objects.filter(programme=pgm.programme)
                for colg_dept in clgpgmobj:
                    colg = colg_dept.college_department.college
                    dt=colg.district.id
                    district_list.append(dt)
            district = District.objects.filter(id__in=district_list).distinct('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,"success",{"dist_data":serializer_class.data},status_code=status.HTTP_200_OK,template_name="college_wise_exam_reg_approval_count_erp.html") 
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST)
    def post(self,request):
        try:
            jsondata=request.data
            college_id=jsondata['cid']
            exam_prg_sem_data=ExaminationCenterExamMapping.objects.filter(exam_center__College_id=college_id)
            exam_prg_em_ser_data=ExamRegistrationApprovalReportSerializer(exam_prg_sem_data,many=True)
            return format_response(True,"success",{"exam_regapvl_report":exam_prg_em_ser_data.data},status_code=status.HTTP_200_OK,template_name="college_wise_exam_reg_approval_count_erp.html")
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST)





class CollegeList(ListAPIView):
    def post(self,request):
        try:
            jsondata=request.data
            dsid=jsondata['d_data']
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college.id    
                    district_list.append(colg)       
            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district_id=dsid).order_by('code')
            CollegeSerializer=AffiliatedCollegeSerializer(college_list,many=True)
            serializerclg_data = sorted(CollegeSerializer.data, key=lambda k: k['code'])
            return format_response(True,"success",{"clg_data":serializerclg_data},status_code=status.HTTP_200_OK,template_name="college_wise_exam_reg_approval_count_erp.html") 
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST)