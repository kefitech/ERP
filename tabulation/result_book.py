from modulefinder import packagePathMap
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
from operator import itemgetter


class ResultBookview(ListAPIView):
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
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='result_book.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_book.html')
    # def post(self,request):
    #     try:
    #         input_data=request.data['data_col_list']
    #         params = config_uat2()
    #         conn = psycopg2.connect(**params)
    #         cur = conn.cursor()
    #         cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s);",[Json(input_data),'first','second','third'])
    #         curfirst = conn.cursor('first')
    #         cursecond = conn.cursor('second')
    #         curthird = conn.cursor('third')
    #         resultn_first = curfirst.fetchall()
    #         resultn_second = cursecond.fetchall()
    #         result_third = curthird.fetchall()
    #         res2=[x[0] for x in resultn_second]
    #         res1=[x[0] for x in resultn_first]
    #         res3=[x[0] for x in result_third]
    #         return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"res1":res1,"res2":res2,"res3":res3},status_code=status.HTTP_200_OK,template_name='result_book.html')
    #     except Exception as e:  
    #         return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_book.html')
    
    def post(self,request):
        try:
            input_data=request.data['data_col_list']
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(input_data),'first','second','third','fourth','fifth'])
            curfirst = conn.cursor('first')
            cursecond = conn.cursor('second')
            curthird = conn.cursor('third')
            curfourth = conn.cursor('fourth')
            resultn_first = curfirst.fetchall()
            resultn_second = cursecond.fetchall()
            result_third = curthird.fetchall()
            result_fourth = curfourth.fetchall()
            res2=[x[0] for x in resultn_second]
            res1=[x[0] for x in resultn_first]
            res3=[x[0] for x in result_third]
            res4=[x[0] for x in result_fourth]
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"res1":res1,"res2":res2,"res3":res3,"res4":res4},status_code=status.HTTP_200_OK,template_name='result_book.html')
        except Exception as e: 
            logger.error(e,exc_info=True) 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_book.html')
            
