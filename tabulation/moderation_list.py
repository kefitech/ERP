from ast import mod
from urllib import request
from rest_framework.generics import ListAPIView
from rest_framework.views import APIView 
from util.models import *
from rest_framework.response import Response
from util.loggings import logging
logger=logging.getLogger(__name__)
from django.http import HttpResponse
from util.constants import *
from tabulation.serializers import *
import logging,traceback
from django.shortcuts import render
import json
from django.utils import timezone
from random import randint
from django.contrib import messages
from django.http import HttpResponse
from rest_framework import status
from random import randint
from util import loggings
from iteration_utilities import unique_everseen
from cryptography.fernet import Fernet







def mark_decrypt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key=privatefile.read()
    f=Fernet(private_key.encode())
    decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()
   
    return decrypted_mark

class ModerationDefinitionList(ListAPIView):
    
    def get(self,request):  
        try:
            user=request.user
            usr_permission = user.groups.filter(name__in=['Assistant Section Officer',"Section Officer","Assistant Registrar","Controller of Examination","Deputy Registrar"]).exists()  
            if usr_permission == False:
                return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
        
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
    
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()       
            exam_prgme = ExamProgrammeSemesterMapping.objects.filter(programme_semester__in=prpg_sem).values_list('exam_id',flat=True)
            exm_list=list(exam_prgme) 
            exm_active=[]
            examcode=[] 
            examobj = Examination.objects.filter(id__in=exm_list,status_id=ACTIVE_STATE)
            for exmob in examobj:
                exm_active.append(exmob.id)
                examcode.append({'examcode':exmob.code ,'examid':exmob.id})
           
            modlist=[]
            
            for exm in exm_active:

                mod_def=ModerationDefinition.objects.filter(exam_id=int(exm)).first()
                if mod_def:          
                    md_course= ModerationCourseMapper.objects.filter(moderation_definition_id=int(mod_def.id))
                
                    serializer_data = MooderationCourserializer(md_course,many=True)
                    
                    qusdata=serializer_data.data 
            
                    for qus in qusdata:
                        modlist.append({"id":qus["ide"],"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["statuslist"]})
               
                  
            mod_status=[]
            modstatus=ModerationDefinition.objects.all()
            serializer_data =ModeationDefenitonstautsSerializer(modstatus,many=True)
                    
            
            qusdat=serializer_data.data     
            
            for qus in qusdat:
                mod_status.append({"status": qus["status"]}) 

            status_list = list(unique_everseen(mod_status)) 
            exam_data = list(unique_everseen(examcode))
            mode_data=list(unique_everseen(modlist))
           
        
            return format_response(True,MODERATION_LIST_FETCH_SUCCESS_MSG,data={"mode_list":mode_data,"exam_code":exam_data,"status_list":status_list},template_name='moderation_definition_list.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ModerationDefinitionView(ListAPIView):

     
    def post(self,request):
        try:       
            exmid=request.data["exm_code"]
        
       
            status=request.data["status"]

            if status != NONE:
              
                next_status =State.objects.get(label=status)      
                exam=Examination.objects.get(id=int(exmid))
       
                mod_def=ModerationDefinition.objects.filter(exam=exam,status=next_status).first()
                if mod_def:  
        
                    md_course= ModerationCourseMapper.objects.filter(moderation_definition_id=mod_def.id)
                    serializer_data = MooderationCourserializer(md_course,many=True)
                    modlist=[]
                    qusdata=serializer_data.data
        
                    for qus in qusdata:
                        modlist.append({"id":qus["ide"],"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["statuslist"]})

                    mode_data=list(unique_everseen(modlist))
            
                    return format_response(True,MODERATION_VIEW_FETCH_SUCCESS_MSG,data={"mod_list_view":mode_data},template_name='moderation_definition_list.html')
                else:
                    return format_response(True,MODERATION_VIEW_FETCH_SUCCESS_MSG,data={"mod_list_view":None},template_name='moderation_definition_list.html')
            else:
                exam=Examination.objects.get(id=int(exmid))
       
                mod_def=ModerationDefinition.objects.filter(exam=exam).first()
                
                if mod_def:  
        
                    md_course= ModerationCourseMapper.objects.filter(moderation_definition_id=mod_def.id)
                    serializer_data = MooderationCourserializer(md_course,many=True)
                    modlist=[]
                    qusdata=serializer_data.data
        
                    for qus in qusdata:
                        modlist.append({"id":qus["ide"],"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["statuslist"]})

                    mode_data=list(unique_everseen(modlist))
            
                    return format_response(True,MODERATION_VIEW_FETCH_SUCCESS_MSG,data={"mod_list_view":mode_data},template_name='moderation_definition_list.html')
                else:
                    return format_response(True,MODERATION_VIEW_FETCH_SUCCESS_MSG,data={"mod_list_view":None},template_name='moderation_definition_list.html')



        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class ModerationDefinitionModelView(ListAPIView):    
    def post(self,request):

        try:
       
            modid=request.data["modeid"]
            mod_def=ModerationDefinition.objects.get(id=int(modid))
            historylist=[]      
            moddata=ModeationDefenitonHistorySerializer(mod_def)
            historylist.append(moddata.data)
            md_course= ModerationCourseMapper.objects.filter(moderation_definition_id=mod_def.id)
            new_data=MooderationCoureLevelserializer(md_course,many=True)
            dat_data= new_data.data
            coslevlmod=[]
            for qus in dat_data:
          
                coslevlmod.append({"sub_mark":qus["subjectmark"],"common_mark":qus["commonmark"],"bol_both":qus["boolianboth"],"bol_common":qus["booliancommon"],"course":qus["course"]})





        
            serializer_data = MooderationViewserializer(md_course,many=True)
            modviewlist=[]
            qusdata=serializer_data.data
       
            for qus in qusdata:
            # modviewlist.append({"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["status"],"exam":qus["exam"],"moderation_code":qus["moderation_code"],"scheme":qus["scheme"],"academic_year":qus["academic_year"]})
                modviewlist.append({"id":qus["ide"],"programme":qus["programme"],"Examcode":qus["exmcode"],"Moderation_Name":qus["moderation_name"],"semester":qus["semester"],"status":qus["status"],"exam":qus["exam"],"scheme":qus["scheme"],"academic_year":qus["academic_year"],"monthandyear":qus["monthandyear"]})
    
            type=[]
            # mdtypemaster=ModerationTypeMaster.objects.all()
            mdtypemaster=ModerationTypeMaster.objects.filter(name__in=['Class Moderation','Semester Moderation','Group Moderation'])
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




class ModerationDefinitionModelDelete(ListAPIView):
    def post(self,request):
        try:
            modid=int(request.data["modeid"])
            mod_def=ModerationStatus.objects.filter(moderation_definition_id=modid,status_id__in=[MODERATION_COMPLETED, MODERATION_IN_PROGRESS]).exists()
            
            if mod_def is False:

                ModerationDefinitionobj=ModerationDefinition.objects.filter(pk = modid).first()
                # print("\nStatusID: ",ModerationDefinitionobj.status_id)
                # print("\nModeratinoID: ",ModerationDefinitionobj.id)
                # mod_def_obj = ModerationDefinitionobj.river.status.get_available_approvals(as_user=request.user)
                # mod_def_obj = ModerationDefinition.river.status.get_on_approval_objects(as_user=request.user)
                # print("Approval status: ",len(mod_def_obj), mod_def_obj)
                try:
                    #Soft delete for ModerationDefinition as django-river prevents hard delete
                    ModerationDefinitionobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label="DELETE"))
                    ModerationDefinitionobj.updated_by=request.user
                    ModerationDefinitionobj.updated_on=timezone.now()
                    ModerationDefinitionobj.save()

                    #Hard delete for rest of dependent objects
                    mod_crs_map = ModerationCourseMapper.objects.filter(moderation_definition_id=int(modid)) # donot add delete here
                    mod_crs_map_idList = []
                    for item in mod_crs_map:
                        mod_crs_map_idList.append(item.id)

                    ModerationCourseMark.objects.filter(moderation_course_id__in = mod_crs_map_idList).delete()
                    # print("ModerationCourseMark--> pgd_mod_crs_mark.. deleted....")
                    ModerationCourseMarkRule.objects.filter(moderation_course_id__in = mod_crs_map_idList).delete()
                    # print("ModerationCourseMarkRule--> pgd_mod_crs_mark_comb.. deleted....")

                    ModerationCourseMapper.objects.filter(moderation_definition_id=int(modid)).delete()
                    # print("ModerationCourseMapper--> pgd_mod_crs.. deleted....")

                    ModerationDocument.objects.filter(moderation_definition_id=int(modid)).delete()
                    # print("ModerationDocument--> pgd_mod_doc.. deleted....")

                    ModerationProgrammeMark.objects.filter(moderation_definition_id=int(modid)).delete()
                    # print("ModerationProgrammeMark--> pgd_mod_prgm_mark.. deleted....")


                    return format_response(True,MODERATION_DELETE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='moderation_definition_list.html')

                except Exception as g:
                    # print("Approval issue")
                    logger.error(g,exc_info=True)
                    return format_response(False, MODERATION_CANNOT_DELETE, {},status_code=status.HTTP_200_OK)

            else:
                return format_response(False, MODERATION_CANNOT_DELETE, {},status_code=status.HTTP_200_OK)
        except Exception as e:
            # print("Error Detected...\n")
            # logger.error(e,exc_info=True)
            return format_response(False, "Something went wrong.", {},status_code=status.HTTP_200_OK)






