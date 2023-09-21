from django.shortcuts import render
from django.utils.safestring import SafeText
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import serializers, status # basically sent back status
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
# from rest_framework.reverse import reverse
from river.utils.exceptions import RiverException   
from util import loggings

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
from django.core.exceptions import PermissionDenied
from rest_framework import permissions

class Teacherlist(ListAPIView):
    def get(self,request):
        jsondata = request.GET.get
        college = jsondata('college')
        group_id=jsondata('groupid')
        states=[ACTIVE_STATE,PENDING_STATE]
        try:
            flag=False
            examcenter=ExaminationCenter.objects.get(College_id=college)
            exam_center_id_list=[]
            group_id_list=[]
            csallo=ChiefSuperintendentAllocation.objects.filter(status_id__in=states)
            for cs in csallo:
                if cs.exam_center_id not in exam_center_id_list:
                        exam_center_id_list.append(cs.exam_center_id)
                if cs.group_id not in group_id_list:    
                        group_id_list.append(cs.group_id)
                if examcenter.id in exam_center_id_list and int(group_id)  in group_id_list:
                    flag=True

            collegeteacher=CollegeTeacher.objects.filter(college_id=college).all()
            collse=CollegeTeacherSerializer(collegeteacher,many=True)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'teachers_list':collse.data,'Flag':flag},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)    
        
class Districtlist(ListAPIView):
    def get(self,request):  
        try:
            cheifsupt=ChiefSuperintendentAllocation.objects.all().order_by('-id')[:10]
            cheifsuptser=ChiefSuperintendentAllocationSerializer(cheifsupt,many=True)
            grp=Group.objects.filter(name__in=['assistant chief superintendent','Chief Suprentendant'])
            colleges=AffiliatedCollege.objects.all()
            district_list=[]
            for coll in colleges:            
                if coll.district not in district_list:
                    district_list.append(coll.district)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'district':district_list,'suptlist':cheifsuptser.data,'group':grp},template_name='cs_allocation.html',status_code=status.HTTP_200_OK)



        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)    




class Districtwiseexamcenter(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            distinct_id = jsondata('district')
            college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
            exam_center=ExaminationCenter.objects.filter(College_id__in=AffiliatedCollege.objects.filter(district=distinct_id).all()).all()
            examcenterser=ExaminationCenterSerializer(exam_center,many=True)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'examcenter':examcenterser.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)    

class Cheifsuptallocation(ListAPIView):
    def post(self,request):
        try:
            created_by=request.user
            jsondata=request.data
            allolist=jsondata.get('allolist')
            listd=json.loads(allolist)
            for i in listd:
                examcenter_id=i.get('examcenter_id')
                examcenterid=int(examcenter_id)
                user_id=i.get('user_id')
                group_id=i.get('group_id')            
                user=User.objects.get(id=user_id)
                group=Group.objects.get(id=group_id)
                examcenter=ExaminationCenter.objects.get(College=examcenterid)
                stateid=State.objects.filter(label='PENDING').first()
                add_supt=ChiefSuperintendentAllocation(exam_center=examcenter,user=user,group=group,created_by=created_by,status=stateid)
                add_supt.save()
                return format_response(True,SUP_ALL_SUCC_MSG,data={},template_name='cs_allocation.html',status_code=status.HTTP_200_OK)
            else:
                return format_response(True,SUPT_ALLO_ALREADY_MSG,data={},template_name='cs_allocation.html',status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)    

