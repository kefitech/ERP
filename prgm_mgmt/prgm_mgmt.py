from re import template
from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth       
from django.shortcuts import render,redirect
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
from iteration_utilities import unique_everseen #for remove dict
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth
from datetime import datetime
from river.utils.exceptions import RiverException  
from rest_framework.generics import ListAPIView
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.pagination import *
from .serializers import *
from datetime import date
from django.db.models import F
logger=logging.getLogger(__name__)

class ProgrammeClassList(ListAPIView):
    def get(self, request):
        try:
            prg_type_obj=ProgrammeTypeMaster.objects.all()
            prg_type_ser=ProgrammeTypeMasterSerializer(prg_type_obj,many=True)
            return format_response(True,"success",{"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name="programme_management.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)

            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="programme_management.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class ProgrammeGroup(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prgtype=jsondata['prgtype']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prgtype)
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class ProgrammeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            prg_group=jsondata['prggrp']
            prg_class=jsondata['prg_class_id']
            programmeobj=Programme.objects.filter(programme_type_id=prg_type,programme_group_id=prg_group,programme_class_id=prg_class).order_by('code')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prg_group,programme__programme_type_id=prg_type,programme__programme_class_id=prg_class)
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            programme_serializer=ProgrammeMasterSerializer(prgm,many=True)
            return format_response(True,"success",{"prg":programme_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
