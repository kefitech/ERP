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
from django.contrib import messages
from django.http import HttpResponse
from rest_framework import status
from random import randint
from util import loggings
from django.contrib.auth.models import User,Group
from django.db.models.query_utils import Q
from django.utils import timezone
from iteration_utilities import unique_everseen
from django.core.files.storage import FileSystemStorage
import base64
from rest_framework.exceptions import (
 APIException,               
 ValidationError
)

logger=logging.getLogger(__name__)




def qp_uploads(doc_file,course_name):
    fs = FileSystemStorage(location=f"pegado/media/qp_upload/{course_name}",base_url=f"pegado/media/qp_upload/{course_name}")
    name = fs.save(doc_file.name, doc_file)
    urls = f"/{fs.url(name)}"
    return urls

#================================================================================#
#                QUESTION UPLOAD COURSE FETCH  API STARTS                        #
#================================================================================#



class QuestionPaperUploads(ListAPIView):




    def get(self,request):
 
        try:
            user = request.user
            panels_data=PanelMaster.objects.filter(panel_type__name=SETTER_PANEL_NAME,panel_designation__panel_member__user=user,status__pk__in=[PENDING_STATE,APPROVED_STATE]).all().values("id")
            panel_data = PanelExaminationCourse.objects.filter(status__pk__in=[PENDING_STATE,APPROVED_STATE],panel_exam__panel_id__in=panels_data).distinct("course")
            panel=PanelMemberListqpSerializer(panel_data,many=True)
            return format_response(True,COURSES_FETCH_SUCCESS_MSG,data={"courses":panel.data},template_name='question_paper_upload/qp_creation .html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='question_paper_upload/qp_creation .html')
            


    def post(self,request):
     
        try:       
            created_by = request.user
            pattern_id = request.POST.get('pattern_id')
            syllabus_id = request.POST.get('syllabus_id')
            course_id = request.POST.get('course_id')
            file_list = request.FILES.getlist("mydatas")
            course_name = CourseMaster.objects.filter(id=course_id).first().title
            status_fetch = State.objects.filter(label='PENDING').first()
            if not pattern_id or not syllabus_id or not file_list :
                return format_response(False,VALIDATION_ERRORS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
            list_of_files = [file_list[single_file:single_file+2] for single_file in range(0, len(file_list), 2)]
            if  (len(file_list) % 2) != 0 or not file_list:
                return format_response(False,UPLOAD_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)    
            for doc_pair in list_of_files:
                qnpaper_url = base64.b64encode(doc_pair[0].read())
                answerkey_url = base64.b64encode(doc_pair[1].read())
                qp_upload = QuestionPaperUploadSerializer(data=request.data)
                if qp_upload.is_valid(raise_exception=True):
                    panel_data = qp_upload.save(created_by=created_by,qp_pattern_id=pattern_id,syllabus_id=syllabus_id,question_paper=qnpaper_url,answer_key=answerkey_url,status=status_fetch)
  
            return format_response(True,QN_PAPER_UPLOAD_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='question_paper_upload/qp_creation .html') 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 




#================================================================================#
#                QUESTION UPLOAD COURSE FETCH  API ENDS                          #
#================================================================================#


#================================================================================#
#                 COURSE WISE SCHEME FETCH API STARTS                            #
#================================================================================#


class GetSchemes(ListAPIView):
    
    def get(self,request):
        try:

            course_id = request.GET.get('course_id')
            qp_blueprint = QuestionPaperBluePrintMaster.objects.filter(course_id = course_id).distinct("scheme")
            qp_scheme=QuestionblueprintschemeSerializer(qp_blueprint,many=True)
            return format_response(True,SCHEME_FETCH_MSG,data={"scheme_list":qp_scheme.data},status_code=status.HTTP_201_CREATED,template_name='question_paper_upload/qp_creation .html')
        
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='question_paper_upload/qp_creation .html')

#================================================================================#
#                 COURSE WISE SCHEME FETCH API ENDS                              #
#================================================================================#


#================================================================================#
#                 SCHEME WISE  SYLLABUS API STARTS                               #
#================================================================================#


class GetSyllabus(ListAPIView):
    
    def get(self,request):
        try:
            scheme_id = request.GET.get("scheme_id")
            qp_blueprint = SchemeSyllabusYear.objects.filter(scheme_id = scheme_id).distinct("syllabus")
            qp_syllabus=QuestionblueprintsyllabusSerializer(qp_blueprint,many=True)  
            return format_response(True,SYLLABUS_FETCH_MSG,data={"syllabus_list":qp_syllabus.data},status_code=status.HTTP_201_CREATED,template_name='question_paper_upload/qp_creation .html')
    
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='question_paper_upload/qp_creation .html')


#================================================================================#
#                     SCHEME WISE  SYLLABUS  API ENDS                            #
#================================================================================#


#================================================================================#
#                     QP PATTERN FETCH  API STARTS                               #
#================================================================================#

class GetQppatten(ListAPIView):
    
    def get(self,request):
        try:

            syllabus_id = request.GET.get("syllabus_id")
            course_id = request.GET.get("course_id")
            scheme_id = request.GET.get("scheme_id")
            qn_blueprints = QuestionPaperBluePrintMaster.objects.filter(course_id = course_id,scheme_id = scheme_id).all()
            qp_blueprint=QuestionPaperBluePrintfetchSerializer(qn_blueprints,many=True)  
            obj_data = SyllabusMaster.objects.filter(id = syllabus_id).first()
            serialized_data = QpSyllabusMasterSerializers(obj_data)            
            return format_response(True,QP_PATTERN_SYLLABUS_MSG,data={"qp_pattern":qp_blueprint.data,"syllabus_link":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='question_paper_upload/qp_creation .html')
    
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='question_paper_upload/qp_creation .html')


#================================================================================#
#                     QP PATTERN FETCH  API ENDS                                 #
#================================================================================#



#================================================================================#
#                     QP PATTERN PREVIEW  API STARTS                             #
#================================================================================#


class QpPatternPreview(ListAPIView):
    
    def get(self,request):
        try:
            pattern_id = request.GET.get("pattern_id")
            obj_data = QuestionPaperBluePrintMaster.objects.filter(id = pattern_id).first()
            serialized_data = QuestionPaperBluePrintPreviewMasterSerializer(obj_data)            
            return format_response(True,PREVIEW_SUCCESS,data={"pattern_link":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='question_paper_upload/qp_creation .html')
    
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='question_paper_upload/qp_creation .html')



#================================================================================#
#                     QP PATTERN PREVIEW  API ENDS                               #
#================================================================================#
