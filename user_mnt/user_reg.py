from django.db import transaction
from django.db.models import Q
from re import T
from tokenize import group
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
# from typing_extensions import Required
from .serializers import *
from util.models import *
#from util.serializers import *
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
from simple_history.utils import bulk_create_with_history,bulk_update_with_history

import logging,traceback

#================mfa===============#
from mfa.models import User_Keys

logger = logging.getLogger(__name__)




class UserCreation(APIView):

    def get(self,request):

        try:
            user=request.user

            gender=UserGenderMaster.objects.all()
            section=SubsectionMaster.objects.all()
            designations = Group.objects.filter(
                name__in=['Deputy Registrar', 'Assistant Registrar', 'Joint Registrar',
                        'Section Officer', 'Assistant Section Officer', 'SDC', 'SMP',
                        'Messenger', 'Section Officer (M&C)', 'Section Officer (Tabulation)',
                        'Section Officer (M&C III)', 'Receiver']
            )
            return render(request,'user_create.html',{'Gen':gender,'Sec':section,'Desig':designations})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_create.html')
    

    def post(self,request):

        try:
            user = request.user
            created_by = user
            created_by_id=user.id

            ex=request.data


            first_name=request.data["first_name"]
         
            last_name=request.data["last_name"]
            email=request.data["email"]
            employee_id=request.data["eid"]
            mob=request.data["mobile_number"]
            gender=request.data["gender_id"]
   
            desig=request.data['desig']

            sub_id=request.data["sect"]


            fullname=first_name+' '+last_name
            username=employee_id
            
            request.data.update({'username':username})

            userslzr=SlzrUser(data=request.data)
            profile=SlzrProfile(data=request.data)
            
            
            if userslzr.is_valid(raise_exception=True):
                if profile.is_valid(raise_exception=True):
                    new_user=userslzr.save()                   
                    user_name=new_user.username 
                    user_id=new_user.id

                    profile.save(created_by_id=created_by_id,user=new_user,full_name=fullname,mobile_number=mob,gender_id=gender)
                    
                    user_designation=Group.objects.get(id=desig)
                    new_user.groups.add(user_designation)



                    # password -------


        
                    staff_user = User.objects.get(username=user_name)
                    new_password = "Staff@1234"

                    # Set the password
                    staff_user.set_password(new_password)
                    staff_user.save()

                    c=staff_user.check_password(new_password)
                    if c:
                        print("Password is correct!")
                    else:
                        print("Password is incorrect.")


                    sections=[]
                    for i in sub_id:
    
                        subsection = SubsectionMaster.objects.get(id=i)
                        sections.append(subsection.name)



                    sub_section=[]        
                    for i in sub_id:

                        section_data =SubsectionMaster.objects.filter(id=i).first()
                        section_id = section_data.id
                        sub_section.append(section_id)

         



                    staff = StaffBase(user_id=user_id,
                                      employee_code=user_name,
                                      created_by=created_by,
                                      status=State.objects.get(label='ACTIVE')
                                      )

                    staff.save()  

                    staff_data=StaffBase.objects.filter(user_id=user_id).first()
                    staff_id=staff_data.id



                    for i in sub_section:
                        subsection = SubsectionMaster.objects.get(id=i)
                        staffsection = StaffSection(sub_section=subsection,
                                                    staff=staff,
                                                    created_by=created_by,
                                                    status=State.objects.get(label='ACTIVE'))
                        staffsection.save()       

                    
                    


            return format_response(True,USER_REG_MSG,status_code=status.HTTP_201_CREATED,template_name='user_create.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_create.html')




class CheckEmail(APIView):
    def get(self,request):
        jsondata=request.GET.get
        email=jsondata("email_data")
        
        if User.objects.filter(email=email).exists():
            
            return format_response(True,EMAIL_EXIST_MSG,data={"emai_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_create.html')
        else:
            return format_response(True,EMAIL_NOTEXIST_MSG,data={"emai_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_create.html')
                   

class CheckMobile(APIView):
    def get(self,request):
        jsondata=request.GET.get
        mobile=jsondata("mob")
        print(mobile)
        if UserProfiles.objects.filter(mobile_number=mobile).exists():
            
            return  format_response(True,MOBILE_EXIST_MSG,data={"mob_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_create.html')
        else:
            return format_response(True,MOBILE_NOTEXIST_MSG,data={"mob_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_create.html')



class CheckEmployee_id(APIView):
    def get(self,request):
        #print("checkemp")
        jsondata=request.GET.get
        emp_id=jsondata("eid")
        print("eid ",emp_id)
        if User.objects.filter(username=emp_id).exists():
            print("ss")
            return  format_response(True,EMP_EXIST_MSG,data={"emp_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_create.html')
        else:
            return format_response(True,EMP_NOTEXIST_MSG,data={"emp_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_create.html')
        

