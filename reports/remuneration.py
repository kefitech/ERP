from django.shortcuts import render
from util.models import *
from django.shortcuts import redirect, render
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
from river.utils.exceptions import RiverException  
from rest_framework import permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)

import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)



class RemunerationView(ListAPIView):
    def get(self,request):
        try:
            user = request.user.id
            CampRoleAllocationobj = CampRoleAllocation.objects.filter(
                camp_user_id=user,
                camp_group__group__name__in=[CAMP_OFFICER],
                status_id=ACTIVE_STATE,
                ).all()
            
            campschl = [i.camp_schedule.id for i in CampRoleAllocationobj]
            
            camp_sched_obj = CampSchedule.objects.filter(id__in=campschl, status= ACTIVE_STATE)
            camp_sched_ser = CampScheduleSerializers(camp_sched_obj, many = True)
            


            return format_response(True,"Success!! Remuneration connected...",data={'camp_details':camp_sched_ser.data},status_code=status.HTTP_200_OK, template_name='Remuneration.html') 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,"Failed!! Remuneration",data={},status_code=status.HTTP_200_OK, template_name='Remuneration.html') 

    def post(self,request):
        
        
        try:
            camp_sched_id = request.POST.get("camp_shed_id")
            chief_remun = float(request.POST.get("chief_remun"))
            additional_remun = float(request.POST.get("additional_remun"))

        
            camp_sched_lst = []
            camp_sched_lst.append(camp_sched_id)

            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            input_data={"camp_schedules":camp_sched_lst}
            cur.execute("CALL uok.remuneration_report_proc(%s,%s);",[Json(input_data),'result'])                            
            cur2 = conn.cursor('result') 
            result = cur2.fetchall() 
            val_status=[x[0] for x in result]

            
            for item in val_status:
                if item["bund_dist_name"] == "Chief cum Additional Evaluation":
                    item["remun_amt"] = chief_remun
                elif item["bund_dist_name"] == "Additional Evaluation":
                    item["remun_amt"] = additional_remun

                item["remun_tot"] = str(item['remun_amt'] * item['no_of_evaluated'])
            
            jsondatas=json.dumps(val_status)

            return format_response(True,"Success!! Remuneration connected...",data={"remun_details":jsondatas},status_code=status.HTTP_200_OK, template_name='remuneration/Remuneration.html') 
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='remuneration/Remuneration.html')    

def config_uat2(filename=procedure_db, section='postgresql'):
    # create a parser
    parser = ConfigParser()
    # read config file
    parser.read(filename)
    # get section, default to postgresql
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, filename))
    return db
