from django.shortcuts import render
from util.models import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
from river.models import State
from river.utils.exceptions import RiverException   
import logging,traceback
from logging import *
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import AllowAny ,IsAuthenticated 

# from django.filters import rest_framework as filters

from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from iteration_utilities import unique_everseen #for remove dict
from util.loggings import logging
logger=logging.getLogger(__name__)
from datetime import datetime
from .serializers import *

@method_decorator(csrf_exempt, name='dispatch')
class SemwiseAdmyearwiseSemesterRegistrationCount(APIView):
    permission_classes=(AllowAny,)

    def post(self,request):
        try:
            jsondata=request.data
            print(request.data)
            programmeGroup = jsondata.get('programme_group')
            admissionYear = jsondata.get('admission_year')
            semester = jsondata.get('semester')
            print(programmeGroup,"programme_group")
            print(admissionYear,"admission_year")
            print(semester,"semester")
            if programmeGroup is None and admissionYear is None and semester is None:
                sem_reg_count_list=[]
                adm_years = AdmissionYearMaster.objects.all()
                for adm_year in adm_years:
                    prgm_groups = ProgrammeGroupMaster.objects.all()
                    for prgm_group in prgm_groups:
                        semesters = SemesterMaster.objects.all()
                        for semester in semesters:
                            sem_reg_count = SemesterRegistrationStatus.objects.filter(
                student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                            data_list = {
                                            'programme_group':prgm_group.title,
                                            'admission_year':adm_year.admission_year,
                                            'semester':semester.title,
                                            'sem_reg_count':sem_reg_count
                                        }
                            sem_reg_count_list.append(data_list)

            elif programmeGroup is not None and admissionYear is not None and semester is not None:
                sem_reg_count_list=[]
                adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                prgm_group = ProgrammeGroupMaster.objects.filter(title=programmeGroup).first()
                semester = SemesterMaster.objects.filter(title=semester).first()

                sem_reg_count = SemesterRegistrationStatus.objects.filter(
                student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                data_list = {
                                'programme_group':prgm_group.title,
                                'admission_year':adm_year.admission_year,
                                'semester':semester.title,
                                'sem_reg_count':sem_reg_count
                            }
                sem_reg_count_list.append(data_list)

            elif programmeGroup is not None and admissionYear is not None:
                sem_reg_count_list=[]
                adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                prgm_group = ProgrammeGroupMaster.objects.filter(title=programmeGroup).first()
                semesters = SemesterMaster.objects.all()
                for semester in semesters:
                    sem_reg_count = SemesterRegistrationStatus.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                    student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                    student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                    data_list = {
                                    'programme_group':prgm_group.title,
                                    'admission_year':adm_year.admission_year,
                                    'semester':semester.title,
                                    'sem_reg_count':sem_reg_count
                                }
                    sem_reg_count_list.append(data_list)
            elif programmeGroup is not None and semester is not None:
                sem_reg_count_list=[]
                semester = SemesterMaster.objects.filter(title=semester).first()
                prgm_group = ProgrammeGroupMaster.objects.filter(title=programmeGroup).first()
                adm_years = AdmissionYearMaster.objects.all()
                for adm_year in adm_years:
                    sem_reg_count = SemesterRegistrationStatus.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                    student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                    student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                    data_list = {
                                    'programme_group':prgm_group.title,
                                    'admission_year':adm_year.admission_year,
                                    'semester':semester.title,
                                    'sem_reg_count':sem_reg_count
                                }
                    sem_reg_count_list.append(data_list)
            elif admissionYear is not None and semester is not None:
                sem_reg_count_list=[]
                adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                semester = SemesterMaster.objects.filter(title=semester).first()
                prgm_groups = ProgrammeGroupMaster.objects.all()
                for prgm_group in prgm_groups:                
                    sem_reg_count = SemesterRegistrationStatus.objects.filter(
                    student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                    student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                    student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                    student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                    data_list = {
                                    'programme_group':prgm_group.title,
                                    'admission_year':adm_year.admission_year,
                                    'semester':semester.title,
                                    'sem_reg_count':sem_reg_count
                                }
                    sem_reg_count_list.append(data_list)
            elif programmeGroup is not None and admissionYear is None and semester is None:
                sem_reg_count_list=[]
                prgm_group = ProgrammeGroupMaster.objects.filter(title=programmeGroup).first()
                adm_years = AdmissionYearMaster.objects.all()
                for adm_year in adm_years:
                    semesters = SemesterMaster.objects.all()
                    for semester in semesters:                
                        sem_reg_count = SemesterRegistrationStatus.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                        student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                        student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                        data_list = {
                                        'programme_group':prgm_group.title,
                                        'admission_year':adm_year.admission_year,
                                        'semester':semester.title,
                                        'sem_reg_count':sem_reg_count
                                    }
                        sem_reg_count_list.append(data_list)
            elif programmeGroup is None and admissionYear is not None and semester is None:
                sem_reg_count_list=[]
                adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                prgm_groups = ProgrammeGroupMaster.objects.all()
                for prgm_group in prgm_groups:
                    semesters = SemesterMaster.objects.all()
                    for semester in semesters:                
                        sem_reg_count = SemesterRegistrationStatus.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                        student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                        student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                        data_list = {
                                        'programme_group':prgm_group.title,
                                        'admission_year':adm_year.admission_year,
                                        'semester':semester.title,
                                        'sem_reg_count':sem_reg_count
                                    }
                        sem_reg_count_list.append(data_list)
            elif programmeGroup is None and admissionYear is None and semester is not None:
                sem_reg_count_list=[]
                semester = SemesterMaster.objects.filter(title=semester).first()
                adm_years = AdmissionYearMaster.objects.all()
                for adm_year in adm_years:
                    prgm_groups = ProgrammeGroupMaster.objects.all()
                    for prgm_group in prgm_groups:                
                        sem_reg_count = SemesterRegistrationStatus.objects.filter(
                        student_semester__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id=prgm_group.id,
                        student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__programme__programme_group_id=prgm_group.id,
                        student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=semester.id,
                        student_semester__student_details__admission_year_id=adm_year.id,status_id=STATE_ACTIVE).count()
                        data_list = {
                                        'programme_group':prgm_group.title,
                                        'admission_year':adm_year.admission_year,
                                        'semester':semester.title,
                                        'sem_reg_count':sem_reg_count
                                    }
                        sem_reg_count_list.append(data_list)
            return Response({'status':status.HTTP_200_OK,'data':{'sem_reg_count_list':sem_reg_count_list},'message':FETCH_SUCCESS_MSG})

        except Exception as e:
            logger.error(e,exc_info=True)
            return Response({'status':status.HTTP_400_BAD_REQUEST,'message':BAD_GATEWAY})

@method_decorator(csrf_exempt, name='dispatch')
class SemwiseAdmyearwiseSemesterRegistrationSchedule(APIView):
    permission_classes=(AllowAny,)

    def post(self,request):
        try:
            jsondata=request.data
            print(request.data)
            programme_type = jsondata.get('programme_type')
            programme_group = jsondata.get('programme_group')
            programme_class = jsondata.get('programme_class')
            programme_id = jsondata.get('programme')
            semester = jsondata.get('semester')
            admissionYear = jsondata.get('admission_year')
            print(programme_group,"programme_group")
            print(admissionYear,"admission_year")
            print(semester,"semester")
            if programme_type is not None and programme_group is not None and programme_class is not None and semester is not None and admissionYear is not None:
                print("all")
                states=[ACTIVE_STATE,PENDING_STATE]
                # adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                # print("adm_year",adm_year.id)
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                    programme_semester__programme__programme_type_id=programme_type,
                    programme_semester__programme__programme_group_id=programme_group,
                    programme_semester__programme__programme_class_id=programme_class,
                    programme_semester__programme_id=programme_id,
                    programme_semester__semester_id=semester,
                    admission_year__admission_year=admissionYear).all().order_by('-created_on','programme_semester__programme__code')
                print("semreg_obj",semreg_obj)
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif programme_type is not None and programme_group is not None :
                print("all")
                states=[ACTIVE_STATE,PENDING_STATE]
                # adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                # print("adm_year",adm_year.id)
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                    programme_semester__programme__programme_type_id=programme_type,
                    programme_semester__programme__programme_group_id=programme_group,
                    programme_semester__programme__programme_class_id=programme_class,
                    programme_semester__programme_id=programme_id,
                    programme_semester__semester_id=semester,
                    admission_year__admission_year=admissionYear).all().order_by('-created_on','programme_semester__programme__code')
                print("semreg_obj",semreg_obj)
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif programme_type is not None:
                states=[ACTIVE_STATE,PENDING_STATE]
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                programme_semester__programme__programme_type_id=programme_type).all().order_by('-created_on','programme_semester__programme__code')
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif programme_group is not None:
                states=[ACTIVE_STATE,PENDING_STATE]
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                programme_semester__programme__programme_group_id=programme_group).all().order_by('-created_on','programme_semester__programme__code')
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif programme_class is not None:
                states=[ACTIVE_STATE,PENDING_STATE]
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                programme_semester__programme__programme_class__in=programme_class).all().order_by('-created_on','programme_semester__programme__code')
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif programme_id is not None:
                states=[ACTIVE_STATE,PENDING_STATE]
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                programme_semester__programme_id=programme_id).all().order_by('-created_on','programme_semester__programme__code')
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif semester is not None:
                states=[ACTIVE_STATE,PENDING_STATE]
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                programme_semester__semester_id=semester).all().order_by('-created_on','programme_semester__programme__code')
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return Response({'status':status.HTTP_200_OK,'message':FETCH_SUCCESS_MSG,'data':{'sem_reg_schedule_list':sem_reg_schedule_list.data}})
            elif admissionYear is not None:
                states=[ACTIVE_STATE,PENDING_STATE]
                adm_year = AdmissionYearMaster.objects.filter(admission_year=admissionYear).first()
                semreg_obj=SemesterRegistration.objects.filter(
                    status_id__in=states,
                admission_year__admission_year=admissionYear).all().order_by('-created_on','programme_semester__programme__code')
                sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
                return format_response(True,FETCH_SUCCESS_MSG,data={'sem_reg_schedule_list':sem_reg_schedule_list.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            print(e,"error")
            return Response({'status':status.HTTP_400_BAD_REQUEST,'message':BAD_GATEWAY})
    
    def get(self,request):
        try:
            states=[ACTIVE_STATE,PENDING_STATE]
            prgm_groups = ProgrammeGroupMaster.objects.all().values_list('id', flat=True)
            semreg_obj=SemesterRegistration.objects.filter(
                status_id__in=states,
            programme_semester__programme__programme_group__in=prgm_groups).all().order_by('-created_on','programme_semester__programme__code')
            sem_reg_schedule_list=SemesterRegistrationScheduleListSerializer(semreg_obj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={'sem_reg_schedule_list':sem_reg_schedule_list.data},status_code=status.HTTP_200_OK)

        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

@method_decorator(csrf_exempt, name='dispatch')
class ActiveSemesterRegistrationSchedule(APIView):
    permission_classes=(AllowAny,)

    def get(self,request):
        try:
            #states=[ACTIVE_STATE,PENDING_STATE]
            current_datetime = timezone.now()
            current_date = current_datetime.date()
            active_semreg_obj=SemesterRegistration.objects.filter(Q(start_date__lte=current_datetime) & Q(end_date__gt=current_datetime)).all().order_by('-created_on','programme_semester__programme__code')
            active_sem_reg_list=SemesterRegistrationScheduleListSerializer(active_semreg_obj,many=True)
            upcoming_semreg_obj=SemesterRegistration.objects.filter(Q(start_date__gt=current_datetime) & Q(end_date__gt=current_datetime)).all().order_by('-created_on','programme_semester__programme__code')
            upcoming_sem_reg_list=SemesterRegistrationScheduleListSerializer(upcoming_semreg_obj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={'active_sem_reg':active_sem_reg_list.data,'upcoming_sem_reg':upcoming_sem_reg_list.data},status_code=status.HTTP_200_OK)

        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
@method_decorator(csrf_exempt, name='dispatch')
class SemesterRegistrationApprovedCount(APIView):
    permission_classes=(AllowAny,)

    def post(self,request):
        try:
            jsondata=request.data
            sem_reg_id = jsondata.get('sem_reg_id')
            is_semreg_obj=SemesterRegistration.objects.filter(id=sem_reg_id).exists()
            if is_semreg_obj:
                semreg_obj=SemesterRegistration.objects.filter(id=sem_reg_id).first()
                prgm_sem_id=ProgrammeSemester.objects.filter(id=semreg_obj.programme_semester.id).first()
                semregenabled=StudentSemester.objects.filter(
                    colg_batch_prgm_sem__prgm_semester__programme_id=prgm_sem_id.programme.id,
                    colg_batch_prgm_sem__prgm_semester_id=prgm_sem_id.id, 
                    student_details__admission_year_id=semreg_obj.admission_year).count()
                principalapproved=SemesterRegistrationStatus.objects.filter(
                student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_sem_id.programme.id,
                student_semester__colg_batch_prgm_sem__prgm_semester_id=prgm_sem_id.id,
                student_semester__student_details__admission_year_id=semreg_obj.admission_year,
                status_id=STATE_ACTIVE).count()
                hodapproved=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_sem_id.programme.id,student_semester__colg_batch_prgm_sem__prgm_semester_id=prgm_sem_id.id, student_semester__student_details__admission_year_id=semreg_obj.admission_year,status_id__in=(STATE_ACTIVE,HOD_APPROVED)).count()
                lectureapproved=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_sem_id.programme.id,student_semester__colg_batch_prgm_sem__prgm_semester_id=prgm_sem_id.id, student_semester__student_details__admission_year_id=semreg_obj.admission_year,status_id__in=(LECTURE_APPROVED,HOD_APPROVED,STATE_ACTIVE)).count()
                registrationintiated=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__prgm_semester__programme_id=prgm_sem_id.programme.id,student_semester__colg_batch_prgm_sem__prgm_semester_id=prgm_sem_id.id, student_semester__student_details__admission_year_id=semreg_obj.admission_year).count()
                sem_reg_details=SemesterRegistrationSerializer(semreg_obj)
                data_list={'sem_reg_details':sem_reg_details.data,'principalapproved':principalapproved,'hodapproved':hodapproved,'lectureapproved':lectureapproved,'registrationinitiated':registrationintiated,'semregcompleted':principalapproved,'semesterenabled':semregenabled}
                return format_response(True,FETCH_SUCCESS_MSG,data=data_list,status_code=status.HTTP_200_OK)
            else:
                return format_response(False,"There is no semester registration scheduled",data=[],status_code=status.HTTP_200_OK)
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        