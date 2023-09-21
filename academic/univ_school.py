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
#                   University school api starts                  #
#                                                                 #
#                                                                 #
# ================================================================#

class SchoolMaster(ListAPIView):
    queryset = UniversitySchoolMaster.objects.all()
    serializer_class = SchoolMasterSerilaizer
    pagination_class = LimitPagination
    def get(self,request,format=None, *args, **kwargs):      
        try:
            data=self.paginate_queryset(self.queryset)
            serializer=self.serializer_class(data,many=True)
            data=self.get_paginated_response(serializer.data)
            return pagination_response(True,SCH_FETCH_SUCCESS_MSG,{"next":data.get("next",None),"previous":data.get("previous",None)},data={"school":data.get("data",{})})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    def post(self,request):
        try:
            created_by = request.user
            school = SchoolMasterSerilaizer(data=request.data) 
            if school.is_valid(raise_exception=True):
                school.save(created_by=created_by)
                return format_response(True,SCH_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED)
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
class SchoolMasterUpdate(ListAPIView):
    serializer_class = SchoolMasterSerilaizer
    def get_object(self,pk):
        school = UniversitySchoolMaster.objects.get(pk=pk)
        return school
    def get(self,request,pk):
        try:
            school = self.get_object(pk)
            serializer = SchoolMasterSerilaizer(school)
            return format_response(True,SCH_FETCH_SUCCESS_MSG,serializer.data,status_code=status.HTTP_200_OK)
        except UniversitySchoolMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,SCH_NOT_FOUND,{},SCH_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)    
       
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def put(self,request,pk):
        try:
            updated_by = request.user
            updated_on = timezone.now()  
            school = UniversitySchoolMaster.objects.filter(pk=pk).first()
            serializer = SchoolMasterSerilaizer(school,data=request.data)
            if serializer.is_valid(raise_exception=True):          
                school_code = serializer.validated_data['code']   
                if UniversitySchoolMaster.objects.filter(~Q(id=pk),code=school_code).exists():                  
                    return format_response(False,SCH_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_409_CONFLICT)                  
                else:
                    serializer.save(updated_by=updated_by,updated_on=updated_on) 
                    return format_response(True,SCH_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
            else:
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status=status.HTTP_400_BAD_REQUEST)
        
        except UniversitySchoolMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,SCH_NOT_FOUND,{},SCH_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
            
    def delete(self,request,pk):
        try:
            school = self.get_object(pk)
            school.delete()
            return format_response(True,SCH_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
            
        except UniversitySchoolMaster.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,SCH_NOT_FOUND,{},SCH_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#=================================================================#
#                   University school api ends                    #
#                                                                 #
#                                                                 #
# ================================================================#

#*******************************************************************************************


#=================================================================#
#             University school department api starts             #
#                                                                 #
#                                                                 #
# ================================================================#

class SchoolDepartment(ListAPIView):
    
    queryset = UniversitySchoolDepartment.objects.all()
    serializer_class = SchoolDepartmentSerializer
    pagination_class = LimitPagination
    def get(self,request,format=None, *args, **kwargs):
        
        try:
            data=self.paginate_queryset(self.queryset)
            serializer=self.serializer_class(data,many=True)
            data=self.get_paginated_response(serializer.data)
            return pagination_response(True,SCH_DEPT_FETCH_SUCCESS_MSG,{"next":data.get("next",None),"previous":data.get("previous",None)},data={"schools":data.get("data",{})})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    
    def post(self,request):
        try:
            user = request.user
            created_by = user
            department = SchoolDepartmentSerializer(data=request.data)
            if department.is_valid(raise_exception=True):
                department.save(created_by=created_by)
                return format_response(True,SCH_DEPT_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED) 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            log_error = err.__dict__
            first_log_error = log_error.get("detail")
            second_log_error = first_log_error.get("code")
            return format_response(False,second_log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#Update api

class SchoolDepartmentUpdate(ListAPIView):
    serializer_class = SchoolDepartmentSerializer
    def get_object(self,pk):
        department = UniversitySchoolDepartment.objects.get(pk=pk)
        return department
    def get(self,request,pk):
        try:
            department = self.get_object(pk)
            serializer = SchoolDepartmentSerializer(department)
            return format_response(True,SCH_DEPT_FETCH_SUCCESS_MSG,serializer.data,status_code=status.HTTP_200_OK)
      
        except UniversitySchoolDepartment.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,SCH_DEPT_NOT_FOUND,{},SCH_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
            logger.error(exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)         
    
    def put(self,request,pk):
        user =request.user
        updated_by = user
        updated_on = timezone.now() 
        try:
            department = self.get_object(pk)
            serializer = SchoolDepartmentSerializer(department,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(updated_by=updated_by,updated_on=updated_on)
                return format_response(True,SCH_DEPT_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
             
        except UniversitySchoolDepartment.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,SCH_DEPT_NOT_FOUND,{},SCH_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    def delete(self,request,pk):
        try:
            faculty = self.get_object(pk)
            faculty.delete()
            return format_response(True,SCH_DEPT_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
            
        except UniversitySchoolDepartment.DoesNotExist:
            logger.error(exc_info=True)
            return format_response(False,SCH_DEPT_NOT_FOUND,{},SCH_DEPT_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#=================================================================#
#                   University school department api ends         #
#                                                                 #
#                                                                 #
# ================================================================#