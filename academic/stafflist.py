from re import T
import re
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
# from typing_extensions import Required
from util.models import *
from util.serializers import *
from academic.serializers import *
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

import base64
#================mfa===============#
from mfa.models import User_Keys

logger = logging.getLogger(__name__)


class DistrictList(APIView):
   
       
    def get(self, request):
        try:

            user = request.user

            distobj=District.objects.filter(id__in=[1,2,3,4]).all()
            distlist=[]
            for dist in distobj:
                district=dist.title
                distlist.append(district)
         
           
          
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"district":distlist
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="stafflist.html",
            )
           
        except Exception as e:
            print(e)
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    
    def post(self,request):
        try:
            
            jsondata = request.data
            
            dist = jsondata["dist_type"]
            
            
            distobj=District.objects.filter(title=dist).first()
            
            distid=distobj.id
            
            collobj=AffiliatedCollege.objects.filter(district_id=distid).all()
            
            colleges = CollegenewDistrictSerializer(collobj, many=True).data
           
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={"collglist":colleges},status_code=status.HTTP_201_CREATED,template_name='stafflist.html')

        except  Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='stafflist.html')
class CollegeSubmit(APIView):
    def post(self, request):
        try:
            jsondata = request.data
            colg_id = jsondata.get("clg_type")
            print("//////",colg_id)
            if colg_id is None:
                return format_response(False, "clg_type is required.", {}, status.HTTP_400_BAD_REQUEST, template_name='stafflist.html')

            collegeobj = AffiliatedCollege.objects.filter(id=colg_id).first()

            if not collegeobj:
                return format_response(False, "College not found.", {}, status.HTTP_404_NOT_FOUND, template_name='stafflist.html')

            collname = collegeobj.name
            collphone = collegeobj.phone_number
            collcode = collegeobj.code

            principal_info = {}
            colltchrobj = CollegeTeacher.objects.filter(college_id=colg_id).all()

            for colltchr in colltchrobj:
                techrid = colltchr.teacher_id
                teachobj = TeacherBase.objects.filter(id=techrid).first()

                if teachobj:
                    user_id = teachobj.user_id
                    user = User.objects.filter(id=user_id).first()

                    if user:
                        usrobj = user.groups.all()

                        for usr in usrobj:
                            if usr.id == 2:  # Assuming 2 is the group ID for principals
                                first_name = user.first_name
                                
                                last_name = user.last_name
                                username=user.username
                                mobobj=user.id
                                
                                roleobj=user.groups.all()
                                role=[]
                                for desig in roleobj:
                                    desigobj=Group.objects.filter(id=desig.id).first()
                                    designme=desigobj.name
                                    role.append(designme)
                                mobid=UserProfiles.objects.filter(user_id=mobobj).first()
                                mobno=mobid.mobile_number
                                fullname = f"{first_name} {last_name}"
                                email = user.email

                                principal_info = {
                                    "name": fullname,
                                    "email": email,
                                    "mobno":mobno,
                                    "role":role,
                                    "username":username
                                }

         

            response_data = {
                "collegename": collname,
                "phone": collphone,
                "code": collcode,
                "principal": principal_info
            }
            
            return format_response(True, "Data retrieved successfully.", data=response_data, status_code=status.HTTP_200_OK, template_name='stafflist.html')

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, "An error occurred.", {}, status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='stafflist.html')
class RemovePrincipal(APIView):
   
    def post(self,request):        
        try:
            
           
            colg_id = request.data['clg_type']
            
            colltchrobj = CollegeTeacher.objects.filter(college_id=colg_id).all()
            
            for colltchr in colltchrobj:
                techrid = colltchr.teacher_id
                
                teachobj = TeacherBase.objects.filter(id=techrid).first()
                
                if teachobj:
                    user_id = teachobj.user_id
                    
                    user = User.objects.filter(id=user_id).first()
                    
                    if user:
                        usrobj = user.groups.all()
                        
                        for usr in usrobj:
                            if usr.id == 2:  # Assuming 2 is the group ID for principals
                                user.groups.remove(2)
           
            
            
           
            return format_response(True,REMOVE_SUCCESS_MESSAGE,data={},status_code=status.HTTP_201_CREATED,template_name='stafflist.html')
        
       
        except Exception as e:

            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='stafflist.html')
