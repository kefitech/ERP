from re import L, T
from sys import exc_info
from unicodedata import name
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse, request
# from typing_extensions import Required
from util.models import *
from util.serializers import *
from django.http import HttpResponse, Http404  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from rest_framework.views import APIView  # normal view can written API data
# get a perticular response every thing is okey then give 200 response
from rest_framework.response import Response
from rest_framework import status  # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User, Group
import json
from util.constants import *
from util.urls import *
import logging
import traceback
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from django.contrib.auth import authenticate, login as lg, logout
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.models import Token
import random
from rest_framework import permissions
from rest_framework.generics import ListAPIView
from django.contrib import messages  # message
# email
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
from .serializers import *
from django.core.exceptions import PermissionDenied
logger = logging.getLogger(__name__)


class UserRegistration(APIView):

    def get(self, request):
        try:
            section = SectionMaster.objects.all()

            
            return format_response(
                True,
                'success',
                data={'sec': section},
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )

    def post(self, request):
        try:
            section_id = request.data['section']
            subsection_id = request.data['subsection_id']
            user_name = StaffSection.objects.filter(sub_section__section__id=section_id,sub_section_id=subsection_id,status_id=ACTIVE_STATE)
            user_list = SectionSerializer(user_name, many=True).data
            user_list.sort(key=lambda x: x.get("name"))

            
            return format_response(True, STAFF_REG_FETCH_MSG, data={'userlist': user_list}, status_code=status.HTTP_201_CREATED, template_name='user_list.html')

            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )


class Subsectionview(APIView):

    def get(self, request):
        try:
            user = request.user
            jsondata = request.GET.get
            sec_id = jsondata("section_id")
            sub_name = SubsectionMaster.objects.filter(section=sec_id)
            sub_id = SubSectionserializer(sub_name,many=True).data

            return format_response(
                True,
                'success',
                data={'sec_id': sub_id},
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )


class UserDisplay(APIView):

    def get(self, request):
        try:
            user = request.user
            jsondata = request.GET.get
            emp = jsondata("empl")
            userid = StaffBase.objects.get(employee_code=emp).user_id
            userobj = User.objects.filter(id=userid).first()
            name = UserProfiles.objects.values_list('full_name', flat=True).get(user_id=userid)
            group_id = userobj.groups.all()
            group = group_id.values_list('name')
            email = User.objects.get(id=userid).email
            mobile = UserProfiles.objects.get(user_id=userid).mobile_number

            return format_response(
                True,
                'success',
                data={'empl': emp, 'des': group,
                      'finame': name,'ema': email, 'mobi': mobile
                      },


                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )

            
class EditDisplay(APIView):

    def post(self,request):
        try:
            jsondata = request.data
            uemp =jsondata["empl"]
            userid = StaffBase.objects.get(employee_code=uemp).user_id
            userobj = User.objects.filter(id=userid).first()
            firstname = User.objects.get(id=userid).first_name
            lastname = User.objects.get(id=userid).last_name
            group_id = userobj.groups.all()
            group = group_id.values_list('name')
            email = User.objects.get(id=userid).email
            mobile = UserProfiles.objects.get(user_id=userid).mobile_number

            return format_response(
                True,
                'success',
                data={'empl':uemp, 'edes': group,
                      'fname': firstname,'lname':lastname, 'emai': email, 'mobi': mobile
                      },

                
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )


class UpdateDisplay(APIView):

    def put(self,request):
        try:
            useremp = request.data["empcode"]
            firname = request.data["fname"]
            lastname = request.data["lname"]
            designation = request.data["desi"]
            email = request.data["mail"]
            mobile = request.data["mob"]
            userid = StaffBase.objects.get(employee_code=useremp).user_id
            edit_user= User.objects.filter(id=userid).first()
            edit_user.first_name=firname
            edit_user.last_name=lastname
            edit_user.email=email
            edit_user.save()
            edit_prof = UserProfiles.objects.filter(user_id=userid).first()
            edit_prof.mobile_number = mobile
            edit_prof.save()
            desig = Group.objects.filter(user=userid).first()
            edit_desig = edit_user.groups.all()
            edit_desig.name = designation
            desig.save()



            return format_response(True,STAFF_EDIT_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')



class DeleteDisplay(APIView):

    def put(self,request):
        try:
            
            jsondata = request.data
            
            uname =jsondata["emp"]
            userid = StaffBase.objects.get(employee_code=uname).user_id
            deletestatus = State.objects.get(label=DELETE)
            del_id = UserProfiles.objects.filter(user_id=userid).last()
            del_id.status = deletestatus
            del_id.save()
            
            del_staffbase = StaffBase.objects.filter(user_id=userid).last()
            del_staffbase.status = deletestatus
            del_staffbase.save()
            staffid = StaffBase.objects.get(employee_code=uname).id
            del_staff = StaffSection.objects.filter(staff_id=staffid)
            for  i in del_staff:
                i.status = deletestatus
                i.save()
        
            proflid = UserProfiles.objects.get(user_id=userid).id
            
            del_addr = UserAddress.objects.filter(user_profile_id=proflid).last()
            if del_addr:
                del_addr.status = deletestatus
                del_addr.save()
           

            
            return format_response(True,STAFF_DELETE_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')

class DeactivateDisplay(APIView):

    def put(self,request):
        try:
           
            jsondata = request.data
            
            usrname =jsondata["emp"]
            
            userid = StaffBase.objects.get(employee_code=usrname)
            userid.is_active = False
            userid.save()            
            return format_response(True,STAFF_DEACTIVATE_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')






class ValidateEmail(APIView):
    def get (self,request):
        jsondata = request.GET.get
        email_data = jsondata('email_data')
        if User.objects.filter(email=email_data).exists():
            return  format_response(True,EMAIL_EXIT_MSG,data={"emai_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        else:
            return format_response(True,EMAIL_NOTEXIT_MSG,data={"emai_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_list.html')



        



