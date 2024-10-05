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
from configparser import ConfigParser
import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser
from django.db.models import Q
from iteration_utilities import unique_everseen
from cryptography.fernet import Fernet
from .moderation import config_uat2
import ast

class ResultAbstractview(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='result_abstract.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')
    def post(self,request):
        try:
            jsondata=request.data
            input_data=jsondata['data_col_list']
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute("CALL uok.result_abstract_proc(%s,%s);",[Json(input_data),'result'])                            
            cur2 = conn.cursor('result')
            result = cur2.fetchall()
            res_abs=[x[0] for x in result]
            return format_response(True,"success",data={"result":res_abs},status_code=status.HTTP_200_OK,template_name='result_abstract.html')
        except Exception as e:  
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')
class ResultAbstractPrint(ListAPIView):
    def post(self,request):
        try:
            jsondata=request.POST.get
            input_data=json.loads(jsondata('data'))
            examcode=jsondata('examcode')
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            if input_data['programme_type'] == ['7'] or input_data['programme_type'] == ['11'] and input_data['programme_group'] == ['4'] :
                cur.execute("CALL uok.result_abstract_proc(%s,%s);",[Json(input_data),'result'])                            
                cur2 = conn.cursor('result')
                result = cur2.fetchall()
                res_abs=[x[0] for x in result if x[0].get('examcode')==examcode]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                return format_response(True,"success",data={"result":res_abs,'currentdate':currentdate},status_code=status.HTTP_200_OK,template_name='result_abstract_print_newgen_pg.html')
            elif input_data['programme_type'] == ['8'] and input_data['programme_class'] == ['15'] :
                cur.execute("CALL uok.result_abstract_proc(%s,%s);",[Json(input_data),'result'])                            
                cur2 = conn.cursor('result')
                result = cur2.fetchall()
                res_abs=[x[0] for x in result if x[0].get('examcode')==examcode]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                return format_response(True,"success",data={"result":res_abs,'currentdate':currentdate},status_code=status.HTTP_200_OK,template_name='result_abstract_print_newgen_pg.html')
            elif input_data['programme_type'] == ['8'] and input_data['programme_class'] == ['16'] :
                cur.execute("CALL uok.result_abstract_proc(%s,%s);",[Json(input_data),'result'])                            
                cur2 = conn.cursor('result')
                result = cur2.fetchall()
                res_abs=[x[0] for x in result if x[0].get('examcode')==examcode]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                return format_response(True,"success",data={"result":res_abs,'currentdate':currentdate},status_code=status.HTTP_200_OK,template_name='result_abstract_print_MCA.html')
            elif input_data['programme_type'] == ['8'] and input_data['programme_class'] == ['14'] :
                cur.execute("CALL uok.result_abstract_proc(%s,%s);",[Json(input_data),'result'])                            
                cur2 = conn.cursor('result')
                result = cur2.fetchall()
                res_abs=[x[0] for x in result if x[0].get('examcode')==examcode]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                return format_response(True,"success",data={"result":res_abs,'currentdate':currentdate},status_code=status.HTTP_200_OK,template_name='result_abstract_print_mba.html')
            else :
                cur.execute("CALL uok.result_abstract_proc(%s,%s);",[Json(input_data),'result'])                            
                cur2 = conn.cursor('result')
                result = cur2.fetchall()
                res_abs=[x[0] for x in result if x[0].get('examcode')==examcode]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                return format_response(True,"success",data={"result":res_abs,'currentdate':currentdate},status_code=status.HTTP_200_OK,template_name='result_abstract_print.html')
        except Exception as e:   
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')
