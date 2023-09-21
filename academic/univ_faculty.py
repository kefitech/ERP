#Api for University Management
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
import logging,traceback
from util import loggings
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)


logger=logging.getLogger(__name__)



#=================================================================#
#                   University faculty api starts                 #
#                                                                 #
#                                                                 #
# ================================================================#
class FacultyMaster(ListAPIView):


    queryset = UniversityFacultyMaster.objects.all()
    serializer_class = FacultyMasterSerilaizers
    pagination_class = LimitPagination
    def get(self,request,format=None, *args, **kwargs):
        try:
            faculty=self.paginate_queryset(self.queryset)
            serializer=self.serializer_class(faculty,many=True)
            data=self.get_paginated_response(serializer.data)
            return pagination_response(True,FEC_FETCH_SUCCESS_MSG,{NEXT_LINK:data.get("next",None),PREV_LINK:data.get("previous",None)},data={"faculties":data.get("data",{})})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    
    def post(self,request):

        try:
            user = request.user
            created_by=user
            faculty = FacultyMasterSerilaizers(data=request.data)
            if faculty.is_valid(raise_exception=True):
                faculty.save(created_by=created_by)
                return format_response(True,FEC_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 
    
        except ValidationError as err:
            logger.error(err,exc_info=True)
            log_error = err.__dict__
            first_log_error = log_error.get("detail")
            second_log_error = first_log_error.get("code")
            return format_response(False,second_log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
        except Exception as e:
           
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#update api
class FacultyMasterUpdate(ListAPIView):
    def get_object(self,pk):
        faculty = UniversityFacultyMaster.objects.get(pk=pk)
        return faculty

    def get(self,request,pk):
        try:
            faculty = self.get_object(pk)
            serializer = FacultyMasterSerilaizers(faculty)
            return format_response(True,FEC_FETCH_SUCCESS_MSG,data={"faculty":serializer.data},status_code=status.HTTP_200_OK)
        
        except UniversityFacultyMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,FEC_NOT_FOUND,{},FEC_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def put(self,request,pk):
        user =request.user
        updated_by = user
        updated_on = timezone.now() 
        try:
            faculty = self.get_object(pk)
            serializer = FacultyMasterSerilaizers(faculty,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(updated_by=updated_by,updated_on=updated_on)
                return format_response(True,FEC_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
           
        except UniversityFacultyMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,FEC_NOT_FOUND,{},FEC_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:           
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    def delete(self,request,pk):
        try:
            faculty = self.get_object(pk)
            faculty.delete()
            return format_response(True,FEC_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
            
        except UniversityFacultyMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,FEC_NOT_FOUND,{},FEC_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
#=================================================================#
#                   University faculty api ends                   #
#                                                                 #
#                                                                 #
# ================================================================#


#*******************************************************************



#=================================================================#
#                   University faculty department api starts      #
#                                                                 #
#                                                                 #
# ================================================================#

class FacultyDepartment(ListAPIView):

    queryset = UniversityFacultyDepartment.objects.all()
    serializer_class = FacultyDepartmentSerializer
    pagination_class = LimitPagination
    def get(self,request,format=None, *args, **kwargs):
        try:
            faculty=self.paginate_queryset(self.queryset)
            serializer=self.serializer_class(faculty,many=True)
            data=self.get_paginated_response(serializer.data)
            print(data)
            return pagination_response(True,FEC_DEPT_FETCH_SUCCESS_MSG,{NEXT_LINK:data.get("next",None),PREV_LINK:data.get("previous",None)},data={"departments":data.get("data",{})})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
    def post(self,request):
        try:
            user =request.user
            created_by = user
            faculty = FacultyDepartmentSerializer(data=request.data)
            print(faculty)
            if faculty.is_valid(raise_exception=True):
                faculty.save(created_by=created_by)
                return format_response(True,FEC_DEPT_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            log_error = err.__dict__
            first_log_error = log_error.get("detail")
            second_log_error = first_log_error.get("code")
            return format_response(False,second_log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)   
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class FacultyDepartmentUpdate(ListAPIView):

    def get_object(self,pk):
        faculty = UniversityFacultyDepartment.objects.get(pk=pk)
        return faculty     
    
    def get(self,request,pk):
        try:
            department = self.get_object(pk)
            serializer = FacultyDepartmentSerializer(department)
            return format_response(True,FEC_DEPT_FETCH_SUCCESS_MSG,serializer.data,status_code=status.HTTP_200_OK)   
        except UniversityFacultyDepartment.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,FEC_DEPT_NOT_FOUND,{},FEC_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)   
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def put(self,request,pk):
        user =request.user
        updated_by = user
        updated_on = timezone.now() 
        try:
            department = self.get_object(pk)
            serializer = FacultyDepartmentSerializer(department,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(updated_by=updated_by,updated_on=updated_on)
                return format_response(True,FEC_DEPT_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
        
        except UniversityFacultyDepartment.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,FEC_DEPT_NOT_FOUND,{},FEC_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    def delete(self,request,pk):
        try:
            faculty = self.get_object(pk)
            faculty.delete()
            return format_response(True,FEC_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)          
        except UniversityFacultyDepartment.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,FEC_DEPT_NOT_FOUND,{},FEC_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
        
#=================================================================#
#                   University faculty department api ends        #
#                                                                 #
#                                                                 #
# ================================================================#
