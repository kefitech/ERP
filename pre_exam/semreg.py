from django.shortcuts import redirect, render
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
from river.utils.exceptions import RiverException  
from rest_framework import permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)


# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from .serializers import *
logger=logging.getLogger(__name__)
import pytz

class ProgrammeGroupList(ListAPIView):  
    def post(self, request):
        try:
            jsondata=request.data
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="programme_management.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class ProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp).order_by('-programme__title')  
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    




class SemesterrRegistration(ListAPIView):
    def get(self,request):
        admisiionyear=AdmissionYearMaster.objects.all()
        admser=AdmissionYearSerializer(admisiionyear,many=True)
        prgclass=ProgrammeClassMaster.objects.all()
        prgclasser=ProgrammeClassMasterSerializers(prgclass,many=True)
        prggrp=ProgrammeGroupMaster.objects.all()
        prgrpser=ProgrammeGroupMasterSerializers(prggrp,many=True)
        scheme=SchemeMaster.objects.all()
        schemeser=SchemeMasterSerializer(scheme,many=True)
        semreg=SemesterRegistration.objects.all()
        semregser=SemesterRegistrationSerializer(semreg,many=True)
        return format_response(True,NOT_APP_SUCCESS_MSG,data={'admission_year':admser.data,'prgclass':prgclasser.data,'prggrp':prgrpser.data,'semreg':semregser.data,'scheme':schemeser.data},status_code=status.HTTP_200_OK, template_name='semregistration.html')

    def post(self,request):
        try:
            jsondata=request.data
            scheme=SchemeMaster.objects.all()
            schemeser=SchemeMasterSerializer(scheme,many=True)

            scheme_id=request.POST.get('scheme_id')
            prgclass_id=request.POST.get('prgclass_id')
            prggrp_id=request.POST.get('prggrp_id')

            staffbase=StaffBase.objects.filter(user=request.user).first()          
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section__in=subsection,programme__programme_class_id=prgclass_id,programme__programme_group_id=prggrp_id).order_by('-programme__title')    
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            universityregulation=UniversityRegulationSchemeProgramme.objects.filter(scheme=scheme_id,programme__in=prgm).order_by('programme__code')
            programmelist=[]
            for prg in universityregulation:
                prgser=SemAddProgrammeSerializers(prg.programme)
                programmelist.append(prgser.data)
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"programmelist":programmelist,'scheme':schemeser.data},status_code=status.HTTP_200_OK,template_name="semregistration.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="semregistration.html")

