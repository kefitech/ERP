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



#==================================================================
#                   University department api starts              #
#                                                                 #
#                                                                 #
# ================================================================#


class UniversityDepartment(ListAPIView):
    queryset = UniversityDepartmentMaster.objects.all()
    serializer_class = UniversityDepartmentMasterSerializers
    pagination_class = LimitPagination

    def get(self,request,format=None, *args, **kwargs):
        try:
        
            data=self.paginate_queryset(self.queryset)
            serializer=self.serializer_class(data,many=True)
            data=self.get_paginated_response(serializer.data)
            return pagination_response(True,DEPTS_FETCH_SUCCESS_MSG,{"next":data.get("next",None),"previous":data.get("previous",None)},data={"departments":data.get("data",{})})
        
        except Exception as e:
            logger.error(err,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    
    def post(self,request):
        
        try:
            user =request.user
            created_by =user
            updated_by = user
            univerity = UniversityDepartmentMasterSerializers(data=request.data)
            if univerity.is_valid(raise_exception=True):   
                univerity.save(created_by=created_by)
                return format_response(True,DEPT_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 
        
        except ValidationError as err:
            logger.error(err,exc_info=True)
            log_error = err.__dict__
            first_log_error = log_error.get("detail")
            second_log_error = first_log_error.get("code")
            return format_response(False,log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(err,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#Update Api
class UniversityDepartmentUpdate(ListAPIView):
    serializer_class = UniversityDepartmentMasterSerializers
    def get_object(self,slug):
        department = UniversityDepartmentMaster.objects.get(slug=slug)      
        return department
  
    def get(self,request,slug): #getting the data from the table
        try:
            university = self.get_object(slug)
            serializer = UniversityDepartmentMasterSerializers(university)
            return format_response(True,DEPT_FETCH_SUCCESS_MSG,data={"department":serializer.data},status_code=status.HTTP_200_OK)

        except UniversityDepartmentMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,DEPT_NOT_FOUND,{},UNIV_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def put(self,request,slug):
        try:
            user =request.user
            updated_by = user
            updated_on = timezone.now()
            university = self.get_object(slug)
            serializer = UniversityDepartmentMasterSerializers(university,data=request.data)
            if serializer.is_valid():
                serializer.save(updated_on=updated_on,updated_by=updated_by)
                return format_response(True,DEPT_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
           
        except UniversityDepartmentMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,DEPT_NOT_FOUND,{},UNIV_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except ValidationError as err:
            logger.error(err,exc_info=True)
            log_error = err.__dict__
            first_log_error = log_error.get("detail")
            second_log_error = first_log_error.get("code")
            return format_response(False,second_log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


    def delete(self,request,slug):
        try:
            university = self.get_object(slug)
            university.delete()
            return format_response(True,FEC_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
            
        except UniversityDepartmentMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,DEPT_NOT_FOUND,{},UNIV_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#=================================================================#
#                   University department api ends                #
#                                                                 #
#                                                                 #
# ================================================================#

