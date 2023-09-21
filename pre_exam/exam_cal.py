#Api for University Management
from abc import abstractmethod
from django.shortcuts import render
from river.models.transitionapproval import PENDING
from util.models import *
from util.serializers import *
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
import logging,traceback
from util import loggings
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from river.utils.exceptions import RiverException
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)

from iteration_utilities import unique_everseen #for remove dict

logger = logging.getLogger(__name__) #for logger


#*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*#
#                   Exam Calendar api start                       #
#*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*#




#=================================================================#
#                   Exam calendar Create api start                #
# ================================================================#
class ExamCal(ListAPIView):
    
    def get(self,request):
        try:
            user = request.user
            
            program_typ = ProgrammeTypeMaster.objects.all()
            prg_typ_serializer = ProgrammeTypeMasterSerializers(program_typ,many=True)
      
            program_grp = ProgrammeGroupMaster.objects.all()
            prg_grp_serializer = ProgrammeGroupMasterSerializers(program_grp,many=True)
            

            program_cls = ProgrammeClassMaster.objects.all()
            prg_cls_serializer = ProgrammeClassMasterSerializers(program_cls,many=True)

            admission_year = AdmissionYearMaster.objects.all()
            year_serializer = CalendarAdmissionYearSerializer(admission_year,many=True)
          
            calendar_activity = ExaminationCalendarActivityMaster.objects.all()
            calendar_activity_serializer = ExaminationCalendarActivityMasterSerializer(calendar_activity,many=True)
            
            Calendar = ExaminationCalendar.objects.filter(status_id__in=[1,2]).order_by('-id')[:20]
            calendar_serializer = ExamCalendarSerializer(Calendar,many=True)
           
            
            return format_response(True,{},data={"prg_typ":prg_typ_serializer.data,"prg_cls":prg_cls_serializer.data,"acad_yr":year_serializer.data,"cal_act":calendar_activity_serializer.data,"prg_grp":prg_grp_serializer.data,"user":user,"calendar":calendar_serializer.data},status_code=status.HTTP_200_OK,template_name='calendarcreation.html')
   
        except ValidationError as err:
                logger.error(err,exc_info=True)
                log_error = err.__dict__
                first_log_error = log_error.get("detail")
               
                
                return format_response(False,first_log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendarcreation.html')
            
        except Exception as e:
                
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendarcreation.html')


    def post(self,request):
          
        try:
            user = request.user
            created_by = user
            jsondata = request.data #requesting json body
            calendar_name = jsondata["calendar_name"]
            calendar_code = jsondata["calendar_code"]
            academic_year = jsondata["academic_year"]
            programme = jsondata["prgmlist"]
            semester = jsondata["semlist"]
            # calendar_description = jsondata["calendar_description"]
            academic_id = AdmissionYearMaster.objects.get(id=academic_year)#getting academic_id
            exam_calendar = ExaminationCalendar(created_by=created_by,name=calendar_name,code=calendar_code,academic_year=academic_id,description="NA")
            exam_calendar.save()#saving exam_calendar         
        #==============loop starts ===================
            for i in programme:
                for j in semester:               
                    prgm_dict = i.get('id')#getting the value from list of dict
                    sem_dict = j.get('id')            
                    prgm = Programme.objects.get(id=prgm_dict)#getting programme_id
                    sem = SemesterMaster.objects.get(id=sem_dict) #getting semester_id
                    exam_calendar_program = ExaminationCalendarProgramme(created_by=created_by,exam_calendar=exam_calendar,programme=prgm,semester=sem)
                    exam_calendar_program.save()#saving exam_calendar_programme
                    activity = j.get('activitylist')      
                    for k in activity:          
                        activity_cal = k.get('id')
                        date = k.get('date')
                        act = ExaminationCalendarActivityMaster.objects.get(id=activity_cal)
                       
                        calendar_program_activity = ExaminationCalendarProgrammeActivity(created_by=created_by,calendar_programme=exam_calendar_program,calendar_activity=act,date=date)
                        calendar_program_activity.save()#saving calendar activity programme

            
          
            return format_response(True,EXAM_CAL_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED,template_name='calendarcreation.html')           
                
        except ValidationError as err:
            logger.error(err,exc_info=True)
            log_error = err.__dict__
            first_log_error = log_error.get("detail")
                  
            return format_response(False,first_log_error,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendarcreation.html')
        
        except Exception as e:
        
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendarcreation.html')


#=================================================================#
#                   Exam Calendar Create api end                  #
# ================================================================#





#=================================================================#
#                   Exam calendar View api start                  #
# ================================================================#

class CalendarViewApi(ListAPIView):
    queryset = ExaminationCalendar.objects.all()
    serializer_class = ExamCalendarSerializer
    pagination_class = LimitPagination

    def get(self,request,format=None, *args, **kwargs):
        
        data=self.paginate_queryset(self.queryset)
        serializer=self.serializer_class(data,many=True)
        data=self.get_paginated_response(serializer.data)
        
        return pagination_response(True,EXAM_FETCH_SUCCESS_MSG,{"next":data.get("next",None),"previous":data.get("previous",None)},data={"exam_calendar_list":data.get("data",{})},template_name=None)
    


#=================================================================#
#                   Exam calendar View api  end                   #
# ================================================================#




#=================================================================#
#                   Exam calendar View List api start             #
# ================================================================#


class CalendarList(ListAPIView):
   

    filter_backends= [DjangoFilterBackend,OrderingFilter]
    filterset_fields = ['name','code']
    def post(self,request):
        try:
          
            jsondata =request.data
            srch=jsondata.getlist('search')
            date_sr = jsondata.getlist('date_search')
            start_data,end_date = date_sr
             
            queryset = ExaminationCalendar.objects.all()
           
            for n in srch:
                
                query=n
                if query!=None:
                        queryset=queryset.filter(
                            Q(academic_year__academic_year__icontains=query)|
                            Q(calendar_programme__programme__programme_group__code__icontains=query)|
                            Q(calendar_programme__programme__programme_type__title__icontains=query)|
                            Q(calendar_programme__programme__programme_class__title__icontains=query)|
                            Q(calendar_programme__status__label__icontains=query)  
                           
                        
                                
                        ).distinct()

            if start_data and end_date :
               
                queryset=queryset.filter(
                         Q(created_on__date__range=(start_data,end_date))
                    ).distinct()

            queryset=self.filter_queryset(queryset) 
            filter_data =ExamCalendarSerializer(queryset,many=True)

            #====================Search Again=========================================#
            #                                                                         #
            calendar = ExaminationCalendar.objects.all()
            serializer_class = CalendarListSerializer(calendar,many=True)
            
            cal = serializer_class.data
           
            dup_typ = []
            dup_grp = []
            dup_cls = []
            dup_year = []
            dup_status = []
            for i in cal:
                
                dup_year.append({"acd_year":i["academic_year"]})
                dup_status.append({"cal_status":i["status"]})
                for j in i["calendar_programme"]:
                    prg_typ = j["program_type"]
                    prg_grp = j["program_grp"]
                    prg_cls = j["program_cls"]

                    dup_typ.append({"prgtyp":prg_typ})
                    dup_grp.append({"prggrp":prg_grp})
                    dup_cls.append({"prgcls":prg_cls})
            
            programme_type = list(unique_everseen(dup_typ))
            programme_group = list(unique_everseen(dup_grp))
            programme_class = list(unique_everseen(dup_cls))
            academic_year = list(unique_everseen(dup_year))
            calendar_status = list(unique_everseen(dup_status))

            #=========================Search Agin End================================================#
            
          
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"prgm_typ":programme_type,"prgm_grp":programme_group,"prgm_cls":programme_class,"year":academic_year,"status":calendar_status,"cal":filter_data.data},status_code=status.HTTP_200_OK,template_name="calendar_list.html")
           
          
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="calendar_list.html")



    def get(self,request):
        try:
            user=request.user

            calendar = ExaminationCalendar.objects.all()
            serializer_class = CalendarListSerializer(calendar,many=True)
            
            cal = serializer_class.data
           
            dup_typ = []
            dup_grp = []
            dup_cls = []
            dup_year = []
            dup_status = []
            for cal_data in cal:
                
                dup_year.append({"acd_year":cal_data["academic_year"]})
                dup_status.append({"cal_status":cal_data["status"]})
                for cal_prgm in cal_data["calendar_programme"]:
                    prg_typ = cal_prgm["program_type"]
                    prg_grp = cal_prgm["program_grp"]
                    prg_cls = cal_prgm["program_cls"]

                    dup_typ.append({"prgtyp":prg_typ})
                    dup_grp.append({"prggrp":prg_grp})
                    dup_cls.append({"prgcls":prg_cls})
          
            
            programme_type = list(unique_everseen(dup_typ))
            programme_group = list(unique_everseen(dup_grp))
            programme_class = list(unique_everseen(dup_cls))
            academic_year = list(unique_everseen(dup_year))
            calendar_status = list(unique_everseen(dup_status))
           
            Calendar_list = ExaminationCalendar.objects.filter(status_id__in=[1,2]).order_by('-id')[:10]
            calendar_serializer = CalendarListSerializer(Calendar_list,many=True)
            
            
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"prgm_typ":programme_type,"prgm_grp":programme_group,"prgm_cls":programme_class,"year":academic_year,"status":calendar_status,"cal":calendar_serializer.data},status_code=status.HTTP_200_OK,template_name="calendar_list.html")
           
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="calendar_list.html")


