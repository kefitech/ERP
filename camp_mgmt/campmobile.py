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
from django.contrib import auth
from django.contrib.auth.models import User,Group
from django.http import HttpResponseRedirect
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from django_filters import rest_framework as filter  
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
from django.contrib.auth import authenticate,login , logout
from rest_framework.permissions import AllowAny ,IsAuthenticated 
import base64 
from .serializers import *
from datetime import datetime as dt
from cachetools import cached, LRUCache, TTLCache
from random import randint
from django.core.mail import EmailMessage
import threading

#============================================MFA UTILS STARTS======================================================================
code_cache=TTLCache(maxsize=1024, ttl=600)

@cached(cache=code_cache)
def cache_code():
    range_start = 10**(4-1)
    range_end = (10**4)-1
    return randint(range_start, range_end)

class EmailThread(threading.Thread):
  def __init__(self, email):
    self.email = email
    threading.Thread.__init__(self)
  def run(self):
    self.email.send()

class Util:
  @staticmethod
  def send_email(data):
    email = EmailMessage(
      subject=data['email_subject'], body=data['email_body'], to=[data['to_email']])
    EmailThread(email).start()


#==========================================MFA UTILS ENDS========================================================================



#==================================================log in api starts===========================================================
class CAMPLogin(ListAPIView):
  permission_classes = (AllowAny,) 
  def post(self,request):
      try:
        usr = request.data.get("username")
        password = request.data.get("password")
        if usr =="" or usr == None:
            return format_response(False,USER_NAME_REQUIRED_MSG,data = {} ,status_code=status.HTTP_400_BAD_REQUEST)
        if password =="" or password == None:
            return format_response(False,USER_PASSWORD_REQUIRED_MSG,data = {} ,status_code=status.HTTP_400_BAD_REQUEST) 
        data = User.objects.filter(username=usr).exists()
        if not data:
            return format_response(False,INVALID_USER_MSG,data = {} ,status_code=status.HTTP_400_BAD_REQUEST)
        user_auth= authenticate(username=usr,password=password) 
        if user_auth == None :
            return format_response(False,INVALID_PASSWORD_MSG,data = {} ,status_code=status.HTTP_400_BAD_REQUEST)
        usr_permission = user_auth.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
            return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        if user_auth.email == "" or user_auth.email == None :
            return format_response(False,EMAIL_NOT_REGISTERED,data = {} ,status_code=status.HTTP_404_NOT_FOUND)
        code_cache.clear()    
        number=cache_code()
        email_body = "Hi,\n\n YOUR OTP IS {id}".format(id=number)
        data = {'email_body': email_body, 'to_email':user_auth.email,
            'email_subject': 'OTP Send'}
        Util.send_email(data)      
        login(request,user_auth)    
        camp_serialized = CamplogindetailSerializer(user_auth,context={'request':request,"user":user_auth}) 
        return format_response(True,USER_LOGIN_SUCCESS_MSG,data = camp_serialized.data,status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
              




#==================================================log in api ends===========================================================

#==================================================otp checks starts===========================================================



class Campotpcheck(ListAPIView):



    def post(self,request):
        try:

            otp = request.data.get("otp")
            if otp == "" or otp == None :
                return format_response(False,MFA_FAILURE_MSG,{},status_code=status.HTTP_406_NOT_ACCEPTABLE,template_name=None)
            email = request.data.get("email")
            if str(cache_code()) != otp:
                return format_response(False,MFA_FAILURE_MSG,{},status_code=status.HTTP_406_NOT_ACCEPTABLE,template_name=None)
            return format_response(True,MFA_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name=None)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)

#==================================================otp checks ends ===========================================================


#==================================================log out api starts===========================================================


class CAMPLogout(ListAPIView):

    permission_classes=(IsAuthenticated,)

    def get(self,request):
        try:
            logout(request)
            messages.success(request,USR_LOGOUT_SUCCESS_MSG, extra_tags='success')

            return format_response(True,USER_LOGOUT_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name=None)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,USR_LOGOUT_FAILURE_MSG,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)


#==================================================log out api ends===========================================================

#====================================================CAMP DETAILS STARTS ==================================================================


