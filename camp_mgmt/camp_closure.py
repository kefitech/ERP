#Api for University Management
from academic import course
from ast import And
from re import T
from scrutiny.serializers import ExaminationScheduleCourseSerializer
from django.shortcuts import render, redirect
from util.models import *
from util.serializers import *
from camp_mgmt.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from datetime import datetime as dt
from rest_framework import generics
import datetime
from datetime import datetime

from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
from django.contrib import auth
from django.contrib.auth.models import User,Group
from iteration_utilities import unique_everseen
from django.http import HttpResponseRedirect
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
from django.db import transaction  
import logging,traceback
from logging import *
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from django_filters import rest_framework as filters
from datetime import date


from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
#================================================================================#
#                     CAMP Closure API START                                    #
#================================================================================# 
class CampClosureManagementNew(ListAPIView):
    def get(self,request):       
        try:
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            return format_response(
                True,
                CAMP_EXAMINER_FETCH_SUCCESS_MSG,
                data={
                   "campdatas":campmasterserializer.data,
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/assign_examiner/campclosure.html',
                # template_name='camp_management/examiners_pool/examiners_pool_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class CampClosureSubCampList(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            subcampmasterserializer=CampSubCampFilterSerializers(subcamdata,many=True)
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_examiner/camp_closure_new.html')
class CampClosureSubCampCourseList(APIView): #subcamp wise schedule list
    def get(self,request):
        try:
            jsondata = request.GET.get
            subcamp = jsondata('subcampdata')
            subcamdata=CampSchedule.objects.filter(Q(sub_camp=subcamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            campcouseserializer = CampSchDataSerializers(subcamdata,many=True)
            collegedata = AffiliatedCollege.objects.all()
            collegeserializer = CollegeSerializer(collegedata,many=True)
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"couse":campcouseserializer.data,"collegedata":collegeserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_examiner/camp_closure_new.html')
class CampClosureFunction(APIView):
    def post(self,request):
        try:

            camp_schedule_id=request.POST.get("camp_schedule_id")
            camp_schedule_obj=CampSchedule.objects.get(id=camp_schedule_id)
            sub_camp_mster=SubCampMaster.objects.filter(id=camp_schedule_obj.sub_camp.id).first()
            if sub_camp_mster.camp_closure !="closed":
                sub_camp_mster.camp_closure="closed"
                sub_camp_mster.save()
                msg="Camp Successfully Concluded"
                return format_response(True,msg,data={},status_code=status.HTTP_201_CREATED,template_name='none')
            else:
                msg="This camp is already closed"
                return format_response(False,msg,data={},status_code=status.HTTP_200_OK,template_name='none')


        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_examiner/camp_closure_new.html')
class CamReopenFunction(APIView):
    def post(self,request):
        try:
            camp_schedule_id=request.POST.get("camp_schedule_id")
            camp_schedule_obj=CampSchedule.objects.get(id=camp_schedule_id)
            sub_camp_mster=SubCampMaster.objects.filter(id=camp_schedule_obj.sub_camp.id).first()
            if sub_camp_mster.camp_closure not in ["reopen", None]:
                sub_camp_mster.camp_closure="reopen"
                sub_camp_mster.save()
                msg="Camp Successfully Reopened"
                return format_response(True,msg,data={},status_code=status.HTTP_201_CREATED,template_name='none')
            else:
                if sub_camp_mster.camp_closure is None:
                    msg="This camp is not closed"
                else:
                    msg="This camp is already reopened"
                return format_response(False,msg,data={},status_code=status.HTTP_200_OK,template_name='none')
     
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_examiner/camp_closure_new.html')
