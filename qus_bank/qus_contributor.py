from traceback import print_tb
from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings 
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import  *
import datetime
from django.contrib import messages
import logging
from logging import *
logger=logging.getLogger(__name__)
 
#================================================================================#
#                   QUESTION CONTRIBUTOR INVITE  START                           #
#================================================================================#
    

def mail_sender(usr_id,subject,content,password,fieldvalue):
    to = []
    for i in usr_id:
        user = User.objects.get(id=i)
        user_email = user.email
        to.append(user_email)
    html_content = render_to_string('qus_contrib_email_invite_screen.html',{'username':user.email,'pass':password,'program_list':fieldvalue})   
    
    from_email =settings.DEFAULT_FROM_EMAIL
    send_mail(subject,None, from_email,to,html_message=content + html_content)

class QusContributorInviteProgrammeSelect(ListAPIView):
  def get(self,request):
    
    pgm_type  =request.GET.get('prgm_type_id')
    pgm_grp =request.GET.get('prgm_grp_id')    
    prg_obj = Programme.objects.all().filter(status=ACTIVE_STATE,programme_group=pgm_grp,programme_type=pgm_type)  
    serialized = ProgrammeListSerializer(prg_obj,many =True)
   
    return format_response(True,QUS_CONTRIBUTOR_INVITE_SUCCESS_MSG,data={'pg_list':serialized.data},status_code=status.HTTP_201_CREATED,template_name='question_contributor_invite.html')
  
class QusContributorInvite(ListAPIView):
    permission_classes = (IsAuthenticated,)
    def get(self,request,format= None):      
        pgm_type_list = ProgrammeTypeMaster.objects.all()
        pgm_group_list = ProgrammeGroupMaster.objects.all()     
        # pgm_list = Programme.objects.all()  
        return format_response(True,QUS_CONTRIBUTOR_INVITE_SUCCESS_MSG,data={'pg_ty_list':pgm_type_list,'pg_gp_list':pgm_group_list},status_code=status.HTTP_201_CREATED,template_name='question_contributor_invite.html')

    
    def post(self,request,*args,**kwargs):      
        try:
            created_by =request.user
            dict_data =request.data       
            
            subject = dict_data["subject"]
            content = dict_data["editor"]             
            mail_data = dict_data["email"]           
            # program_List = dict_data.getlist("program_id[]") 
            program_List = dict_data.getlist("program_id") 
               
            mail_lists = mail_data.split (",")
            mail_List =[]
            for maillists in mail_lists:
                mail_List.append(maillists)               
            for maillist in mail_List:                
                user =User.objects.create(username =maillist,email = maillist,is_staff = 'True')                
                usr_id =user.id
                password =User.objects.make_random_password(length=14)
                user.set_password(password)                 
                user_list= []            
                user_list.append(user.id)                                             
                user.save()   
                qusContrib = QuestionContributor(created_by = created_by,user_id = usr_id)
                qusContrib.save()                                 
                field_list = []
                for pgmlists in program_List:                    
                    pgm_obj = Programme.objects.get(pk = pgmlists)
                    pgm_data = pgm_obj.id
                    field_name = 'title'
                    field_object = Programme._meta.get_field(field_name)
                    field_value = getattr(pgm_obj, field_object.attname)                
                    field_list.append(field_value)                    
                    qusContrbPgmMap = QuestionContributorProgramme(created_by = created_by,qus_contributor_id = qusContrib.id,programme_id=pgm_data)
                    qusContrbPgmMap.save()                                               
                mail_sender(user_list,subject,content,password,field_list)             
            messages.success(request, QUS_CONTRIBUTOR_INVITE_SUCCESS_MSG)                       
            return format_response(True,QUS_CONTRIBUTOR_INVITE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='question_contributor_invite.html')
         
        except Exception as e:
            logger.error(e,exc_info=True)
            messages.error(request, QUS_CONTRIBUTOR_INVITE_FAILURE_MSG)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='question_contributor_invite.html')

#================================================================================#
#                       QUESTION CONTRIBUTOR INVITE END                          #
#================================================================================#
 