class Cheifsuptallocationapproval(ListAPIView):
    def get(self,request):
        jsondata=request.data
        chid=jsondata.get('id')
        states=[ACTIVE_STATE,PENDING_STATE]
        csallo=ChiefSuperintendentAllocation.objects.filter(status_id__in=states)
        csalloser=ChiefSuperintendentAllocationSerializer(csallo,many=True)
        hist = ChiefSuperintendentAllocation.history.filter(id=chid).all()
        hist_serializer= ChiefSuperintendentAllocationHistorySerializer(hist,many=True)        
        return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'chser':csalloser.data,'history':hist_serializer.data},status_code=status.HTTP_200_OK)

    def post(self,request):
        try:
            approved_by=request.user
            jsondata=request.data
            chid=jsondata.get('id')
            next_status=State.objects.filter(label='ACTIVE').first()
            challo=ChiefSuperintendentAllocation.objects.filter(id=chid).first()
            challo.river.status.approve(as_user=approved_by,next_state=next_status)
            user_id=challo.user_id
            group_id= challo.group_id 
            allo_group = Group.objects.get(id=group_id) 
            allo_group.user_set.add(user_id)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='cs_allocation.html')
        except RiverException as e:
            logger.error(e,exc_info=True)
            error_msg = e.args[0]
            return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class Viewcslist(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user and request.user.has_perm('util.can_view_cs_list'):
            return True       
        raise PermissionDenied()


class CheifsuptallocationList(ListAPIView):
    permission_classes=[Viewcslist,]
    def get(self,request):
        try:
            jsondata = request.GET.get
            distinct_id = jsondata('district')
            college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
            exam_center=ExaminationCenter.objects.filter(College_id__in=AffiliatedCollege.objects.filter(district=distinct_id).all()).all()
            examcenterser=ExaminationCenterSerializer(exam_center,many=True)
            csallocations=ChiefSuperintendentAllocation.objects.filter(status_id=ACTIVE_STATE)
            csser=ChiefSuperintendentAllocationSerializer(csallocations,many=True)
            cs=ChiefSuperintendentAllocation.objects.filter(status_id=ACTIVE_STATE)
            districtlist=[]
            for allo in cs:
                if allo.exam_center.College.district not in districtlist:
                    districtlist.append(allo.exam_center.College.district)
            distser=DistrictSerializers(districtlist,many=True)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'csallocation':csser.data,'district':distser.data},status_code=status.HTTP_200_OK,template_name='cs_allocation_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='503.html')
    def post(self,request):
        cs_id=request.POST.get('districtid')
        if cs_id!="all":
            districts=District.objects.filter(id=cs_id)
            cs_list=[]
            for dist in districts:
                colleges=AffiliatedCollege.objects.filter(district_id=cs_id)
                district_name=dist.title
                examcenter=ExaminationCenter.objects.filter(College__in=colleges)
                csallocations=ChiefSuperintendentAllocation.objects.filter(exam_center__in=examcenter,status_id=ACTIVE_STATE).all().order_by('exam_center__College__code')
                csser=ChiefSuperintendentAllocationSerializer(csallocations,many=True)
                cs_list.append(csser.data)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'csallocation':cs_list,'district_name':district_name},status_code=status.HTTP_200_OK,template_name='cs_allocation_list.html')
        else:
            districts=District.objects.all()
            cs_list=[]
            for dist in districts:
                colleges=AffiliatedCollege.objects.filter(district=dist)
                examcenters=ExaminationCenter.objects.filter(College__in=colleges)
                csallocation=ChiefSuperintendentAllocation.objects.filter(exam_center__in=examcenters,status_id=ACTIVE_STATE)
                csseri=ChiefSuperintendentAllocationSerializer(csallocation,many=True)
                if csseri.data:
                    cs_list.append(csseri.data)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'csallocation':cs_list},status_code=status.HTTP_200_OK,template_name='cs_allocation_list.html')

class CheifsuptallocationListPrint(ListAPIView):
    def get(self,request,pk):
        if pk!="all":
            districts=District.objects.filter(id=pk)
            cs_list=[]
            for dist in districts:
                colleges=AffiliatedCollege.objects.filter(district_id=pk)
                district_name=dist.title
                examcenter=ExaminationCenter.objects.filter(College__in=colleges)
                csallocations=ChiefSuperintendentAllocation.objects.filter(exam_center__in=examcenter,status_id=ACTIVE_STATE).all().order_by('exam_center__College__code')
                csser=ChiefSuperintendentAllocationSerializer(csallocations,many=True)
                cs_list.append(csser.data)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'csallocation':cs_list,'district_name':district_name},status_code=status.HTTP_200_OK,template_name='cs_print.html')
        else:
            districts=District.objects.all()
            cs_list=[]
            for dist in districts:
                colleges=AffiliatedCollege.objects.filter(district=dist)
                examcenters=ExaminationCenter.objects.filter(College__in=colleges)
                csallocation=ChiefSuperintendentAllocation.objects.filter(exam_center__in=examcenters,status_id=ACTIVE_STATE)
                csseri=ChiefSuperintendentAllocationSerializer(csallocation,many=True)
                if csseri.data:
                    cs_list.append(csseri.data)
            return format_response(True,TEACHER_FETCH_SUCESS_MSG,data={'csallocation':cs_list},status_code=status.HTTP_200_OK,template_name='cs_print.html')
