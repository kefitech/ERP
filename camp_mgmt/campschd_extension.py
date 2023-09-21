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


from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
class CampScheduleExtendAPI(ListAPIView):
    serializer_class = ChairmanlistAllocationSerializers
    def get(self,request):       
        try:
        
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            courseObj=CampScheduleCourse.objects.all()
            courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            collegedata = AffiliatedCollege.objects.all().order_by('code')
            collegeserializer = CollegeSerializer(collegedata,many=True)
            chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            chiefserializer = UserListSerializers(chiefuserObj,many=True)
            additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all()
            additionalserializer = UserListSerializers(additionaluserObj,many=True)
            group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            chiefObj = CampRoleAllocation.objects.filter(camp_group=group,status__label=PENDING).all() 
            mainlist=[]
            for i in chiefObj:
                scheduleid=i.id
                courseid=i.camp_course.exam_schedule.programme_semester_course.course.id
                coursename=i.camp_course.exam_schedule.programme_semester_course.course.name          
                a=i.camp_schedule.sub_camp.id
                additionalList=[]
                additionalObj=CampRoleAllocation.objects.filter(parent_id=scheduleid,status__label=PENDING).all()
                for j in additionalObj:
                    additional_name=j.camp_user.first_name
                    additionalList.append(additional_name)  
                scheduledict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_name":i.camp_schedule.sub_camp.name,"course_name":coursename,"course_id":courseid,"chief_examiner":i.camp_user.first_name,"additional_list":additionalList,"camp_rollallocation_id":scheduleid}
                mainlist.append(scheduledict)
            return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"camp_list":campserializer.data ,"course_list":courseserializer.data,"campdatas":campmasterserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/camschd_extension.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
class CampWiseExtendSubCampList(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            subcampmasterserializer=CampSubCampSerializers(subcamdata,many=True)
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')



class SubCampschdlList(APIView): #subcamp wise schedule list
    def get(self,request):
        try:
            jsondata = request.GET.get
            subcamp = jsondata('subcampdata')
            subcamdata=CampSchedule.objects.filter(Q(sub_camp=subcamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            campcouseserializer = CampSchDataSerializers(subcamdata,many=True)
            
            # campcouse = CampScheduleCourse.objects.filter(camp_schedule__in=subcamdata)
            
            # campcouseserializer = CampScheduleCourseSerializers(campcouse,many=True)
            collegedata = AffiliatedCollege.objects.all()
            collegeserializer = CollegeSerializer(collegedata,many=True)
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"couse":campcouseserializer.data,"collegedata":collegeserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class CampschdEndate(APIView): #subcamp wise schedule list
    def get(self,request):
        try:
            jsondata = request.GET.get
            campschdle = jsondata('campschdle')
            
            campschdobj=CampSchedule.objects.filter(id=campschdle).all()
            
            
            for camp_schedule in campschdobj:
                enddate=camp_schedule.end_date
                

            # campcouse = CampScheduleCourse.objects.filter(camp_schedule__in=subcamdata)
            
            # campcouseserializer = CampScheduleCourseSerializers(campcouse,many=True)
            
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"enddate":enddate},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class DateExtension(APIView):
    def post(self, request):
        try:
            jsondata = request.data
            campschdle = jsondata.get('campschdl')
            enddate = jsondata.get('extendate')
            
            
            
            # Get the CampSchedule object by ID
            camp_schedule = CampSchedule.objects.filter(id=campschdle).first()
            
            if camp_schedule:
                camp_schedule.end_date = enddate
                camp_schedule.save()
                

                return format_response(
                    True,
                    EXTEND_SUCCESS_MSG,
                    data={'message': 'Successfully updated end date'},  # You can provide a response message
                    status_code=status.HTTP_201_CREATED,
                    template_name='none'
                )
            else:
                return format_response(
                    False,
                    'Camp Schedule not found',
                    {},
                    status_code=status.HTTP_404_NOT_FOUND,
                    template_name='none'
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name='none'
            )