#================================================================================#
#       QUESTION CONTRIBUTOR PROGRAMME LISTING API   START                       #
#================================================================================#


class QusContributorProgrammeListing(ListAPIView):
  permission_classes = (IsAuthenticated,)
  def get(self,request):

    try:
      user = request.user      
      user_obj = QuestionContributor.objects.filter(user = request.user).first()      
      serialized_data = QuestionContributorSerializer(user_obj)     
      return format_response(True,QUS_CONTRIBUTOR_PROGRAMME_LIST_SUCCESS_MSG,data=serialized_data.data,status_code=status.HTTP_201_CREATED,template_name='course_select.html')
         
    except Exception as e:      
        logger.error(e,exc_info=True)               
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_select.html')

 
#================================================================================#
#       QUESTION CONTRIBUTOR PROGRAMME LISTING API   END                         #
#================================================================================#



#================================================================================#
#       QUESTION CONTRIBUTOR SCHEME SYLLABUS LISTING  API   START                #
#================================================================================#


 
 
class QusContributorSchemeSyllabusList(ListAPIView):
    permission_classes = (IsAuthenticated,)
    def post(self,request):
      try:
        prgm_id = request.data["programme_id"]  
        obj_data = UniversityRegulationSchemeProgramme.objects.filter(programme = prgm_id).all()         
        serialized_data = UniversityRegulationSchemeProgrammeSerializer(obj_data,many = True)
        return format_response(True,QUS_CONTRIBUTOR_SCHEME_SYLLABUS_LISTING_SUCCESS_MSG,data={"scheme_list":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='qus_contrib_prgm_schm_syllabus_slct.html')
        
      except Exception as e:     
        logger.error(e,exc_info=True)               
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='qus_contrib_prgm_schm_syllabus_slct.html')



#================================================================================#
#       QUESTION CONTRIBUTOR SCHEME SYLLABUS LISTING  API   END                  #
#================================================================================#

#================================================================================#
# QUESTION CONTRIBUTOR  SYLLABUS WISE SEMESTER_COURSE LISTING  API START #
#================================================================================#



class QusContribSyllabusCourseSelection(ListAPIView):
    permission_classes = (IsAuthenticated,)
    
    def post(self,request):
      try:
        syllabus_id = request.data["syllabus_id"]
        obj_data = SyllabusMaster.objects.filter(id = syllabus_id).first()
        serialized_data = SyllabusMasterSerializer(obj_data)
        return format_response(True,QUS_CONTRIBUTOR_COURSE_LISTING_SUCCESS_MSG,data=serialized_data.data,status_code=status.HTTP_201_CREATED,template_name='course_select.html')
        
      except Exception as e:   
        logger.error(e,exc_info=True)              
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_select.html')



#================================================================================#
# QUESTION CONTRIBUTOR SYLLABUS WISE SEMESTER_COURSE LISTING  API END   #
#================================================================================#


#================================================================================#
# QUESTION CONTRIBUTOR COURSES SELECTION AND SUBMIT API START                        #
#================================================================================#

class QusContribSubmitCourseSelect(ListAPIView):
    permission_classes = (IsAuthenticated,)
    def post(self,request): 
      try:
        user = request.user
        created_by = user
        prgm_id = request.data["qus_contributor_prgm"]
        course_list = request.data["course"]
        status_fetch = State.objects.get(id=PENDING_STATE) 
        for courselist in course_list :
          serialized_data = QuestionContributorCourseSerializer(data = request.data)
          if serialized_data.is_valid(raise_exception=True):
            serialized_data.save(created_by=created_by,qus_contributor_prgm_id=prgm_id,course_id=courselist,status =status_fetch) 
        return format_response(True,QUS_CONTRIBUTOR_COURSE_SUBMIT_SUCCESS_MSG,data=serialized_data.data,status_code=status.HTTP_200_OK,template_name="course_select.html")         
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='course_select.html')


#================================================================================#
# QUESTION CONTRIBUTOR COURSES SELECTION AND SUBMIT  API END   #
#================================================================================#




