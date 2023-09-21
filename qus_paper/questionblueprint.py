from rest_framework.generics import ListAPIView
from rest_framework.views import APIView 
from util.models import *
from rest_framework.response import Response
from django.http import HttpResponse
from util.constants import *
from util.serializers import *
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
from util.serializers import *


#================================================================================#
#                   QUESTION BLUEPRINT PREVIEW API  START                           #
#================================================================================#

class Questionblueprint(ListAPIView):   
    def get(self,request):  

        try:     
            user = request.user  
            prg_group=ProgrammeGroupMaster.objects.all()

            # digi=DigitalFalseNumber.objects.all()
            # print("hai",digi)

            prg_groupserializers=ProgrammeGroupMasterPanelSerializers(prg_group,many=True)
            typedata = ProgrammeTypeMaster.objects.all()
            typeserializers = ProgrammeTypeMasterPanelSerializers(typedata,many=True)
            blueprint=QuestionPaperBluePrintMaster.objects.all()
            queblueprintsrlzr=QuestionblueprintSerializer(blueprint,many=True)
            data=queblueprintsrlzr.data        
            panel_obj = PanelMember.objects.filter(user = user).all()         
            if not panel_obj:
                return format_response(False,NOT_PANEL_MEMBER,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')                 
            panel_list = []            
            for panel_mem in panel_obj:
                if panel_mem.panel_desig.panel not in panel_list:
                    panel_list.append(panel_mem.panel_desig.panel)             
            panel_names =[]        
            for panel in panel_list:
                panel_names.append(panel.panel_type.name)
            if SETTER_PANEL_NAME not in  panel_names:
                return format_response(False,PERMISSION_DENIED,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')           
            courses = []
            for panel_objs in panel_list:
                panelexam_objs = PanelExamination.objects.filter(panel = panel_objs).all()
                for panel_exam in panelexam_objs:
                    panel_excourses = PanelExaminationCourse.objects.filter(panel_exam = panel_exam).all()
                    for panelex_course in panel_excourses:
                        if panelex_course.course not in courses:
                            courses.append(panelex_course.course)   
            program=[]
            for cour_obj in courses:
                prg=ProgrammeSemester.objects.filter(course_list=cour_obj)
                
                for prg_obj in prg:                          
                    program.append(prg_obj.programme)        
            
            programm_class=[]
            for prg_obj in program:
                print(prg_obj.programme_class)
                programm_class.append(prg_obj.programme_class)

            return format_response(True,PROGRAM_CLASS_FETCH_SUCCESS_MSG,data={"data":data,"groupdatas":prg_groupserializers.data,"typedatas":typeserializers.data,"classdatas":programm_class},template_name='questionblueprint/blueprint.html')
    
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')    
#================================================================================#
#                   QUESTION BLUEPRINT PREVIEW API  END                          #
#================================================================================#

#================================================================================#
#                   QUESTION BLUEPRINT  PROGRM SELECT API  START                           #
#================================================================================#


class BlueprintPrgmSelect(ListAPIView):
    def get(self, request):

        try:              
            programmegroup_id = int(request.GET.get('programmegroup_id'))            
            programmetype_id = int(request.GET.get('programmetype_id'))            
            programmeclass_id = int(request.GET.get('programmeclass_id'))        
            user = request.user        
            panel_obj = PanelMember.objects.filter(user = user).all()         
            if not panel_obj:
                return format_response(False,NOT_PANEL_MEMBER,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')                 
            panel_list = []            
            for panel_mem in panel_obj:
                if panel_mem.panel_desig.panel not in panel_list:
                    panel_list.append(panel_mem.panel_desig.panel)             
            panel_names =[]        
            for panel in panel_list:
                panel_names.append(panel.panel_type.name)
            if SETTER_PANEL_NAME not in  panel_names:
                return format_response(False,PERMISSION_DENIED,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')           
            courses = []
            for panel_objs in panel_list:
                panelexam_objs = PanelExamination.objects.filter(panel = panel_objs).all()
                for panel_exam in panelexam_objs:
                    panel_excourses = PanelExaminationCourse.objects.filter(panel_exam = panel_exam).all()
                    for panelex_course in panel_excourses:
                        if panelex_course.course not in courses:
                            courses.append(panelex_course.course) 
        
            program=[]
            for cour_obj in courses:
                prg=ProgrammeSemester.objects.filter(course_list=cour_obj)
                
                for prg_obj in prg:                          
                    program.append(prg_obj.programme)           
            programm=[]
            for prg_obj in program:       
                programm.append({"program_name":prg_obj.name,"program_id":prg_obj.id})                
            programmes = list(unique_everseen(programm))                    
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"program_list":programmes},status_code=status.HTTP_200_OK, template_name='questionblueprint/blueprint.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')    

 #================================================================================#
#                   QUESTION BLUEPRINT  PROGRM SELECT API END                         #
#================================================================================#
   


class QpBlueprintPreview(ListAPIView):#name change requried last we can look
    
    def get(self,request):
        try:
            pattern_id = request.GET.get("pattern_id")
           
            obj_data = QuestionPaperBluePrintMaster.objects.filter(id = pattern_id).first()
            serialized_data = QuestionPaperBluePrintPreviewMasterSerializer(obj_data)            
            return format_response(True,PREVIEW_SUCCESS,data={"pattern_link":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='questionblueprint/blueprint.html')
    
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')


#================================================================================#
#                   QUESTION BLUEPRINT  SCHEME SELECT API  START                           #
#================================================================================#

class BlueprintSchemeSelect(ListAPIView):
    def get(self, request):
        try:
            
            programme_id = int(request.GET.get('program_id'))  
            
            prgsem = UniversityRegulationSchemeProgramme.objects.filter(programme=programme_id)
            
            scheme_list=[]
            for prgsem_obj in prgsem:
               
                scheme_list.append({"schem_name":prgsem_obj.scheme.name,"scheme_id":prgsem_obj.scheme.id})         
            return format_response(True,SCHEME_FETCH_SUCCESS_MSG,data={"scheme_list":scheme_list  },status_code=status.HTTP_200_OK, template_name='questionblueprint/blueprint.html')
        except Exception as e:
           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')

#================================================================================#
#                   QUESTION BLUEPRINT  SCHEME SELECT API  END                          #
#================================================================================#


#================================================================================#
#                   QUESTION BLUEPRINT  SEMESTER SELECT API  START                           #
#================================================================================#
class BlueprintSemsesterSelect(ListAPIView):
    def get(self, request):
        try:
         
            user = request.user  
          
            panel_obj = PanelMember.objects.filter(user = user).all()         
            if not panel_obj:
                return format_response(False,NOT_PANEL_MEMBER,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')                 
            panel_list = []            
            for panel_mem in panel_obj:
                if panel_mem.panel_desig.panel not in panel_list:
                    panel_list.append(panel_mem.panel_desig.panel)             
            panel_names =[]        
            for panel in panel_list:
                panel_names.append(panel.panel_type.name)
            if SETTER_PANEL_NAME not in  panel_names:
                return format_response(False,PERMISSION_DENIED,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')           
            courses = []
            for panel_objs in panel_list:
                panelexam_objs = PanelExamination.objects.filter(panel = panel_objs).all()
                for panel_exam in panelexam_objs:
                    panel_excourses = PanelExaminationCourse.objects.filter(panel_exam = panel_exam).all()
                    for panelex_course in panel_excourses:
                        if panelex_course.course not in courses:
                            courses.append(panelex_course.course) 
           
            programme_id = int(request.GET.get('program_id'))  
            scheme_id = int(request.GET.get('scheme_id'))  
          
            
            semester_list=[]
            for cour_obj in courses:
            
                prgsem = ProgrammeSemester.objects.filter(programme=programme_id,course_list=cour_obj)
                for prgsem_obj in prgsem:
                  
                    semester_list.append({"semester_name":prgsem_obj.semester.name,"semester_id":prgsem_obj.semester.id})                    
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={"semester_list":semester_list},status_code=status.HTTP_200_OK, template_name='questionblueprint/blueprint.html')
        except Exception as e:
           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')   
    

#================================================================================#
#                   QUESTION BLUEPRINT  SEMESTER SELECT API  END                           #
#================================================================================#

#================================================================================#
#                   QUESTION BLUEPRINT  SYLLABUS SELECT API  START                           #
#================================================================================#
class BlueprintSyllabusSelect(ListAPIView):
    def get(self, request):
       
        try:
            programme_id = int(request.GET.get('program_id'))        
            semester_id = int(request.GET.get('semester_id'))            
            progsem=ProgrammeSemester.objects.filter(programme=programme_id,semester=semester_id )
            sems=[]
            for pgr_obj in progsem:
                prgcousem=ProgrammeCourseSemester.objects.filter(programme_semester=pgr_obj)
            
                for prgsem_obj in prgcousem:
                    sylbs=SyllabusDetails.objects.filter(programme_course_semester=prgsem_obj)
                
                    for sem_obj in sylbs:
                        sems.append(sem_obj.syllabus)                
            syllabus_list=[]
            for j in sems:
                syllabus_list.append({"syllabus_name":j.name,"syllabus_id":j.id})

            syllabuslist = list(unique_everseen(syllabus_list))
                
            return format_response(True,SYLLABUS_FETCH_SUCCESS_MSG,data={"syllabus_list":syllabuslist},status_code=status.HTTP_200_OK, template_name='questionblueprint/blueprint.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html') 

#================================================================================#
#                   QUESTION BLUEPRINT  SYLLABUS SELECT API  END                         #
#================================================================================#

#================================================================================#
#                   QUESTION BLUEPRINT  COURSE SELECT API  START                           #
#================================================================================#
class BlueprintCourseSelect(ListAPIView):
    def get(self, request):
        try:
            user = request.user             
            panel_obj = PanelMember.objects.filter(user = user).all()         
            if not panel_obj:
                return format_response(False,NOT_PANEL_MEMBER,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')                 
            panel_list = []            
            for panel_mem in panel_obj:
                if panel_mem.panel_desig.panel not in panel_list:
                    panel_list.append(panel_mem.panel_desig.panel)             
            panel_names =[]        
            for panel in panel_list:
                panel_names.append(panel.panel_type.name)
            if SETTER_PANEL_NAME not in  panel_names:
                return format_response(False,PERMISSION_DENIED,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')           
            courses = []
            for panel_objs in panel_list:
                panelexam_objs = PanelExamination.objects.filter(panel = panel_objs).all()
                for panel_exam in panelexam_objs:
                    panel_excourses = PanelExaminationCourse.objects.filter(panel_exam = panel_exam).all()
                    for panelex_course in panel_excourses:
                        if panelex_course.course not in courses:
                            courses.append(panelex_course.course) 
            course_list=[]

            for cour_obj in courses:
                course_list.append({"course_name":cour_obj.name,"course_id":cour_obj.id})     
            courselist = list(unique_everseen(course_list))
            return format_response(True,COURSES_FETCH_SUCCESS_MSG ,data={"course_list":courselist },status_code=status.HTTP_200_OK, template_name='questionblueprint/blueprint.html')

        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionblueprint/blueprint.html')  
        
