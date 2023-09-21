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



#================================================================================#
#                QUESTION  APPROVE API STARTS                        #
#================================================================================#

class QuestionApprove(ListAPIView):

    
    def get(self,request):

        try:
            user = request.user        
            panel_obj = PanelMember.objects.filter(user = user).all()         
            if not panel_obj:
                return format_response(False,NOT_PANEL_MEMBER,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')                 
            panel_list = []            
            for panel_mem in panel_obj:
                if panel_mem.panel_desig.panel not in panel_list:
                    panel_list.append(panel_mem.panel_desig.panel)             
            panel_names =[]        
            for panel in panel_list:
                panel_names.append(panel.panel_type.name)
            if SETTER_PANEL_NAME not in  panel_names:
                return format_response(False,PERMISSION_DENIED,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')           
            courses = []
            for panel_objs in panel_list:
                panelexam_objs = PanelExamination.objects.filter(panel = panel_objs).all()
                for panel_exam in panelexam_objs:
                    panel_excourses = PanelExaminationCourse.objects.filter(panel_exam = panel_exam).all()
                    for panelex_course in panel_excourses:
                        if panelex_course.course not in courses:
                            courses.append(panelex_course.course)         
            return format_response(True,COURSES_FETCH_SUCCESS_MSG,data={"courses":courses},template_name='approve.html')
            
                 
            
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')

    def post(self,request):

        try:

        
        
            cour= request.POST.get('course_list', False)    
            she= request.data["scheme_list"]            
            course_obj =CourseMaster.objects.get(id=cour)           
            scheme_obj =SchemeMaster.objects.get(id=she)
            syll= request.data["syllabus_list"]           
            status=request.data["status_list"] 
            
            next_status = State.objects.get(label=status)            
           
            syll_obj=SyllabusMaster.objects.get(id=syll)
            questionpape=[]       
            questionpa=[] 
            
            blue_print=QuestionPaperBluePrintMaster.objects.filter(course=course_obj,scheme=scheme_obj)    
              
            for blu in blue_print:

                
                 
               
                Questionupld=QuestionPaperUpload.objects.filter(qp_pattern=blu,syllabus=syll_obj,status=next_status.id) 
                Questionupldee=QuestionPaperUpload.objects.filter(qp_pattern=blu)  
                
            
                states=[]                  
                for que in Questionupldee:              
                  
                    states.append(str(que.status))              
                if APPROVE  in states:

                   
                    Questionupldee=QuestionPaperUpload.objects.filter(qp_pattern=blu,status=next_status.id)
                    questionserilaizer=QuestionApprove_status(Questionupldee,many=True)                
                    data=questionserilaizer.data
                    return format_response(True,"success",data={"question":data},template_name='approve.html') 
                else:
                    questionserilaizer=QuestionApprove_status(Questionupld,many=True)                
                    data=questionserilaizer.data
                    for dat in data:    
                        questionpape.append(dat)

                    return format_response(True,"success",data={"questionpape":questionpape},template_name='approve.html') 
                    
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,template_name='approve.html')


#================================================================================#
#                QUESTION APPROVE API ENDS                          #
#================================================================================#


#================================================================================#
#                 COURSE WISE SCHEME FETCH API STARTS                            #
#================================================================================#


class ApproveSchemes(ListAPIView):
    
    def get(self,request):
        try:

            course_id = request.GET.get('course_id')        
            qp_blueprint = QuestionPaperBluePrintMaster.objects.filter(course_id = course_id).all()        
            scheme_list =[]
            for qp_blueobj in qp_blueprint:
                if {"title":qp_blueobj.scheme.title,"id":qp_blueobj.scheme.id} not in scheme_list:
                    scheme_list.append({"title":qp_blueobj.scheme.title,"id":qp_blueobj.scheme.id})
            schemes = list(unique_everseen(scheme_list))              
            return format_response(True,"success",data={"scheme_list":schemes},status_code=status.HTTP_201_CREATED,template_name='approve.html')

        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')

#================================================================================#
#                 COURSE WISE SCHEME FETCH API ENDS                              #
#================================================================================#


#================================================================================#
#                 SCHEME WISE  SYLLABUS API STARTS                               #
#================================================================================#


class ApproveSyllabus(ListAPIView):


    
    def get(self,request):

        try:
        
            scheme_id = request.GET.get("scheme_id")         
            syllabus_years = SchemeSyllabusYear.objects.filter(scheme_id = scheme_id).all()
            syllabus_list = []
            for syllabus_yr in syllabus_years:
                if {"title":syllabus_yr.syllabus.title,"id":syllabus_yr.syllabus.id} not in syllabus_list:
                    syllabus_list.append({"title":syllabus_yr.syllabus.title,"id":syllabus_yr.syllabus.id})
            syllabus = list(unique_everseen(syllabus_list))            
            return format_response(True,"success",data={"syllabus_list":syllabus},status_code=status.HTTP_201_CREATED,template_name='approve.html')

        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')




#================================================================================#
#                     SCHEME WISE  SYLLABUS  API ENDS                            #
#================================================================================#

#================================================================================#
#             STATUS API STARTS                               #
#================================================================================#



 



class StatusFetch(ListAPIView):

    
    def get(self,request):

        try:
            
            course_id = request.GET.get('scheme_id') 
            Qus_status=[]
            Ques=QuestionPaperUpload.objects.all()           
            quesserilaizer=QuestionApprove_status(Ques,many=True)
            qusdata=quesserilaizer.data     
           
            for qus in qusdata:
                Qus_status.append({"status": qus["status"]}) 
            
            status_list = list(unique_everseen(Qus_status))      
            return format_response(True,"success",data={"status_list":status_list},status_code=status.HTTP_201_CREATED,template_name='approve.html')

        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')



#================================================================================#
#                 Question Paper APPROVE API STARTS                               
#================================================================================#


class QuestionApproveApi(ListAPIView):
    def post(self,request):
        try:

            
            approved_by = request.user         
            updated_on = timezone.now() 
            jsondata = request.data            
            approval_id=jsondata.get('approval_id')
      
        
            status=jsondata.get('next_status') 
            codee=jsondata.get('code') 
            
            next_status = State.objects.get(label=status)       
            panel=QuestionPaperUpload.objects.filter(id=approval_id).first()     
            my_model_objects = QuestionPaperUpload.river.status.get_available_approvals(as_user=approved_by)   
            
            panel.river.status.approve(as_user=approved_by,next_state=next_status)          
            panel.updated_by=approved_by            
            panel.updated_on=updated_on
            panel.save()           
            panal=QuestionPaperUpload.objects.filter(id=approval_id) 
    
            for pan in panal:

                courseid=pan.qp_pattern.course
            prgcoursem=ProgrammeCourseSemester.objects.filter(course=courseid) 
                
            if status==APPROVE:
                qsar=[]      
                qpobj=QuestionPaperUpload.objects.get(id=approval_id)
                qsar.append(qpobj)                         
                for qs in qsar:                  
                    code = codee      
                    created_on = timezone.now()
                    quspap=qs.question_paper_url
                    qpattern=qs.qp_pattern                 
                    answerurl=qs.answer_key_url
                    examtype=qs.qp_pattern.exam_type                  
                    quspaper=QuestionPaper(qp_code=code,qp_pattern=qpattern,question_paper_url=quspap,answer_key_url=answerurl,exam_type=examtype,qp_uploaded=approved_by,created_by=approved_by,created_on=created_on)
                    
                    quspaper.save()
                
                for prg in prgcoursem:
                    exams= Examination.objects.get(programme_semester_course=prg)                        
                    qusexm_mapper=QuestionPaperExamMapper(qp=quspaper,exam=exams,created_by=approved_by,created_on=created_on)
                
                    qusexm_mapper.save()

            return format_response(True,QUESTION_PAPER_APPROVED_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='approve.html')
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,template_name='approve.html')
# #================================================================================#
#                 Question Paper APPROVE API ENDS                               
#================================================================================#