class CAMPDetails(ListAPIView):

  def post(self,request):
      try:
        user = request.user
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
            return pagination_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        camp_serialized = CampmobiledetailsSerializer(user) 
        camp_obj = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user=user).last().camp_schedule.sub_camp.camp
        campdetail_serialized = CampmobileapiSerializer(camp_obj,context={"user":user})      
        campdetail_serialize = CampmobilsheetSerializer(camp_obj) 
        return pagination_response(True,CAMP_DETAILS_FETCH_SUCCESS_MSG,data = {"userDetails":camp_serialized.data,"campDetails":campdetail_serialized.data,"answersheetDetails":campdetail_serialize.data},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return pagination_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   
#====================================================CAMP DETAILS ENDS ==================================================================




#====================================================BUNDLE FETCH STARTS==================================================================


class Bundlefetch(ListAPIView):

  def post(self,request):
      try:
        user = request.user
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
            return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        bundl_examnr = BundleExaminer.objects.filter(camp_rol_allo__camp_user=user).all() 
        bundl_details = CampmobilebundleSerialzer(bundl_examnr,many=True)
        return format_response(True,CAMP_BUNDLE_DETAILS_FETCH_SUCCESS_MSG,data = {"bundleList":bundl_details.data},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   

#====================================================BUNDLE FETCH ENDS==================================================================



#====================================================CAMP BUNDLE APPROVE STARTS==================================================================

class Bundleapprove(ListAPIView):

  def post(self,request):
      try:
        user = request.user
        bundleId = request.data.get("bundle_id")
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
          return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        recevd_state = State.objects.get(id=RECEIVED) 
        check = BundleMaster.objects.filter(id=bundleId).last().status.id 
        if check==RECEIVED:
          return format_response(False,ALREADY_RECIEVED_MSG,data = {} ,status_code=status.HTTP_208_ALREADY_REPORTED)
        approved_by = user
        updated_on = timezone.now() 
        bunble_obj = BundleMaster.objects.filter(id=bundleId,status_id = DISTRIBUTED).first()
        bundlecamp_query = BundleCamp.objects.filter(bundle=bundleId,status_id = ALLOCATED).all()
        bundleexam_query = BundleExaminer.objects.filter(bundle_camp__bundle=bundleId,status_id = ALLOCATED).all()
        if bunble_obj == None or len(bundlecamp_query) == 0  or len(bundleexam_query) == 0  :
          return format_response(False,UNABLE_TO_APPROVE,data = {} ,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) 
        # bunble_obj.river.status.approve(as_user=approved_by,next_state=recevd_state)#river didnt worked here
        bunble_obj.status_id=RECEIVED #status change is done by manual code 
        bunble_obj.updated_by=approved_by
        bunble_obj.updated_on=updated_on
        bunble_obj.comments="RECEIVED"
        bunble_obj.save() 
        ##
        bundle_slip = BundleSlip.objects.filter(bundle=bunble_obj,status_id = DISTRIBUTED).last()
        bundle_slip.status_id=RECEIVED #status change is done by manual code 
        bundle_slip.updated_by=approved_by
        bundle_slip.updated_on=updated_on
        bundle_slip.comments="RECEIVED"
        bundle_slip.save() 
        ##
        for bundlecamp in bundlecamp_query:
          # bundlecamp.river.status.approve(as_user=approved_by,next_state=recevd_state)
          bundlecamp.status_id=RECEIVED
          bundlecamp.updated_by=approved_by
          bundlecamp.updated_on=updated_on
          bundlecamp.comments="RECEIVED"
          bundlecamp.save() 
        for bundleexam in bundleexam_query:
          # bundleexam.river.status.approve(as_user=approved_by,next_state=recevd_state)
          bundleexam.status_id=RECEIVED
          bundleexam.updated_by=approved_by
          bundleexam.updated_on=updated_on
          bundleexam.comments="RECEIVED"
          bundleexam.save() 

        return format_response(True,CAMP_BUNDLE_DETAILS_APPROVE_SUCCESS_MSG,data = {},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   


#====================================================CAMP BUNDLE APPROVE ENDS==================================================================



#====================================================CAMP BUNDLE REJECTION STARTS==================================================================

class Bundlereject(ListAPIView):

  def post(self,request):
      try:
        user = request.user
        rejected_state = State.objects.get(id=REJECTED)        
        user = request.user
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
          return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        bundleId = request.data.get("bundle_id")
        check = BundleMaster.objects.filter(id=bundleId).last().status.id 
        if check==REJECTED:
          return format_response(False,ALREADY_REJECTED_MSG,data = {} ,status_code=status.HTTP_208_ALREADY_REPORTED)  
        approved_by = user
        reason = request.data.get("reason")
        updated_on = timezone.now() 
        bunble_obj = BundleMaster.objects.filter(id=bundleId,status_id = DISTRIBUTED).first()
        bundlecamp_query = BundleCamp.objects.filter(bundle=bundleId,status_id = ALLOCATED).all()
        bundleexam_query = BundleExaminer.objects.filter(bundle_camp__bundle=bundleId,status_id = ALLOCATED).all()
        if bunble_obj == None or len(bundlecamp_query) == 0  or len(bundleexam_query) == 0  :
          return format_response(False,UNABLE_TO_REJECT,data = {} ,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) 
        # bunble_obj.river.status.approve(as_user=approved_by,next_state=rejected_state)#river didnt worked here
        bunble_obj.status_id=REJECTED#status change is done by manual code 
        bunble_obj.updated_by=approved_by
        bunble_obj.updated_on=updated_on
        bunble_obj.comments="REJECTED"+ " "+reason
        bunble_obj.save() 
        ##
        bundle_slip = BundleSlip.objects.filter(bundle=bunble_obj,status_id = DISTRIBUTED).last()
        bundle_slip.status_id=REJECTED #status change is done by manual code 
        bundle_slip.updated_by=approved_by
        bundle_slip.updated_on=updated_on
        bundle_slip.comments="REJECTED"+ " "+reason
        bundle_slip.save() 
        ##
        for bundlecamp in bundlecamp_query:
          # bundlecamp.river.status.approve(as_user=approved_by,next_state=rejected_state)
          bundlecamp.status_id=REJECTED
          bundlecamp.updated_by=approved_by
          bundlecamp.updated_on=updated_on
          bundlecamp.comments="REJECTED"+ " "+reason
          bundlecamp.save() 
        for bundleexam in bundleexam_query:
          # bundleexam.river.status.approve(as_user=approved_by,next_state=rejected_state)
          bundleexam.status_id=REJECTED
          bundleexam.updated_by=approved_by
          bundleexam.updated_on=updated_on
          bundleexam.comments="REJECTED"+ " "+reason
          bundleexam.save() 

        return format_response(True,CAMP_BUNDLE_DETAILS_REJECT_SUCCESS_MSG,data = {},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   



#====================================================CAMP BUNDLE REJECTION ENDS==================================================================


#====================================================CAMP AS FETCH STARTS=====================================================


class Anssheetdistribution(ListAPIView):

  def post(self,request):
      try:
        camp_id = request.data.get("camp_id")
        user = request.user
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
          return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        examnrfalsenum_query = ExaminerFalseNumber.objects.filter(status__pk__in=[PENDING_STATE,EVALUATED],camp_rol_allo__camp_schedule__sub_camp__camp__id=camp_id,camp_rol_allo__camp_user=user)    
        srlzd_data = CampmobileExaminerFalseNumberSerialzer(examnrfalsenum_query,many=True)
        camprole_obj = CampRoleAllocation.objects.filter(camp_schedule__sub_camp__camp__id=camp_id,camp_group__group__name="Additional Examiner",status_id=ACTIVE_STATE,camp_user=user).last()
        bun_exam = BundleExaminer.objects.filter(camp_rol_allo=camprole_obj).values("bundle_camp__bundle__id").distinct("bundle_camp__bundle__id")
        bundlmap_distbtd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=DISTRIBUTED).count()#now filtered with active state , in future status may change 
        bundlmap_rcvd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=RECEIVED).count()#now filtered with active state , in future status may change 
        bundlmap_evaluatd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=EVALUATED).count()#now filtered with active state , in future status may change 
        total_allocted = bundlmap_distbtd + bundlmap_rcvd + bundlmap_evaluatd 
        received_count = bundlmap_rcvd + bundlmap_evaluatd 
        evaluated_count = ExaminerFalseNumber.objects.filter(camp_rol_allo__camp_schedule__sub_camp__camp__id=camp_id,camp_rol_allo__camp_user=user,status_id=EVALUATED).count()
        try:
          dateOfDistribution  = dt.strftime(BundleExaminer.objects.filter(camp_rol_allo=camprole_obj,status_id=RECEIVED).last().updated_on,"%d-%m-%Y")
        except:
          dateOfDistribution = "NA"
        answersheetDetails =  {"totalAllocated": total_allocted,"totalrecieved": received_count,"totalEvaluated": evaluated_count,"dateOfDistribution":dateOfDistribution}


        return pagination_response(True,CANDIDATE_DETAILS_SUCCESS_MSG,data = {"candidateDetails":srlzd_data.data,"answersheetDetails":answersheetDetails},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return pagination_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   



#====================================================CAMP AS  FETCH ENDS=====================================================



#====================================================QPCODE FETCH STARTS=====================================================

class Qpcodefetchcamp(ListAPIView):

  def post(self,request):
      try:



        camp_id = request.data.get("camp_id")
        user = request.user
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
          return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        check = CampMaster.objects.filter(id=camp_id).exists()#camp master with approved status fetched here , verify in future  
        if check==False:
          return format_response(False,CAMP_INVALID,data = {} ,status_code=status.HTTP_204_NO_CONTENT)
        checks = CampMaster.objects.filter(id=camp_id,status_id=APPROVED_STATE).exists()  
        if checks==False:
          return format_response(False,CAMP_NO_DATA,data = {} ,status_code=status.HTTP_204_NO_CONTENT)
        qp_codes = BundleCamp.objects.filter(camp_id=camp_id,status__pk__in=[ALLOCATED,RECEIVED]).values("bundle__qp_code")#check status on future
        qp_query = QuestionPaper.objects.filter(status_id=ACTIVE_STATE,qp_code__in=qp_codes)
        qp_codes = CampmobileQuestionPaperSerialzer(qp_query,many=True)
        return pagination_response(True,QP_CODE_CAMP_SUCCESS_MSG,data = {"qpCodeDetails":qp_codes.data,},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return pagination_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   


#====================================================QPCODE  FETCH ENDS=================================================================

#====================================================CAMP EXAMINER FETCH STARTS=========================================================
class Campexaminerfetch(ListAPIView):

  def post(self,request):
      try:

        user = request.user
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
          return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        qpCodeId = request.data.get("qp_code_id")
        qp_id = QuestionPaper.objects.filter(status_id=ACTIVE_STATE,id=qpCodeId)
        if qp_id.exists()==False:
          return format_response(False,QP_INVALID,data = {} ,status_code=status.HTTP_204_NO_CONTENT)
        budlexmr_query = BundleExaminer.objects.filter(status__pk__in=[ALLOCATED,RECEIVED],bundle_camp__bundle__qp_code=qp_id.last().qp_code,camp_rol_allo__camp_group__group__name="Additional Examiner")#status allocated,recieved  taken verify in future
        examiner = CampmobileexaminerfetchSerialzer(budlexmr_query,many=True)
        if len(examiner.data)==0:
          return pagination_response(True,EXAMINER_DETAILS_EMPTY_MSG,data = {"examinersList":examiner.data},status_code=status.HTTP_200_OK)

        return pagination_response(True,EXAMINER_FETCH_SUCCESS_MSG,data = {"examinersList":examiner.data},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return pagination_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   


#====================================================CAMP EXAMINER FETCH ENDS============================================================


#====================================================CAMP EVALUATION REPORT STARTS=========================================================
class Campevaluationreport(ListAPIView):

  def post(self,request):
      try:

        user = request.user
        qpCodeId = request.data.get("qp_code_id")
        usr_permission = user.groups.filter(name__in=['Additional Examiner',"Chief Examiner","Chairman"]).exists()  
        if usr_permission == False:
          return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        qp_id = QuestionPaper.objects.filter(status_id=ACTIVE_STATE,id=qpCodeId)
        if qp_id.exists()==False:
          return format_response(False,QP_INVALID,data = {} ,status_code=status.HTTP_204_NO_CONTENT)  
        examiner_id = request.data.get("examiner_id")
        examnrid_check = BundleExaminer.objects.filter(status_id__in=[ALLOCATED,RECEIVED,EVALUATED],id=examiner_id)
        if examnrid_check.exists()==False:
          return format_response(False,EXAMINER_INVALID,data = {} ,status_code=status.HTTP_204_NO_CONTENT)  
        qp_code = QuestionPaper.objects.filter(status_id=ACTIVE_STATE,id=qpCodeId).last().qp_code
        budlexmr_obj = BundleExaminer.objects.filter(bundle_camp__bundle__qp_code=qp_code,id=examiner_id,status__pk__in=[ALLOCATED,RECEIVED,EVALUATED]).last()#status allocated,recieved  taken verify in future
        report = CampmobevaluationreportSerialzer(budlexmr_obj,context={'qp_code':qp_code})


        return pagination_response(True,ANSWER_SHEET_REPORT_SUCCESS_MSG,data = {"examinersList":report.data},status_code=status.HTTP_200_OK)
      except Exception as e:
        logger.error(e,exc_info=True)
        return pagination_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
   


#====================================================CAMP EVALUATION REPORT ENDS==========================================================


