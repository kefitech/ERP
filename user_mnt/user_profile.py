#Api for University Management
from decimal import Context
from django.shortcuts import render,redirect
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
import urllib
from util.constants import *
import logging,traceback
from util import loggings
from rest_framework import generics,status,views,permissions
from datetime import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from django.contrib.auth import authenticate,login as lg, logout
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.models import Token
logger=logging.getLogger(__name__)
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth 
# email
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMessage 
from django.conf import settings 
from django.core.mail import send_mail 
from django.core import mail 
from django.template.loader import render_to_string 
from django.utils.html import strip_tags 
from django.http import JsonResponse
import random
#emailreset
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import smart_str, force_str, smart_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.shortcuts import redirect
from django.http import HttpResponsePermanentRedirect
from .notifications import Util
from django.urls import NoReverseMatch, reverse                         
from .forms import MyForm
from calendar import monthrange
import random

#============================captcha generating function============================================#
def captcha_gen_function():
    ret = u''
    for i in range(6):
        ret += str(random.randint(0,9))
    return ret, ret
#====================================================================================================#
#===================================User Login API=========================================================#
def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip 


class UserLogin(APIView):

    permission_classes=(permissions.AllowAny,)
    def post(self,request):
        
        try:
            user = User.objects.get(username=request.POST["username"])
            user_designation = user.groups.all()
            group_list =[]
            login_list =[STUDENT,TEACHER,HEAD_OF_THE_DEPARTMENT,LECTURE,PRINCIPAL,CHIEF_SUPERENTENDANT]
            for grp in user_designation:
                group_list.append(grp.name)
            data_permission = any(elem in group_list  for elem in login_list)
            if not data_permission: 
                serializer = AuthTokenSerializer(data=request.data)
                username=request.POST["username"]
                password=request.POST["password"]
                # Get IP address and user agent
                ip_address = get_client_ip(request)
                user_agent = request.META.get('HTTP_USER_AGENT', '')
                form = MyForm(request.POST)
                if form.is_valid():
                    user=authenticate(username=username,password=password)
                    if serializer.is_valid(raise_exception=True):
                        user = serializer.validated_data['user']
                        login_log, created = UserLoginLog.objects.get_or_create(
                            user=user,
                            ip_address=ip_address,
                            defaults={'user_agent': user_agent}
                        )
                        if not created:
                            login_log.user_agent = user_agent
                            login_log.save()
                                
                        if user.last_login is None: 
                            lg(request, user)
                            token,created = Token.objects.get_or_create(user=user)
                            form = MyForm()
                            return format_response(True,USR_LOGIN_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='auth_pass_reset.html')

                        else:                     
                            if user:
                                from mfa.helpers import has_mfa
                                res = has_mfa(username = username, request = request)                           
                                if res:
                                    return res  
                                lg(request, user)          
                                token,created =Token.objects.get_or_create(user=user)
                                                    
                            # return format_response(True,USR_LOGIN_SUCCESS_MSG,{"token":token},status_code=status.HTTP_201_CREATED,template_name='dashboard.html')
                            return redirect("dashboard")                      
                else:
                    messages.error(request, USR_CAPTCHA_INVALID, extra_tags='error')
                    return redirect("login")

            else:
                messages.error(request, USR_ACCESS_DENIED, extra_tags='error')
                return redirect("login")             
        except Exception as e:
            logger.error(e,exc_info=True)
            messages.error(request, USR_LOGIN_FAILURE_MSG,  extra_tags='error')
            return redirect("login")

    def get(self,request):
        form = MyForm()
        return render(request, 'auth_login.html', {'form':form})
        
      

def create_session(request,username):
    user = User.objects.get(username=username)
    user.backend='django.contrib.auth.backends.ModelBackend'
    lg(request, user)
    return redirect("dashboard")









#======================================Userlogin reCaptche================================================#
# class UserLogin(APIView):

#     permission_classes=(permissions.AllowAny,)
#     def post(self,request):
        
#         try:  
#             user = User.objects.get(username=request.POST["username"])
#             user_designation = user.groups.all()
#             group_list =[]
#             login_list =[STUDENT,TEACHER,HEAD_OF_THE_DEPARTMENT,LECTURE,PRINCIPAL,CHIEF_SUPERENTENDANT]
#             for grp in user_designation:
#                 group_list.append(grp.name)
#             data_permission = any(elem in group_list  for elem in login_list)
#             if not data_permission: 
#                 serializer = AuthTokenSerializer(data=request.data)
#                 username=request.POST["username"]
#                 password=request.POST["password"]
#                 ''' Begin reCAPTCHA validation '''
#                 recaptcha_response = request.POST.get('g-recaptcha-response')
#                 url = 'https://www.google.com/recaptcha/api/siteverify'
#                 values = {
#                         'secret': settings.RECAPTCHA_PRIVATE_KEY,
#                         'response': recaptcha_response
#                     }
#                 data = urllib.parse.urlencode(values).encode()
#                 req =  urllib.request.Request(url, data=data)
#                 response = urllib.request.urlopen(req)
#                 result = json.loads(response.read().decode())
                
