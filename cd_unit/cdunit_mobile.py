from django.shortcuts import render,redirect
from django.contrib import auth
from django.contrib.auth.models import User,Group
from django.shortcuts import render
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.authtoken.serializers import AuthTokenSerializer
from django.contrib.auth import authenticate,login as lg, logout
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from util.constants import *
from util.serializers import *
from rest_framework import status
import logging
from logging import *
from pymemcache.client import base
from random import randint
import random
import string
import secrets
import hashlib
from django.db.models.query_utils import Q
from django.core.mail import EmailMessage
import threading
import ssl
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
logger=logging.getLogger(__name__)
from django.contrib import messages
cache=TTLCache(1024,86400)


class CDLogin(ListAPIView):
    permission_classes = (AllowAny,)
    def post(self,request):
        try:
            user=request.user
            # if Group.objects.get(name="Messenger").user_set.filter(id=request.user.id).exists():
            test=User.objects.filter(groups__name=MESSENGER).first()
            if test != None:
                serializer = AuthTokenSerializer(data = request.data)
                username =  request.data.get("username")
                password = request.data.get("password")
                user = authenticate(username=username,password=password)
                
                if serializer.is_valid(raise_exception=True):
                    user = serializer.validated_data['user']
                    if user.last_login is None:
                        lg(request,user)
                        token,created = Token.objects.get_or_create(user=user)
                        username = User.objects.get(username = user)
                        image = UserProfiles.objects.get(user = username).photo_url
                        mobile = UserProfiles.objects.get(user = username).mobile_number
                        isFirstLogin = True
                        dict ={}         
                        dict['token'] = str(token) 
                        dict['isFirstLogin'] = isFirstLogin
                        dict['image'] = image
                        dict['username'] = str(username)          
                        dict['mobile'] = mobile
                        return format_response(True,USER_LOGIN_SUCCESS_MSG,data = dict,status_code=status.HTTP_201_CREATED)
                    else:
                        if user :
                            lg(request,user)
                            token,created = Token.objects.get_or_create(user = user)   
                            username = User.objects.get(username = user)
                            image = UserProfiles.objects.get(user = username).photo_url
                            mobile = UserProfiles.objects.get(user = username).mobile_number
                            isFirstLogin = False
                            dict ={}         
                            dict['token'] = str(token) 
                            dict['isFirstLogin'] = isFirstLogin
                            dict['image'] = image
                            dict['username'] = str(username)          
                            dict['mobile'] = mobile
                            return format_response(True,USER_LOGIN_SUCCESS_MSG,data = dict,status_code=status.HTTP_201_CREATED) 
                else:
                    return format_response(True,USR_LOGIN_FAILURE_MSG,{},status_code=status.HTTP_201_CREATED)
                
                
            else:
                return format_response(True,USR_LOGIN_FAILURE_MSG,{},status_code=status.HTTP_201_CREATED)
                
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
# #==========================================Messenger Logout Api=======================================#

class CDLogout(ListAPIView):

    permission_classes=(IsAuthenticated,)

    def get(self,request):
        try:
            logout(request)
            messages.success(request,USR_LOGOUT_SUCCESS_MSG, extra_tags='success')
          
            return format_response(True,USER_LOGOUT_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,USR_LOGOUT_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT)



