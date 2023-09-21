#Api for University Management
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
import logging,traceback
from util import loggings
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)

class GeneralPurposeCertificate(APIView):
    
   
    def get(self, request):
        try:          
            # user = request.user.id
            # stdbase=StudentBase.objects.filter(user_id=user).first()
            # stddet=StudentDetail.objects.filter(student_id=stdbase).first()
            admissionyearmaster = AdmissionYearMaster.objects.all()
            stdservice = StudentService.objects.all()
            stdserreq=StudentServiceRequest.objects.all()
            userservice_details= serializerstudentservicerequsts(stdserreq ,many=TRUE).data  
            

            return format_response(True, DEPTS_FETCH_SUCCESS_MSG, data={"userservice_details":userservice_details,"admissionyearmaster":admissionyearmaster,"stdservice":stdservice},status_code=status.HTTP_201_CREATED, template_name='general-purpose-certificateview.html')

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='general-purpose-certificateview.html')

class RecognitionSubmissionDetails(APIView):
    
    def post(self, request):
        try:   
                
            jsondata=request.data
            stdsevreqid = jsondata['recognition']
            studid = jsondata['studid']
            
            
            
            user = request.user.id
            name=UserProfiles.objects.filter(user_id=studid).first()
            userprofile_details= serializeruserprofiles(name).data 
            stdbase=StudentBase.objects.filter(user_id=studid).first()
            stddet=StudentDetail.objects.filter(student_id=stdbase).first()
            stdserreq=StudentServiceRequest.objects.filter(id=stdsevreqid).all()
            userservice_details= serializerstudentservicerequsts(stdserreq ,many=TRUE).data 
            studsem=StudentSemester.objects.filter(student_details_id=stddet.id).last()
            useracdemic_details= StudentDetailSerializers(studsem).data  
            
            strdict = userservice_details[0]['commentsdicts']
            dictionary = eval(strdict)
            
            generalist = []
            generalist.append(dictionary)
            
            stdserreq=StudentServiceRequest.objects.filter(student_details_id=stddet,id = stdsevreqid).all()
            userservice_details= serializerstudentservicerequsts(stdserreq ,many=TRUE).data
            
           
            return format_response(True, DEPTS_FETCH_SUCCESS_MSG, data={"userprofile_details":userprofile_details,"userservice_details":userservice_details,"useracdemic_details":useracdemic_details,"generalist":generalist},status_code=status.HTTP_201_CREATED, template_name='general-purpose-certificateview.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='general-purpose-certificateview.html') 

class StudentServiceDetails(APIView):
        
    def post(self, request):
        try:
            jsondata=request.data
            admissionyearid = jsondata['admissionyear']
            stdservicecode = jsondata['applicationtype']
            
            principal_state = State.objects.get(label="PRINCIPAL APPROVED")
            admissionyear = AdmissionYearMaster.objects.filter(id = admissionyearid).last()
            stdservice = StudentService.objects.filter(code =stdservicecode).last()
            stdservrequest = StudentServiceRequest.objects.filter(student_service = stdservice,student_details__admission_year = admissionyear,status = principal_state)
            userservice_details= serializerstudentservicerequsts(stdservrequest ,many=TRUE).data  
            return format_response(True, DEPTS_FETCH_SUCCESS_MSG, data={"userservice_details":userservice_details},status_code=status.HTTP_201_CREATED, template_name='general-purpose-certificateview.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='general-purpose-certificateview.html') 
        
        
class SSRApproveCertificateView(APIView):
    def post(self, request):
        try:
            stdservid  = request.data.get("stdservid")
            stdservreq = StudentServiceRequest.objects.get(id = stdservid)   
            stdservreq.status = State.objects.get(label="APPROVE")
            stdservreq.save()
            stdservreqpay = StudentServiceRequestPaymentStatus.objects.filter(student_service_request = stdservreq).last()   
            stdservreqpay.status = State.objects.get(label="APPROVE")
            stdservreqpay.save()

            return format_response(True, DEPTS_FETCH_SUCCESS_MSG, data={},status_code=status.HTTP_201_CREATED, template_name='principal-approval-view.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='principal-approval-view.html')         
        
class SSRRevertCertificateView(APIView):
    def post(self, request):
        try:
            stdservid  = request.data.get("stdservid")
            
            stdservreq = StudentServiceRequest.objects.get(id = stdservid)   
            stdservreq.status = State.objects.get(label="REVERT")
            stdservreq.save()
            stdservreqpay = StudentServiceRequestPaymentStatus.objects.filter(student_service_request = stdservreq).last()   
            stdservreqpay.status = State.objects.get(label="REVERT")
            stdservreqpay.save()

            return format_response(True, DEPTS_FETCH_SUCCESS_MSG, data={},status_code=status.HTTP_201_CREATED, template_name='principal-approval-view.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='principal-approval-view.html')         