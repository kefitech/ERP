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


class CadateDistrictList(APIView):
   
       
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
                template_name="ca_datextension.html",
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
           
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={"collglist":colleges},status_code=status.HTTP_201_CREATED,template_name='ca_datextension.html')

        except  Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='ca_datextension.html')
class CadateTeacherProgramList(APIView):
    
    def post(self, request):
        try:
            user = request.user
            print("///////////",user)

            jsondata = request.data

            college_id= jsondata.get('college_id')
            print("22222222222222",college_id)
            colldeptobj=CollegeDepartment.objects.filter(college_id=college_id).all()
            colldept_id=[]
            for colldept in colldeptobj:
                colldeptid=colldept.id
                colldept_id.append(colldeptid)
            clprgobj=CollegeProgramme.objects.filter(college_department_id__in=colldept_id).all()
            prgmid=[]
            for colprg in clprgobj:
                prgid=colprg.programme_id
                prgmid.append(prgid)
            prgmobj=Programme.objects.filter(id__in=prgmid).all()
            clgprgm_serializer = ProgrammePanelSerializers(
                prgmobj, many=True
            )
            templist = list(unique_everseen(clgprgm_serializer.data))
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programmelist": templist},
                status_code=status.HTTP_201_CREATED,
                template_name="ca_datextension.html",
            )

        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="ca_datextension.html",
            )



class cadatePrgmwiseSchemeSyllabusList(APIView):
    def post(self, request):
        try:
            prgm_id = request.data["programme_id"]
            obj_data = UniversityRegulationSchemeProgramme.objects.filter(
                programme=prgm_id
            ).all()
            scheme_list = []
            for i in obj_data:
                if i.scheme_id not in scheme_list:
                    scheme_list.append(i.scheme_id)
            schemesyallabus = SchemeSyllabusYear.objects.filter(
                scheme_id__in=scheme_list
            ).distinct("admission_year")
            admissionyearlist = []
            for adm in schemesyallabus:
                admser = AdmissionYearSerializer(adm.admission_year)
                admissionyearlist.append(admser.data)

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"adm_list": admissionyearlist},
                status_code=status.HTTP_201_CREATED,
                template_name="ca_datextension.html",
            )

        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="ca_datextension.html",
            )
class CadateTeacherprogramSemesterList(APIView):
    def get(self, request):
        try:
            jsondata = request.GET.get
            programme = jsondata("program_id")
            prgmsem = ProgrammeSemester.objects.filter(
                Q(programme=programme)
                & Q(status=State.objects.get(label="ACTIVE"))
            )
            prgm_serializer = ProgrammeSemesterListSerializers(prgmsem, many=True)
            return format_response(
                True,
                STUDENT_LIST_FETCH_MSG,
                data={"progm_semester": prgm_serializer.data},
                status_code=status.HTTP_201_CREATED,
                template_name="ca_datextension.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="ca_datextension.html",
            )