# # #==================================Messenger Change Password API=====================================================#
class CDChangePassword(ListAPIView):
    permission_classes = (AllowAny, )

    def get_object(self, queryset=None):
      return self.request.user
    
    def post(self, request):
    
        self.object = self.get_object()    
        try:        
            serializer = ChangePasswordSerializer(data=request.data)
               
            if serializer.is_valid(raise_exception= True):
        
                old_password = serializer.data.get("old_password")    
                    
            if not self.object.check_password(old_password):
                messages.error(request,USR_OLD_PASSWORD_FAILURE_MSG,extra_tags='error')
                return format_response(False,USR_OLD_PASSWORD_FAILURE_MSG,{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)                              
                self.object.set_password(serializer.data.get("new_password"))               
                self.object.save()
                return format_response(True,USER_PASSWORD_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,USR_PASSWORD_UPDATE_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT)
        
        
        
# Caching the verification code
@cached(cache=TTLCache(maxsize=1024, ttl=600))
def cache_code(email_id):
    range_start = 10**(4-1)
    range_end = (10**4)-1
    return randint(range_start, range_end)

class CDSendOTP(ListAPIView):
    serializer_class = ResetPasswordEmailRequestSerializer
    def post(self, request):
        try:
            serializer = self.serializer_class(data=request.data)
            emailid = request.data.get('emailid')
            user = User.objects.get(email=emailid)
            if user!=None:
                number=cache_code(emailid)
                email_body = "Hi,\n\n YOUR OTP IS {id}".format(id=number)
                data = {'email_body': email_body, 'to_email':emailid,
                    'email_subject': 'OTP Send'}
                Util.send_email(data)
                return format_response(True,OTP_SENT_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED)
            else:
                return format_response(True,EMAIL_SENT_FAILURE_MSG,{},status_code=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,OTP_SEND_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT)
        
       
        
class CDResetPassword(ListAPIView):
    def post(self,request):
        try:
            userid = request.user.id
            code=request.data['code']
            emailid =request.data['emailid']
            number=cache_code(emailid)
            if number==code:
                password = User.objects.make_random_password(length=8)
                usr = User.objects.get(id=userid)
                usr.set_password(password)
                usr.save()
                
                email_body = "Hi,\n\n Your new password is {id}".format(id=password)
                data = {'email_body': email_body, 'to_email':emailid,
                    'email_subject': 'Reset Password'}
                Util.send_email(data)
                return format_response(True,USR_PASSWORD_SEND_AND_RESET_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED)
            else:
                return format_response(True,USR_OTP_INVALID,{},status_code=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,USR_PASSWORD_RESET_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT)
    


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
        
        
        
        
class CDProfileView(ListAPIView):
    def get(self,request):
        try:
            user = request.user
            user_id = user.id
            user_designation = Group.objects.filter(user=user)
        
            if user.groups.filter( Q(name = MESSENGER )).exists():
        
                userprof = UserProfiles.objects.filter(user=user).first()
                serialized_data=UserProfilesSerializer(userprof)
                collegestaf = CollegeStaff.objects.filter(staff__user=user).first()
                college = collegestaf.college.name
                user_data = serialized_data.data
                userName = user_data['user']
                mobileNo = user_data['mobile_number']
                designation = user_data['designation'][0].get('name')
                phno = user_data['land_number']
                image = user_data['photo_url']
                 
            return format_response(True,CD_PROFILE_SUCCESS_MSG,{'collegeName':college,'designation':designation,'userName':userName,"mobileNo":mobileNo,"phnno":phno,"image":image},status_code=status.HTTP_201_CREATED,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            messages.error(request, 'Password Reset Failed',extra_tags='error')
            return format_response(False,USR_PASSWORD_UPDATE_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT,template_name=None)
        
        
        
        
class RouteList(ListAPIView):
    def post(self,request):
        try:
            routeid=request.data["route_id"]
            routlist=[]
            camplist=[]
            routeObj = RouteCamp.objects.filter(route_id=routeid)
            
            serialized_data = RouteCampSerializer(routeObj,many=True)
            route_data= serialized_data.data
            route_name=route_data[0].get('routename')
             
            routedict={"route_id":routeid,"route_name":route_name}
            routlist.append(routedict)
            for i in route_data:
                subcampid= i['sub_camp_id']
                subcampname= i['subcampname']
                campdict={"camp_id":subcampid,"camp_name":subcampname}
                camplist.append(campdict)
            return format_response(True,CD_PROFILE_SUCCESS_MSG,{"route_list":routlist,"camp_details":camplist},status_code=status.HTTP_201_CREATED,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


           
            
            
            
            
  
