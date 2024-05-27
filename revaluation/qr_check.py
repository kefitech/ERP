import datetime
import json
import logging
import traceback
from datetime import date, datetime
from re import template

import re
from qr_map.exam_mobile_app import qr_validator_api_call

import cryptography
from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404, HttpResponse  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from django.shortcuts import redirect, render
from django.utils import timezone
from iteration_utilities import unique_everseen  # for remove dict
from rest_framework import status  # basically sent back status
from rest_framework import generics, permissions
from rest_framework.exceptions import APIException
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import (
    Response,
)  # get a perticular response every thing is okey then give 200 response
from rest_framework.serializers import Serializer
from rest_framework.views import APIView  # normal view can written API data
from river.utils.exceptions import RiverException
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
)

from util.constants import *
from util.models import *
from util.pagination import *
from util.serializers import *

from .serializers import *
class Qrexam(ListAPIView):
    def get(self, request):
        try:
            jsondata = request.data
            
            return format_response(
                True,
                COURSE_FETCH_SUCCESS_MSG,
                data={
                        
                    },
                status_code=status.HTTP_200_OK,
                template_name="qr_check.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    def post(self, request):
        try:
            
            examcode=request.data.get("examcode")
            
            examobj=Examination.objects.filter(code=examcode).first()
            
            exam=examobj.title
            
            return format_response(
                True,
                COURSE_FETCH_SUCCESS_MSG,
                data={
                        "exam":exam
                    },
                status_code=status.HTTP_200_OK,
                template_name="qr_check.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class Decryptqrcode(ListAPIView):
    def post(self, request):
        try:
            base64val = request.POST.get("base64")
           
            
          
            user = request.user
            coursecode = request.POST.get("coursecode")
            
            with open("fernet_key.pem", "r") as hfile:
                private_key = hfile.read()
            f = Fernet(private_key)
            lenth = len(base64val) - 1
            myStr = base64val[2:lenth]
            decrypted_message = f.decrypt((str(myStr).encode()))
            
            message = decrypted_message.decode()


            # course_id = message.split("|")
            
            ###--- QR Validation and Data Fetch. ---###
            if re.match(OLD_STUD_QR_RE_PATTERN, message):
                course_id = message.split("|")[0]
            else:
                qr_validator_resp = qr_validator_api_call(base64val)

                if qr_validator_resp["data"]["valid"] == True:
                    course_id = qr_validator_resp["data"]["data"]["examRegCrsId"]
                    qp_code = qr_validator_resp["data"]["data"]["qpCode"]
                else:
                    return format_response(False, qr_validator_resp["message"], {}, status_code=status.HTTP_200_OK) 
            ###--- QR Validation and Data Fetch. -END- ---###

            digi = DigitalFalseNumber.objects.filter(
                exam_registration_course=course_id
            ).first()
            
           
            candidate = (
                digi.exam_registration_course.student_semester_course.student_semester.student_details.candidate_code
            )
       
            
          
        
            
            bundlecandidatemapperobj = BundleCandidateMapper.objects.filter(
                digital_false_no_id=digi.id,status_id=ACTIVE_STATE
            ).last()
            
            sequence_no=bundlecandidatemapperobj.sequence_no
            
            bundid=bundlecandidatemapperobj.bundle_id
            
            bundcodeobj=BundleMaster.objects.filter(id=bundid).first()
            
            bundcode=bundcodeobj.bundle_code
            examiner = []
             
            examinerobjs = ExaminerFalseNumber.objects.filter(digital_false_no_id=digi.id).all()
            
            for examinerobj in examinerobjs:
                examinerid = examinerobj.updated_by_id
                
              
                try:
                    nameobj = User.objects.get(id=examinerid)
                    firstname = nameobj.first_name
                    lastname = nameobj.last_name
                    fullname = f"{firstname} {lastname}"  # Use string formatting to concatenate names
                    examiner.append(fullname)
                    
                except User.DoesNotExist:
                    # Handle the case where the User object with the specified ID does not exist
                    print(f"User with ID {examinerid} does not exist")
            revalexaminerobj = RevaluationExaminerFalseNumber.objects.filter(digital_false_no_id=digi.id).all()
            for revexaminerobj in revalexaminerobj:
                examinerid = revexaminerobj.updated_by_id
                try:
                    nameobj = User.objects.get(id=examinerid)
                    firstname = nameobj.first_name
                    lastname = nameobj.last_name

                    fullname = f"{firstname} {lastname}"
                    examiner.append(fullname)
                except User.DoesNotExist:
                    
                    print(f"User with ID {examinerid} does not exist")
            return format_response(
                True,
                "success",
                data={
                    
                    "seq_no": sequence_no,
                    "bundlecode":bundcode,
                    "candidate":candidate,
                    "nameofexaminer":examiner
                    
                },
                status_code=status.HTTP_201_CREATED,
                template_name="qr_check.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
