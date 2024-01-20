from re import T
import re
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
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
from simple_history.utils import bulk_create_with_history,bulk_update_with_history

import base64
#================mfa===============#
from mfa.models import User_Keys

logger = logging.getLogger(__name__)


class AttndsDistrictList(APIView):
    def get(self, request):
        try:
            user = request.user

            distobj = District.objects.filter(id__in=[1, 2, 3, 4]).all()
            distlist = []
            for dist in distobj:
                district = dist.title
                distlist.append(district)

            semobj = SemesterMaster.objects.all()
            semlist = []
            for sem in semobj:
                semid = sem.id
                semlist.append(semid)  # Append semid instead of an empty value

            batchobj = AdmissionYearMaster.objects.all()
            batchlist = []
            for batch in batchobj:
                batchid = batch.admission_year
                batchlist.append(batchid)

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                    "district": distlist,
                    "semlist": semlist,
                    "batchlist": batchlist
                },
                status_code=status.HTTP_200_OK,
                template_name="attnds_view.html",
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
            print("///////",dist)
            
            distobj=District.objects.filter(title=dist).first()
            print("///////",distobj)
            distid=distobj.id
            print("///////",distid)
            collobj=AffiliatedCollege.objects.filter(district_id=distid).all()
            print("///////",collobj)
            colleges = AffiliatedCollegeSerializer(collobj, many=True).data
            print("///////",colleges)
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={"collglist":colleges},status_code=status.HTTP_201_CREATED,template_name='attnds_view.html')

        except  Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='attnds_view.html')
class AttndsExtProgrammeList(APIView):
   
    def post(self, request):
        try:
            user = request.user
            collobj = request.data['college']
            print("////////", collobj)
            
            dept_id = CollegeDepartment.objects.filter(college_id=collobj).all()
            
            prglist = []  # Initialize prglist here
            
            for dept in dept_id:
                coldept_id = dept.id
                colprgobj = CollegeProgramme.objects.filter(college_department_id=coldept_id).all()

                for prg in colprgobj:
                    prg_id = prg.programme_id
                    
                    
                    prgname=Programme.objects.filter(id=prg_id).first().name
                    code=Programme.objects.filter(id=prg_id).first().code

                    prglist.append(prg_id)
                    prglist.append(prgname)
                    prglist.append(code)

            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={"prglist":prglist},status_code=status.HTTP_201_CREATED,template_name='attnds_view.html')
           
        except Exception as e:
            print(e)
            logger.error(e, exc_info=True)
            return Response({
                'success': False,
                'message': str(e),
            }, status=status.HTTP_400_BAD_REQUEST)
class AttndsExternalSchemes(APIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data
            programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
            semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data
            data={
                "schemes":schemes,
                "semesters":semesters
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='attnds_view.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='attnds_view.html')
class BulkattendanceViews(APIView):    #attendance list api
    def post(self,request):
        try:
            user=request.user
            created_by=user
            prgm_id=request.data["prgm_id"]
            sem_id=request.data["sem_id"]
            adm_id=request.data["adm_id"]

            coll_id=request.data["coll_id"]
            admobj=AdmissionYearMaster.objects.filter(admission_year=adm_id).first()
            batchid=Batch.objects.filter(academic_year_id=admobj.id).first().id
            prgmsemid=ProgrammeSemester.objects.filter(programme_id=prgm_id,semester_id=sem_id).first().id
            colprgobj=CollegeProgramme.objects.filter(programme_id=prgm_id).all()
            print("22222222",colprgobj)

            deptid=[]
            for colprg in colprgobj:
                colldeptid=colprg.college_department_id
                    
                dept_id=CollegeDepartment.objects.filter(id=colldeptid,college_id= coll_id).first()
                if dept_id:

                    deptid.append(dept_id.id)
              
            colprgid=CollegeProgramme.objects.filter(college_department_id__in=deptid,programme_id=prgm_id).first()
            print("22222222",colprgid)


            colg_batch_prgmid=CollegeBatchProgramme.objects.filter(college_programm_id=colprgid.id,batch_id=batchid).first()
            print("3333333",colg_batch_prgmid)
            
            
            attandance=AttendanceUpload.objects.filter(prgm_semester_id=prgmsemid,colg_batch_prgm_id=colg_batch_prgmid).first()
            attendanceid=attandance.id
            AttendanceCollegeWorkingDaysObj=AttendanceCollegeWorkingDays.objects.filter(attendance_id=attendanceid).first()
            print("\n\n//////",AttendanceCollegeWorkingDaysObj)
            attendancestudentobj=AttendanceStudents.objects.filter(attendance_colg_working_day=AttendanceCollegeWorkingDaysObj.id).all()
            print("\n\n@@@@",attendancestudentobj,"\nnxt")

            serialized_data=AttendanceStuViewSerilazer(attendancestudentobj,many=True)
            print("44444444",serialized_data.data)
            print("55555555",attendanceid)

            # attandancehis=AttendanceUpload.history.filter(id=attendanceid).all()
            # print("\n$$$$$$$$$$$$",attandancehis)

            # attendancehistoryserialized_data=AttendanceUploadHistorySerializer(attandancehis,many=True)
            # print("\n\n!!!!!!!!!!",attendancehistoryserialized_data)rySerializer(attandancehis,many=True)
            # print("\n\n!!!!!!!!!!",attendancehistoryserialized_data)

            # history_list= [dict(tupleized) for tupleized in set(tuple(item.items()) for item in attendancehistoryserialized_data.data)]
            return format_response(True,FETCH_SUCCESS_MSG,data={'student_list':serialized_data.data,"history_details":"attendancehistoryserialized_data.data"},status_code=status.HTTP_201_CREATED,template_name='attnds_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='attnds_view.html')    