#=================================================================#
#                   Exam calendar View api list  end              #
# ================================================================#




#=================================================================#
#                   Exam Calendar Approval api starts             #
# ================================================================#

class CalendarApprovalApi(ListAPIView):
        # def get(self,request):
        #     user=request.user
            
        #     calendar = ExaminationCalendar.objects.filter(Q(status=1) | Q(status=2))
        #     calendar_serializer = ExamCalendarSerializer(calendar,many=True)
        #     return format_response(True,{},data={"cal":calendar_serializer.data,"user":user},status_code=status.HTTP_200_OK,template_name='calendarapproval.html')


        def get_object(self,pk):
            calendar = ExaminationCalendar.objects.get(pk=pk)      
            return calendar

        def post(self,request):
           
            my_model_objects = ExaminationCalendar.river.status.get_available_approvals(as_user=request.user)
            updated_by = request.user
            updated_on = timezone.now()
            try:
                jsondata = request.data #requesting json body
                calendar_id = jsondata["calendar_id"]
                comment = jsondata["comment"]
                satus = jsondata["sate"]
                
                cal = self.get_object(calendar_id)
                cal.river.status.approve(as_user=request.user,next_state=State.objects.get(label=satus))
                serializer_one = CalendarDeleteSerializers(cal,data=request.data)
                if serializer_one.is_valid(raise_exception=True):
                    serializer_one.save(comments=comment,updated_by=updated_by,updated_on=updated_on)


                cal_prgm = ExaminationCalendarProgramme.objects.filter(exam_calendar=cal)
               
                
                for i in cal_prgm:
                    serializer_two = CalendarProgramDeleteSerializers(i,data=request.data)
                    if serializer_two.is_valid(raise_exception=True):
                        serializer_two.save(comments=comment,updated_by=updated_by,updated_on=updated_on)

                    cal_prgm_activity = ExaminationCalendarProgrammeActivity.objects.filter(calendar_programme=i)
                   
                    i.river.status.approve(as_user=request.user,next_state=State.objects.get(label=satus))
                    for j in cal_prgm_activity:
                        serializer_final = CalendarProgramActivityDeleteSerializers(j,data=request.data)
                        if serializer_final.is_valid(raise_exception=True):
                            serializer_final.save(comments=comment,updated_by=updated_by,updated_on=updated_on)
                        j.river.status.approve(as_user=request.user,next_state=State.objects.get(label=satus))

                return format_response(True,EXAM_CAL_APPD_MSG,{},status_code=status.HTTP_200_OK)
       

            except RiverException as e:
               
                logger.error(e,exc_info=True)
                error_msg = e.args[0]
                return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendar_list.html')
            except Exception as e:
               
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendar_list.html')


