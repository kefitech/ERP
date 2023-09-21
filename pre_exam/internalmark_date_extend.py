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
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
import pytz
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from datetime import datetime, date

logger=logging.getLogger(__name__)




class ProgrammetypewiseGroupwiseClass(ListAPIView):
    
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            programmegroups = ProgrammeGroupMasterSerializers(prgm_grp,many=True)
            programmeclasss = ProgrammeClassMasterSerializers(prgm_class,many=True)
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmegroups': programmegroups.data,'programmetypes': programmetypes.data,'programmeclasss': programmeclasss.data},status_code=status.HTTP_200_OK, template_name='ca_mark_entry_date_extend.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='ca_mark_entry_date_extend.html')    
        

class programmelist(ListAPIView):

    def post(self,request):
        try:
            prgramtype_id=request.data["programme_type_id"]  
            prgrmgrp_id=request.data["programme_group_id"]
            prgmclass_id=request.data["programme_class_id"]
            
            prg = Programme.objects.filter(programme_class=prgmclass_id,programme_type=prgramtype_id,programme_group=prgrmgrp_id).first()
            prm_sem=ProgrammeSemester.objects.filter(programme=prg).first()
            exam_prgm_sem_map=ExamProgrammeSemesterMapping.objects.filter(programme_semester=prm_sem)
            prg_list = ExamProgrammeSemesterMappingSerializers(exam_prgm_sem_map,many=True)
            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={"programmel_list":prg_list.data},status_code=status.HTTP_200_OK, template_name='ca_mark_entry_date_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
class CaProgramwiseView(APIView):   
    def post(self,request):
        try:
            exprogmsemmap_id = request.data["examprogrammesemestermapping_id"]
            examprogmsemmapObj=ExamProgrammeSemesterMapping.objects.filter(id__in=exprogmsemmap_id)
            prg_list = ExamProgrammeSemesterMappingSerializers(examprogmsemmapObj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={'p_list':prg_list.data},status_code=status.HTTP_201_CREATED,template_name='ca_mark_entry_date_extend.html')
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='ca_mark_entry_date_extend.html')

                
class CaDateextension(ListAPIView):

    def post(self,request):
        try:
            notification_id_list=request.data['exam_noti_id']
            camark_new_date=request.data['newdate']
            dateobj=(datetime.strptime(camark_new_date,"%Y-%m-%d")).replace(hour=15,minute=00,second=00,tzinfo=pytz.utc).astimezone(pytz.timezone('Asia/Kolkata'))
            examnotificationobj=ExaminationNotification.objects.filter(id__in=notification_id_list).all()
            for examnotid in examnotificationobj:
                examnotid.updated_by=request.user
                examnotid.updated_on=timezone.now()
                examnotid.ca_mark_entry_last_date=dateobj
                bulk_update_with_history(examnotificationobj, ExaminationNotification, ['updated_by','updated_on','ca_mark_entry_last_date'], batch_size=500)
            return format_response(True,CA_DATE_EXTENDED,data={},status_code=status.HTTP_200_OK, template_name='ca_mark_entry_date_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        