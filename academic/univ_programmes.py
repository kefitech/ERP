from django.shortcuts import render
from util.models import *
from util.serializers import *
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
from rest_framework.reverse import reverse
import logging,traceback
from util import loggings
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)




#====================================ProgrammeClassMasterAPI==================================================================
class ProgrammeClassMasterAPI(generics.GenericAPIView):
    
    serializer_class = ProgrammeClassMasterSerializers
    def post(self,request):  
        try:
            user =request.user
            created_by =user
            updated_by = user
            program = ProgrammeClassMasterSerializers(data=request.data)
            if program.is_valid(raise_exception=True):
                
                program.save(created_by=created_by)
                return format_response(True,PRGTYPE_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 

        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(True,PRGCL_ALREADY_EXIST,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



#=============================================ProgrammeTypeMasterAPI===================================================   
       
        
class ProgrammeTypeMasterAPI(generics.GenericAPIView):
    
    serializer_class = ProgrammeTypeMasterSerializers 
    def post(self,request):   
        try:
            user =request.user
            created_by =user
            updated_by = user
            program = ProgrammeTypeMasterSerializers(data=request.data)
            if program.is_valid(raise_exception=True):       
                program.save(created_by=created_by)
                return format_response(True,PRGTYPE_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED)      
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



    
#==================================================================================

class ProgrammeGroupMasterAPI(generics.GenericAPIView):
    
    serializer_class = ProgrammeGroupMasterSerializers
    def post(self,request):        
        try:
            user =request.user
            created_by =user
            updated_by = user
            program = ProgrammeGroupMasterSerializers(data=request.data)
            if program.is_valid(raise_exception=True):         
                program.save(created_by=created_by)
                return format_response(True,PRGGRP_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(True,PRGGRP_ALREADY_MSG,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



#===================================================================================


class ProgrammeDurationMasterAPI(generics.GenericAPIView):
    
    serializer_class = ProgrammeDurationMasterSerializers
    def post(self,request):     
        try:
            user =request.user
            created_by =user
            updated_by = user
            program = ProgrammeDurationMasterSerializers(data=request.data)
            if program.is_valid(raise_exception=True):         
                program.save(created_by=created_by)
                return format_response(True,PRGDUR_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED)       
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(True,PRGDUR_ALREADY_EXIST,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
     



#==============================================================================

class ProgrammeCategoryMasterrAPI(generics.GenericAPIView):
    
    serializer_class = ProgrammeCategoryMasterSerializers
    def post(self,request):     
        try:
            user =request.user
            created_by =user
            updated_by = user
            program = ProgrammeCategoryMasterSerializers(data=request.data)
            if program.is_valid(raise_exception=True):       
                program.save(created_by=created_by)
                return format_response(True,PRGCAT_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 

        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(True,PRGCAT_ALREADY_EXIST,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#=========================================================================

class ProgrammeMasterrAPI(generics.GenericAPIView):
    
    serializer_class = ProgrammeMasterSerializers
    def post(self,request):
        
        try:
            user =request.user
            created_by =user
            updated_by = user
            program = ProgrammeMasterSerializers(data=request.data)
            if program.is_valid(raise_exception=True):
                
                program.save(created_by=created_by)
                return format_response(True,PRG_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(True,PRG_ALREADY_EXIST,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    
#============================================================
class CourseTypeMasterAPI(generics.GenericAPIView):
    serializer_class = CourseTypeMasterSerializer
    def post(self,request):      
        try:
            user =request.user
            created_by =user
            updated_by = user
            course = CourseTypeMasterSerializer(data=request.data)        
            if course.is_valid(raise_exception=True):          
                course.save(created_by=created_by)
                return format_response(True,COURSE_TYPE_ADD_SUCcESS_MSG,{},status_code=status.HTTP_201_CREATED) 
            else:
                return format_response(True,BAD_GATEWAY_ERROR_CODE,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError  as err:
            
            logger.error(err,exc_info=True)
            return format_response(False,COURSE_TYPE_ALREADY_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

        
       

#=========================================================

class CourseMasterAPI(generics.GenericAPIView):
    serializer_class = CourseMasterSerializer
    def post(self,request):   
        try:
            user =request.user
            created_by =user
            updated_by = user
        
            course = CourseMasterSerializer(data=request.data)
            
            if course.is_valid(raise_exception=True):
                course.save(created_by=created_by)
                return format_response(True,COURSE_ADD_SUCcESS_MSG,{},status_code=status.HTTP_201_CREATED) 
                        
        except ValidationError  as err:     
            logger.error(err,exc_info=True)
            return format_response(False,COURSE_ALREADY_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

        


   