#=================================================================#
#                   Exam Calendar Approval Api end                #
# ================================================================#


#=================================================================#
#                   Exam Calendar Delete api starts               #
#=================================================================#

class CalendarDeletionApi(ListAPIView):
        

        def get_object(self,pk):
            calendar = ExaminationCalendar.objects.get(pk=pk)      
            return calendar

        def post(self,request):
           
            my_model_objects = ExaminationCalendar.river.status.get_available_approvals(as_user=request.user)
            updated_by = request.user
            updated_on = timezone.now()
            try:
                jsondata = request.data #requesting json body
                calendar_id = jsondata["calendar_id"]
                comment = jsondata["comment"]
                stat = jsondata["sate"]
                
                cal = self.get_object(calendar_id)
                serializer_one = CalendarDeleteSerializers(cal,data=request.data)
                if serializer_one.is_valid(raise_exception=True):
                    serializer_one.save(comments=comment,updated_by=updated_by,updated_on=updated_on)
                
                
                cal_prgm = ExaminationCalendarProgramme.objects.filter(exam_calendar=cal)
               
                cal.river.status.approve(as_user=request.user,next_state=State.objects.get(label=stat))
                
                for i in cal_prgm:
                   
                   serializer_two = CalendarProgramDeleteSerializers(i,data=request.data)
                   if serializer_two.is_valid(raise_exception=True):
                        serializer_two.save(comments=comment,updated_by=updated_by,updated_on=updated_on)

                   cal_prgm_activity = ExaminationCalendarProgrammeActivity.objects.filter(calendar_programme=i)
                   
                   i.river.status.approve(as_user=request.user,next_state=State.objects.get(label=stat))
                   for j in cal_prgm_activity:
                       serializer_final = CalendarProgramActivityDeleteSerializers(j,data=request.data)
                       if serializer_final.is_valid(raise_exception=True):
                            serializer_final.save(comments=comment,updated_by=updated_by,updated_on=updated_on)
                       j.river.status.approve(as_user=request.user,next_state=State.objects.get(label=stat))
                if stat == "DELETE":
                    return format_response(True,EXAM_CAL_DELETE_MSG,{},status_code=status.HTTP_200_OK)
                elif stat == "REVERT":
                    return format_response(True,EXAM_CAL_REVERT_MSG,{},status_code=status.HTTP_200_OK)
            except RiverException as e:
               
                logger.error(e,exc_info=True)
                error_msg = e.args[0]
                return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendar_list.html')
            except Exception as e:
               
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='calendar_list.html')



