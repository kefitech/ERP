from django.shortcuts import render,redirect
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth       
from django.shortcuts import render,redirect
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth
from datetime import datetime
from .import attendance
from rest_framework.permissions import AllowAny
from rest_framework.generics import ListAPIView
from .serializers import AttProgrammeTypeProgrammeSerializers

logger=logging.getLogger(__name__)



#================================================================================#
#               ATTENDENCE PROGRAMME LIST  API                    #
#================================================================================# 




class ProgramwiseView(APIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()       
            staffsection=StaffSection.objects.filter(staff=staffbase)        
            subsection=[]
            for subsect in staffsection:
                subsection.append(subsect.sub_section)            
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__id')
        
            examNotificationObj=ExaminationNotification.objects.filter(exam_prgm_sem__programme_semester__programme__id__in=subsectionprg,status__pk__in=[ACTIVE_STATE]).all()
            
            prg_list = ProgrammeListSerializer(examNotificationObj,many=True)
            prg_list_2 = AttendanceUploadProgrammeSerializer(examNotificationObj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={'programmel_list':prg_list.data,'prgm_list':prg_list_2.data},status_code=status.HTTP_201_CREATED,template_name='attendance_list_new.html')
            
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='attendance_list_new.html')





class AttendanceAllProgrammeViews(APIView): #attendance list api
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first() 
            staffsection=StaffSection.objects.filter(staff=staffbase) 
            subsection=[]
            for subsect in staffsection:
                subsection.append(subsect.sub_section) 
                subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__id')
 
            examNotificationObj=ExaminationNotification.objects.filter(exam_prgm_sem__programme_semester__programme__id__in=subsectionprg,status__pk__in=[ACTIVE_STATE]).all()

            prg_list = AttendanceUploadProgrammeSerializer(examNotificationObj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={'prgm_list':prg_list.data},status_code=status.HTTP_201_CREATED,template_name='attendance_list_new.html')
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='attendance_list_new.html')

class AttendanceProgramwiseView(APIView):   
    def post(self,request):
        try:
            progm_id = request.data["program_id"]
            examNotificationObj=ExaminationNotification.objects.filter(exam_prgm_sem__programme_semester__programme__id=int(progm_id),status__pk__in=[ACTIVE_STATE])
            
            prg_list = AttendanceUploadProgrammeSerializer(examNotificationObj,many=True)
            
            
            return format_response(True,FETCH_SUCCESS_MSG,data={'p_list':prg_list.data},status_code=status.HTTP_201_CREATED,template_name='attendance_list_new.html')
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='attendance_list_new.html')


