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
from django.db import transaction


class ModerationGetExams(ListAPIView):    

    def get(self,request):
        try:
            
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            
            subsection=[]
            subsection = [subsect.sub_section for subsect in staffsection]
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            
            prgm_type = []
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser = ProgrammeTypeMasterSerializer(prgm_type, many=True)
            
            return format_response(
                True,
                "success",
                data={"prg_type_ser": prg_type_ser.data},
                status_code=status.HTTP_200_OK,
                template_name='moderation_definition.html',
            )
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) 


class ModerationGetExamDetails(ListAPIView):
    def post(self,request):
        try:
            status_data = [ACTIVE_STATE]
            jsondata = request.POST.get
            exam_id = jsondata("exam_id")
            scheme_id = jsondata("scheme_id")


            exm_prgm_sem = ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id,status__in=status_data).first()

            serializer_data = ModerationExamProgrammeSemesterSerializer(exm_prgm_sem)
            
            course_type_id = [8,7,13]
            obj_data = ProgrammeCourseSemester.objects.filter(programme_semester=exm_prgm_sem.programme_semester.id,scheme=scheme_id).exclude(course__course_type_id__in=course_type_id).order_by('course_order')       
            course_data = ProgramCourseListSerializers(obj_data,many=True)

            programmesemlast=ProgrammeSemester.objects.filter(programme=exm_prgm_sem.programme_semester.programme).order_by('semester__title').last()
            
            if programmesemlast.id==exm_prgm_sem.programme_semester.id:
                last_sem=True
            else:
                last_sem=False

            # course_data = ModerationSemesterwiseCourseSerializer(exm_prgm_sem.programme_semester)
            return format_response(True,EXAM_WISE_PRGM_SEM,data={"exam":serializer_data.data,"course":course_data.data,"last_sem":last_sem},status_code=status.HTTP_202_ACCEPTED,template_name='exam_schedule.html')            

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ModerationSemesterwiseCourseFetch(ListAPIView):
    def post(self,request):
        try:
            
            prgm_id= request.data['programme_id']
            semester_id = request.data['semester_id']
            prgm_sem = request.data['prgm_sem']          
           
            exam_get = ExamProgrammeSemesterMapping.objects.filter(programme_semester_id=prgm_sem,status_id=ACTIVE_STATE).first()            
            
            obj_data = ProgrammeSemester.objects.filter(programme = prgm_id,semester=semester_id).all()  
            serialized_data = ModerationSemesterwiseCourseSerializer(obj_data,many=True)
            
            return format_response(True,"success",data=serialized_data.data,status_code=status.HTTP_201_CREATED,template_name='exam.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')   


def mod_mark_encrypt(x):
    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()  
    f = Fernet(private_key.encode())
    x.max_mark=f.encrypt(str(x.max_mark).encode())
    return x