#=================================================================#
#                   Exam Calendar Delete api end                  #
#=================================================================#






#=================================================================#
#      Exam Calendar Single Get,Update and Delete api start       #
# ================================================================#


class ExamCalendarUpdate(ListAPIView):

    serializer_class = ExamCalendarSerializer
    def get_object(self,pk):
        exam = ExaminationCalendar.objects.get(pk=pk)
             
        return exam

    def get(self,request,pk): #getting the data from the table
        try:
            exam_obj = self.get_object(pk)
            serialize_data=ExamCalendarSerializer(exam_obj)

            exam = serialize_data.data
           
            exam_calendar_list=[]
            
            calendar_program = exam.get('calendar_programme')
    
            for index,prgm in enumerate(calendar_program):
                
                prgm_list = list(filter(lambda x:x.get("programme")==prgm.get("programme"),calendar_program))
               
                prgms_dict = {"sem_list":prgm_list,"programme":prgm.get("programme")}
                if prgms_dict not in exam_calendar_list:
                    exam_calendar_list.append(prgms_dict)
                
            calendar_id = exam.get('id')
            calendar_name = exam.get('name')
            calendar_code = exam.get('code')
            academic_year = exam.get('academic_year')
            calendar_status = exam.get('status')
            
           
            
            #-----------------------#
            #   for History  start  #
            #-----------------------#

            hist = ExaminationCalendar.history.filter(id=pk).all()
            hist_serializer= CalendarHistorySerializer(hist,many=True)
                
            
            #-----------------------#
            #   for History end     #
            #-----------------------#


            calendar_dict = {
                "calendar_id":calendar_id,
                "calendar_name":calendar_name,
                "calendar_code":calendar_code,
                "academic_year":academic_year,
                "calendar_programme":exam_calendar_list,
                "calendar_status":calendar_status,
                "calendar_history" : hist_serializer.data,
                

            }
            return format_response(True,EXAM_CAL_FETCH_SUCCESS_SUCCESS_MSG,data=calendar_dict,status_code=status.HTTP_200_OK,template_name='calendar_list.html')

        except ExaminationCalendar.DoesNotExist:
            return format_response(False,EXAM_CAL_NOT_FOUND,{},EXAM_CAL_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def put(self,request,pk):
        try:
            user =request.user
            updated_by = user
            updated_on = timezone.now()
            exam = self.get_object(pk)
            serializer = ExamCalendarSerializer(exam,data=request.data)
            if serializer.is_valid():
                serializer.save(updated_on=updated_on,updated_by=updated_by)
                return format_response(True,EXAM_CAL_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
           
        except ExaminationCalendar.DoesNotExist:
            return format_response(False,EXAM_CAL_NOT_FOUND,{},EXAM_CAL_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except ValidationError as err:
            logger.error(err,exc_info=True)
          
            return format_response(False,DEPT_EXIT_MSG,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
           
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


    def delete(self,request,pk):
        try:
            exam = self.get_object(pk)
            exam.delete()
            return format_response(True,EXAM_CAL_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
            
        except ExaminationCalendar.DoesNotExist:
            return format_response(False,EXAM_CAL_NOT_FOUND,{},EXAM_CAL_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#=================================================================#
#    Exam Calendar Single Get,Update and Delete api end           #
# ================================================================#


#=================================================================#
#    programme type and programme group Id get api start          #
# ================================================================#
#For Year
class PrgTypGrp(ListAPIView):
    def get(self,request):
        jsondata = request.GET.get
        prgm_type = jsondata('prg_typ_id')
        prgm_group = jsondata("prg_grp_id")
        prgm_class = jsondata("prg_cls_id")
        
        prgm = Programme.objects.filter(programme_type=prgm_type,programme_group=prgm_group,programme_class=prgm_class).order_by('title')
        return format_response(True,{},data={"prg":prgm},status_code=status.HTTP_202_ACCEPTED,template_name='calendar_creation_ajax.html')
    
        # return format_response(True,{},data={},status_code=status.HTTP_202_ACCEPTED,template_name='calendar_creation_ajax.html')
#For Batch
class PrgTypGrp2(ListAPIView):
    def get(self,request):
        jsondata = request.GET.get
        prgm_type = jsondata("prg_typ_id")
        prgm_group = jsondata("prg_grp_id")
        prgm_class = jsondata("prg_cls_id")
        prgm = Programme.objects.filter(programme_type=prgm_type,programme_group=prgm_group,programme_class=prgm_class).order_by('title')
        
        
        return format_response(True,{},data={"prg2":prgm},status_code=status.HTTP_202_ACCEPTED,template_name='calendar_creation_ajax2.html')

#=================================================================#
#    programme type and programme group Id get api end            #
# ================================================================#

#=================================================================#
#    programme  Id get for semester api start                     #
# ================================================================#
class PrgSem(ListAPIView):
    def post(self,request):
        prgm_one = request.data["prg_id"]
       
        sem = ProgrammeSemester.objects.filter(programme=prgm_one).order_by('semester')
    
        return format_response(True,{},data={"sem":sem.count()},status_code=status.HTTP_202_ACCEPTED,template_name=None)

class PrgSem2(ListAPIView):
    def post(self,request):
        prgm_two = request.data["prg_id"]
      
        sem_two = ProgrammeSemester.objects.filter(programme=prgm_two).order_by('semester')
    
        return format_response(True,{},data={"sem2":sem_two.count()},status_code=status.HTTP_202_ACCEPTED,template_name=None)






#=================================================================#
#    programme  Id get for semester api end                       #
# ================================================================#


#*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*#
#                   Exam calendar api ends                        #
#*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*=*#



