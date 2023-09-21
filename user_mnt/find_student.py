from calendar import c
from re import A, L, T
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



class ViewStudent(APIView):
   
    def get(self,request):
        try:            
            jsondata=request.GET.get
            ccode=jsondata('ccode')
            student_id=StudentDetail.objects.get(candidate_code=ccode).student_id
            user_id=StudentBase.objects.values_list('user_id',flat=True).get(id=student_id)
            name=UserProfiles.objects.values_list('full_name',flat=True).get(user_id=user_id)
            email=User.objects.values_list('email').get(id=user_id)
            mobile=UserProfiles.objects.values_list('mobile_number').get(user_id=user_id)
            return format_response(True,'success',data={'code':ccode,'name':name,'email':email,'mob':mobile},status_code=status.HTTP_200_OK,template_name='student_search.html')
        except Exception as e:
            logger.error(e,exc_info=True) 
            return format_response(False,BAD_GATEWAY,BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_search.html')

    def post(self, request):
        try:
            ccode=request.data['ccode']
            student_id = StudentDetail.objects.get(candidate_code=ccode).student_id
            studentdet_id = StudentDetail.objects.get(candidate_code=ccode).id
            college_id = StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id', flat=True).filter(student_details_id=studentdet_id).first()

            yoa_id= StudentDetail.objects.get(candidate_code=ccode).admission_year_id
            pgm_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id',flat=True).filter(student_details_id=studentdet_id).first()
            pgm=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__programme__name',flat=True).filter(student_details_id=studentdet_id).first()
            dept_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__department__id').filter(student_details_id=studentdet_id).first()
            dept = StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__department__title').filter(student_details_id=studentdet_id).first()
            sem=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__semester__name',flat=True).filter(student_details_id=studentdet_id).first()
            college=AffiliatedCollege.objects.get(id=college_id).name
            yoa=AdmissionYearMaster.objects.get(id=yoa_id).admission_year
            user_id=StudentBase.objects.get(id=student_id).user_id
            birthdate=UserProfiles.objects.get(user_id=user_id).date_of_birth
            dob=birthdate.strftime("%d-%m-%Y")

            desig=[LECTURE_ID]
            teach=CollegeTeacher.objects.filter(teacher__user__groups__in=desig,college_id=college_id,department_id=dept_id).all().values_list('teacher_id')
            if teach:
                teacherbase=TeacherBase.objects.filter(id__in=teach).all().values_list('user_id')
                tutors=UserProfiles.objects.filter(user_id__in=teacherbase).all().values_list('full_name')
            else:
                
                tutors='NA'
            
           
            try:
                student_pic = UserProfiles.objects.get(user_id=user_id).profile_pic
                img_url= base64.b64encode(base64.b64decode(student_pic)).decode()  
            except:
                img_url = ""
           
            fee_status=StudentBase.objects.values_list('fee_concession_status',flat=True).get(id=student_id)
            community_id=StudentBase.objects.values_list('community_id',flat=True).get(id=student_id)   
            if community_id:
                community=CommunityMaster.objects.values_list('name').get(id=community_id)
            else:
                community='NA'
            userprofile_id=UserProfiles.objects.values_list('id',flat=True).get(user_id=user_id)
            caste_id=UserProfiles.objects.values_list('caste_id',flat=True).get(user_id=user_id)
            if caste_id:
                caste=UserCasteMaster.objects.values_list('name',flat=True).get(id=caste_id)
                rel_id=UserCasteMaster.objects.values_list('religion_id',flat=True).get(id=caste_id)
                religion=UserReligionMaster.objects.values_list('name',flat=True).get(id=rel_id)
            else:
                caste='NA'
                religion='NA'
          
            name=UserProfiles.objects.values_list('full_name',flat=True).get(user_id=user_id)
            address=UserAddress.objects.values_list('address_line_1','address_line_2').get(user_profile_id=userprofile_id)
            # for edit
            fname=User.objects.values_list('first_name').get(id=user_id)
            lname=User.objects.values_list('last_name').get(id=user_id)
            nation_id=UserAddress.objects.values_list('country_id').get(user_profile_id=userprofile_id)
            mobile=UserProfiles.objects.values_list('mobile_number').get(user_id=user_id)
            email=User.objects.values_list('email').get(id=user_id)
            return format_response(True,FETCH_SUCCESS_MSG,data={'name':name,'code':ccode,'college':college,'dob':dob,'tutor':tutors,
            'year':yoa,'dept':dept,'pgm':pgm,'sem':sem,'caste':caste,'fees':fee_status,
            'fname':fname,'lname':lname,'nation':nation_id,'mob':mobile,'email':email,
            'religion':religion,'address':address,'img':img_url,'community':community},
            status_code=status.HTTP_201_CREATED,template_name='student_search.html')

            
        except Exception as e:
            logger.error(e,exc_info=True) 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_search.html')

class UpdateStudent(APIView):

    def post(self,request):
        
        try:
            updated_by = request.user
            updated_on = timezone.now()
            updatedby_id=User.objects.get(username=updated_by).id
            mail=request.data['mail']
            mobile=request.data['mobile']
            ccode=request.data['ccode']
            studid=StudentDetail.objects.get(candidate_code=ccode).student_id 

            user_id=StudentBase.objects.get(id=studid).user_id
            student=User.objects.filter(id=user_id).first()
            student.email=mail
            student.updated_on=updated_on
            student.updated_by_id=updatedby_id
            student.save()
            studprofile=UserProfiles.objects.filter(user_id=user_id).first()
            studprofile.mobile_number=mobile
            studprofile.updated_on=updated_on
            studprofile.updated_by_id=updatedby_id
            studprofile.save()
          
            return format_response(True,STUD_EDIT_MSG,status_code=status.HTTP_201_CREATED,template_name='student_search.html')
        except Exception as e:
            logger.error(e,exc_info=True) 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_search.html')

class StudentDeactivate(APIView):

    def put(self,request):
        updated_by = request.user
        updated_on = timezone.now()
        try:
            jsondata=request.data
            
            code=jsondata['code']
            
            studdetid=StudentDetail.objects.get(candidate_code=code).id
            studid=StudentDetail.objects.get(student_id=studdetid).student_id      
            user_id=StudentBase.objects.get(id=studid)
            user_id.is_active = False
            user_id.save()  
            return format_response(True,STUD_DEACTIVATE_MSG,status_code=status.HTTP_201_CREATED,template_name='student_search.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_search.html')