class SemesterrRegistrationAdd(ListAPIView):
    def get(self,request):
        admisiionyear=AdmissionYearMaster.objects.all()
        admser=AdmissionYearSerializer(admisiionyear,many=True)
        prgclass=ProgrammeClassMaster.objects.all()
        prgclasser=ProgrammeClassMasterSerializers(prgclass,many=True)
        prggrp=ProgrammeGroupMaster.objects.all()
        prgrpser=ProgrammeGroupMasterSerializers(prggrp,many=True)
        scheme=SchemeMaster.objects.all()
        schemeser=SchemeMasterSerializer(scheme,many=True)
        semreg=SemesterRegistration.objects.all()
        semregser=SemesterRegistrationSerializer(semreg,many=True)
        return format_response(True,NOT_APP_SUCCESS_MSG,data={'admission_year':admser.data,'prgclass':prgclasser.data,'prggrp':prgrpser.data,'semreg':semregser.data,'scheme':schemeser.data},status_code=status.HTTP_200_OK, template_name='semregistration.html')

    def post(self,request):
        try:
            semesterreg=request.data.get('semesterreg')
            created_by=request.user
            next_status=State.objects.filter(label="PENDING").first()
            for reg in semesterreg:
                start=reg['start_date']
                end_date=reg['end_date']
                start=reg['start_date']+' '+'00:00:00'
                end_date=reg['end_date']+' '+'23:59:59'
                programme_semester_id=ProgrammeSemester.objects.filter(programme=reg['programme'],semester=reg['semester']).first()
                semreg=SemesterRegistration(admission_year_id=reg['admission_year'],programme_semester_id=programme_semester_id.id,start_date=start,end_date=end_date,created_by=created_by,status=next_status)
                semreg.comments="Semester Registration Added"
                semreg.save()
            return format_response(True,SEMREG_ADD_SUCCESS_MSG,status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SemesterrRegistrationApproval(ListAPIView):
    def get(self,request):
        semreg=SemesterRegistration.objects.all()
        semregser=SemesterRegistrationSerializer(semreg,many=True)
        return format_response(True,NOT_APP_SUCCESS_MSG,data={'semreg':semregser.data},status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')

    def post(self,request):
        try:        
            checked_data=request.POST.get('prgid_list')
            list_prg=json.loads(checked_data)
            prgs=list_prg.get('id')
            comment=request.data.get('comment')
            approved_by=request.user
            updated_on=timezone.now()
            next_status=State.objects.filter(label="ACTIVE").first()
            for id in prgs:
                semreg=SemesterRegistration.objects.filter(id=id).first()
                semreg.river.status.approve(as_user=approved_by,next_state=next_status)
                semreg.updated_on=updated_on
                semreg.comments=comment
                semreg.save()
            return format_response(True,SEMREG_APPROVE_SUCCESS_MSG,status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class SemesterrRegistrationRevert(ListAPIView):
    def get(self,request):
        semreg=SemesterRegistration.objects.all()
        semregser=SemesterRegistrationSerializer(semreg,many=True)
        return format_response(True,NOT_APP_SUCCESS_MSG,data={'semreg':semregser.data},status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')

    def post(self,request):
        try:        
            checked_data=request.POST.get('prgid_list')
            list_prg=json.loads(checked_data)
            prgs=list_prg.get('id')
            comment=request.data.get('comment')
            approved_by=request.user
            updated_on=timezone.now()
            next_status=State.objects.filter(label="REVERT").first()
            for id in prgs:
                semreg=SemesterRegistration.objects.filter(id=id).first()
                semreg.river.status.approve(as_user=approved_by,next_state=next_status)
                semreg.comments=comment
                semreg.updated_on=updated_on
                semreg.save()
            return format_response(True,SEMREG_REVERT_SUCCESS_MSG,status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




class SemesterrRegistrationDelete(ListAPIView):
    def post(self,request):
        try:
            id=request.POST.get('id')
            comment=request.POST.get('text')
            approved_by=request.user
            updated_on=timezone.now()
            next_status=State.objects.filter(label="DELETE").first()
            semreg=SemesterRegistration.objects.filter(id=id).first()
            semreg.river.status.approve(as_user=approved_by,next_state=next_status)
            semreg.comments=comment
            updated_on=timezone.now()
            semreg.save()
            return format_response(True,SEMREG_DELETE_SUCCESS_MSG,status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SemesterrRegistrationEdit(ListAPIView):
    def get(self,request):
        id=request.GET.get('semregid')
        semreg=SemesterRegistration.objects.filter(id=id).first()
        semregser=SemesterRegistrationSerializer(semreg)
        return format_response(True,NOT_APP_SUCCESS_MSG,data={'semreg':semregser.data},status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')

    def post(self,request):
        try:
            start=request.data.get('start')
            end=request.data.get('end')
            id=request.data.get('id')
            created_by=request.user
            semreg=SemesterRegistration.objects.filter(id=id).first()
            if(start):
                start_date=start+' '+'00:00:00'
            else:
                start_date=semreg.start_date
            if(end):    
                end_date=end+' '+'23:59:59'
            else:
                end_date=semreg.end_date
            semreg.start_date=start_date
            semreg.end_date=end_date
            semreg.updated_by=request.user
            semreg.updated_on=timezone.now()
            semreg.comments="Semester Registration Edited"
            semreg.save()
            return format_response(True,SEMREG_EDIT_SUCCESS_MSG,status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SemesterrRegistrationExtend(ListAPIView):
    def post(self,request):
        try:
            end=request.data.get('end')
            id=request.data.get('id')
            created_by=request.user
            for reg in id:
                semreg=SemesterRegistration.objects.filter(id=reg).first()
                end_date=end+' '+'23:59:59'
                semreg.end_date=end_date
                semreg.updated_by=request.user
                semreg.updated_on=timezone.now()
                semreg.comments="Semester Registration Extended"
                semreg.save()
            return format_response(True,SEMREG_EDIT_SUCCESS_MSG,status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class SemesterrRegistrationList(ListAPIView):
    def get(self,request):
        try:
            states=[ACTIVE_STATE,PENDING_STATE]
            sem_adm = []
            sem_grp = []
            sem_cls = []
            sem_sem=[]
            sem_status = []
            sem_sch=[]
            sem_typ=[]

            staffbase=StaffBase.objects.filter(user=request.user).first()          
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section__in=subsection).order_by('-programme__code')    
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)

            semreg_obj=SemesterRegistration.objects.filter(status_id__in=states,programme_semester__programme__in=prgm).all().order_by('-created_on','programme_semester__programme__code')
            semregser=SemesterRegistrationListSerializer(semreg_obj,many=True)            


            for sem in semreg_obj:
                if sem.status not in sem_status:
                    sem_status.append(sem.status)
                if sem.admission_year not in sem_adm:
                    sem_adm.append(sem.admission_year)
                if sem.programme_semester.programme.programme_group not in sem_grp:
                    sem_grp.append(sem.programme_semester.programme.programme_group)
                if sem.programme_semester.programme.programme_class not in sem_cls:
                    sem_cls.append(sem.programme_semester.programme.programme_class)   
                if sem.programme_semester.programme.programme_type not in sem_typ:
                    sem_typ.append(sem.programme_semester.programme.programme_type)   

                if sem.programme_semester.semester.title not in sem_sem:
                    sem_sem.append(sem.programme_semester.semester.title)   
                schemesyllabus=SchemeSyllabusYear.objects.filter(admission_year__in=sem_adm)
                for sch in schemesyllabus:
                    if sch.scheme.title not in sem_sch:
                        sem_sch.append(sch.scheme.title)

            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"semreg_list":semregser.data,"prg_cls":sem_cls,"prg_grp":sem_grp,'prg_typ':sem_typ,'admission_year':sem_adm,'status':sem_status,'semester':sem_sem,'scheme':sem_sch},status_code=status.HTTP_200_OK,template_name="semregistrationlist.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self,request):
        try:
            states=[ACTIVE_STATE,PENDING_STATE]
            sem_adm = []
            sem_grp = []
            sem_cls = []
            sem_sem=[]
            sem_status = []
            sem_sch=[]
            semester = request.data.get('semester')
            scheme = request.data.get('scheme')

            queryset=SemesterRegistration.objects.filter(status_id__in=states).all()     
            semreg_obj=SemesterRegistration.objects.filter(status_id__in=states).all()
            srch=request.data.get('search')
            start_date = request.data.get('startdate_search')
            end_date= request.data.get('enddate_search')
            if scheme:            
                schsyll=SchemeSyllabusYear.objects.filter(scheme__title=scheme)
                admy=[]
                for sche in schsyll:
                    admy.append(sche.admission_year.admission_year)
                Q(admission_year__admission_year__in__icontains=admy)
            for n in srch:                
                query=n
                if query!=None:
                    queryset=queryset.filter(
                        Q(admission_year__admission_year__icontains=query)|
                        Q(programme_semester__programme__programme_type__title__icontains=query)|
                        Q(programme_semester__programme__programme_group__title__icontains=query)|
                        Q(programme_semester__programme__programme_class__title__icontains=query)|
                        Q(status__label__icontains=query)
                    ).distinct()
            if start_date:
                   
                queryset=queryset.filter(
                         Q(start_date__date=start_date                     )
                    ).distinct()
            if end_date:
                   
                queryset=queryset.filter(
                         Q(end_date__date=end_date                     )
                    ).distinct()

            if semester:            
                    queryset=queryset.filter(Q(programme_semester__semester__title__icontains=semester)).distinct()            
            queryset=self.filter_queryset(queryset)  
            serializer_class = SemesterRegistrationListSerializer(queryset,many=True)   
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"semreg_list":serializer_class.data},status_code=status.HTTP_200_OK,template_name="semregistrationlist.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class Schemewiseadmissionyear(ListAPIView):
    def get(self,request):
        scheme_id=request.GET.get('scheme_id')
        schemesyallabus=SchemeSyllabusYear.objects.filter(scheme=scheme_id).distinct('admission_year')
        admissionyearlist=[]
        staffbase=StaffBase.objects.filter(user=request.user).first()           
        staffsection=StaffSection.objects.filter(staff=staffbase)        
        subsection=[]
        for  subsect in staffsection:
            subsection.append(subsect.sub_section)            
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')        
        prgm_grp=[]
        prgm_class=[]
        for subsectprg in subsectionprg:
            if subsectprg.programme.programme_group not in prgm_grp:
                prgm_grp.append(subsectprg.programme.programme_group)
            if subsectprg.programme.programme_class not in prgm_class:
                prgm_class.append(subsectprg.programme.programme_class)

        prgrpser = ProgrammeGroupMasterSerializers(prgm_grp,many=True)
        prgclasser = ProgrammeClassMasterSerializers(prgm_class,many=True)

        for adm in schemesyallabus:
            admser=AdmissionYearSerializer(adm.admission_year)
            admissionyearlist.append(admser.data)
        return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"admissionyear_list":admissionyearlist,"prg_cls":prgclasser.data,"prg_grp":prgrpser.data},status_code=status.HTTP_200_OK,template_name="exam_list.html")

class Programmultipleview(ListAPIView):    
    def get(self,request):
        try:
            checked_data=request.GET.get('prgid_list')
            prggrp=request.GET.get('prggrp')
            prggrp=ProgrammeGroupMaster.objects.get(id=prggrp)
            list_prg=json.loads(checked_data)
            prgs=list_prg.get('id')
            if prggrp.title=="PG":
                sem=SemesterMaster.objects.order_by('id')[:10]
            else :
                sem=SemesterMaster.objects.order_by('id')[:8]
            semser=SemesterMasterSerializer(sem,many=True)
            programme=Programme.objects.filter(id__in=prgs)
            prgser=ProgrammeSerializers(programme,many=True)
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"programme_list":prgser.data,"semester":semser.data},status_code=status.HTTP_200_OK,template_name="exam_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class Semregsingleview(ListAPIView):
    def get(self, request):
        id=request.GET.get('semregid')
        semreg=SemesterRegistration.objects.filter(id=id).first()
        semregser=SemesterRegistrationListSerializer(semreg)
        return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"semreg_list":semregser.data,},status_code=status.HTTP_200_OK,template_name="exam_list.html")
 
