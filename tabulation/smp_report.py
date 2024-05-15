from re import T
import re
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
# from typing_extensions import Required
from util.models import *
from util.serializers import *
from academic.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User,Group
import json
from util.constants import *
from util.urls import *
import logging,traceback
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from django.contrib.auth import authenticate,login as lg, logout
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.models import Token
import random
from rest_framework import permissions
from rest_framework.generics import ListAPIView
from django.contrib import messages # message
#email
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMessage 
from django.conf import settings 
from django.core.mail import send_mail 
from django.core import mail 
from django.template.loader import render_to_string 
from django.utils.html import strip_tags 
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from simple_history.utils import bulk_create_with_history,bulk_update_with_history

import base64
#================mfa===============#
from mfa.models import User_Keys

logger = logging.getLogger(__name__)
class SmpReport(ListAPIView):

    def get(self, request):
        try:

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="smp_report.html",
            )
           
        except Exception as e:
            print(e)
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    def post(self, request):
        try:
            
            
            examcode = request.POST.get("examcode")
            
            examid=Examination.objects.filter(code=str(examcode)).first().id
            examregobj=ExamRegistration.objects.filter(exam_id=examid).first()
            smpstatus=Smpstatushistory.objects.filter(exam_reg_id=examregobj.id).all()
            candicode=[]
            comment=[]
            campname=[]
            for smpstat in smpstatus:
                candidatecode=smpstat.candidate_code
                comments=smpstat.comments
                camp=smpstat.campname
                candicode.append(candidatecode)
                comment.append(comments)
                campname.append(camp)

            
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data={"candicode":candicode,"comment":comment,'campname':campname},
                status_code=status.HTTP_200_OK,
                template_name='smp_report.html',
            )
            
          
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class SmpRelease(ListAPIView):

    def post(self, request):
        try:
            newcandcode = request.POST.get("newcandcode")
            bundlecode = request.POST.get("bundlecode")
            comment = request.POST.get("comment")

            smphistoryobj=Smpstatushistory.objects.filter(candidate_code=newcandcode,bundle_code=bundlecode).first()
            smphistoryobj.status_id=COMPLETED_STATE
            smphistoryobj.comments=comment
            smphistoryobj.save()
            
           

            
            
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name='smp_report.html',
            )
            
          
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )


