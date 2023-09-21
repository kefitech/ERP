from re import T
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse, request
# from typing_extensions import Required
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User,Group
import json
from util.constants import *
from util.urls import *
import logging,traceback
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from django.contrib.auth import authenticate,login as lg, logout
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.models import Token
import random
from rest_framework import permissions
from rest_framework.generics import ListAPIView
from django.contrib import messages # message
#email
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMessage 
from django.conf import settings 
from django.core.mail import send_mail 
from django.core import mail 
from django.template.loader import render_to_string 
from django.utils.html import strip_tags 
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
# from rest_framework.renderers import TemplateHTMLRenderer  
  
logger = logging.getLogger(__name__)


#============================================== staff registration ========================================================================#

class StaffRegisterAPIView(APIView):
    

    permission_classes = (permissions.AllowAny,)

    def send_mailer(self,user_id,password,request):
 
        user = User.objects.get(id=user_id)
        user_email = user.email
        current_site = get_current_site(request=request).domain
        relativelink = '/user/login'
        absurl = 'http://'+current_site+relativelink
        html_content = render_to_string('registration.html', {'username':user.username,'pass':password,'message':EMAIL_CONTENT_MSG,'link':absurl})
        html_message = strip_tags(html_content)
        from_email =settings.DEFAULT_FROM_EMAIL
        subject='registration link'
        send_mail(subject,html_message,from_email,[user_email], html_message=html_content)

    def post(self,request,format=None):
        
        try:
            
            user = request.user
            created_by = user
            
            userserializer = SerializerUser(data=request.data)
            
            profile = ProfileSerializer(data=request.data)
            if userserializer.is_valid(raise_exception=True):
                if profile.is_valid(raise_exception=True): # check the condition serializer is valid or not
              
                    new_user = userserializer.save()
                    user_name = new_user.username
                    user_id = new_user.id
                    
                    profile.save(created_by=created_by,user=new_user,full_name=new_user.first_name+''+new_user.last_name)
                   
                    
                    #============================ checking the condition whether staff or teacher ================================================================#

                    user_staff= request.data.get("etype")
                    
                    if user_staff=="teacher":  
           
                        teacher = TeacherBase(user_id=user_id,beneficiary_id=user_name)

                        #============================== creating random password for teacher ==================================================================#

                        password = User.objects.make_random_password(length=10)
                        teacherpassword = User.objects.get(username=user_name)
                        teacherpassword.set_password(password)
                        teacherpassword.save()  

                        #============================== sending an email to corresponding registered teacher ======================================================================#

                        self.send_mailer(user_id,password,request)

                        teacher.save()    
                        
                        messages.success(request,'Teacher profile is created successfully!')
                        
                        return format_response(True,STAFF_REG_ADD_MSG,{},status_code=status.HTTP_201_CREATED,template_name='auth_reg.html')
                    else:

                        staff = StaffBase(user_id=user_id,employee_code=user_name)
                        
                        #============================== creating random password for staff ==================================================================================#
                        password = User.objects.make_random_password(length=10)
                        
                        staffpassword = User.objects.get(username=user_name)
                        staffpassword.set_password(password)
                        staffpassword.save()

                        #============================== sending an email corresponding registered staff =========================================================================================#
                        self.send_mailer(user_id,password,request)

                        staff.save()         
                        
                        messages.success(request, 'Staff profile is created successfully!')
                      

                        return format_response(True,STAFF_REG_ADD_MSG,{},status_code=status.HTTP_201_CREATED,template_name='auth_reg.html')
                        
                return format_response(True,STAFF_REG_ADD_MSG,{},status_code=status.HTTP_201_CREATED,template_name='auth_reg.html')

        except  Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='auth_reg.html')
       

    def get(self,request):
        
        return render(request,template_name='auth_reg.html')

#==========================================================================================================================================================#        
    
