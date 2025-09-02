from rest_framework.serializers import Serializer
from util.models import *
from util.serializers import *
from academic.serializers import *

from django.db import transaction
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404, redirect # 404 if object is not exists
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
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django_filters.rest_framework import DjangoFilterBackend
import logging,traceback
from util import loggings
from django.http import QueryDict

from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)

logger=logging.getLogger(__name__)

# course parameter list api
class CourseMarkConfigListAPI(APIView):
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='course_mark_config_list.html')
   
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm = jsondata['prgm']
            sem_count=Programme.objects.filter(id=prgm).all().values('programme_duration_count')
            for i in sem_count:
                x=i['programme_duration_count']
            
            sem_id=list(range(1,x+1))
            prgm_sem=[]
            prgmsem=ProgrammeSemester.objects.filter(programme__programme_type_id=prgm_type,programme__programme_group_id=pgm_grp,semester_id__in=sem_id,programme_id=prgm).all()
            for i in prgmsem:
                prgm_sem.append(i.id)
            prgm_sem_crs=ProgrammeCourseSemester.objects.filter(programme_semester_id__in=prgm_sem).all().order_by('programme_semester__semester__title')
            crs_param=ProgrammeCourseMarkSemesterSerializer(prgm_sem_crs,many=True,context={'prgm_type':prgm_type}).data

            
            crs_param=filter_courses_with_status_pending(crs_param)
            

            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'pgm_crs':crs_param},status_code=status.HTTP_200_OK,template_name='course_mark_config_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')
class PrgmGroupListAPI(APIView): 
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            prgm_grp=Programme.objects.filter(programme_type_id=prgm_type).all()
            prgm_grp_id=[]
            for i in prgm_grp:
                prgm_grp_id.append(i.programme_group_id)
            prgm_grp=ProgrammeGroupMaster.objects.filter(id__in=prgm_grp_id).all()
            programme_grp_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'prgroup':programme_grp_serializer.data},status_code=status.HTTP_200_OK,template_name='course_mark_config_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')
        
class PrgmListAPI(APIView): 
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm=Programme.objects.filter(programme_type_id=prgm_type,programme_group_id=pgm_grp).all().order_by('programme_class__title')
            
            programme=ProgrammeMasterSerializer(prgm,many=True)
            
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'prgm':programme.data},status_code=status.HTTP_200_OK,template_name='course_mark_config_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')
        
class SemesterListAPI(APIView):  
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm = jsondata['prgm']
            
            prgm=Programme.objects.filter(id=prgm).all()
            programme=ProgrammeMasterSerializer(prgm,many=True)
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'prgm':programme.data},status_code=status.HTTP_200_OK,template_name='course_mark_config_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')


#course parameter entry page list api
class CourseMarkConfigEnterAPI(APIView): 
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='course_mark_config.html')
   
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm = jsondata['prgm']
            sem_id = jsondata['sem_id']
            prgm_sem=[]
            prgmsem=ProgrammeSemester.objects.filter(programme__programme_type_id=prgm_type,programme__programme_group_id=pgm_grp,semester_id__in=sem_id,programme_id=prgm).all()
            for i in prgmsem:
                prgm_sem.append(i.id)
            
            prgm_sem_crs=ProgrammeCourseSemester.objects.filter(programme_semester_id__in=prgm_sem).all().order_by('programme_semester__semester__title')

            crs_param=ProgrammeCourseMarkSemesterSerializer(prgm_sem_crs,many=True,context={'prgm_type':prgm_type}).data
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'pgm_crs':crs_param},status_code=status.HTTP_200_OK,template_name='course_mark_config.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')
        


#course parameter modal api 
class CourseMarkParameterEntryAPI(APIView): 
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            course_id=jsondata['course_id']
            course = CourseMaster.objects.filter(id=course_id)
            
            crs_param=CourseListSerializers(course,many=True,context={'prgm_type':prgm_type,'course_id':course_id}).data
            
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'course_param':crs_param},status_code=status.HTTP_200_OK,template_name='course_mark_config.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')
        

