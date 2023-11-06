from django.utils import timezone
from datetime import datetime as dt
from django.contrib.auth.models import User
from django.shortcuts import render
from django.http import HttpResponseRedirect, HttpResponse
from django.views import View
from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework import status
import json, uuid, requests
from rest_framework.renderers import JSONRenderer, TemplateHTMLRenderer
from river.models import State
from river.utils.exceptions import RiverException
from django.db.models import Q
from django.db.models import F
from rest_framework.response import Response
from util.constants import *
from util.models import *
from .serializers import *
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
import logging,traceback
from logging import *
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import redirect
from rest_framework.permissions import AllowAny ,IsAuthenticated 
import random
import string


class StudentGrievanceList(APIView):
    permission_classes = (AllowAny,) 

    def get(self, request):
        try:    
            GrievanceObj=StudentGrievanceMaster.objects.all()
            GrievanceData = StudentGrievanceMasterSerializer(GrievanceObj,many=True).data
            
            return format_response(True, FETCH_SUCCESS_MSG, data={"GrievanceData" : GrievanceData},status_code=status.HTTP_201_CREATED, template_name='grievance_list_support.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='grievance_list_support.html')
    
    def post(self, request):
                try:    
                   
                    GrievanceObj=StudentGrievanceMaster.objects.filter(id=request.data.get("id")).first()
                    closed_state = State.objects.get(id=CLOSED)
                    GrievanceObj.status = closed_state
                    GrievanceObj.updated_by = request.user
                    GrievanceObj.updated_on = dt.now()
                    GrievanceObj.save()
                     
                    return format_response(True, FETCH_SUCCESS_MSG, data={},status_code=status.HTTP_201_CREATED, template_name='grievance_list_support.html')
                except Exception as e:
                    logger.error(e, exc_info=True)
                    return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='grievance_list_support.html')




        