class Semregmultipleview(ListAPIView):
    def get(self, request):
        checked_data=request.GET.get('prgid_list')
        list_prg=json.loads(checked_data)
        prgs=list_prg.get('id')
        semreg=SemesterRegistration.objects.filter(id__in=prgs)
        semregser=SemesterRegistrationListSerializer(semreg,many=True)
        hist=HistoricalSemesterRegistration.objects.filter(id__in=prgs)
        histser=SemregistrationHistorySerializer(hist,many=True)
        return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"semreg_list":semregser.data,'hist':histser.data},status_code=status.HTTP_200_OK,template_name="exam_list.html")
class SemregExistanceCheck(ListAPIView):
    def get(self,request):
        checked_data=request.GET.get('prgid_list')
        list_prg=json.loads(checked_data)
        prgs=list_prg.get('id')    
        semester_id=request.GET.get('semester_id')
        admission_id=request.GET.get('admission_id')
        states=[ACTIVE_STATE,PENDING_STATE]
        flag=False
        for i in prgs:
            programme_semester_id=ProgrammeSemester.objects.filter(programme=i,semester=semester_id).first()
            semreg=SemesterRegistration.objects.filter(programme_semester=programme_semester_id,admission_year__id=admission_id,status_id__in=states).first()
            if semreg != None:
                flag=True
        return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"flag":flag},status_code=status.HTTP_200_OK,template_name="exam_list.html")