#================================================================================#
#                 Question Paper DELETE API STARTS                               
#================================================================================#
class QuestionPaperDeleteApi(ListAPIView):
    def post(self,request):

        try:
          
            approved_by = request.user            
            updated_on = timezone.now() 
            jsondata = request.data
            approval_id=jsondata.get('deletion_id')  
                                
            stats=jsondata.get('next_status')   
                
            next_status = State.objects.get(label=stats)  
        
            panel=QuestionPaperUpload.objects.filter(id=approval_id).first() 
            my_model_objects = QuestionPaperUpload.river.status.get_available_approvals(as_user=approved_by)          
            panel.river.status.approve(as_user=approved_by,next_state=next_status)
            panel.updated_by=approved_by        
            panel.updated_on=updated_on
            panel.save()          

            return format_response(True,QUESTION_PAPER_DELETED,{},status_code=status.HTTP_201_CREATED,template_name='approve.html')

        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')

#================================================================================#
#                 Question Paper DELETE API ENDS                             
#================================================================================#

#================================================================================#
#                 QuestionPaperview API STARTS                         
#================================================================================#     

class QuestionPaperview(ListAPIView):

    
    def get(self,request,pk):

        try:
            qusupload=QuestionPaperUpload.objects.filter(id=pk)
            questionserilaizer=QuestPaperviewSerializer(qusupload,many=True)                
            data=questionserilaizer.data
            hitoryserilaizer=QuspaperuploadHistorySerializer(qusupload,many=True)  
            historydata=hitoryserilaizer.data

            return format_response(True,QUESTION_PAPER_DELETED,data={"render_list":data,"history_data":historydata},status_code=status.HTTP_201_CREATED,template_name='approve.html')

        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='approve.html')

#================================================================================#
#                  QuestionPaperview API ENDS                    
#================================================================================#     




