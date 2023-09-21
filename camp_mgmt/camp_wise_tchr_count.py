
from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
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
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth       
from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from iteration_utilities import unique_everseen #for remove dict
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
from datetime import date
from django.db.models import F
import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser
from django.db.models import Q
from iteration_utilities import unique_everseen
from cryptography.fernet import Fernet
from prgm_mgmt.serializers import *
from tabulation.moderation import config_uat2

logger=logging.getLogger(__name__)

class CampWiseTchrCntview(ListAPIView):
    def get(self,request):
        try:
            print("get")
            prg_type_ser = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            print(prg_type_ser)
            #pegado/templates/camp_management/campwise_teacher_count/teacher_student_course_list.html
            return format_response(
                True, 
                'success', 
                data = {
                    "prg_type_ser":prg_type_ser
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/campwise_teacher_count/campwise_teachers_count.html'
            )
        except Exception as e:
            print("errore")
            logger.error(e,exc_info=True)           
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                INTERNAL_SERVER_ERROR, 
                status_code=status.HTTP_400_BAD_REQUEST, 
                template_name='camp_management/campwise_teacher_count/campwise_teachers_count.html'
            )

    def post(self,request):
        try:
            jsondata=request.data
            input_data=jsondata['data_col_list']
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute("CALL uok.camp_wise_teacher_count_proc(%s,%s);",[Json(input_data),'result'])                            
            cur2 = conn.cursor('result')
            result = cur2.fetchall()
            camp_count=[x[0] for x in result]
            print(camp_count)
            return format_response(
                True, 
                'success', 
                data = {
                    "camp_wise_count":camp_count
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/campwise_teacher_count/campwise_teachers_count.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)           
            return format_response(
                False, 
                INTERNAL_SERVER_ERROR, 
                {}, 
                INTERNAL_SERVER_ERROR, 
                status_code=status.HTTP_400_BAD_REQUEST, 
                template_name='camp_management/campwise_teacher_count/campwise_teachers_count.html'
            )