#course parameter update api     
class CourseParameterUpdate(ListAPIView):
    def post(self,request):
        try:
            pending_state = State.objects.get(id=PENDING_STATE)
            active_state = State.objects.get(id=ACTIVE_STATE)
            courseid=request.data.get('courseid')
            pgm_grp=request.data.get('pgm_grp')
            pgm_type=request.data.get('pgm_type')
            prgm=request.data.get('prgm')
            parametervallist = request.data.get('parametervallist')
            print("parametervallistparametervallistparametervallist",parametervallist)
            course = CourseMaster.objects.filter(id=courseid).first()
            coursename = course.name
            coursecode = course.code
            prgmtype = ProgrammeTypeMaster.objects.filter(id=pgm_type).first()
            prgmtypename = prgmtype.title
            parameterprgmtypes  = CourseParametersProgrammeType.objects.filter(programme_type=pgm_type).order_by('course_parms__code').values_list('course_parms__name','course_parms__id')
            paramdict={}
            for i,j in parameterprgmtypes:
                paramdict[i.lower()]=j

            for key,pvalue in parametervallist.items():
                if pvalue == 'NA':
                    if key in paramdict.keys():
                        paramtypeid = paramdict[key]
                        corseparamprgmtype=CourseParametersProgrammeType.objects.filter(programme_type=pgm_type,course_parms=paramtypeid).first()
                        courseparvalaobj = CourseParamsValue.objects.filter(course=courseid,course_parms_programme_type=corseparamprgmtype.id).first()
                        if courseparvalaobj:
                            courseparvalaobj.delete()
                    
                    
                else:
                    
                    if key in paramdict.keys():
                        paramtypeid = paramdict[key]
                        print("paramtypeidparamtypeidparamtypeid",paramtypeid)
                        corseparamprgmtype=CourseParametersProgrammeType.objects.filter(programme_type=pgm_type,course_parms=paramtypeid).first()
                        courseparvalaobj = CourseParamsValue.objects.filter(course=courseid,course_parms_programme_type=corseparamprgmtype.id).first()
                        print("pvaluepvaluepvaluepvaluepvaluepvalue",pvalue)
                        print("pvalue type:", type(pvalue))
                        if course.course_type.id == 7:
                            qp_paper_print_master=QuestionPaperBluePrintMaster.objects.filter(course=course.id).all()
                            for i in qp_paper_print_master:
                                i.maximum_mark=pvalue
                                i.save()

                        if courseparvalaobj:

                            courseparvalaobj.course_parmas_value=pvalue
                            courseparvalaobj.status=pending_state
                            courseparvalaobj.updated_by=request.user
                            courseparvalaobj.updated_on=timezone.now() 
                            courseparvalaobj.save()
                        else:
                            val=CourseParamsValue(course=course,course_parms_programme_type=corseparamprgmtype,course_parmas_value=pvalue,created_by=request.user,created_on=timezone.now(),status=pending_state,description=coursename.lower(),comments=coursecode)
                            val.save()
                    else:
                        if course.course_type.id == 7:
                            qp_paper_print_master=QuestionPaperBluePrintMaster.objects.filter(course=course.id).all()
                            for i in qp_paper_print_master:
                                i.maximum_mark=pvalue
                                i.save()
                        crsparam = CourseParameters.objects.filter(name__icontains=key).first()
                        comments = (prgmtypename+" "+key).upper()
                        newparamtype = CourseParametersProgrammeType(course_parms=crsparam,programme_type=prgmtype,created_by=request.user,created_on=timezone.now(),status=active_state,comments=comments)
                        newparamtype.save()
                        courseparvalaobj=CourseParamsValue(course=course,course_parms_programme_type=newparamtype,course_parmas_value=pvalue,created_by=request.user,created_on=timezone.now(),status=pending_state,description=coursename,comments=coursecode)
                        courseparvalaobj.save()
                        
            return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='course_mark_config.html'
            
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')

#course parameter approve api  
class CourseParameterApprove(APIView):
    def post(self,request):
        try:
            pending_state = State.objects.get(id=PENDING_STATE)
            active_state = State.objects.get(id=ACTIVE_STATE)
            course_list=request.data.get('course_list')
            for course in course_list:
                parameterlist = CourseParamsValue.objects.filter(course_id=course,status=pending_state).all()
                if parameterlist:
                    for paramvalue in parameterlist:
                        paramvalue.status=active_state
                        paramvalue.updated_by=request.user
                        paramvalue.updated_on=timezone.now()
                        paramvalue.save()
            return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = {},
            status_code=status.HTTP_200_OK,
            template_name='course_mark_config_list.html'
            
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')




