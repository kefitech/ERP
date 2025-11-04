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
from iteration_utilities import unique_everseen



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

            # semreg_obj=SemesterRegistration.objects.filter(status_id__in=states,programme_semester__programme__in=prgm).all().order_by('-created_on','programme_semester__programme__code')
            # print("semreg_objsemreg_objsemreg_objsemreg_obj",semreg_obj)
            # semregser=SemesterRegistrationListSerializer(semreg_obj,many=True)  


            # for sem in semreg_obj:
            #     if sem.status not in sem_status:
            #         sem_status.append(sem.status)
            #     if sem.admission_year not in sem_adm:
            #         sem_adm.append(sem.admission_year)
            #     if sem.programme_semester.programme.programme_group not in sem_grp:
            #         sem_grp.append(sem.programme_semester.programme.programme_group)
            #     if sem.programme_semester.programme.programme_class not in sem_cls:
            #         sem_cls.append(sem.programme_semester.programme.programme_class)   
            #     if sem.programme_semester.programme.programme_type not in sem_typ:
            #         sem_typ.append(sem.programme_semester.programme.programme_type)   

            #     if sem.programme_semester.semester.title not in sem_sem:
            #         sem_sem.append(sem.programme_semester.semester.title)   
            #     schemesyllabus=SchemeSyllabusYear.objects.filter(admission_year__in=sem_adm)
            #     for sch in schemesyllabus:
            #         if sch.scheme.title not in sem_sch:
            #             sem_sch.append(sch.scheme.title)
            prog_obj=Programme.objects.all()
            pgm_type_list=[i.programme_type.title  for i in prog_obj]
            pgm_type=list(unique_everseen(pgm_type_list))
            prgm_group=ProgrammeGroupMaster.objects.all().exclude(title='INDUSTRIAL')
            prog_group_lst=[i.title for i in prgm_group]

           
            # Filter out dictionaries with specific titles

            # return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"semreg_list":semregser.data,"prg_cls":sem_cls,"prg_grp":sem_grp,'prg_typ':pgm_type_filtered,'admission_year':sem_adm,'status':sem_status,'semester':sem_sem,'scheme':sem_sch},status_code=status.HTTP_200_OK,template_name="semregistrationlist.html")
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={'prg_typ':pgm_type,"prg_grp":prog_group_lst},status_code=status.HTTP_200_OK,template_name="semregistrationlist.html")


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
            srch=request.data.get('search')
            # srch_btach=srch[3]
            # print("---------",srch_btach)
            # srch_batch_filt=srch_btach[6:]
            # print("---------ppppppppp",srch_batch_filt)
            # srch.pop(3)
            # srch.append(srch_batch_filt)
            # Extract and process the required batch info
            srch_batch_filt = srch.pop(3)[6:]
            # Append the filtered batch info back to the list
            srch.append(srch_batch_filt)
            # srch_prog_id=srch.pop(2)
            # prog_class_obj=ProgrammeClassMaster.objects.get(id=srch_prog_id).title
            # srch.append(prog_class_obj)
           
            prg_id = srch.pop(2)  # Remove and store the value at index 2
            

            progrm_obj = Programme.objects.filter(id=prg_id).first()
            if progrm_obj:
                progm_name = progrm_obj.name
                srch.append(progm_name)  # Append the program name back to the list
                
            else:
                print('No programme found with id:', prg_id)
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
                        Q(programme_semester__programme__name__icontains=query)|
                        Q(status__label__icontains=query)
                    ).distinct()
            if start_date:
                   
                queryset=queryset.filter(
                         Q(start_date__date=start_date)
                    ).distinct()
            if end_date:
                   
                queryset=queryset.filter(
                         Q(end_date__date=end_date)
                    ).distinct()

            if semester:            
                    queryset=queryset.filter(Q(programme_semester__semester__title__icontains=semester)).distinct()
            queryset=self.filter_queryset(queryset)  
            serializer_class = SemesterRegistrationListSerializer(queryset,many=True)   
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"semreg_list":serializer_class.data},status_code=status.HTTP_200_OK,template_name="semregistrationlist.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class SemesterRegistrationProgramClassFetch(ListAPIView):
    def post(self,request):
        try:
            pgm_typ=request.data.get('programme_type')
            pgm_grp=request.data.get('programme_group')
            programme_obj=Programme.objects.filter(programme_type__title=pgm_typ,programme_group__title=pgm_grp).order_by('code').all().distinct()
            programmes_list=[{"prog_class_id":i.programme_class.id,"prog_class":i.programme_class.title} for  i in programme_obj]
            programmes_filter=list(unique_everseen(programmes_list))

            # programmes=ExamRegCountPrgmGroupSerializer(programme_obj,many=True).data
            # print("programmesprogrammesprogrammes",programmes)
            data={
                "pgm_classes":programmes_filter,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='semregistrationlist.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='semregistrationlist.html')
class SemesterRegistrationProgramFetch(ListAPIView):
    def post(self,request):
        try:
            pgm_obj=request.data.get('programme_class_id')
            prog_obj=Programme.objects.filter(programme_class_id=pgm_obj)
            # prog_dem_obj=ProgrammeSemester.objects.filter(programme=prog_obj).all()
            # prog_id=[prog_id.id for prog_id in prog_dem_obj]
            # prog_sem=[prog_sem.semester.code for prog_sem in prog_dem_obj]
            prog_name=[prog_sem.name for prog_sem in prog_obj]
            prog_id=[prog_sem.id for prog_sem in prog_obj]
            
            # progm_batch_obj=CollegeBatchProgramme.objects.filter(college_programm__programme=prog_obj)
            # prog_batch=[i.batch.title   for i in progm_batch_obj]
            # prog_batch=list(unique_everseen(prog_batch))
            # prog_course_sem=ProgrammeCourseSemester.objects.filter(programme_semester_id__in=prog_id)
            # prog_scheme_list=[prog_scheme.scheme.name for prog_scheme in prog_course_sem]
            # prog_scheme=list(unique_everseen(prog_scheme_list))
            data={
                # "pgm_batch":prog_batch,
                'prog_id':prog_id,
                "prog_name":prog_name
                # "prog_scheme":prog_scheme
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='semregistrationlist.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='semregistrationlist.html')
class SemesterRegistrationProgramBatchFetch(ListAPIView):
    def post(self,request):
        try:
            pgm_obj=request.data.get('programme')
            prog_obj=Programme.objects.filter(id=pgm_obj).first()
            prog_dem_obj = ProgrammeSemester.objects.filter(programme=prog_obj).order_by('semester').all()
            prog_id=[prog_id.id for prog_id in prog_dem_obj]
            prog_sem=[prog_sem.semester.code for prog_sem in prog_dem_obj]
            progm_batch_obj=CollegeBatchProgramme.objects.filter(college_programm__programme=prog_obj)
            
            
            prog_batch=[i.batch.title   for i in progm_batch_obj]
            
            prog_batch=list(unique_everseen(prog_batch))
            prog_course_sem=ProgrammeCourseSemester.objects.filter(programme_semester_id__in=prog_id)
            prog_scheme_list = [prog_scheme.scheme.name for prog_scheme in prog_course_sem if prog_scheme.scheme is not None]
            prog_scheme=list(unique_everseen(prog_scheme_list))
            data={
                "pgm_batch":prog_batch,
                "prog_sem":prog_sem,
                "prog_scheme":prog_scheme
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='semregistrationlist.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='semregistrationlist.html')  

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
                sem=SemesterMaster.objects.order_by('id')[:10]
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
    
###########################################################TEACHER COURSE REGISTRATION START##################################################################

class TeacherCourseRegistrationAcademicYear(ListAPIView):
    def get(self,request):
        try:
            academic_year_list = AdmissionYearSerializer(AdmissionYearMaster.objects.filter(status_id = ACTIVE_STATE).order_by("-admission_year"), many = True)
            return format_response(
            True, 
            "success",
            data={
            "academic_year": academic_year_list.data,
            }, 
            status_code=status.HTTP_200_OK, 
            template_name='teacher_course_registration.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class TeacherCourseRegistrationTerm(ListAPIView):
    def get(self,request):
        try:
            checked_data=request.GET.get('prgid_list')

            list_prg=json.loads(checked_data)
            prgs=list_prg.get('id')
            term = CourseTermMaster.objects.all().order_by("id")
            terms = []

            for i in term:
                terms.append({"term_id":i.id, "term_title":i.name, "term_code":i.code})

            term_data = list(unique_everseen(terms))
            programme = Programme.objects.filter(id__in = prgs)

            prg=ProgrammeSerializers(programme,many=True).data
            return format_response(True,"success",data={"term":term_data,"prog_list":prg},status_code=status.HTTP_200_OK,template_name='teacher_course_registration.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class TeacherCourseRegistrationProgrammeType(ListAPIView):
    def post(self,request):
        try:
            prog_type = ProgrammeTypeMaster.objects.filter(id__in = [NEW_GEN,PG_REGULAR_SEM,BA_HONOURS,CSS,PROFESSIONAL,FYUGP]).all()
            types = []

            for i in prog_type:
                types.append({"typ_id":i.id, "typ_name":i.title})

            prg_type = list(unique_everseen(types))

            return format_response(True,"success",data={"prgtype":prg_type},status_code=status.HTTP_200_OK,template_name='teacher_course_registration.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class TeacherCourseRegistrationProgrammeGroup(ListAPIView):
    def post(self,request):
        try:
            prg_type = request.data['prg_type']

            staffbase=StaffBase.objects.filter(user=request.user).first() 
            staffsection=StaffSection.objects.filter(staff=staffbase) 
            subsection=[subsect.sub_section for subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prg_grp = []
            for grp in subsectionprg:
                if grp.programme.programme_group not in prg_grp:
                    prg_grp.append(grp.programme.programme_group)

            programme_group_serializer=ProgrammeGroupSerializer(prg_grp,many=True)

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programmegroup":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name='teacher_course_registration.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCourseRegistrationProgrammeClass(ListAPIView):
    def post(self,request):
        try:
            prg_type = request.data['prg_type']
            prg_grp = request.data['prg_grp']

            staffbase=StaffBase.objects.filter(user=request.user).first() 
            staffsection=StaffSection.objects.filter(staff=staffbase) 
            subsection=[subsect.sub_section for subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type,programme__programme_group_id = prg_grp).order_by('-programme__title')
            prg_class = []
            for grp in subsectionprg:
                if grp.programme.programme_class not in prg_class:
                    prg_class.append(grp.programme.programme_class)

            programme_class_serializer=ProgrammeClassSerializer(prg_class,many=True)

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programme_class":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name='teacher_course_registration.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
class TeacherCourseRegistrationProgrammes(ListAPIView):
    def post(self,request):
        try:
            prg_type = request.data.get('prg_type')
            prg_grp = request.data.get('prggrp_id')
            prg_cls = request.data.get('prgclass_id')
            term_id = request.data.get('term_id')
            acad_yrid = request.data.get('academicyear')

            staffbase=StaffBase.objects.filter(user=request.user).first() 
            staffsection=StaffSection.objects.filter(staff=staffbase) 
            subsection=[subsect.sub_section for subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type,programme__programme_group_id = prg_grp, programme__programme_class_id = prg_cls).order_by('programme__code')
            prg = []
            for i in subsectionprg:
                if i.programme not in prg:
                    prg.append(i.programme)

            programme_list = ProgrammeSerializers(prg,many=True).data

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programme_list":programme_list},status_code=status.HTTP_200_OK,template_name='teacher_course_registration.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCourseRegistrationExistenceCheck(ListAPIView):
    def get(self,request):
        try:
            checked_data=request.GET.get('prgid_list')
            term_id = request.GET.get('term_id')
            acad_yr_id = request.GET.get('academic_id')
            list_prg=json.loads(checked_data)
            prgs=list_prg.get('id')
            flag=False

            for i in prgs:
                tcr_crs_reg_date = TeacherSemesterRegistrationLastDate.objects.filter(programme=i,academic_year = acad_yr_id, term = term_id, status_id__in = [ACTIVE_STATE,PENDING_STATE]).first()
                if tcr_crs_reg_date !=None:
                    flag = True

            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"flag":flag},status_code=status.HTTP_200_OK,template_name="teacher_course_registration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCourseRegistrationAdd(ListAPIView):
    def post(self,request):
        try:
            semesterreg=request.data.get('tcrcrsreg')
            created_by=request.user
            next_status=State.objects.filter(label="PENDING").first()
            for reg in semesterreg:
                start=reg['start_date']
                end_date=reg['end_date']
                tcr_crs_reg=TeacherSemesterRegistrationLastDate(academic_year_id=reg['academic_year'],term_id = reg['term'],programme_id=reg['programme'],start_date=start,end_date=end_date,created_by=created_by,status=next_status)
                tcr_crs_reg.comments="Teacher Course Registration Added"
                tcr_crs_reg.save()
            return format_response(True,TEACHER_COURSE_ALLOCATION_DATES_ASSIGNED,status_code=status.HTTP_200_OK, template_name='teacher_course_registration.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationListAcademicYear(ListAPIView):
    def get(self,request):
        try:
            academic_year_list = AdmissionYearSerializer(AdmissionYearMaster.objects.filter(status_id = ACTIVE_STATE).order_by("-admission_year"), many = True)
            return format_response(
            True, 
            "success",
            data={
            "academic_year": academic_year_list.data,
            }, 
            status_code=status.HTTP_200_OK, 
            template_name='teacher_course_registration_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class TeacherCourseRegistrationListTerm(ListAPIView):
    def post(self,request):
        try:
            term = CourseTermMaster.objects.all().order_by("id")

            term_data = CourseTermCodeSerializer(term, many=True).data
            return format_response(True,"success",data={"term":term_data},status_code=status.HTTP_200_OK,template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class TeacherCourseRegistrationListProgrammeType(ListAPIView):
    def post(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first() 
            staffsection=StaffSection.objects.filter(staff=staffbase) 
            subsection=[subsect.sub_section for subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).all()
            prg_typ = []
            for i in subsectionprg:
                if i.programme.programme_type not in prg_typ:
                    prg_typ.append(i.programme.programme_type)
            prg_type = ProgrammeTypeMasterSerializer(prg_typ, many=True).data

            return format_response(True,"success",data={"prgtype":prg_type},status_code=status.HTTP_200_OK,template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationListProgramme(ListAPIView):
    def post(self,request):
        try:
            term = request.data.get('term')
            acad_yr = request.data.get('academic_year')
            prg_type = request.data.get('prg_type')
            prg_class = request.data.get('prg_class')
            prg_grp = request.data.get('prg_grp')

            staffbase=StaffBase.objects.filter(user=request.user).first() 
            staffsection=StaffSection.objects.filter(staff=staffbase) 
            subsection=[subsect.sub_section for subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type,programme__programme_group_id = prg_grp, programme__programme_class_id = prg_class).all().order_by("programme__code")
            prg = []
            for i in subsectionprg:
                if i.programme.id not in prg:
                    prg.append(i.programme.id)

            tchr_sem_reg = TeacherSemesterRegistrationLastDate.objects.filter(programme_id__in = prg, term_id = term, academic_year_id = acad_yr, status_id__in =[ACTIVE_STATE,PENDING_STATE]).all()

            tchr_cors_date_serializer = TeacherSemRegDateSerializer(tchr_sem_reg,many = True).data

            return format_response(True,"success",data={"tchrcors_date":tchr_cors_date_serializer},status_code=status.HTTP_200_OK,template_name='teacher_course_registration_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationApprovalList(ListAPIView):
    def get(self,request):
        try:
            checked_data=request.GET.get('tchrdate_list')
            list_prg=json.loads(checked_data)
            tcrdate=list_prg.get('id')

            tchrsemreg_datelist = TeacherSemesterRegistrationLastDate.objects.filter(id__in = tcrdate).all()
            tchrcorsreg_date_serializer = TeacherSemRegDateSerializer(tchrsemreg_datelist,many=True).data

            tchrdate_hist = HistoricalTeacherSemesterRegistrationLastDate.objects.filter(id__in = tcrdate)
            tchrcorshist_date = TeacherCourseDateHistorySerializer(tchrdate_hist,many=True).data

            return format_response(True,"success",data={"tchrcors_date":tchrcorsreg_date_serializer,"histtchr_date":tchrcorshist_date},status_code=status.HTTP_200_OK,template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationListApprove(ListAPIView):
    def post(self,request):
        try:
            checked_data = request.data.get('tcrdate_list')
            list_date = json.loads(checked_data)
            tcrdate_id = list_date.get('id')
            comment=request.data.get('comment')
            approved_by=request.user
            updated_on=timezone.now()
            state = State.objects.filter(label = "ACTIVE").first()
            for date in tcrdate_id:
                tchrcorsregdate = TeacherSemesterRegistrationLastDate.objects.filter(id = date).first()
                tchrcorsregdate.status = state
                tchrcorsregdate.updated_on = updated_on
                tchrcorsregdate.updated_by = approved_by
                tchrcorsregdate.comments = comment
                tchrcorsregdate.save()

            return format_response(True,TEACHER_COURSE_ALLOCATION_DATES_APPROVED,status_code=status.HTTP_200_OK, template_name='teacher_course_registration_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class TeacherCourseRegistrationDateExtend(ListAPIView):
    def post(self,request):
        try:
            tchrdate_id = request.data.get('id')
            extend_date = request.data.get('end')
            extended_by = request.user
            updated_on=timezone.now()
            state = State.objects.filter(label = "PENDING").first()
            for i in tchrdate_id:
                tcrdate = TeacherSemesterRegistrationLastDate.objects.filter(id = i).first()
                tcrdate.end_date = extend_date
                tcrdate.status = state
                tcrdate.updated_on = updated_on
                tcrdate.updated_by = extended_by
                tcrdate.comments = "Teacher Course Registration Date Extended!"
                tcrdate.save()

            return format_response(True,TEACHER_COURSE_ALLOCATION_DATES_EXTENDED,status_code=status.HTTP_200_OK, template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationDateDelete(ListAPIView):
    def post(self,request):
        try:
            tcr_id = request.data.get('id')
            approved_by=request.user
            updated_on=timezone.now()
            state = State.objects.filter(label="DELETE").first()
            tcrdate = TeacherSemesterRegistrationLastDate.objects.filter(id=tcr_id).first()
            tcrdate.status = state
            tcrdate.comments = "Deleted!"
            tcrdate.updated_by = approved_by
            tcrdate.updated_on = updated_on
            tcrdate.save()

            return format_response(True,TEACHER_COURSE_ALLOCATION_DATES_DELETED,status_code=status.HTTP_200_OK, template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationDateView(ListAPIView):
    def get(self,request):
        try:
            tcr_id = request.GET.get('tcrdate_id')
            tcrdate = TeacherSemesterRegistrationLastDate.objects.filter(id=tcr_id).first()
            tcrdate_ser = TeacherSemRegDateSerializer(tcrdate).data

            return format_response(True,"success",data={"tchrcors_date":tcrdate_ser},status_code=status.HTTP_200_OK,template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherCourseRegistrationDateEdit(ListAPIView):
    def post(self,request):
        try:
            start_date = request.data.get('start_date')
            end_date = request.data.get('end_date')
            tchr_id = request.data.get('id')

            tcrdate = TeacherSemesterRegistrationLastDate.objects.filter(id = tchr_id).first()
            tcrdate.start_date = start_date
            tcrdate.end_date = end_date
            tcrdate.comments = "Teacher Course Registration Edited"
            tcrdate.updated_by = request.user
            tcrdate.updated_on = timezone.now()
            tcrdate.save()

            return format_response(True,TEACHER_COURSE_ALLOCATION_DATES_EDITED,data={},status_code=status.HTTP_200_OK,template_name='teacher_course_registration_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDate(ListAPIView):
    def get(self,request):
        try:
            academic_yr = AdmissionYearMaster.objects.filter(status_id = ACTIVE_STATE).all().order_by("-admission_year")
            acad_year = []
            for i in academic_yr:
                acad_year.append({"yr_id":i.id, "admis_yr":i.admission_year, "acad_yr":i.academic_year})

            academic_year = list(unique_everseen(acad_year))

            return format_response(True,YEAR_FETCH_SUCCESS_MSG,data={"academic_year":academic_year},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateList(ListAPIView):
    def post(self,request):
        try:
            acad_yr = request.POST.get('acad_year')
            tcr_prof_date = TeacherProfileUpdatePeriod.objects.filter(academic_year_id = acad_yr, status_id__in = [ACTIVE_STATE]).all().order_by("term_id")
            tcr_date = TeacherUpdateDateSerializer(tcr_prof_date,many=True).data

            return format_response(True,YEAR_FETCH_SUCCESS_MSG,data={"tcr_date":tcr_date},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) 
        
class TeacherProfileUpdateDateTerm(ListAPIView):
    def post(self,request):
        try:
            acad_yr = request.data['acad_year']
            academ = AdmissionYearMaster.objects.filter(id = acad_yr).first()
            academic_year = academ.academic_year
            term_master = CourseTermMaster.objects.filter(status_id = ACTIVE_STATE).all()
            terms = []
            for i in term_master:
                terms.append({"term_id":i.id, "term_name":i.name, "term_code":i.code})

            term = list(unique_everseen(terms))

            return format_response(True,"success",data = {"term":term, "acad_year":academic_year },status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateExistenceCheck(ListAPIView):
    def post(self,request):
        try:
            user = request.user
            created_on = timezone.now()
            acadyr_id = request.data['acad_year']
            term_id = request.data['term']
            prof_date = TeacherProfileUpdatePeriod.objects.filter(academic_year_id = acadyr_id, term_id = term_id, status_id = ACTIVE_STATE).first()
            flag = False
            if prof_date != None:
                flag = True
            else:
                flag = False

            print('\nflllfll',flag)
                
            return format_response(True,"success",data={"flag":flag},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateAdd(ListAPIView):
    def post(self,request):
        try:
            print("tttttttttt")
            user = request.user
            created_on = timezone.now()
            acadyr_id = request.data['acad_year']
            term_id = request.data['term']
            start_date = request.data['start_date']
            end_date = request.data['end_date']
            prof_date = TeacherProfileUpdatePeriod.objects.create(academic_year_id = acadyr_id,
                                                                  term_id = term_id,
                                                                  start_date = start_date,
                                                                  end_date = end_date,
                                                                  created_by = user,
                                                                  comments = "Profile Updation Date Created!",
                                                                  created_on = created_on,
                                                                  status_id = ACTIVE_STATE)
            prof_date.save()

            return format_response(True,TEACHER_PROFILE_UPDATE_DATES_CREATED,{},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateView(ListAPIView):
    def get(self,request):
        try:
            print('eeeee')
            tcrup_date_id = request.GET.get('tcrdate_id')
            print('rrrrr',tcrup_date_id)
            tcrprof_date = TeacherProfileUpdatePeriod.objects.filter(id = tcrup_date_id).first()
            
            date_details = TeacherUpdateDateSerializer(tcrprof_date).data

            return format_response(True,"success",data={'tcrprof_date':date_details},status_code=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateEdit(ListAPIView):
    def post(self,request):
        try:
            start_date = request.data.get('start_date')
            end_date = request.data.get('end_date')
            tchr_id = request.data.get('id')

            tcrdate = TeacherProfileUpdatePeriod.objects.filter(id = tchr_id).first()
            tcrdate.start_date = start_date
            tcrdate.end_date = end_date
            tcrdate.comments = "Profile updation dates edited!"
            tcrdate.updated_by = request.user
            tcrdate.updated_on = timezone.now()
            tcrdate.save()

            return format_response(True,TEACHER_PROFILE_UPDATE_DATES_EDITED,data={},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateExtend(ListAPIView):
    def post(self,request):
        try:
            date_id = request.data.get('id')
            print('ttttt',date_id)
            e_date = request.data.get('end')
            print('wwwwwwwww',e_date)

            tcrdate = TeacherProfileUpdatePeriod.objects.filter(id = date_id).first()
            tcrdate.end_date = e_date
            tcrdate.comments = "Profile updation date extended!"
            tcrdate.updated_by = request.user
            tcrdate.updated_on = timezone.now()
            tcrdate.save()

            return format_response(True,TEACHER_PROFILE_UPDATE_DATES_EXTENDED,data={},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileUpdateDateDelete(ListAPIView):
    def post(self,request):
        try:
            date_id = request.data.get('id')

            tcrdate = TeacherProfileUpdatePeriod.objects.filter(id = date_id).first()
            tcrdate.status_id = DELETE_STATE
            tcrdate.comments = "Deleted!"
            tcrdate.updated_by = request.user
            tcrdate.updated_on = timezone.now()
            tcrdate.save()

            return format_response(True,TEACHER_PROFILE_UPDATE_DATE_DELETED,data={},status_code=status.HTTP_200_OK,template_name='tcr_schdl_date.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
            

            

            



