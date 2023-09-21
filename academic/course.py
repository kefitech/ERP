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

#============================================================

class CourseTypeMasterDefinition(ListAPIView):
    """Course type master class view."""

    queryset = CourseTypeMaster.objects.all()
    serializer_class = CourseTypeMasterSerializer
    pagination_class = LimitPagination

    def get(self, request, format=None, *args, **kwargs): 
        try:
            course_types = self.paginate_queryset(self.queryset)
            serializer = self.serializer_class(course_types, many=True)
            paginated_data = self.get_paginated_response(serializer.data)
            return pagination_response(True, COURSE_TYPE_FETCH_SUCcESS_MSG, {NEXT_LINK:paginated_data.get("next",None),PREV_LINK:paginated_data.get("previous",None)},data={"course_types":paginated_data.get("data",{})})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    def post(self,request):      
        try:
            user = request.user
            created_by = user
            updated_by = user
            course_type = CourseTypeMasterSerializer(data=request.data)        
            if course_type.is_valid(raise_exception=True):  
                course_type.save(created_by=created_by)
                return format_response(True,COURSE_TYPE_ADD_SUCcESS_MSG,{},status_code=status.HTTP_201_CREATED, ) 
            else:
                return format_response(True,BAD_GATEWAY_ERROR_CODE,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError  as err:
            logger.error(err,exc_info=True)
            return format_response(False,COURSE_TYPE_ALREADY_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#============================================================

class CourseMasterAPI(ListAPIView):
    """Course master class view."""

    pagination_class = LimitPagination

    def get(self, request):
        try:
            if 'prgrm_class' in request.GET or 'prgrm_group' in request.GET:
                course_program_group = CourseProgrammeGroup.objects.filter(
                    programme_group_id=self.request.GET.get('prgrm_group' or None)
                ).values('course_id').distinct()
                course_program_class = CourseProgrammeClass.objects.filter(
                    programme_class_id=self.request.GET.get('prgrm_class' or None)
                ).values('course_id').distinct()
                course_obj = CourseMaster.objects.filter(pk__in=course_program_class.union(course_program_group))
            else:
                course_obj = CourseMaster.objects.all()
            course_serializer= CourseMasterSerializer(course_obj, many=True)
            prgrm_class = ProgrammeClassMaster.objects.filter(status_id=1).order_by('-id')
            prgrm_group = ProgrammeGroupMaster.objects.filter(status_id=1).order_by('-id')
            return format_response(
                True, 
                COURSE_FETCH_SUCcESS_MSG, 
                data={
                    "courses": course_serializer.data,
                    "programme_class": prgrm_class,
                    "programme_group": prgrm_group,
                }, 
                status_code=status.HTTP_200_OK, 
                template_name="course_list.html"
            )

        except CourseMaster.DoesNotExist:
            return format_response(False, COURSE_NOT_FOUND,{}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='500.html')

    @transaction.atomic
    def post(self,request):      
        try:
            user = request.user
            created_by = user
            updated_by = user
            pending_state = State.objects.get(label='PENDING')
            course = CourseMasterSerializer(data=request.data)        
            if course.is_valid(raise_exception=True): 
                course.save(created_by=created_by, status=pending_state)
                if 'course_parms_programme_type' in request.data:
                    cppt_data = request.data['course_parms_programme_type']
                    course_param_progrm_type_exist = CourseParametersProgrammeType.objects.get(
                        course_parms_id=cppt_data['course_parms'], 
                        programme_type_id=cppt_data['programme_type']
                    )
                    if not course_param_progrm_type_exist:
                        course_parms_programme_type = CourseParamsProgramTypeSerializer(data=request.data['course_parms_programme_type'])
                        if course_parms_programme_type.is_valid(raise_exception=True):
                            course_parms_programme_type.save(created_by=created_by, status=pending_state)
                    else:
                        course_parms_programme_type = course_param_progrm_type_exist
                if 'sub_course' in request.data:
                    sub_course = SubCourseMasterSerializer(data=request.data['sub_course'])
                    if sub_course.is_valid(raise_exception=True):
                        sub_course.save(created_by=created_by, status=pending_state)
                        if 'sub_course_parms_values' in request.data['sub_course']:
                            for parms in request.data['sub_course']['sub_course_parms_values']:
                                course_parms_value = SubCourseParamsValueSerializer(data=parms)
                                if course_parms_value.is_valid(raise_exception=True):
                                    course_parms_value.save(created_by=created_by, status=pending_state)
                    sub_course_mapper = SubCourseMapper()
                    sub_course_mapper.course_id = course.data['id']
                    sub_course_mapper.sub_course_id = sub_course.data['id']
                    sub_course_mapper.created_by = created_by
                    sub_course_mapper.status = pending_state
                    sub_course_mapper.save()
                if 'course_parms_values' in request.data:
                    for parms in request.data['course_parms_values']:
                        course_parms_value = CourseParamsValueSerializer(data=parms)
                        if course_parms_value.is_valid(raise_exception=True):
                            course_parms_value.save(
                                created_by=created_by, 
                                course_parms_programme_type=course_parms_programme_type,
                                course_id=course.data['id'],
                                sub_course_id=sub_course.data['id'],
                                status=pending_state,
                            )
                if 'course_programme_group' in request.data:
                    course_program_group = CourseProgrammeGroupSerializer(data=request.data['course_programme_group'])
                    if course_program_group.is_valid(raise_exception=True):
                        course_program_group.save(created_by=created_by, course_id=course.data['id'], status=pending_state)
                if 'course_programme_class' in request.data:
                    course_program_class = CourseProgrammeClassSerializer(data=request.data['course_programme_class'])
                    if course_program_class.is_valid(raise_exception=True):
                        course_program_class.save(created_by=created_by, course_id=course.data['id'], status=pending_state)

                return format_response(True,COURSE_ADD_SUCcESS_MSG,{},status_code=status.HTTP_201_CREATED) 
            else:
                return format_response(True,BAD_GATEWAY_ERROR_CODE,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,COURSE_ALREADY_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        except Exception as e:
            logger.error(e)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='500.html')


#============================================================

   
class CourseMasterUpdateAPI(ListAPIView):
    """Course Master Update Api View."""

    def get_object(self, pk):
        course = CourseMaster.objects.get(pk=pk)
        return course

    def get(self, request, pk):
        try:
            course = self.get_object(pk)
            serializer = CourseMasterDetailsSerializer(course)
            hist = CourseMaster.history.filter(id=pk).all()
            hist_serializer = CourseHistorySerializer(hist, many=True)
            return format_response(True, COURSE_FETCH_SUCCESS_MSG, data={"course":serializer.data, 'his_details': hist_serializer.data}, status_code=status.HTTP_200_OK)
        
        except CourseMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False, COURSE_NOT_FOUND, {}, COURSE_NOT_FOUND_ERROR_CODE, status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY,{}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='500.html')

    def put(self, request, pk):
        user = request.user
        updated_by = user
        updated_on = timezone.now() 
        try:
            course = self.get_object(pk)
            serializer = CourseMasterSerializer(course, data=request.data)
            if serializer.is_valid(raise_exception=True):
                comments = request.data['comments'] if 'comments' in request.data else 'Updated'
                serializer.save(comments=comments, updated_by=updated_by, updated_on=updated_on)
                return format_response(True, COURSE_UPDATE_SUCCESS_MSG, serializer.data, status_code=status.HTTP_202_ACCEPTED)
        
        except CourseMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False, COURSE_NOT_FOUND, {}, COURSE_NOT_FOUND_ERROR_CODE, status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='500.html')

    def delete(self, request, pk):
        user = request.user
        updated_by = user
        updated_on = timezone.now() 
        try:
            state = State.objects.get(label='DELETE')
            course = self.get_object(pk)
            course.status = state
            course.comments = request.data['comments'] if 'comments' in request.data else 'Deleted'
            course.updated_by = request.user
            course.updated_on = datetime.datetime.now()
            course.save()
            return format_response(True, COURSE_DEL_MSG, {}, status_code=status.HTTP_202_ACCEPTED)          
        except CourseMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False, COURSE_NOT_FOUND,{}, COURSE_NOT_FOUND_ERROR_CODE, status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST)
        

