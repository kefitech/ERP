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


class UserRegistration(APIView):

    def get(self,request):
        # print("*****","get","******")

        try:
            user=request.user
            user_designation = Group.objects.filter(user=user).first()
            desig = str(user_designation)

            gender=UserGenderMaster.objects.all()
            section=SubsectionMaster.objects.all()
            salut=SalutationMaster.objects.exclude(name='Not Available')

            #designation=Group.objects.exclude(Q(id__lte=9)| Q(id=12)| Q(Q(id__gte=16) & Q(id__lte=24))|Q(id=27)|Q(id=28))#use name instead ofid
            designation=Group.objects.filter(Q(name='Deputy Registrar') | Q(name='Assistant Registrar') | Q(name='Joint Registrar') |
                                             Q(name='Section Officer') | Q(name='Assistant Section Officer') |  Q(name='SDC') | Q(name='SMP') | 
                                             Q(name='Messenger') | Q(name='Section Officer (M&C)') | Q(name='Section Officer (Tabulation)') |
                                             Q(name='Section Officer (M&C III)') | Q(name='Receiver'))

            return render(request,'user_profile_create.html',{'Gen':gender,'Sec':section,'Sal':salut,'Desig':designation})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_profile_create.html')
    
    @transaction.atomic
    def post(self,request):

        #print("*******","POST","******")
        
        try:
            
            user = request.user
            created_by = user
            created_by_id=user.id
            #print("************POST********")
            salutation=request.data["sal"]
            first_name=request.data["first_name"]
            print("fname=",first_name)
            last_name=request.data["last_name"]
            email=request.data["email"]
            employee_id=request.data["eid"]
            mob=request.data["mobile_number"]
            gender=request.data["gender_id"]
            subsection_id=request.data["sect"]
            desig=request.data['desig']
            #print("Groupid=",desig)
            fullname=first_name+' '+last_name
            username=employee_id
            # usrobj=User(username=username,first_name=fname,last_name=lname,email=email)
            # usrobj.save()
            # request.data.update({'created_by_id':created_by_id,'full_name':fullname,'mobile_number':mob,'gender_id':gender})
            
            request.data.update({'username':username})
            userslzr=SlzrUser(data=request.data)
            profile=SlzrProfile(data=request.data)
            #print(profile)

            if userslzr.is_valid(raise_exception=True):
                if profile.is_valid(raise_exception=True):
                    new_user=userslzr.save()                    #inserting data to auth_user
                    user_name=new_user.username 
                    user_id=new_user.id
                    # if user_id!='':
                    #     messages.success(request,"%s was succesfully created",user_id)
                    # print("userid=",user_id)
                    comments=fullname+'_'+str(user_id)+'_'+user_name        #fullname+user_id+employee_id
                    profile.save(comments=comments,created_by_id=created_by_id,user=new_user,full_name=fullname,mobile_number=mob,gender_id=gender)#inserting data to pgd_profl
                # userprofile=UserProfiles.objects.filter(user_id=user_id).first()
                # userprofile_id= userprofile.id
                # useraddress=UserAddress(user_profile_id=userprofile_id,address_type_id=1,country_id=1,created_by_id=created_by_id)
                # useraddress.save()                                  #inserting data to pgd_addr ........required fields needer
                
                user_designation=Group.objects.get(id=desig)

                new_user.groups.add(user_designation)               #inserting data to auth_user_group !! new_user uses SlzrUser
                password = User.objects.make_random_password(length=10)
                staffpassword = User.objects.get(username=user_name)
                #print(staffpassword)*
                staffpassword.set_password(password)
                staffpassword.save()
                # print("userid=",user_id)
                sect=SubsectionMaster.objects.values_list('section_id',flat=True).get(id=subsection_id) #getting section id
                
                section_data =SectionMaster.objects.filter(id=sect).first()
                section_id = section_data.id
                subsection = SubsectionMaster.objects.filter(id=subsection_id).first()
                # print("*************\n",subsection)
                staff_comments=comments+'Section_id'+str(section_id)
                staff = StaffBase(comments=staff_comments,user_id=user_id,employee_code=user_name,salutation_id=salutation,created_by=created_by,status=State.objects.get(label='ACTIVE'))
                
                user_designation = Group.objects.get(id=desig)
                #self.send_mailer(user_id,password,request)
                staff.save()                # inserting data to pgd_staff_base
                staff_data=StaffBase.objects.filter(user_id=user_id).first()
                staff_id=staff_data.id
                #print("Sec_id",section_id,"***","Staff_id",staff_id)
                staff_sect_comments= staff_comments+'_'+str(staff_id)
                staffsection = StaffSection(comments=staff_sect_comments,sub_section=subsection,staff=staff,created_by=created_by,status=State.objects.get(label='ACTIVE'))
                staffsection.save()         #inserting data to pgd_staff_sect
                
            #return render(request,'user_profile_create.html')
            return format_response(True,USER_REG_MSG,status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_profile_create.html')


class CheckEmail(APIView):
    def get(self,request):
        jsondata=request.GET.get
        email=jsondata("email_data")
        
        if User.objects.filter(email=email).exists():
            
            return format_response(True,EMAIL_EXIST_MSG,data={"emai_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')
        else:
            return format_response(True,EMAIL_NOTEXIST_MSG,data={"emai_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')
                   

class CheckMobile(APIView):
    def get(self,request):
        jsondata=request.GET.get
        mobile=jsondata("mob")
        print(mobile)
        if UserProfiles.objects.filter(mobile_number=mobile).exists():
            
            return  format_response(True,MOBILE_EXIST_MSG,data={"mob_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')
        else:
            return format_response(True,MOBILE_NOTEXIST_MSG,data={"mob_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')

class CheckEmployee_id(APIView):
    def get(self,request):
        #print("checkemp")
        jsondata=request.GET.get
        emp_id=jsondata("eid")
        print("eid ",emp_id)
        if User.objects.filter(username=emp_id).exists():
            print("ss")
            return  format_response(True,EMP_EXIST_MSG,data={"emp_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')
        else:
            return format_response(True,EMP_NOTEXIST_MSG,data={"emp_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_profile_create.html')