class AddModerationDefinition(ListAPIView):
    @transaction.atomic
    def post(self,request):
        try:
            jsondata = request.data
            user = request.user
            mod_def_name = jsondata["mod_def_name"]
            exam_id = jsondata["exam_id"]
            order_number=jsondata['order_num']
            mod_cours_mark_list = jsondata["mod_cours_mark_list"]
            mod_cours_mark_rule_list = jsondata["mod_cours_mark_rule_list"]
            notification_url =  jsondata.get('my_file')
            schedule_list = jsondata["schedule_list"]
            check_moderation = ModerationDefinition.objects.filter(exam_id=exam_id,status__label=GRANTED)
            if check_moderation:
                return format_response(False,'Moderation already granted for this exam',{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
            else:
                moderation_type_list = jsondata["moderation_type_list"]                
                prgm_sem_cors_list = []                
                schedule_list=json.loads(schedule_list)
                mod_cours_mark_list=json.loads(mod_cours_mark_list)
                mod_cours_mark_rule_list=json.loads(mod_cours_mark_rule_list)
                status_fetch=State.objects.filter(label='PENDING').first()               
                list(map(lambda z:prgm_sem_cors_list.append(ProgrammeCourseSemester.objects.get(id=z.get('prgm_course_sem_id'))),schedule_list))
                defintion_data = ModerationDefinition(name= mod_def_name,exam_id=exam_id,created_by=user,comments="Moderation definition created",status=status_fetch)
                defintion_data.save()
                mod_course_map_data = [ModerationCourseMapper(moderation_definition=defintion_data,programme_course_semester_id=a.get('prgm_course_sem_id'),
                    created_by=user,comments="Moderation definition created",status=status_fetch)for a in schedule_list] 
                objs_mod_cors = bulk_create_with_history(mod_course_map_data, ModerationCourseMapper, batch_size=500)
                mod_cors_mark_data = [ModerationCourseMark(moderation_course=ModerationCourseMapper.objects.filter(moderation_definition=defintion_data,programme_course_semester=a[0].get('prgm_course_sem_id')).first(),
                    moderation_type=ModerationTypeMaster.objects.get(code=a[0].get("moderation_type")),max_mark=a[0].get('mark'),status=status_fetch,created_by=user,comments="Moderation definition created")for a in zip(mod_cours_mark_list)] 
                new_list=list(map(mod_mark_encrypt,mod_cors_mark_data))
                objs_cors_mark = bulk_create_with_history(new_list, ModerationCourseMark, batch_size=500)   
                mod_cors_mark_rule_data = [ModerationCourseMarkRule(moderation_course=ModerationCourseMapper.objects.filter(moderation_definition=defintion_data,programme_course_semester=a[0].get('prgm_course_sem_id')).first(),
                    is_both_applicable=a[0].get('is_both_applicable'),is_common=a[0].get('is_common'),status=status_fetch,created_by=user,comments="Moderation definition created")for a in zip(mod_cours_mark_rule_list)]
                objs_cors_mark_rule = bulk_create_with_history(mod_cors_mark_rule_data, ModerationCourseMarkRule, batch_size=500)  
                mod_prgm_mark_data = [ModerationProgrammeMark(moderation_definition=defintion_data,moderation_type=ModerationTypeMaster.objects.filter(code=b[0].get('moderation_type')).first(),
                    max_mark=b[0].get('max_marks'),status=status_fetch,created_by=user,comments="Moderation Definition created")for b in zip(json.loads(moderation_type_list))]
                new_list=list(map(mod_mark_encrypt,mod_prgm_mark_data))
                objs_mod_prgm_mark = bulk_create_with_history(new_list, ModerationProgrammeMark, batch_size=500)  
                encodedZip = base64.b64encode(notification_url.read())
                pdf = encodedZip
                moddocument=ModerationDocument(created_by=request.user,moderation_definition=defintion_data,order_number=order_number,moderation_url=pdf,description="NA",created_on=timezone.now())
                moddocument.save()

                return format_response(True,MOD_DEF_SUCCESS_MSG,data={},status_code=status.HTTP_202_ACCEPTED,template_name='exam_schedule.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) 

class ModerationEffectExamList(ListAPIView):

    def post(self,request):
        try:
            jsondata = request.data
            prgm_id= jsondata['programme_id']   
            obj_data = ProgrammeSemester.objects.filter(programme_id=prgm_id).all()
          
            serialized_data = ModerationEffectExamSerializer(obj_data,many=True)
            
            return format_response(True,MOD_EXAM_SUCCESS_MSG,data={"data_list":serialized_data.data},status_code=status.HTTP_200_OK,template_name='exam.html')
            
                
        except Exception as e:   
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')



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

def config_uat(filename=procedure_db, section='postgresql'):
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

class ModerationEffect(ListAPIView):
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
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='moderation_effect.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')
    def post(self,request):
        try:
            jsondata = request.data
            user = request.user
            moderation_id= jsondata['moderation_id']  
            description =  jsondata['description'] 
            programme_id =  jsondata['programme_id']
            programme_type =  jsondata['programme_type']
            programme_group =  jsondata['programme_group']
            programme_class =  jsondata['programme_class']
            
            status_fetch=State.objects.filter(label='IN PROGRESS').first()
            mod_status_data_exists = ModerationStatus.objects.filter(moderation_definition_id=moderation_id).first()
            if mod_status_data_exists:
                return format_response(False,MOD_EFFECT_ALREADY_MSG,status_code=status.HTTP_200_OK,template_name='exam.html')
            else:
                mod_status_data = ModerationStatus(moderation_definition_id=moderation_id,description=description,code=REGULAR,created_by=user,comments="Moderation effected",status=status_fetch) 
                mod_status_data.save()
                moderation_id_array=[]
                moderation_id_array.append(moderation_id)
                mod_status_id_list=[]
                mod_status_id_list.append(mod_status_data.id)
                programme_type_list =[]
                programme_type_list.append(programme_type)
                programme_group_list = []
                programme_group_list.append(programme_group)
                programme_class_list = []
                programme_class_list.append(programme_class)
                programme_id_list = []
                programme_id_list.append(programme_id)
                effected_by_list = []
                effected_by_list.append(request.user.id)
                
                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"moderation_definition":moderation_id_array,"moderation_status":mod_status_id_list,"effected_by":effected_by_list}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("call uok.moderation_effect_proc(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                return format_response(True,result[0],status_code=status.HTTP_200_OK,template_name='exam.html')
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')



        
      
# class ModerationApproval(ListAPIView):
#     def post(self,request):
#         try:
#             moderation_id=request.data['moderation_id']
#             comment=request.data['comment']
#             ModerationDefinitionobj=ModerationDefinition.objects.filter(id=moderation_id).first()
#             existingstatus = ModerationDefinitionobj.status.label
#             user = request.user
#             user_designation = Group.objects.filter(user=user).first()
#             desig = str(user_designation)
#             if existingstatus == "PENDING" and desig =="Assistant Registrar":
#                 ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="VERIFIED"))
#                 ModerationDefinitionobj.comments=comment
#                 ModerationDefinitionobj.updated_by=request.user
#                 ModerationDefinitionobj.updated_on=timezone.now()
#                 ModerationDefinitionobj.save()
                
#                 ModerationCourseMapperobj=ModerationCourseMapper.objects.filter(moderation_definition_id=moderation_id,status__label="PENDING").all()
#                 for modcourse in ModerationCourseMapperobj:
#                     modcourse.river.status.approve(as_user=request.user,next_state=State.objects.get(label="VERIFIED"))
#                     modcourse.comments=comment
#                     modcourse.updated_by=request.user
#                     modcourse.updated_on=timezone.now()
#                     modcourse.save()
                
#                 ModerationCourseMarkobj=ModerationCourseMark.objects.filter(moderation_course__in=ModerationCourseMapperobj,status__label="PENDING").all()
#                 for modcoursemark in ModerationCourseMarkobj:
#                     modcoursemark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="VERIFIED"))
#                     modcoursemark.comments=comment
#                     modcoursemark.updated_by=request.user
#                     modcoursemark.updated_on=timezone.now()
#                     modcoursemark.save()
                
#                 ModerationCourseMarkRuleobj=ModerationCourseMarkRule.objects.filter(moderation_course__in=ModerationCourseMapperobj,status__label="PENDING").all()
#                 for modcoursemarkrule in ModerationCourseMarkRuleobj:
#                     modcoursemarkrule.river.status.approve(as_user=request.user,next_state=State.objects.get(label="VERIFIED"))
#                     modcoursemarkrule.comments=comment
#                     modcoursemarkrule.updated_by=request.user
#                     modcoursemarkrule.updated_on=timezone.now()
#                     modcoursemarkrule.save()
                
#                 ModerationProgrammeMarkobj=ModerationProgrammeMark.objects.filter(moderation_definition_id=moderation_id,status__label="PENDING").all()
#                 for modprgmark in ModerationProgrammeMarkobj:
#                     modprgmark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="VERIFIED"))
#                     modprgmark.comments=comment
#                     modprgmark.updated_by=request.user
#                     modprgmark.updated_on=timezone.now()
#                     modprgmark.save()
                
                
#                 return format_response(True,MODERATION_APPORVE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')
            
            
#             elif existingstatus == "VERIFIED" and  desig in ["Deputy Registrar"]:
#                 ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="GRANTED"))
#                 ModerationDefinitionobj.comments=comment
#                 ModerationDefinitionobj.updated_by=request.user
#                 ModerationDefinitionobj.updated_on=timezone.now()
#                 ModerationDefinitionobj.save()
                
#                 ModerationCourseMapperobj=ModerationCourseMapper.objects.filter(moderation_definition_id=moderation_id,status__label="VERIFIED").all()
#                 for modcourse in ModerationCourseMapperobj:
#                     modcourse.river.status.approve(as_user=request.user,next_state=State.objects.get(label="GRANTED"))
#                     modcourse.comments=comment
#                     modcourse.updated_by=request.user
#                     modcourse.updated_on=timezone.now()
#                     modcourse.save()
                
#                 ModerationCourseMarkobj=ModerationCourseMark.objects.filter(moderation_course__in=ModerationCourseMapperobj,status__label="VERIFIED").all()
#                 for modcoursemark in ModerationCourseMarkobj:
#                     modcoursemark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="GRANTED"))
#                     modcoursemark.comments=comment
#                     modcoursemark.updated_by=request.user
#                     modcoursemark.updated_on=timezone.now()
#                     modcoursemark.save()
                
#                 ModerationCourseMarkRuleobj=ModerationCourseMarkRule.objects.filter(moderation_course__in=ModerationCourseMapperobj,status__label="VERIFIED").all()
#                 for modcoursemarkrule in ModerationCourseMarkRuleobj:
#                     modcoursemarkrule.river.status.approve(as_user=request.user,next_state=State.objects.get(label="GRANTED"))
#                     modcoursemarkrule.comments=comment
#                     modcoursemarkrule.updated_by=request.user
#                     modcoursemarkrule.updated_on=timezone.now()
#                     modcoursemarkrule.save()
                
#                 ModerationProgrammeMarkobj=ModerationProgrammeMark.objects.filter(moderation_definition_id=moderation_id,status__label="VERIFIED").all()
#                 for modprgmark in ModerationProgrammeMarkobj:
#                     modprgmark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="GRANTED"))
#                     modprgmark.comments=comment
#                     modprgmark.updated_by=request.user
#                     modprgmark.updated_on=timezone.now()
#                     modprgmark.save()
                
              
#                 return format_response(True,MODERATION_APPORVE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')
    

#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='500.html')   
        
class ModerationApproval(ListAPIView):
    def post(self,request):
        try:
            moderation_id=request.data['moderation_id']
            comment=request.data['comment']
            ModerationDefinitionobj=ModerationDefinition.objects.filter(id=moderation_id).first()
            existingstatus = ModerationDefinitionobj.status.label
            user = request.user
            user_designation = Group.objects.filter(user=user).all()
            desig=[]
            for i in user_designation:
                desig.append(i.name)
            if existingstatus == "PENDING" and  "Assistant Registrar" in desig:
                ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="VERIFIED"))
                ModerationDefinitionobj.comments=comment
                ModerationDefinitionobj.updated_by=request.user
                ModerationDefinitionobj.updated_on=timezone.now()
                ModerationDefinitionobj.save()
                ModerationCourseMapperobj=ModerationCourseMapper.objects.filter(moderation_definition_id=moderation_id,status_id=PENDING_STATE).all()
                next_state=State.objects.get(label="VERIFIED")
                for modcourse in ModerationCourseMapperobj:
                    modcourse.status=next_state
                    modcourse.comments=comment
                    modcourse.updated_by=request.user
                    modcourse.updated_on=timezone.now()
                    modcourse.save()
                ModerationCourseMarkobj=ModerationCourseMark.objects.filter(moderation_course__moderation_definition_id=moderation_id,status_id=PENDING_STATE).all()
                for modcoursemark in ModerationCourseMarkobj:
                    modcoursemark.status=next_state
                    modcoursemark.comments=comment
                    modcoursemark.updated_by=request.user
                    modcoursemark.updated_on=timezone.now()
                    modcoursemark.save()
                
                ModerationCourseMarkRuleobj=ModerationCourseMarkRule.objects.filter(moderation_course__moderation_definition_id=moderation_id,status__label="PENDING").all()
                for modcoursemarkrule in ModerationCourseMarkRuleobj:
                    modcoursemarkrule.status=next_state
                    modcoursemarkrule.comments=comment
                    modcoursemarkrule.updated_by=request.user
                    modcoursemarkrule.updated_on=timezone.now()
                    modcoursemarkrule.save()
                
                ModerationProgrammeMarkobj=ModerationProgrammeMark.objects.filter(moderation_definition_id=moderation_id,status__label="PENDING").all()
                for modprgmark in ModerationProgrammeMarkobj:
                    modprgmark.status=next_state
                    modprgmark.comments=comment
                    modprgmark.updated_by=request.user
                    modprgmark.updated_on=timezone.now()
                    modprgmark.save()
                
                
                
                return format_response(True,MODERATION_APPORVE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')
            
            
            elif existingstatus == "VERIFIED"   and  "Deputy Registrar" in desig:
                ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="GRANTED"))
                ModerationDefinitionobj.comments=comment
                ModerationDefinitionobj.updated_by=request.user
                ModerationDefinitionobj.updated_on=timezone.now()
                ModerationDefinitionobj.save()
                
                ModerationCourseMapperobj=ModerationCourseMapper.objects.filter(moderation_definition_id=moderation_id,status__label="VERIFIED").all()
                next_state=State.objects.get(label="GRANTED")
                for modcourse in ModerationCourseMapperobj:
                    modcourse.status=next_state
                    modcourse.comments=comment
                    modcourse.updated_by=request.user
                    modcourse.updated_on=timezone.now()
                    modcourse.save()
                ModerationCourseMarkobj=ModerationCourseMark.objects.filter(moderation_course__moderation_definition_id=moderation_id,status__label="VERIFIED").all()
                for modcoursemark in ModerationCourseMarkobj:
                    modcoursemark.status=next_state
                    modcoursemark.comments=comment
                    modcoursemark.updated_by=request.user
                    modcoursemark.updated_on=timezone.now()
                    modcoursemark.save()
                
                ModerationCourseMarkRuleobj=ModerationCourseMarkRule.objects.filter(moderation_course__moderation_definition_id=moderation_id,status__label="VERIFIED").all()
                for modcoursemarkrule in ModerationCourseMarkRuleobj:
                    modcoursemarkrule.status=next_state
                    modcoursemarkrule.comments=comment
                    modcoursemarkrule.updated_by=request.user
                    modcoursemarkrule.updated_on=timezone.now()
                    modcoursemarkrule.save()
                
                ModerationProgrammeMarkobj=ModerationProgrammeMark.objects.filter(moderation_definition_id=moderation_id,status__label="VERIFIED").all()
                for modprgmark in ModerationProgrammeMarkobj:
                    modprgmark.status=next_state
                    modprgmark.comments=comment
                    modprgmark.updated_by=request.user
                    modprgmark.updated_on=timezone.now()
                    modprgmark.save()
                
              
                return format_response(True,MODERATION_APPORVE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')
    

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='500.html')   

       
class ModerationDelete(ListAPIView):
    def post(self,request):
        try:
            moderation_id=request.data['moderation_id']
            comment=request.data['comment']
            ModerationDefinitionobj=ModerationDefinition.objects.filter(id=moderation_id,status__label="PENDING").first()
            existingstatus = ModerationDefinitionobj.status.label
            user = request.user
            user_designation = Group.objects.filter(user=user).first()
            desig = str(user_designation)
            if existingstatus == "PENDING" and desig =="Section Officer":
                ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                ModerationDefinitionobj.comments=comment
                ModerationDefinitionobj.updated_by=request.user
                ModerationDefinitionobj.updated_on=timezone.now()
                ModerationDefinitionobj.save()
                
                ModerationCourseMapperobj=ModerationCourseMapper.objects.filter(moderation_definition_id=moderation_id,status__label="PENDING").all()
                for modcourse in ModerationCourseMapperobj:
                    modcourse.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modcourse.comments=comment
                    modcourse.updated_by=request.user
                    modcourse.updated_on=timezone.now()
                    modcourse.save()
                
                ModerationCourseMarkobj=ModerationCourseMark.objects.filter(moderation_course=ModerationCourseMapperobj,status__label="PENDING").all()
                for modcoursemark in ModerationCourseMarkobj:
                    modcoursemark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modcoursemark.comments=comment
                    modcoursemark.updated_by=request.user
                    modcoursemark.updated_on=timezone.now()
                    modcoursemark.save()
                
                ModerationCourseMarkRuleobj=ModerationCourseMarkRule.objects.filter(moderation_course=ModerationCourseMapperobj,status__label="PENDING").all()
                for modcoursemarkrule in ModerationCourseMarkRuleobj:
                    modcoursemarkrule.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modcoursemarkrule.comments=comment
                    modcoursemarkrule.updated_by=request.user
                    modcoursemarkrule.updated_on=timezone.now()
                    modcoursemarkrule.save()
                
                ModerationProgrammeMarkobj=ModerationProgrammeMark.objects.filter(moderation_definition_id=moderation_id,status__label="PENDING").all()
                for modprgmark in ModerationProgrammeMarkobj:
                    modprgmark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modprgmark.comments=comment
                    modprgmark.updated_by=request.user
                    modprgmark.updated_on=timezone.now()
                    modprgmark.save()
                    
               
                return format_response(True,MODERATION_DELETE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')
            
            
            elif existingstatus == "VERIFIED" and  desig in ["Section Officer","Deputy Registrar","Assistant Registrar","Controller of Examination"]:
                ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                ModerationDefinitionobj.comments=comment
                ModerationDefinitionobj.updated_by=request.user
                ModerationDefinitionobj.updated_on=timezone.now()
                ModerationDefinitionobj.save()
                
                ModerationCourseMapperobj=ModerationCourseMapper.objects.filter(moderation_definition_id=moderation_id,status__label="VERIFIED").all()
                for modcourse in ModerationCourseMapperobj:
                    modcourse.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modcourse.comments=comment
                    modcourse.updated_by=request.user
                    modcourse.updated_on=timezone.now()
                    modcourse.save()
                    
                ModerationCourseMarkobj=ModerationCourseMark.objects.filter(moderation_course=ModerationCourseMapperobj,status__label="VERIFIED").all()
                for modcoursemark in ModerationCourseMarkobj:
                    modcoursemark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modcoursemark.comments=comment
                    modcoursemark.updated_by=request.user
                    modcoursemark.updated_on=timezone.now()
                    modcoursemark.save()
                
                ModerationCourseMarkRuleobj=ModerationCourseMarkRule.objects.filter(moderation_course=ModerationCourseMapperobj,status__label="VERIFIED").all()
                for modcoursemarkrule in ModerationCourseMarkRuleobj:
                    modcoursemarkrule.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modcoursemarkrule.comments=comment
                    modcoursemarkrule.updated_by=request.user
                    modcoursemarkrule.updated_on=timezone.now()
                    modcoursemarkrule.save()
                
                ModerationProgrammeMarkobj=ModerationProgrammeMark.objects.filter(moderation_definition_id=moderation_id,status__label="VERIFIED").all()
                for modprgmark in ModerationProgrammeMarkobj:
                    modprgmark.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    modprgmark.comments=comment
                    modprgmark.updated_by=request.user
                    modprgmark.updated_on=timezone.now()
                    modprgmark.save()
                
               
                return format_response(True,MODERATION_DELETE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')
    

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='500.html')   
        
class ModerationDefinitionModelView(ListAPIView):    
    def post(self,request):
        try:      
            modid=request.data["modeid"]
            mod_def=ModerationDefinition.objects.get(id=int(modid))
            hist = ModerationDefinition.history.filter(id=int(modid)).all()
            hist_serializer= ModeationDefenitonHistorySerializer(hist,many=True)
            md_course= ModerationCourseMapper.objects.filter(moderation_definition_id=mod_def.id)
            coslevlmod_data=MooderationCoureLevelserializer(md_course,many=True)
            serializer_data = MooderationViewserializer(md_course,many=True)
            mdtypemaster=ModerationTypeMaster.objects.all()
            mdlevelmark=[]
            type=[i.id for i in mdtypemaster]
            modiflevlmark=ModerationProgrammeMark.objects.filter(moderation_definition_id=mod_def.id,moderation_type__code__in=["01","02","05"])
            for j in modiflevlmark:
                modname=ModerationTypeMaster.objects.get(id=j.moderation_type_id)
                mdlevelmark.append({"Moderationtype":modname.name,"maxmark":mark_decrypt(j.max_mark)})
            return format_response(True,COURSES_FETCH_SUCCESS_MSG,data={"mode__view":serializer_data.data,"prg_levlMark":mdlevelmark,"coslevlmod":coslevlmod_data.data,"history_list":hist_serializer.data},template_name='moderation_definition_list.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class Resultpublishview(ListAPIView):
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
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='result_publish.html')
        except Exception as e:           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')
    def post(self,request):
        try:
            input_data=request.POST.get('data_list')
            json_data=json.loads(input_data)
            params = config_uat2()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute("CALL uok.result_publish_proc(%s,%s);",[Json(json_data),'res'])
            cur2 = conn.cursor('res')
            result = cur2.fetchall()
            result_view=[i[0] for i in result]
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"result_view":result_view},status_code=status.HTTP_200_OK,template_name='result_publish.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')