class AttendanceEntryDateextension(ListAPIView):

    def post(self,request):
        try:
            
            examnotification_id=request.data.get('exam_noti_id')  # Headers
            exam_new_date=request.data.get('newdate')
            check_status = AttendanceUpload.objects.filter(notification_id=examnotification_id,status__label="ACTIVE").first()
            # sta=check_status.status.label
            if check_status!=None:
                # ex_date=AttendanceUpload.objects.filter(notification_id=examnotification_id).first()
                check_status.end_date=exam_new_date
                check_status.save()
                noti_date=ExaminationNotification.objects.filter(id=examnotification_id).first()
                noti_date.attendance_upload_end_date=exam_new_date
                noti_date.save()          
            else:
                noti_date=ExaminationNotification.objects.filter(id=examnotification_id).first()
                noti_date.attendance_upload_end_date=exam_new_date
                noti_date.save()
            return format_response(True,ENDDATE_SUCCESS_EXTENDED,data={},status_code=status.HTTP_200_OK, template_name='attendance_list_new.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




#================================================================================#
#               ATTENDENCE REPORT  API                                           #
#================================================================================# 
class AttendanceCollegewiseView(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()  
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)    
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')   
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)            
            program_typ = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            return format_response(True,'',data={'program_typ':program_typ.data},status_code=status.HTTP_200_OK, template_name='college_wise_attendance_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AttProgrammeTypeGroup(ListAPIView):
    def post(self,request):
        try:
            jsondata = request.data
            prgm_type = jsondata['prg_typ_id']
            prgm_grp = jsondata['prg_grp_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)    
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)  
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type=prgm_type,programme__programme_group=prgm_grp).order_by('programme__code') 
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            prgser=AttProgrammeTypeProgrammeSerializers(prgm,many=True)
            return format_response(True,{},data={"prg":prgser.data},status_code=status.HTTP_202_ACCEPTED,template_name='college_wise_attendance_view.html')
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AttProgrammeGroupList(ListAPIView):  
    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="college_wise_attendance_view.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class AttPrgmwiseSchemeSyllabusList(ListAPIView):
    def post(self,request):
      try:
        prgm_id= request.data['programme_id']
        obj_data = UniversityRegulationSchemeProgramme.objects.filter(programme = prgm_id).all()  
        scheme_list=[]  
        for i in obj_data:
            if i.scheme_id not in scheme_list:
    
                scheme_list.append(i.scheme_id)
        schemesyallabus=SchemeSyllabusYear.objects.filter(scheme_id__in=scheme_list).distinct('admission_year')
        admissionyearlist=[]
        for adm in schemesyallabus:
            admser=AdmissionYearSerializer(adm.admission_year)
            admissionyearlist.append(admser.data)

                
        return format_response(True,"success",data={"adm_list":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='college_wise_attendance_view.html')
        
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class AttPrgmSchemeWiseSemesterList(ListAPIView):
    def post(self,request):
        try:

            prgm_id= request.data['programme_id']
            prgm_sem = ProgrammeSemester.objects.filter(programme=prgm_id).all().order_by('semester')
            serialized_data = ProgrammeSemesterExamAddSerializer(prgm_sem,many=True)
            return format_response(True,"success",data={"sem_list":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='college_wise_attendance_view.html')
        
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class AttCollegeList(ListAPIView):
    
    def post(self,request):
        try:
            jsondata = request.POST.get
            sem_id=jsondata('sem_id')
            prg_id=jsondata('prg_id')
            adm_id=jsondata('adm_id')
            clg_wkng_dys=AttendanceCollegeWorkingDays.objects.prefetch_related('attendance').filter(attendance__colg_batch_prgm__batch__academic_year_id=adm_id,attendance__colg_batch_prgm__college_programm__programme__id=prg_id,attendance__prgm_semester__programme_id=prg_id,attendance__prgm_semester__semester_id=sem_id).order_by('attendance__colg_batch_prgm__college_programm__college_department__college__code')
            
            clg_lst=[]
            for clg in clg_wkng_dys:
                college=clg.attendance.colg_batch_prgm.college_programm.college_department.college
                college_name=college.name
                college_code=college.code
                up_date=clg.created_on.strftime("%d-%m-%Y")
                cwd_id=clg.id

                clg_lst.append({'clgname':college_name,'clgcode':college_code,'updte':up_date,'clgwd':cwd_id})

            return format_response(True,'',data={'colleges': clg_lst},status_code=status.HTTP_200_OK, template_name='college_wise_attendance_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class AttStudentList(ListAPIView):
    
    def post(self,request):
        try:
            jsondata = request.POST.get
            attclgwdid=jsondata('clgwd')
            print(attclgwdid)
            attlst=AttendanceCollegeWorkingDays.objects.prefetch_related('attendance').filter(id=attclgwdid).first()
            yrofadm=attlst.attendance.colg_batch_prgm.batch.academic_year.admission_year
            prgm=attlst.attendance.colg_batch_prgm.college_programm.programme
            prgmname=prgm.name
            prgmcode=prgm.code
            prgmcls=prgm.programme_class.title
            clg=attlst.attendance.colg_batch_prgm.college_programm.college_department.college
            clgname=clg.name
            clgcode=clg.code
            sem=attlst.attendance.prgm_semester.semester.title
            ttldys=attlst.total_no_of_working_days
            stud=AttendanceStudents.objects.prefetch_related('student').filter(attendance_colg_working_day=attclgwdid).order_by('student__user__username')
            studlist=[]
            for student in stud:
                cand=student.student.user
                candcode=cand.username
                candfname=cand.first_name
                candlname=cand.last_name
                attend=student.no_of_days_present
                statuss=student.status.label
                attpercent=round((attend*100/ttldys),2)
                studlist.append({'ccode':candcode,'cfname':candfname,'clname':candlname,'noofdays':attend,'percent':attpercent,'statuss':statuss})

            return format_response(True,'',data={'clgcode':clgcode,'clgname':clgname,'year':yrofadm,'sem':sem,'pgmname':prgmname,'pgmcode':prgmcode,'pgmcls':prgmcls,'days':ttldys,'stud':studlist},status_code=status.HTTP_200_OK, template_name='college_wise_attendance_view.html')


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