#                 ''' End reCAPTCHA validation '''
#                 if result['success']:
#                     user=authenticate(username=username,password=password)
#                     if serializer.is_valid(raise_exception=True):
#                         user = serializer.validated_data['user']             
#                         if user.last_login is None: 
#                             lg(request, user)
#                             token,created = Token.objects.get_or_create(user=user)
#                             return format_response(True,USR_LOGIN_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='auth_pass_reset.html')

#                         else:                     
#                             if user:
#                                 from mfa.helpers import has_mfa
#                                 res = has_mfa(username = username, request = request)                           
#                                 if res:
#                                     return res  
#                                 lg(request, user)          
#                                 token,created =Token.objects.get_or_create(user=user)
                                                    
#                             # return format_response(True,USR_LOGIN_SUCCESS_MSG,{"token":token},status_code=status.HTTP_201_CREATED,template_name='dashboard.html')
#                             return redirect("dashboard")                      
#                 else:
#                     messages.error(request, USR_CAPTCHA_INVALID, extra_tags='error')
#                     return redirect("login")
#             else:
#                 messages.error(request, USR_ACCESS_DENIED, extra_tags='error')
#                 return redirect("login")                  
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             messages.error(request, USR_LOGIN_FAILURE_MSG,  extra_tags='error')
#             return redirect("login")

#     def get(self,request):
         
#         return format_response(True,USR_CAPTCHA_VALID,data={},status_code=status.HTTP_200_OK,template_name='auth_login.html')       

# def create_session(request,username):
#     user = User.objects.get(username=username)
#     user.backend='django.contrib.auth.backends.ModelBackend'
#     lg(request, user)
#     return redirect("dashboard")
#===========================================================================================================#

#==========================================User Logout Api=======================================#

class UserLogout(APIView):

    def get(self,request):
        try:
            logout(request)
            messages.success(request, 'Successfully logged out', extra_tags='success')
            return redirect("login")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,USR_LOGOUT_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT,template_name=None)

#=================================================================================================#        


#=============================Password Reset=======================================================#

class PasswordReset(APIView):
    def get(self,request):
        
        return format_response(True,USR_PASSWORD_RESET_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name="pass_reset.html")

   


