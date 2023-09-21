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


def mark_decrypt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key=privatefile.read()
    f=Fernet(private_key.encode())
    decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()
   
    return decrypted_mark



class ProgmTypeList(ListAPIView):
    # def get(self, request):
    #     try:
    #         prg_type_obj=ProgrammeTypeMaster.objects.all()
    #         prg_type_ser=ProgmTypeSerializer(prg_type_obj,many=True)
    #         year = timezone.now().year
    #         date_list=[]
    #         date_list.extend([int(year)-1,year,int(year)+1])
    #         return format_response(True,"success",data={"prg_type_ser":prg_type_ser.data,"datelist":date_list},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
    #     except Exception as e:
    #         logger.error(e,exc_info=True)
    #         return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')    

    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            programmeobj=Programme.objects.filter(programme_type_id=prg_type).distinct('programme_group')
            programme_group_list=[i.programme_group  for i in programmeobj]
            programme_group_serializer=ProgmGrupSerializer(programme_group_list,many=True)

            return format_response(True,"success",data={"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')    

class ProgmGroupList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prgtype=jsondata['prgtype']
            programmeobj=Programme.objects.filter(programme_group_id=prggrp,programme_type_id=prgtype).distinct('programme_class')
            programme_class_list=[i.programme_class for i in programmeobj]
            programme_class_serializer=ProgmClassSerializer(programme_class_list,many=True)

            return format_response(True,"success",data={"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')    

class ProgrammTypeGroupProgmList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.POST.get
            prg_type=jsondata('prg_typ_id')
            prg_group=jsondata('prggrp')
            prg_class=jsondata('prg_class_id')
            programmeobj=Programme.objects.filter(programme_type_id=prg_type,programme_group_id=prg_group,programme_class_id=prg_class)
            programme_serializer=ProgmMasterSerializer(programmeobj,many=True)
            return format_response(True,"success",data={"prg":programme_serializer.data},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')    


class ModerationStatuses(ListAPIView):
    def post(self,request):
        try:
            
            user=request.user
            prg_type_obj=ProgrammeTypeMaster.objects.all()
            prg_type_ser=ProgmTypeSerializer(prg_type_obj,many=True)
            year = timezone.now().year
            date_list=[]
            date_list.extend([int(year)-1,year,int(year)+1])
            progrm_data = request.POST.get('programme', False)
            if progrm_data == False:
                progrm_data =request.data['prg_input']
                
            else:
                progrm_data = request.data['programme']
            exm_prg_sem = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=progrm_data).first()
           
            exam_data = exm_prg_sem.exam
            modrationdefinition = ModerationDefinition.objects.filter(exam=exam_data,status=State.objects.get(label=GRANTED)).all()
            for defintion in modrationdefinition:
                moderstatus = ModerationStatus.objects.filter(moderation_definition = defintion.id)
                if not moderstatus:
                    modstatusserializer = DefinitionSerialzier(modrationdefinition,many=True)
                    return format_response(True,"Exam successfully fetched",data={"data":modstatusserializer.data,"prg_type_ser":prg_type_ser.data,"datelist":date_list,"status":"null","type":"NA","progrm_data":progrm_data},status_code=status.HTTP_202_ACCEPTED,template_name='moderation_effect_status.html')
     
                else:
                    modstatusserializer = Moddefinitionserialzier(modrationdefinition,many=True)
                    return format_response(True,"Exam successfully fetched",data={"data":modstatusserializer.data,"prg_type_ser":prg_type_ser.data,"datelist":date_list,"progrm_data":progrm_data},status_code=status.HTTP_202_ACCEPTED,template_name='moderation_effect_status.html')
     
           # modstatusserializer = Moddefinitionserialzier(modrationdefinition,many=True)
            
            return format_response(True,"Exam successfully fetched",data={"prg_type_ser":prg_type_ser.data,"datelist":date_list,"progrm_data":progrm_data},status_code=status.HTTP_202_ACCEPTED,template_name='moderation_effect_status.html')
        

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def get(self, request):
        try:
            prg_type_obj=ProgrammeTypeMaster.objects.all()
            prg_type_ser=ProgmTypeSerializer(prg_type_obj,many=True)
            year = timezone.now().year
            date_list=[]
            date_list.extend([int(year)-1,year,int(year)+1])
            return format_response(True,"success",data={"prg_type_ser":prg_type_ser.data,"datelist":date_list},status_code=status.HTTP_200_OK,template_name="moderation_effect_status.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='moderation_effect_status.html')    



class ModerationDefModelViewList(ListAPIView):    
    def post(self,request):

        try:
            modid=request.data["modeid"]
            mod_def=ModerationDefinition.objects.get(id=int(modid))
            historylist=[]      
            moddata=ModeationDefinHistySerializer(mod_def)
            historylist.append(moddata.data)
            md_course= ModerationCourseMapper.objects.filter(moderation_definition_id=mod_def.id)
            new_data=ModerationCursLvlserializer(md_course,many=True)
            dat_data= new_data.data
            coslevlmod=[]
            for qus in dat_data:
          
                coslevlmod.append({"sub_mark":qus["subjectmark"],"common_mark":qus["commonmark"],"bol_both":qus["boolianboth"],"bol_common":qus["booliancommon"],"course":qus["course"]})
            serializer_data = ModeratonViewserializer(md_course,many=True)
            modviewlist=[]
            qusdata=serializer_data.data
       
            for qus in qusdata:
            # modviewlist.append({"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["status"],"exam":qus["exam"],"moderation_code":qus["moderation_code"],"scheme":qus["scheme"],"academic_year":qus["academic_year"]})
                modviewlist.append({"id":qus["ide"],"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["status"],"exam":qus["exam"],"scheme":qus["scheme"],"academic_year":qus["academic_year"],"monthandyear":qus["monthandyear"]})
    
            type=[]
            # mdtypemaster=ModerationTypeMaster.objects.all()
            mdtypemaster=ModerationTypeMaster.objects.filter(name__in=['Class Moderation','Semester Moderation'])
            mdlevelmark=[]
            for i in mdtypemaster:
                type.append(i.id)
       
            for i in type:
                modiflevlmark=ModerationProgrammeMark.objects.filter(moderation_definition_id=mod_def.id,moderation_type=int(i))
              
                if modiflevlmark :
                    for j in modiflevlmark:
                  
                        modname=ModerationTypeMaster.objects.get(id=i)
                        mdlevelmark.append({"Moderationtype":modname.name,"maxmark":mark_decrypt(j.max_mark)})
                else:
                    modname=ModerationTypeMaster.objects.get(id=i)
                    mdlevelmark.append({"Moderationtype":modname.name,"maxmark":"--"})

        

            return format_response(True,MODERATION_DEF_MODEL_FETCH_SUCCESS_MSG,data={"mode__view":modviewlist,"prg_levlMark":mdlevelmark,"coslevlmod":coslevlmod,"history_list":historylist},template_name='moderation_definition_list.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