class PricipalFetch(APIView):
    def post(self, request):
        try:
            jsondata = request.data
            search_id = jsondata["search_id"]
            

            userobj = None

            if "@" in search_id:  # Check if it's an email
                userobj = User.objects.filter(email=str(search_id)).first()
                
            else:  # Check if it's a beneficiary ID (contains only digits)
                
                usernameobj = TeacherBase.objects.filter(beneficiary_id=str(search_id)).first()
                userobj = User.objects.filter(id=usernameobj.user_id).first()
                
            if userobj:
                usernameobj = User.objects.filter(id=userobj.id).first()
                
                teachusr=usernameobj.id
                
                roleobj=userobj.groups.all()
                role=[]
                for desig in roleobj:
                    desigobj=Group.objects.filter(id=desig.id).first()
                    designme=desigobj.name
                    role.append(designme)
                teachobj=TeacherBase.objects.filter(user_id=userobj.id).first()
                
                collteachobj=CollegeTeacher.objects.filter(teacher_id=teachobj.id).first().college_id
                
                collobjects=AffiliatedCollege.objects.filter(id=collteachobj).first()
                collobj=collobjects.name
                

                mob_no = UserProfiles.objects.filter(user_id=userobj.id).first()
                mail_id = usernameobj.email
                mobile = mob_no.mobile_number
                username=usernameobj.username
                first_name = usernameobj.first_name
                last_name = usernameobj.last_name
                fullname = f"{first_name} {last_name}"
                return format_response(True,REMOVE_SUCCESS_MESSAGE,data={"fullname": fullname,"mail_id": mail_id,"mobile": mobile,"collobj":collobj,"role":role,"username":username},status_code=status.HTTP_201_CREATED,template_name='stafflist.html')

               
            else:
                return Response({"message": "User not found"}, status=status.HTTP_NOT_FOUND)

        except Exception as e:
            return Response(
                {"message": "An error occurred"},
                status=status.HTTP_400_BAD_REQUEST
            )

class PrincipalAdd(APIView):
 
    def post(self,request,format = None):        
        try:
        
            created_by= request.user
            received_json_data = request.data            
            email = received_json_data["search_id"]
            created_on=timezone.now()
            colg = received_json_data["clg_type"]
            
            if "@" in email:  # Check if it's an email
                userobj = User.objects.filter(email=str(email)).first()
                
            else:  # Check if it's a beneficiary ID (contains only digits)
                
                usernameobj = TeacherBase.objects.filter(beneficiary_id=str(email)).first()
                userobj = User.objects.filter(id=usernameobj.user_id).first()
                
            
            teachr = TeacherBase.objects.filter(user_id=userobj.id).first()
            
            clgm = CollegeTeacher.objects.filter(teacher=teachr.id,college_id=colg).first()
            
            if clgm:
               
            
                clgdept = CollegeDepartment.objects.filter(college_id=colg).all()
                
                clgprgm = CollegeProgramme.objects.filter(college_department__in=clgdept).all()
                
                userobj.groups.add(2)
                for prg in clgprgm:
                    colgprgmid=prg.id
                    
                    collgobj=CollegeTeacherProgramme.objects.filter(college_teacher_id=clgm.id,college_programm_id=colgprgmid).first()
                    
                    if not collgobj:
                        coll_teacher=CollegeTeacherProgramme(college_teacher_id=clgm.id,college_programm_id=colgprgmid,created_on=created_on,created_by=created_by,status_id=ACTIVE_STATE)
                        

                        coll_teacher.save()                    
                    prgm_name= prg.programme
                    prgm_mentor_exists = ProgrammeMentor.objects.filter(programme=prgm_name,teacher=teachr).first()
                                      
                    if not prgm_mentor_exists:
                        prgm_mentor = ProgrammeMentor(programme=prgm_name,teacher=teachr,created_by=created_by,status_id=ACTIVE_STATE)
                        prgm_mentor.save()
                

                return format_response(True,ROLL_ASSIGN_SUCCESS_MSG,data={"message"},status_code=status.HTTP_201_CREATED,template_name='stafflist.html')
            else:
                
                return format_response(False,status_code=status.HTTP_201_CREATED,template_name='stafflist.html')
      
        except Exception as e:

            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='stafflist.html')
class ResetPassword(APIView):
   
    def post(self,request):        
        try:
            
           
            colg_id = request.data['clg_type']
            
            colltchrobj = CollegeTeacher.objects.filter(college_id=colg_id).all()
            
            for colltchr in colltchrobj:
                techrid = colltchr.teacher_id
                
                teachobj = TeacherBase.objects.filter(id=techrid).first()
                
                if teachobj:
                    user_id = teachobj.user_id
                    
                    user = User.objects.filter(id=user_id).first()
                    
                    if user:
                        usrobj = user.groups.all()
                        
                        for usr in usrobj:
                            if usr.id == 2:  # Assuming 2 is the group ID for principals
                                passwordobj=User.objects.filter(username='5390').first()
                                
                                password=passwordobj.password
                                
                                user.password=password
                                
                                user.save()   
            
            
           
            return format_response(True,PASSWORD_SUCCSS_MSG,data={"message"},status_code=status.HTTP_201_CREATED,template_name='stafflist.html')
        
       
        except Exception as e:

            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='stafflist.html')
class ResetTeacherPassword(APIView):
   
    def post(self,request):        
        try:
            
           
            colg = request.data['clg_type']
            userid=request.data['username']
            
         
                
               
                    
            user = User.objects.filter(username=str(userid)).first()
                 
                    
                           
            passwordobj=User.objects.filter(username='5996').first()
                 
                          
            password=passwordobj.password
        
            user.password=password
                                
            user.save()   
            
            
           
            return format_response(True,PASSWORD_SUCCSS_MSG,data={"message"},status_code=status.HTTP_201_CREATED,template_name='stafflist.html')
        
       
        except Exception as e:

            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='stafflist.html')       