class CourseMasterStatusAPI(ListAPIView):
    """Course master status to active/pending."""

    def get_object(self, pk):
        course = CourseMaster.objects.get(pk=pk)
        return course

    def patch(self, request, pk, state, format=None):
        try:
            
            course = self.get_object(pk)
            update_state = State.objects.get(label=state)
            course.status = update_state
            course.comments = request.data['comments'] if 'comments' in request.data else ''
            course.updated_by = request.user
            course.updated_on = datetime.datetime.now()
            course.save()
            return format_response(True, COURSE_STATUS_SUCcESS_MSG, {'success': True}, status_code=status.HTTP_202_ACCEPTED, template_name="course_list.html")        
        except CourseMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False, COURSE_NOT_FOUND,{}, COURSE_NOT_FOUND_ERROR_CODE, status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='500.html')

class CourseAddAPI(ListAPIView):
    """Course add page view."""


    def get(self, request):
        try:
            course_type=CourseTypeMaster.objects.all()
            course_type_srlzr=CourseTypeMasterserializer(course_type,many=True).data
            return format_response(True, COURSE_STATUS_SUCcESS_MSG, data={'data':course_type_srlzr}, status_code=status.HTTP_202_ACCEPTED, template_name="course_config.html")        

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='500.html')
    @transaction.atomic
    def post(self,request):      
        try:
            jsondata=request.data
            user = request.user
            created_by = user
            updated_by = user
            course_name = jsondata['course_name']
            course_code =jsondata['course_code']
            course_type =jsondata['course_type']
            pgm_grp =jsondata['pgm_grp']
            pgm_class =jsondata['pgm_class']
            course_name_sub1 = jsondata['course_name_sub1']
            
            course_grp=ProgrammeGroupMaster.objects.filter(id=pgm_grp).first()
            pending_state = State.objects.get(label='PENDING')
            active_state = State.objects.get(label='ACTIVE')
            course = CourseMaster.objects.filter(code=course_code).first()
            if course: 
                return format_response(False,CODE_EXISTS,{},status_code=status.HTTP_201_CREATED) 

            else:
                if course_name_sub1 == "":
                    course=CourseMaster(
                        name=course_name,
                        code=course_code,
                        title=course_name,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=pending_state

                    )
                    course.save()

                    SubCourseMaster
                    coursegrp=CourseGroupMaster(
                        name=course_grp.title,
                        code=course_grp.code,
                        description="N.A",
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,                        
                        updated_on=timezone.now(),
                        status=active_state
                    )
                    coursegrp.save()
                    
                else:
                    course_name_sub1 = jsondata['course_name_sub1']
                    course_name_sub2 = jsondata['course_name_sub2']
                    course=CourseMaster(
                        name=course_name,
                        code=course_code,
                        title=course_name,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=pending_state

                    )
                    course.save()

                    
                    coursegrp=CourseGroupMaster(
                        name=course_grp.title,
                        code=course_grp.code,
                        description="N.A",
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,                        
                        updated_on=timezone.now(),
                        status=active_state
                    )
                    coursegrp.save()
                     
                    sub_course1=SubCourseMaster(
                        name=course_name_sub1,
                        code=course_code,
                        title=course_name_sub1,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=active_state
                    )
                    sub_course1.save()
                    sub_course2=SubCourseMaster(
                        name=course_name_sub2,
                        code=course_code,
                        title=course_name_sub2,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=active_state
                    )
                    sub_course2.save()

                return format_response(True,COURSE_ADD_SUCcESS_MSG,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,COURSE_ALREADY_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='500.html')


class ProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_class=ProgrammeClassMaster.objects.all().order_by('code')  
            
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
class ProgrammeGroupList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_class = jsondata['pgm_class']
            prgm_grp=Programme.objects.filter(programme_class_id=prgm_class).all()
            prgm_grp_id=[]
            for i in prgm_grp:
                prgm_grp_id.append(i.programme_group_id)
            prgm_grp=ProgrammeGroupMaster.objects.filter(id__in=prgm_grp_id).all()
            programme_grp_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prgroup":programme_grp_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
class ProgrammeTypeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_class = jsondata['pgm_class']
            pgm_grp = jsondata['pgm_grp']
            prgm_grp=Programme.objects.filter(programme_class_id=prgm_class,programme_group_id=pgm_grp).all()
            prgm_type_id=[]
            for i in prgm_grp:
                prgm_type_id.append(i.programme_type_id)
            prgm_type=ProgrammeTypeMaster.objects.filter(id__in=prgm_type_id).all()
            programme_type_serializer=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,"success",{"prgmtype":programme_type_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
    
class CourseEditAPI(ListAPIView):
    """Course edit page view."""


    def get(self, request, pk):
        try:
            course_type=CourseTypeMaster.objects.all()
            course_type_srlzr=CourseTypeMasterserializer(course_type,many=True).data
            sub_course_data=[]
            course = CourseMaster.objects.get(pk=pk)
            # for i in course:
            #     course_code.append(i.code)
            course_srlzr=CourseEditserializer(course)            
            sub_crs=SubCourseMaster.objects.filter(code=course.code).all()
            for i in sub_crs:
                ss_course = SubCourseMaster.objects.get(pk=i.id)
                sub_course=SubCoursSerializer(ss_course)
                
                sub_course_data.append(sub_course.data)
            course_jdata=json.dumps(course_srlzr.data)
            sub_jdata=json.dumps(sub_course_data)
            return format_response(True, COURSE_STATUS_SUCcESS_MSG, data={"course":course_jdata,"sub_course":sub_jdata,"data":course_type_srlzr}, status_code=status.HTTP_202_ACCEPTED, template_name="course_edit.html")        

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='500.html')
    @transaction.atomic
    def post(self,request, pk):      
        try:
            jsondata=request.data
            user = request.user
            created_by = user
            updated_by = user
            course_name = jsondata['course_name']
            course_code =jsondata['course_code']
            course_type =jsondata['course_type']
            pgm_grp =jsondata['pgm_grp']
            pgm_class =jsondata['pgm_class']
            course_name_sub1 = jsondata['course_name_sub1']
            
            course_grp=ProgrammeGroupMaster.objects.filter(id=pgm_grp).first()
            pending_state = State.objects.get(label='PENDING')
            active_state = State.objects.get(label='ACTIVE')
            course = CourseMaster.objects.filter(code=course_code).first()
            if course: 
                return format_response(False,CODE_EXISTS,{},status_code=status.HTTP_201_CREATED) 

            else:
                if course_name_sub1 == "":
                    course=CourseMaster(
                        name=course_name,
                        code=course_code,
                        title=course_name,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=pending_state

                    )
                    course.save()

                    # SubCourseMaster
                    # coursegrp=CourseGroupMaster(
                    #     name=course_grp.title,
                    #     code=course_grp.code,
                    #     description="N.A",
                    #     created_on=timezone.now(),
                    #     created_by=created_by,
                    #     updated_by=updated_by,                        
                    #     updated_on=timezone.now(),
                    #     status=active_state
                    # )
                    # coursegrp.save()
                else:
                    course_name_sub1 = jsondata['course_name_sub1']
                    course_name_sub2 = jsondata['course_name_sub2']
                    course=CourseMaster(
                        name=course_name,
                        code=course_code,
                        title=course_name,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=pending_state

                    )
                    course.save()

                    
                    # coursegrp=CourseGroupMaster(
                    #     name=course_grp.title,
                    #     code=course_grp.code,
                    #     description="N.A",
                    #     created_on=timezone.now(),
                    #     created_by=created_by,
                    #     updated_by=updated_by,                        
                    #     updated_on=timezone.now(),
                    #     status=active_state
                    # )
                    # coursegrp.save()
                    sub_course1=SubCourseMaster(
                        name=course_name_sub1,
                        code=course_code,
                        title=course_name_sub1,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=active_state
                    )
                    sub_course1.save()
                    sub_course2=SubCourseMaster(
                        name=course_name_sub2,
                        code=course_code,
                        title=course_name_sub2,
                        description="N.A",
                        course_type_id=course_type,
                        created_on=timezone.now(),
                        created_by=created_by,
                        updated_by=updated_by,
                        updated_on=timezone.now(),
                        status=active_state
                    )
                    sub_course2.save()

                return format_response(True,COURSE_ADD_SUCcESS_MSG,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,COURSE_ALREADY_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND, template_name='404.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='500.html')

