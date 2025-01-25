from django.shortcuts import render
from util.models import *
from.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
from util.constants import *
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
import random
from river.models import State
from river.utils.exceptions import RiverException   
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from iteration_utilities import unique_everseen #for remove dict
from util.loggings import logging
logger=logging.getLogger(__name__)
from datetime import datetime
from django.core.files.storage import FileSystemStorage
import os
from base64 import b64decode
from django.core.exceptions import PermissionDenied
from rest_framework import permissions
from django.http import HttpResponseForbidden


#================================================================================#
#                        QP_CODE GET AND POST  API STARTS                        #
#================================================================================#


class QpCodeEnter(ListAPIView):
    def get(self,request):
        try:          
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            status_data = [ACTIVE_STATE]
            schedule_status_data = [ACTIVE_STATE,PENDING_STATE]
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)   
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()       
            prgm_cors = ProgrammeCourseSemester.objects.filter(programme_semester__in=prpg_sem,status_id=ACTIVE_STATE)
            schld = ExaminationSchedule.objects.filter(programme_semester_course__in=prgm_cors,status__in=schedule_status_data).all()
            exam_dtls_list = []
            for x in schld:
                exam_dtls_list.append({"exam_title":x.exam.title,"exam_code":x.exam.code,"exam_id":x.exam.id,"prgm_name":x.programme_semester_course.programme_semester.programme.title,"sem_name":x.programme_semester_course.programme_semester.semester.title,"exam_name":x.exam.title,"schedule_status":x.status.label})         
            exam_data = list(unique_everseen(exam_dtls_list))
            exam_data = list(unique_everseen(exam_dtls_list))
            exam_data.sort(key=lambda x:x.get("exam_code"))
            return format_response(True,EXAM_DETAILS_FETCH_SUCCESS_MSG,data={"exam_data":exam_data},status_code=status.HTTP_202_ACCEPTED,template_name='qp_code_up.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self,request):
        try:

            created_by = request.user
            inactive_status = State.objects.get(id=INACTIVE_STATE)  
            active_status = State.objects.get(id=ACTIVE_STATE)  
            exam_type = ExaminationTypeMaster.objects.filter(id=2).first()
            exam_id =request.data['exam_id']
            scheme_id =request.data['scheme_id']  
            scheme = SchemeMaster.objects.filter(title=scheme_id).first()
            qp_codedict = request.data['qp_code']
            exm_mappr = QuestionPaperExamMapper.objects.filter(exam_id=exam_id,status_id=ACTIVE_STATE).first()
            if  exm_mappr:
                exm_mapprquery = QuestionPaperExamMapper.objects.filter(exam_id=exam_id,status_id=ACTIVE_STATE).values("qp_id")
                qp_query =QuestionPaper.objects.filter(pk__in=exm_mapprquery,status_id=ACTIVE_STATE).all()
                for qp in qp_query:
                    qp.status=inactive_status
                    qp.save()  
                exm_mapprquerys = QuestionPaperExamMapper.objects.filter(exam_id=exam_id,status_id=ACTIVE_STATE).all()
                for qp_map in exm_mapprquerys:
                    qp_map.status=inactive_status
                    qp_map.save()  
            for course_id , qp_code in qp_codedict.items():
                qp_blueprint = QuestionPaperBluePrintMaster.objects.filter(scheme=scheme,course_id = course_id).first()
                qn_paper = QuestionPaper.objects.create(qp_code=qp_code,qp_pattern=qp_blueprint,exam_type=exam_type,created_by=created_by,status=active_status)
                qpex_mapr = QuestionPaperExamMapper.objects.create(qp=qn_paper,exam_id=exam_id,created_by=created_by,status=active_status)
            return format_response(True,QP_CODE_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='qp_code_up.html')
        except Exception as e:
            logger.error(e,exc_info=True)
           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='qp_code_up.html')
            

#================================================================================#
#                        QP_CODE GET AND POST  API ENDS                          #
#================================================================================#


#================================================================================#
#               EXAM WISE PROGRAMME,SEM,SCHEME API STARTS                        #
#================================================================================#

class ExamWisePrgmSchmSem(ListAPIView):
    def get(self,request):
        try:            
            exam_id = request.GET.get("exam_id")        
            exm_prgm_sem = ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id).first()
            serializer_data = ExamProgrammeSemesterMappingFetchSerializer(exm_prgm_sem)
            exm_mapr = QuestionPaperExamMapper.objects.filter(exam_id=exam_id,status_id=ACTIVE_STATE).first()
            qpcode_exist=False
            if  exm_mapr:
                qpcode_exist=True        
            return format_response(True,EXAM_WISE_PRGM_SEM,data={"exm":serializer_data.data,"qpcode_exist":qpcode_exist},status_code=status.HTTP_202_ACCEPTED,template_name="qp_code_up.html")

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
#================================================================================#
#               EXAM WISE PROGRAMME,SEM,SCHEME API END                           #
#================================================================================#



#================================================================================#
#                         COURSE FETCH API STARTS                                #
#================================================================================#

class QpCodeCourseFetch(ListAPIView):

    def post(self,request):
        try:
            prgm_id= request.data['programme_id']
            semester_id = request.data['semester_id']
            prgm_sem = request.data['prgm_sem']
            scheme_name=request.data['schemeid']
            exm=request.data['examid']
            # obj_data = ProgrammeSemester.objects.filter(programme = prgm_id,semester=semester_id).all() 
            exm = Examination.objects.filter(id = exm)

            serialized_data = ExamwiseCourse(exm,many=True,context={'scheme_name': scheme_name})   
            # serialized_data = SemesterwiseCourse(obj_data,many=True,context={'scheme_name': scheme_name})         
      
            return format_response(True,COURSE_FETCH_SUCCESS_MSG_QPCODE,data={"data_list":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='qp_code_up.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='qp_code_up.html')


#================================================================================#
#                         COURSE FETCH API ENDS                                  #
#================================================================================#            
            
           

