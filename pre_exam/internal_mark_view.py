from django.shortcuts import render
from util.models import *
from util.serializers import *
from .serializers import *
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
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from datetime import datetime, date

logger=logging.getLogger(__name__)


class InternalMarkDetails(ListAPIView):  
    def get(self,request,pk):
        try:
            return format_response(True,'',data={},status_code=status.HTTP_200_OK, template_name='internal_mark_indiv.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class InternalMarkView(ListAPIView):
    
    def get(self,request):
        try:
            pk=request.GET.get('id')
            collegecourseinternalmark=CollegewiseCourseInternalMarkPublish.objects.filter(id=pk).first()
            colg_batch_prgm_sem=collegecourseinternalmark.colg_batch_prgm_sem
            stdsem=StudentSemester.objects.filter(colg_batch_prgm_sem=colg_batch_prgm_sem
                ).order_by('student_details__candidate_code').exclude(student_details__student__user__groups__id=53)
            int_mark_stud_serializer=InternalMarkStudentSerializer(stdsem,many=True)
            prgm_semester=collegecourseinternalmark.colg_batch_prgm_sem.prgm_semester
            programmecoursesemester=ProgrammeCourseSemester.objects.filter(programme_semester=prgm_semester).order_by('course_order')
            prg_cours_int_mark=ProgrammeCourseSemesterInnternalmarkserializer(programmecoursesemester,many=True)
            return format_response(True,'',data={'stud_marks': int_mark_stud_serializer.data,'prg_cours_int_mark':prg_cours_int_mark.data,"id":pk},status_code=status.HTTP_200_OK, template_name='internal_mark_indiv.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class CollegeList(ListAPIView):
    
    def post(self,request):
        try:
            jsondata = request.POST.get
            sem_id=jsondata('sem_id')
            prg_id=jsondata('prg_id')
            adm_id=jsondata('adm_id')

            collegeProgramme=CollegeProgramme.objects.filter(programme__id=prg_id)
            collegebatchprogramme=CollegeBatchProgramme.objects.filter(batch=Batch.objects.filter(academic_year_id=adm_id).first(),college_programm__in=collegeProgramme)
            programme_semester=ProgrammeSemester.objects.filter(programme_id=prg_id,semester_id=sem_id).first()
            colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=programme_semester,college_batch_prgm__in=collegebatchprogramme)
            college_internal_mark=CollegewiseCourseInternalMarkPublish.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_sem,status_id=PRINCIPAL_APPROVED)
            college_list=[]
            for i in college_internal_mark:
                collg_ser=CollegeWiseInternalMarkPublishSerializer(i)
                college_list.append(collg_ser.data)
            return format_response(True,'',data={'colleges': college_list},status_code=status.HTTP_200_OK, template_name='in.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class InternalMarkList(ListAPIView):    
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)               
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')           
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)            
            program_typ = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            return format_response(True,'',data={'program_typ':program_typ.data},status_code=status.HTTP_200_OK, template_name='internal_mark_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class ProgrammeTypeGroup(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prgm_type = jsondata('prg_typ_id')
            staffbase=StaffBase.objects.filter(user=request.user).first()        
            staffsection=StaffSection.objects.filter(staff=staffbase)        
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)            
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type=prgm_type).order_by('-programme__code')        
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            prgser=ProgrammeTypeProgrammeSerializers(prgm,many=True)
            return format_response(True,{},data={"prg":prgser.data},status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
class PrgmwiseSchemeSyllabusList(ListAPIView):
    def post(self,request):
      try:
        prgm_id= request.data['programme_id']
        obj_data = UniversityRegulationSchemeProgramme.objects.filter(programme = prgm_id).all()  
        scheme_list=[]  
        for i in obj_data:
            if i.scheme_id not in scheme_list:
    
                scheme_list.append(i.scheme_id)
        schemesyallabus=SchemeSyllabusYear.objects.filter(scheme_id__in=scheme_list).distinct('admission_year')
        admissionyearlist=[]
        for adm in schemesyallabus:
            admser=AdmissionYearSerializer(adm.admission_year)
            admissionyearlist.append(admser.data)

                
        return format_response(True,"success",data={"adm_list":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='exam_scheme_ajax.html')
        
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam_scheme_ajax.html')


class PrgmSchemeWiseSemesterList(ListAPIView):
    def post(self,request):
        try:

            prgm_id= request.data['programme_id']
            prgm_sem = ProgrammeSemester.objects.filter(programme=prgm_id).all().order_by('semester')
            serialized_data = ProgrammeSemesterExamAddSerializer(prgm_sem,many=True)
            return format_response(True,"success",data={"sem_list":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='schemewise_sem_ajax.html')
        
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='schemewise_sem_ajax.html')



class InternalViewMarkPrint(APIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            collegeid = jsondata('id')
            
            user=request.user
           
           
            CollegewiseCourseInternalMarkPublishobj=CollegewiseCourseInternalMarkPublish.objects.filter(id=collegeid).first()
            
            
            if CollegewiseCourseInternalMarkPublishobj!=None:
                
               
                stdsem=StudentSemester.objects.filter(colg_batch_prgm_sem_id=CollegewiseCourseInternalMarkPublishobj.colg_batch_prgm_sem.id).order_by('student_details__candidate_code'
                                                                                                                                                      ).exclude(student_details__student__user__groups__id=53)
                int_mark_stud_serializer=InternalMarkStudentprintSerializer(stdsem,many=True)
                
                ProgrammeSemesteronj=ProgrammeSemester.objects.filter(id=CollegewiseCourseInternalMarkPublishobj.colg_batch_prgm_sem.prgm_semester.id).first()
                
                programmecoursesemester=ProgrammeCourseSemester.objects.filter(programme_semester=CollegewiseCourseInternalMarkPublishobj.colg_batch_prgm_sem.prgm_semester).order_by('course_order')
                prg_cours_int_mark=ProgrammeCourseSemesterInnternalmarkserializer(programmecoursesemester,many=True)
                
                
                AffiliatedCollegeobj=AffiliatedCollege.objects.filter(id=CollegewiseCourseInternalMarkPublishobj.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.id).first()
               
                return format_response(True,INTERNALMARK_PRINT_SUCCESS_MSG,data={'studentmarks': int_mark_stud_serializer.data,'prg_cours_int_mark':prg_cours_int_mark.data,"prgmname":ProgrammeSemesteronj.programme.title,"programmecode":ProgrammeSemesteronj.programme.code,"collegename":AffiliatedCollegeobj.name,"collegecode":AffiliatedCollegeobj.code,"semester":ProgrammeSemesteronj.semester.title},status_code=status.HTTP_200_OK, template_name='internal_mark_print.html')
            else:
               
                return format_response(False,INTERNALMARK_NOT_PUSHLISH_MSG,data={},status_code=status.HTTP_200_OK, template_name='internal_mark_print.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