class CamarkEndate(APIView): #subcamp wise schedule list
    def get(self,request):
        try:
            jsondata = request.GET.get
            admin_yr = jsondata('batch_id')
            print("////////////",admin_yr)

            prg_id = jsondata('prgm_id')
            sem_id = jsondata('sem_id')
            prgm_sem_id=ProgrammeSemester.objects.filter(programme_id=prg_id,semester_id=sem_id).first()
            print("////////////",prgm_sem_id)

            ExaminationAdmissionYearobj = (
                        ExaminationAdmissionYear.objects.filter(
                            admission_year_id=admin_yr
                        ).all()
                    )

            examlist = []

            for exam in ExaminationAdmissionYearobj:
                examlist.append(exam.id)

                stateid = State.objects.filter(label=ACTIVE).first()
                print("////////////",examlist)

                Examinationobj = Examination.objects.filter(
                    id__in=examlist, status=stateid
                ).all()
                print("////////////",Examinationobj)

                codelist = []
                for i in Examinationobj:
                    # if i.code[-3:]=='101':
                    #     newexmcode=i
                    codelist.append(i)
                ExamProgrammeSemesterMappingobj = (
                    ExamProgrammeSemesterMapping.objects.filter(
                        exam__in=codelist,
                       
                    ).first()
                )
                print("////////////",ExamProgrammeSemesterMappingobj)
                ExaminationNotificationobj = (
                    ExaminationNotification.objects.filter(
                        exam_prgm_sem=ExamProgrammeSemesterMappingobj.id
                    ).last()
                )
                print("////////////",ExaminationNotificationobj)

                enddates = (
                    ExaminationNotificationobj.ca_mark_entry_last_date
                )
                enddate = enddates.strftime(
                            "%Y-%m-%d"
                        )  # Last date in db
                print("////////////",enddate)

            # campcouse = CampScheduleCourse.objects.filter(camp_schedule__in=subcamdata)
            
            # campcouseserializer = CampScheduleCourseSerializers(campcouse,many=True)
            
                return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"enddate":enddate},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class CadatemarkDateExtension(APIView):
    def post(self, request):
        try:
            jsondata = request.data
            college_id= jsondata.get('college_id')
            print("////////",college_id)
            prgm_id= jsondata.get('prgm_id')
            print("////////",prgm_id)

            batch= jsondata.get('batch_id')
            batch_id=Batch.objects.filter(academic_year_id=batch).first()
            user = request.user

            sem_id= jsondata.get('sem_id')
            enddate = jsondata.get('extendate')
            
            prgsemid=ProgrammeSemester.objects.filter(programme_id=prgm_id,semester_id=sem_id).first()
            colldeptobj=CollegeDepartment.objects.filter(college_id=college_id).all()

            colldept_id=[]
            for colldept in colldeptobj:
                colldeptid=colldept.id
                colldept_id.append(colldeptid)
            clprgobj=CollegeProgramme.objects.filter(college_department_id__in=colldept_id,programme_id=prgm_id).first()
            print("//////////11111",clprgobj)

            colbatchobj=CollegeBatchProgramme.objects.filter(college_programm_id=clprgobj.id,batch_id=batch_id).first()
            print("//////////11111",colbatchobj)
            colbatchsemobj=CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=prgsemid,college_batch_prgm_id=colbatchobj.id).first()
            print("//////////22222",colbatchsemobj)

            caextdateobj=CadateExtension(created_by=user,created_on=timezone.now(),status_id=ACTIVE_STATE,colgbatch_semid=colbatchsemobj.id,end_date=enddate)
            caextdateobj.save()
            return format_response(
                    True,
                    EXTEND_SUCCESS_MSG,
                    data={'message': 'Successfully updated end date'},  # You can provide a response message
                    status_code=status.HTTP_201_CREATED,
                    template_name='ca_datextension.html'
                )
          
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name='ca_datextension.html'
            )
class PushDown(APIView):
    def post(self, request):
        try:
            jsondata = request.data
            college_id= jsondata.get('college_id')
            prgm_id= jsondata.get('prgm_id')
            batch= jsondata.get('batch_id')
            user = request.user
            batch_id=Batch.objects.filter(academic_year_id=batch).first()

            sem_id= jsondata.get('sem_id')
            enddate = jsondata.get('extendate')

            batch_id=Batch.objects.filter(academic_year_id=batch).first()
            prgsemid=ProgrammeSemester.objects.filter(programme_id=prgm_id,semester_id=sem_id).first()
            prgcorssemobj=ProgrammeCourseSemester.objects.filter(programme_semester_id=prgsemid.id).all()
            prgmcors=[]
            for prgcorssem in prgcorssemobj:
                prgmcorsid=prgcorssem.id
                prgmcors.append(prgmcorsid)
            colldeptobj=CollegeDepartment.objects.filter(college_id=college_id).all()

            colldept_id=[]
            for colldept in colldeptobj:
                colldeptid=colldept.id
                colldept_id.append(colldeptid)
            clprgobj=CollegeProgramme.objects.filter(college_department_id__in=colldept_id,programme_id=prgm_id).first()
            colbatchobj=CollegeBatchProgramme.objects.filter(college_programm_id=clprgobj.id,batch_id=batch_id).first()

            colbatchsemobj=CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=prgsemid,college_batch_prgm_id=colbatchobj.id).first()
            studintcolgobj=CollegewiseCourseInternalMarkPublish.objects.filter(colg_batch_prgm_sem_id=colbatchsemobj.id).first()
            if studintcolgobj:
                print("////////", studintcolgobj)
                # Delete the object
                studintcolgobj.status_id=DELETE_STATE
                studintcolgobj.save()
            studintcorsobj=CoursewiseInternalMarkPublish.objects.filter( college_batch_prgm=colbatchobj.id,programme_course_semester_id__in=prgmcors).all()
            for studintcors in studintcorsobj:
                studintcors.delete()
            return format_response(
                    True,
                    EXTEND_SUCCESS_MSG,
                    data={'message': 'push down to the lecturer level'},  # You can provide a response message
                    status_code=status.HTTP_201_CREATED,
                    template_name='ca_datextension.html'
                )
          
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name='ca_datextension.html'
            )