#==================================Change Password API=====================================================#
class UpdatePassword(APIView):
    """
    An endpoint for changing password.
    """

    def get_object(self, queryset=None):
        return self.request.user

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
       
        serializer = ChangePasswordSerializer(data=request.data)
        
        try:

            if serializer.is_valid(raise_exception=True):
               
                old_password = serializer.data.get("old_password")
                
                if not self.object.check_password(old_password):
                    messages.error(request, 'Old password incorrect',extra_tags='error')
                    return format_response(False,USR_PASSWORD_UPDATE_FAILURE_MSG,{},status_code=status.HTTP_400_BAD_REQUEST,template_name='auth_pass_reset.html')

               
                self.object.set_password(serializer.data.get("new_password"))
                
                self.object.save()
                messages.success(request, 'Password reset successfully', extra_tags='success')
                return redirect('login')

            return format_response(True,USR_PASSWORD_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            messages.error(request, 'Password reset failed', extra_tags='error')
            return format_response(False,USR_PASSWORD_UPDATE_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT,template_name='auth_pass_reset.html')

          
#==========================================================================================================#
#====================================update password dashboard=============================================#
class UpdatePasswordDashboard(APIView):

    def get_object(self, queryset=None):
        return self.request.user

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
       
        serializer = ChangePasswordSerializer(data=request.data)
        
        try:
            if serializer.is_valid(raise_exception=True):               
                old_password = serializer.data.get("old_password")               
                if not self.object.check_password(old_password):
                    messages.error(request, 'Old password incorrect',extra_tags='error')
                    return format_response(False,USR_PASSWORD_UPDATE_FAILURE_MSG,{},status_code=status.HTTP_400_BAD_REQUEST,template_name='pass_reset.html')                               
                self.object.set_password(serializer.data.get("new_password"))               
                self.object.save()
                messages.success(request, 'Password reset successfully',extra_tags='success')
                return redirect('login')
            return format_response(True,USR_PASSWORD_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            messages.error(request, 'Password reset failed',extra_tags='error')
            return format_response(False,USR_PASSWORD_UPDATE_FAILURE_MSG,{},status_code=status.HTTP_204_NO_CONTENT,template_name='pass_reset.html')

#===========================================================================================================================================#

#===================================Forgot Password API====================================================#

class PasswordRecover(APIView):
    permission_classes=(permissions.AllowAny,)

    def get(self,request):
        
        
        return format_response(True,USR_PASSWORD_RESET_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name="auth_pass_recovery.html")

   
#=======================================================================================================================#

#=============================Request Password Reset Email API===============================================================#

class RequestPasswordResetEmail(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny, )
    serializer_class = ResetPasswordEmailRequestSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        email = request.data.get('email', '')
        try: 
            user = User.objects.get(email=email)
            uidb64 = urlsafe_base64_encode(smart_bytes(user.id))
            token = PasswordResetTokenGenerator().make_token(user)
            relativeLink = reverse('password-reset-confirm',kwargs={'uidb64':uidb64,'token':token})
            absurl= base_url+relativeLink
            email_body = 'Hello, \n We have received a request to reset the password for the account. \n Use the link below to reset your password. \n ' + absurl + '  \n If you did not request a new password,please ignore this email.\n Thank You \n'
            data = {'email_body': email_body, 'to_email': user.email,
                    'email_subject': 'Reset your passsword'}
            Util.send_email(data)
            return format_response(True,EMAIL_SENT_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='pages_pls_check_mail.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            messages.error(request,USR_EMAIL_VALID_CHECK,extra_tags='info')
            return format_response(False,EMAIL_SENT_FAILURE_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='auth_pass_recovery.html')

#=================================================================================================================================================#


#===================================Password Token Check API===============================================================================#


class PasswordTokenCheckAPI(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny, )
    serializer_class = SetNewPasswordSerializer
    
    def get(self, request, uidb64, token):

        try:
            id = smart_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(id=id) 
        

            if not PasswordResetTokenGenerator().check_token(user, token):
                
                return format_response(False,USR_EMAIL_TOKEN_CHECK_FAILURE_MSG ,{},status_code=status.HTTP_201_CREATED,template_name='invalid_paswrd.html')

            
            return format_response(True,USR_EMAIL_TOKEN_CHECK_SUCCESS_MSG ,data={'uidb64':uidb64,'token': token},status_code=status.HTTP_200_OK,template_name='paswrd_reset.html')

        
        except Exception as e:
            logger.error(e,exc_info=True)        
            return format_response(False,USR_EMAIL_TOKEN_CHECK_FAILURE_MSG ,{},status_code=status.HTTP_204_NO_CONTENT,template_name=None)

#====================================================================================================================#                   
          


#=======================================Set New Password API View=====================================================#


class SetNewPasswordAPIView(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny, )
    serializer_class = SetNewPasswordSerializer

    def post(self, request):
        try:
            serializer = self.serializer_class(data=request.data)
            serializer.is_valid(raise_exception=True)
            messages.success(request, 'Password reset successfully', extra_tags='success')
            return redirect("login")    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,USR_PASSWORD_RESET_FAILED_MSG,{},status_code=status.HTTP_204_NO_CONTENT,template_name=None)
            

#===========================================================#
#              USER PROFILE API START                       #
#===========================================================#
class UserProfile(generics.GenericAPIView):
    
    # def get(self,request):

    #     class UserProfile(generics.GenericAPIView):
    
    def get(self,request):
        
        user_id =request.user.id
        
        usr = request.user
        stud = User.objects.get(pk=user_id)
        stud_email=stud.email
        profile = UserProfiles.objects.filter(user=stud).first()
        serializer = UserProfileviewSerializer(profile)
        personal= {
                "user":serializer.data,
                "Email":stud_email,
            }
        useraddr = UserAddress.objects.filter(user_profile=profile).first()
        
        useraddress=UserAddressviewSerializer(useraddr)
        address = {
                "perment":useraddress.data,
                "communication":useraddress.data
            }
        
        user_designation = Group.objects.filter(user=stud).first()
        
        desig = str(user_designation)
        
            
        
        temp_list =[]
        staffuser = StaffBase.objects.filter(user= stud).first()
        serializers_data = StaffBaseviewSerializer(staffuser)
        staff_details = {
            "personal_info":personal,
            "address":address,
            "acadmic_info":serializers_data.data
            # "acadmic_info":temp_list
        }

        
        return format_response(True,STAFF_FETCH_MSG,data={"Userdetails":staff_details},status_code=status.HTTP_201_CREATED,template_name='user_profile.html')
        # return format_response(True,STUDENT_FETCH_MSG,status_code=status.HTTP_201_CREATED,template_name='user_profile.html')

#===========================================================#
#              USER PROFILE API END                         #
#===========================================================#


#==========================================Dashboard===========================================================#
#===================================================#
#           USER DASHBOARD VIEW API START           #
#===================================================#


class Dashboard(APIView):
    def get(self,request):
        try:
            usr = request.user
            print(usr.id)
        #============================================#
        #             BASIC INFO STARTS              #                
        #============================================#
           
            user_grp=[]
            for g in request.user.groups.all():
                user_grp.append(g.name)
            
            user_data = User.objects.filter(username=usr).first()
         
            user_serializer = UserViewSerializer(user_data)
            for desig in user_serializer.data.get('designation'):
                if(desig['name']=="Camp Assistant"):
                    user_serializer.data.get('designation').remove(desig)
        
        #============================================#
        #             BASIC INFO END                 #                
        #============================================#
            if ("Section Officer" in str(user_grp)):

                user_type = "section_Officer"
                staff = StaffBase.objects.filter(user=usr).first()
                
                staff_section = StaffSection.objects.filter(staff=staff).first()
               
                section_name = staff_section.sub_section.name
               
                token,created =Token.objects.get_or_create(user=request.user)

                
                return format_response(True,USR_LOGIN_SUCCESS_MSG,{"user_data":user_serializer.data,"token":token,"user_type":user_type,"section_name":section_name},status_code=status.HTTP_200_OK,template_name="dashboard.html")

            token,created =Token.objects.get_or_create(user=request.user)
             
            return format_response(True,USR_LOGIN_SUCCESS_MSG,{"user_data":user_serializer.data,"token":token},status_code=status.HTTP_200_OK,template_name="dashboard.html")
            # return format_response(True,USR_LOGIN_SUCCESS_MSG,{"token":token},status_code=status.HTTP_200_OK,template_name="dashboard.html")


        except  Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="dashboard.html")
        
class GetMonthlyExams(APIView):
    permission_classes = [IsAuthenticated]
    def get(self,request):
        try:
            print("\nshshshshs")
            year = int(request.GET.get('year'))
            month = int(request.GET.get('month'))
            print("\nyyayyyayyya",year,month)
            
            start_date = datetime(year, month, 1)
            end_date = datetime(year, month, monthrange(year, month)[1])

            exam_schedule = ExaminationSchedule.objects.filter(start_date__range=[start_date, end_date], status_id = ACTIVE_STATE).order_by("start_date")

            exam_programme_map = {
                m.exam.id: m for m in ExamProgrammeSemesterMapping.objects.select_related('programme_semester__programme').filter(exam__in=[exm.exam for exm in exam_schedule])
            }
            
            exam_data = []
            for exm in exam_schedule:
                mapping = exam_programme_map.get(exm.exam.id)
                if not mapping:
                    continue
                if not mapping.programme_semester or not mapping.programme_semester.programme:
                    continue

                course = getattr(exm.programme_semester_course, 'course', None)
                if not course:
                    continue
                exam_data.append({
                    "exam_date": exm.start_date.strftime("%Y-%m-%d"),
                })

            exams_data = list(unique_everseen(exam_data))
            print("\nexamdata",exams_data)
            
            return JsonResponse({"success": True, "exam_data": exams_data})
                
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        

class GetExamCalendarDetails(APIView):
    def get(self,request):
        try:
            startdate = request.GET.get('exam_date')
            exam_schedule = ExaminationSchedule.objects.filter(start_date = startdate, status_id = ACTIVE_STATE).only('id').order_by("programme_semester_course__programme_semester__programme__code")
            exam_details = []

            for exm in exam_schedule:
                exam_details.append({
                    "programme":exm.programme_semester_course.programme_semester.programme.name,
                    "programme_code":exm.programme_semester_course.programme_semester.programme.code,
                    "course":exm.programme_semester_course.course.name,
                    "course_code":exm.programme_semester_course.course.code,
                    "start_time":exm.start_time,
                    "end_time": exm.end_time if exm.end_time > exm.start_time else "NA",
                    "exam_code":exm.exam.code
                })

            exams_data = list(unique_everseen(exam_details))

            return JsonResponse({"success": True, "exam_data": exams_data})

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#===================================================#
#           USER DASHBOARD VIEW API END             #
#===================================================#
#=====================================================================================================================#  