class ResultBookprint(ListAPIView):
    def post(self,request):
        try:
            input_data=request.POST.get('data_col_list')
            json_data=json.loads(input_data)
            #---------------------MCA-------------------#
            if json_data["programme_type"] == ["8"] and json_data["programme_class"] == ["16"]:
                if json_data["semester"] != ['4']:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    curfifth = conn.cursor('fifth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    result_fifth =curfifth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    #---Bridge course For MCA----#
                    bridge_courses=[x[0] for x in result_fifth]
                    #---Bridge course For MCA----#
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        bridge_passed = [j for j in bridge_courses if college["collegeid"]==j['collegeid']]
                        bridge_splited = [bridge_passed[x:x+6] for x in range(0, len(bridge_passed), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['brigde_course_stud_list']=bridge_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_print_MCA.html')
                
                else:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    curfifth = conn.cursor('fifth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    result_fifth =curfifth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    first_class=[x[0] for x in result_fifth]
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        first_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='D']
                        first_splited = [first_passed[x:x+6] for x in range(0, len(first_passed), 6)]
                        second_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='I']
                        second_splited = [second_passed[x:x+6] for x in range(0, len(second_passed), 6)]
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                        college['first_splited_stud_list']=first_splited
                        college['second_splited_stud_list']=second_splited

                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_mca_final.html')
            elif json_data["programme_type"] == ["8"] and json_data["programme_class"] == ["14"]:
                if ((json_data["semester"] == ['4'] and json_data["programme"] != ["79"]) and (json_data["semester"] == ['10'] and json_data["programme"] == ["79"])):
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    curfifth = conn.cursor('fifth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    result_fifth =curfifth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    first_class=[x[0] for x in result_fifth]
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        first_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='D']
                        first_splited = [first_passed[x:x+6] for x in range(0, len(first_passed), 6)]
                        second_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='I']
                        second_splited = [second_passed[x:x+6] for x in range(0, len(second_passed), 6)]
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                        college['first_splited_stud_list']=first_splited
                        college['second_splited_stud_list']=second_splited

                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_mca_final.html')
                else:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passedstud_sorted = sorted(passedstud, key=lambda x: x['sum_total'], reverse=True)
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_print.html')
            elif ((json_data["programme_type"] == ["7"] or json_data["programme_type"] == ["11"]) and json_data["programme_group"] == ["4"] and json_data["semester"] == ['4']):
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    curfifth = conn.cursor('fifth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    result_fifth =curfifth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    first_class=[x[0] for x in result_fifth]
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        first_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='I']
                        first_splited = [first_passed[x:x+6] for x in range(0, len(first_passed), 6)]
                        second_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='II']
                        second_splited = [second_passed[x:x+6] for x in range(0, len(second_passed), 6)]
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                        college['first_splited_stud_list']=first_splited
                        college['second_splited_stud_list']=second_splited

                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_print_newgenpg_sem4.html')
            elif json_data["programme_class"] == ["13"] and json_data["semester"] == ["6"]:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                curfirst = conn.cursor('first')
                cursecond = conn.cursor('second')
                curthird = conn.cursor('third')
                curfourth = conn.cursor('fourth')
                curfifth = conn.cursor('fifth')
                resultn_first = curfirst.fetchall()
                resultn_second = cursecond.fetchall()
                result_third = curthird.fetchall()
                result_fourth =curfourth.fetchall()
                result_fifth =curfifth.fetchall()
                passed_list=[x[0] for x in resultn_second]
                collegelist=[x[0] for x in resultn_first]
                pass_per_parts=[x[0] for x in result_third]
                withheld_data=[x[0] for x in result_fourth]
                first_class=[x[0] for x in result_fifth]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                for college in collegelist:
                    passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                    passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                    passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                    pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                    first_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='D']
                    first_splited = [first_passed[x:x+6] for x in range(0, len(first_passed), 6)]
                    second_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='I']
                    second_splited = [second_passed[x:x+6] for x in range(0, len(second_passed), 6)]
                    third_passed = [j for j in first_class if college["collegeid"]==j['collegeid'] if j["final_class"]=='II']
                    third_splited = [third_passed[x:x+6] for x in range(0, len(third_passed), 6)]
                    withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                    withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                    college['paased_stud_list']=passed_splited
                    college['paased_parts_stud_list']=pass_per_parts_splited
                    college['withheld_parts_stud_list']=withheld_splited
                    college['first_splited_stud_list']=first_splited
                    college['second_splited_stud_list']=second_splited
                    college['third_splited_stud_list']=third_splited
                    
                return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_llb_final.html')      
                 
            elif json_data["programme_class"] == ["15"] and json_data["programme"] == ["362"] and json_data["semester"] == ['4']:
                    print(json_data["programme"],'json_data["programme"]')
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc_bed(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    curfifth = conn.cursor('fifth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    result_fifth =curfifth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    full_pass=[x[0] for x in result_fifth]
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        full_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] ]
                        sem_full_passed = [full_passed[x:x+6] for x in range(0, len(full_passed), 6)]
                        
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                        college['sem_full_pass_stud_list']=sem_full_passed
                        print(college['sem_full_pass_stud_list'])

                        
                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_print_spl_bed_sem4.html')
            
            elif json_data["programme_type"] == ["8"] and json_data["programme_class"] == ["15"] and json_data["semester"] == ['4']:
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_book_proc_bed(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                    curfirst = conn.cursor('first')
                    cursecond = conn.cursor('second')
                    curthird = conn.cursor('third')
                    curfourth = conn.cursor('fourth')
                    curfifth = conn.cursor('fifth')
                    resultn_first = curfirst.fetchall()
                    resultn_second = cursecond.fetchall()
                    result_third = curthird.fetchall()
                    result_fourth =curfourth.fetchall()
                    result_fifth =curfifth.fetchall()
                    passed_list=[x[0] for x in resultn_second]
                    collegelist=[x[0] for x in resultn_first]
                    pass_per_parts=[x[0] for x in result_third]
                    withheld_data=[x[0] for x in result_fourth]
                    full_pass=[x[0] for x in result_fifth]
                    currentdate=datetime.now().strftime("%d/%m/%Y")
                    for college in collegelist:
                        passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                        passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                        passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                        pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                        full_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] ]
                        sem_full_passed = [full_passed[x:x+6] for x in range(0, len(full_passed), 6)]
                        
                        withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                        withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                        college['paased_stud_list']=passed_splited
                        college['paased_parts_stud_list']=pass_per_parts_splited
                        college['withheld_parts_stud_list']=withheld_splited
                        college['sem_full_pass_stud_list']=sem_full_passed

                    return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_print_bed_sem4.html')
            #---------------------MPES 4th sem-------------------#
            elif json_data["programme_type"] == ["8"] and json_data["programme_class"] == ["18"] and json_data["semester"] == ['4']:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                curfirst = conn.cursor('first')
                cursecond = conn.cursor('second')
                curthird = conn.cursor('third')
                curfourth = conn.cursor('fourth')
                curfifth = conn.cursor('fifth')
                resultn_first = curfirst.fetchall()
                resultn_second = cursecond.fetchall()
                result_third = curthird.fetchall()
                result_fourth =curfourth.fetchall()
                result_fifth =curfifth.fetchall()
                passed_list=[x[0] for x in resultn_second]
                collegelist=[x[0] for x in resultn_first]
                pass_per_parts=[x[0] for x in result_third]
                withheld_data=[x[0] for x in result_fourth]
                full_pass=[x[0] for x in result_fifth]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                rank_list = sorted(full_pass, key=itemgetter('ccpa'),reverse=True) 
                for college in collegelist:
                    passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                    passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                    passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                    pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                    first_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='']
                    first_splited = [first_passed[x:x+6] for x in range(0, len(first_passed), 6)]
                    second_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='A+']
                    second_splited = [second_passed[x:x+6] for x in range(0, len(second_passed), 6)]
                    third_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='A']
                    third_splited = [third_passed[x:x+6] for x in range(0, len(third_passed), 6)]
                    fourth_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='B+']
                    fourth_splited = [fourth_passed[x:x+6] for x in range(0, len(fourth_passed), 6)]
                    fifth_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='B']
                    fifth_splited = [fifth_passed[x:x+6] for x in range(0, len(fifth_passed), 6)]
                    sixth_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='C+']
                    sixth_splited = [sixth_passed[x:x+6] for x in range(0, len(sixth_passed), 6)]
                    seventh_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='C']
                    seventh_splited = [seventh_passed[x:x+6] for x in range(0, len(seventh_passed), 6)]
                    eigth_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='D+']
                    eigth_splited = [eigth_passed[x:x+6] for x in range(0, len(eigth_passed), 6)]
                    ninth_passed = [j for j in full_pass if college["collegeid"]==j['collegeid'] if j["f_grade"]=='D']
                    ninth_splited = [ninth_passed[x:x+6] for x in range(0, len(ninth_passed), 6)]
                    withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                    withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                    college['paased_stud_list']=passed_splited
                    college['paased_parts_stud_list']=pass_per_parts_splited
                    college['withheld_parts_stud_list']=withheld_splited
                    college['first_splited_stud_list']=first_splited
                    college['second_splited_stud_list']=second_splited
                    college['third_splited_stud_list']=third_splited
                    college['fourth_splited_stud_list']=fourth_splited
                    college['fifth_splited_stud_list']=fifth_splited
                    college['sixth_splited_stud_list']=sixth_splited
                    college['seventh_splited_stud_list']=seventh_splited
                    college['eigth_splited_stud_list']=eigth_splited
                    college['ninth_splited_stud_list']=ninth_splited



                return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate,"ranklist":rank_list[0]},status_code=status.HTTP_200_OK,template_name='result_book_print_mpes_s4.html')

            else:
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("CALL uok.result_book_proc(%s,%s,%s,%s,%s,%s);",[Json(json_data),'first','second','third','fourth','fifth'])
                curfirst = conn.cursor('first')
                cursecond = conn.cursor('second')
                curthird = conn.cursor('third')
                curfourth = conn.cursor('fourth')
                resultn_first = curfirst.fetchall()
                resultn_second = cursecond.fetchall()
                result_third = curthird.fetchall()
                result_fourth =curfourth.fetchall()
                passed_list=[x[0] for x in resultn_second]
                collegelist=[x[0] for x in resultn_first]
                pass_per_parts=[x[0] for x in result_third]
                withheld_data=[x[0] for x in result_fourth]
                currentdate=datetime.now().strftime("%d/%m/%Y")
                for college in collegelist:
                    passedstud=[j for j in passed_list if college["collegeid"]==j['collegeid']]
                    passedstud_sorted = sorted(passedstud, key=lambda x: x['sum_total'], reverse=True)
                    passed_splited = [passedstud[x:x+6] for x in range(0, len(passedstud), 6)]
                    passedpartsstud=[j for j in pass_per_parts if college["collegeid"]==j['collegeid']]
                    pass_per_parts_splited = [passedpartsstud[x:x+4] for x in range(0, len(passedpartsstud), 4)]
                    withheldstud=[j for j in withheld_data if college["collegeid"]==j['collegeid']]
                    withheld_splited = [withheldstud[x:x+6] for x in range(0, len(withheldstud), 6)]
                    college['paased_stud_list']=passed_splited
                    college['paased_parts_stud_list']=pass_per_parts_splited
                    college['withheld_parts_stud_list']=withheld_splited
                return format_response(True,"success",data={"collegelist":collegelist,"currentdate":currentdate},status_code=status.HTTP_200_OK,template_name='result_book_print.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='result_book.html')


class ExamList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prg=jsondata['prg']
            sem=jsondata['sem']
            exam=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=prg,programme_semester__semester_id=sem)
            examlist=[i.exam for i in exam]
            examser=ExamSerializer(examlist,many=True)
            return format_response(True,"success",data={"exams":examser.data},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')   

class ExamDetails(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            examid=jsondata['examid']
            examlist=Examination.objects.filter(id=examid)
            examser=ExamSerializer(examlist,many=True)
            return format_response(True,"success",data={"exams":examser.data},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')    