class ResultPublishAdd(ListAPIView):
    def post(self,request):
        try:
            jsondata = request.data
            user = request.user
            exam_id= jsondata['exam_id']  
            # description =  jsondata['description'] 
            result_check=ResultPublish.objects.filter(exam_id=exam_id,status__label="RESULT PUBLISHED").first()
            if result_check:
                return format_response(False,"Result already published",status_code=status.HTTP_200_OK)
            status_fetch=State.objects.filter(label='RESULT PUBLISHED').first()
            result_data = ResultPublish(exam_id=exam_id,date=date.today(),description="NA",created_by=user,comments="Result Published",status=status_fetch) 
            result_data.save()
            return format_response(True,RES_PUBLISH_SUCCESS_MSG,status_code=status.HTTP_200_OK,template_name='exam.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ResultPublishExamList(ListAPIView):

    def post(self,request):
        try:
            jsondata = request.data
            prgm_id= jsondata['programme_id']   
            obj_dcata = ProgrammeSemester.objects.filter(programme_id=prgm_id).all()
            result_generated_ids=ResultGenerationStatus.objects.filter(status_id=RESULT_GENERATED).values_list('exam_id',flat=True)
            examprgsem=ExamProgrammeSemesterMapping.objects.filter(exam_id__in=result_generated_ids,programme_semester__in=obj_dcata)
            serialized_data = ResultPublishExamListSerializer(examprgsem,many=True)           
            return format_response(True,MOD_EXAM_SUCCESS_MSG,data={"data_list":serialized_data.data},status_code=status.HTTP_200_OK,template_name='exam.html')        
        except Exception as e:   
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam.html')