def filter_courses_with_all_na(data):
    """
    Filters out courses where all course_param_value entries are 'NA'.

    :param data: List of OrderedDict containing semester and course data.
    :return: Filtered list of OrderedDicts with courses that do not have all 'NA' parameters.
    """
    filtered_data = []

    for semester in data:
        filtered_courses = []
        for course in semester['course']:
            # Check if all course_param have 'course_param_value' == 'NA'
            all_na = all(param['course_param_value'] == 'NA' for param in course['course_param'])
            if all_na:
                filtered_courses.append(course)
        
        if filtered_courses:
            # Add semester with filtered courses only
            filtered_semester = OrderedDict(semester)
            filtered_semester['course'] = filtered_courses
            filtered_data.append(filtered_semester)

    return filtered_data



def filter_courses_with_status_pending(data):
    """
    Filters out courses where  status 2.

    :param data: List of OrderedDict containing semester and course data.
    :return: Filtered list of OrderedDicts with courses that do  have status 2.
    """
    filtered_data = []

    for semester in data:
        filtered_courses = []
        for course in semester['course']:
            
            all_na = any(param['status'] == 2 for param in course['course_param'])
            if all_na:
                filtered_courses.append(course)
        
        if filtered_courses:
            # Add semester with filtered courses only
            filtered_semester = OrderedDict(semester)
            filtered_semester['course'] = filtered_courses
            filtered_data.append(filtered_semester)

    return filtered_data


                            
class SectionCourseMarkConfigEnterAPI(APIView): 
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='section_course_config.html')
   
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='section_course_config.html')
    
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm = jsondata['prgm']
            sem_id = jsondata['sem_id']
            prgm_sem=[]
            prgmsem=ProgrammeSemester.objects.filter(programme__programme_type_id=prgm_type,programme__programme_group_id=pgm_grp,semester_id__in=sem_id,programme_id=prgm).all()
            for i in prgmsem:
                prgm_sem.append(i.id)
            
            
            prgm_sem_crs=ProgrammeCourseSemester.objects.filter(programme_semester_id__in=prgm_sem).all().order_by('programme_semester__semester__title')


            crs_param=ProgrammeCourseMarkSemesterSerializer(prgm_sem_crs,many=True,context={'prgm_type':prgm_type}).data
            

            crs_param = filter_courses_with_all_na(crs_param)
                       
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'pgm_crs':crs_param},status_code=status.HTTP_200_OK,template_name='course_mark_config.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')
        


class CourseMarkConfigViewAPI(APIView):
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='course_mark_view.html')
   
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_view.html')
    
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm = jsondata['prgm']
            sem_count=Programme.objects.filter(id=prgm).all().values('programme_duration_count')
            for i in sem_count:
                x=i['programme_duration_count']
            
            sem_id=list(range(1,x+1))
            prgm_sem=[]
            prgmsem=ProgrammeSemester.objects.filter(programme__programme_type_id=prgm_type,programme__programme_group_id=pgm_grp,semester_id__in=sem_id,programme_id=prgm).all()
            for i in prgmsem:
                prgm_sem.append(i.id)
            prgm_sem_crs=ProgrammeCourseSemester.objects.filter(programme_semester_id__in=prgm_sem).all().order_by('programme_semester__semester__title')
            crs_param=ProgrammeCourseMarkSemesterSerializer(prgm_sem_crs,many=True,context={'prgm_type':prgm_type}).data

            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'pgm_crs':crs_param},status_code=status.HTTP_200_OK,template_name='course_mark_config_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config_list.html')




class FetchCourse(ListAPIView):
    
    def post(self, request):
        
        user = request.user

        prgm_id = request.data.get("prgm")
        scheme_id = request.data.get("scheme")

        course_obj=ProgrammeCourseSemester.objects.filter(
            programme_semester__programme_id=prgm_id,
            scheme_id=scheme_id
        )
        courses=[]
        for crs in course_obj:
            courses.append((crs.course.id, crs.course.name + " " + crs.course.code))

       
        
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={"courses": courses},
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
        )





class ProjectCourseMark(APIView): 
    def get(self,request):
        try:

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='project_mark_config.html')
   
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')                  
        

                            
                            
    def post(self,request):
        try:
            jsondata=request.data
            prgm_type = jsondata['pgm_type']
            pgm_grp = jsondata['pgm_grp']
            prgm = jsondata['prgm']
            scheme = jsondata['scheme']
            course =  jsondata['course']
            
            prgm_sem_crs=ProgrammeCourseSemester.objects.filter(course_id=course)
            crs_param=ProgrammeCourseMarkSemesterSerializer(prgm_sem_crs,many=True,context={'prgm_type':prgm_type}).data
            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={'pgm_crs':crs_param},status_code=status.HTTP_200_OK,template_name='course_mark_config.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='course_mark_config.html')
        

     