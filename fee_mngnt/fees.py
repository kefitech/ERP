import ast
from venv import create
from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings 
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import  *
import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
import json




from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
from .serializers import (
    ExamRegistrationCollegeSerializer,
    RegistrationCollegeSerializer,
    ExamTypeCollegeStudentSerializer,
    )
logger=logging.getLogger(__name__)
from django.contrib import messages

cache=TTLCache(1024,86400)



      
class FeeDetailsView(APIView):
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
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True).data  
            data={
                 
                 "pgm_types":programmetypes,
            }
            
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='Fee_details_university_view_college_wise.html')
            
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')


class ProgrammeGroupList(ListAPIView):  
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
            data={
                "prggrp":programme_group_serializer.data,
            }
            return format_response(True,"success",data=data,status_code=status.HTTP_200_OK,template_name="Fee_details_university_view_college_wise.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')    

class ProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            
            jsondata=request.data
            
            prggrp=jsondata['prggrp']
            
            prg_type=jsondata['prg_typ_id']
            
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prg_type).order_by('-programme__title')  
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassMasterSerializer(prgm_class,many=True)
            
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="Fee_details_university_view_college_wise.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')    

class ProgrammeTypeGroup(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prgm_type = jsondata('prg_typ_id')
            prgm_group = jsondata("prg_grp_id")
            prgm_class = jsondata("prg_cls_id")
            programme_obj=Programme.objects.filter(programme_class_id=prgm_class,programme_type_id=prgm_type,programme_group_id=prgm_group).all() #
            prgm=ProgrammeSerializers(programme_obj,many=True).data
           
            return format_response(True,{},data={"prg":prgm},status_code=status.HTTP_202_ACCEPTED,template_name='Fee_details_university_view_college_wise.html')
        except Exception as e:
             logger.error(e,exc_info=True)
             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')

class TypeGroupWiseProgramme(ListAPIView):
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            prgm_type = jsondata('prg_typ_id')
            prgm_group = jsondata("prg_grp_id")
            prgm_class = jsondata("prg_cls_id")
            programme_obj=Programme.objects.filter(programme_class_id=prgm_class,programme_type_id=prgm_type,programme_group_id=prgm_group).all() #
            prgm=ProgrammeSerializers(programme_obj,many=True).data
            # print(programme_obj.query)
            # print(prgm)
            return format_response(True,{},data={"prg":prgm},status_code=status.HTTP_202_ACCEPTED,template_name='fee_details_university_view.html')
        except Exception as e:
             logger.error(e,exc_info=True)
             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view.html')
        
class ExamList(ListAPIView):
    
    def get(self,request): #getting the data from the table
        try:
            jsondata = request.GET.get
            prgm = jsondata('prgm')
            states=[ACTIVE_STATE,PENDING_STATE]
            staffbase=StaffBase.objects.filter(user=request.user).first()
           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
           
            prpg_sem = ProgrammeSemester.objects.filter(programme__id=prgm).all()
            exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester__in=prpg_sem).all()
            serialize_data=ExamProgrammeSemesterMappingSerializers(exam_prgm,many=True)
       
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,{"exam_list":serialize_data.data},status_code=status.HTTP_200_OK,template_name="Fee_details_university_view_college_wise.html")

        except Examination.DoesNotExist:
            return format_response(False,PRGM_NOT_FOUND_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='404.html')
        
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')

class FeeDetailsViewMain(ListAPIView):
    def post(self,request):
        try:
            
            pgm_type_id=request.data.get('pgm_type_id')
            pgm_grp_id=request.data.get('pgm_grp_id')
            pgm_cls_id=request.data.get('prg_cls_id')
            prg=request.data.get('prg')
            exam=request.data.get('exam')
            college_det=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(status_id=22,exam_registration__exam=exam).distinct('exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code').order_by('exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code')
            college_data=ExamRegistrationCollegeSerializer(college_det,many=True).data
           
            for college in college_data:
                for key, value in college.items():                   
                    if key=='college_id':
                        count_conc=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(Q(payment_type=PAYMENT_TYPE_INTEGRATED)|Q(payment_type=PAYMENT_TYPE_EAPY),status_id=SUCCESS_STATUS,exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=value).count()
                        countable=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(payment_type=PAYMENT_TYPE_CONCESSION,status_id=SUCCESS_STATUS,exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=value).count()
                        amt=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(status_id=SUCCESS_STATUS,exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=value)
                        tot= sum(amt.values_list('amount_to_paid', flat=True))                
                #college['amount']=float(tot)
                college['amount']=format(tot,".2f")
                college['without_conc'] = count_conc
                college['with_conc'] = countable  
            data={
                "colleges":college_data,
                }
            return format_response(
            True,
            FETCH_SUCCESS_MSG, 
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='Fee_details_university_view_college_wise.html'
            )        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise.html')


class FeeDetailsViewPrint(ListAPIView):
    def post(self,request):
        try:
            
            prg=request.data.get('prg')
            exam=request.data.get('exam')
            class_name=request.data.get('pgm_class_name')
            exam_name=request.data.get('exam_name')
            prg_name=request.data.get('pgm_name')
            total=request.data.get('total')
            
            college_det=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(exam_registration__exam=exam).distinct('exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code').order_by('exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code')
            college_data=ExamRegistrationCollegeSerializer(college_det,many=True).data
            for college in college_data:
                for key, value in college.items():                   
                    if key=='college_id':
                        count_conc=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(Q(payment_type=PAYMENT_TYPE_INTEGRATED)|Q(payment_type=PAYMENT_TYPE_EAPY),status_id=SUCCESS_STATUS,exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=value).count()
                        countable=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(payment_type=PAYMENT_TYPE_CONCESSION,status_id=SUCCESS_STATUS,exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=value).count()
                        amt=ExamRegistrationPaymentType.objects.select_related('exam_registration').filter(status_id=SUCCESS_STATUS,exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=value)
                        tot= sum(amt.values_list('amount_to_paid', flat=True))                
              
                college['amount']=format(tot,".2f")
                college['without_conc'] = count_conc
                college['with_conc'] = countable  

            data={
                "exam_name":exam_name,
                "class_name":class_name,
                "prg_name":prg_name,
                "total":total,
                "colleges":college_data,
                }
            return format_response(
            True,
            FETCH_SUCCESS_MSG, 
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='Fee_details_university_view_college_wise_print.html'
            )        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view_college_wise_print.html')


#================================================================================#
#              UNIVERSITY FEES DETAILS  API                    #
#================================================================================# 

class FeeDetailsViewMainUniversity(APIView):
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
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True).data       
            
            data={
                 
                 "pgm_types":programmetypes,
              
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='Fee_details_university_view.html')
            
        except Exception as e: 
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view.html')



class ProgrammeScheme(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prgm = jsondata('prgm')
            prgm_scheme_obj = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prgm).distinct('scheme__name')
            serializer_data = ExamProgrammeSemesterMappingSerializer(prgm_scheme_obj,many=True).data
            data={
                "scheme":serializer_data
            }
            return format_response(True,{},data=data,status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')
        except Exception as e:
            return format_response(True,{},data={},status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')

class ProgrammeSemesterList(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prgm = jsondata('prgm')
            scheme= jsondata('scheme')
            prgm_scheme_obj = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prgm,scheme__name=scheme).all()
            serializer_data = ExamProgrammeSemesterMappingSerializer(prgm_scheme_obj,many=True).data
            data={
                "semester":serializer_data
            }
            return format_response(True,{},data=data,status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')
        except Exception as e:
            return format_response(True,{},data={},status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')

class ExaminationList(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prgm = jsondata('prgm')
            scheme= jsondata('scheme')
            sem=jsondata('sem')
            exam_obj = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prgm,scheme__name=scheme,programme_semester__semester=sem).order_by('exam__code')
            serializer_data = ExamProgrammeSemesterMappingSerializers(exam_obj,many=True).data
            data={
                "exam":serializer_data
            }
            return format_response(True,{},data=data,status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')
        except Exception as e:
            return format_response(True,{},data={},status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')

class CollegeList(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            examid=jsondata('exam')
            college_det=ExamRegistration.objects.filter(exam=examid).distinct('student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code').order_by('student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code')
            college_data=RegistrationCollegeSerializer(college_det,many=True).data
            data={
                "college":college_data
            }
            return format_response(True,{},data=data,status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')
        except Exception as e:
            return format_response(True,{},data={},status_code=status.HTTP_202_ACCEPTED,template_name='exam_creation_ajax.html')


class FeeDetailsUniversityMain(ListAPIView):
    def post(self,request):
        try:
            prg=request.data.get('prg')
            exam=request.data.get('exam')
            sem=request.data.get('sem')
            scheme=request.data.get('scheme')
            college=request.data.get('college')
            stu_obj=ExamRegistrationPaymentType.objects.filter(status_id=SUCCESS_STATUS,
            exam_registration__exam=exam,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=college,
            exam_registration__student_semester__colg_batch_prgm_sem__prgm_semester__semester=sem,
            exam_registration__student_semester__colg_batch_prgm_sem__prgm_semester__programme=prg
            ).order_by('exam_registration__student_semester__student_details__candidate_code') 
            stu_data=ExamTypeCollegeStudentSerializer(stu_obj,many=True).data
            data={
                "student":stu_data,
               
                }
            return format_response(
            True,
            FETCH_SUCCESS_MSG, 
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='Fee_details_university_view.html'
            )     
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Fee_details_university_view.html')
       
class FeeDefinitionView(ListAPIView):
    def get(self,request):
        
       
        program = Programme.objects.all()
        program = ProgrammeMasterSerializers(program,many=True)
        staffbase=StaffBase.objects.filter(user=request.user).first()           
        staffsection=StaffSection.objects.filter(staff=staffbase)
        
        subsection=[]
        subsection=[subsect.sub_section  for  subsect in staffsection]
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
        
        prgm_type=[]
        for subsectprg in subsectionprg:
            if subsectprg.programme.programme_type not in prgm_type:
                prgm_type.append(subsectprg.programme.programme_type)

        
        program_typ = ProgrammeTypeMasterSerializers(prgm_type,many=True)
        states=[ACTIVE_STATE,PENDING_STATE]
            
        Feeparamters = FeeParameters.objects.all().order_by('name')       
        
        data={
        "pgm_types":program_typ.data,
        "fee_params":Feeparamters,
        } 
        return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = data,
            status_code=status.HTTP_200_OK,
            template_name='fee_defi.html'
                        )

class AdmissionYear(ListAPIView):
    def post(self,request):
        user = request.user
        usr_permission = user.groups.filter(name__in=['Section Officer']).exists() 
        if usr_permission == False:
              return format_response(False,PERMISSION_DENIED,data = {} ,status_code=status.HTTP_401_UNAUTHORIZED)
        schemeid = request.data.get('schemeid')
        
        years = []
        admyr = SchemeSyllabusYear.objects.filter(scheme = schemeid).distinct('admission_year')
        for year in admyr:
            
            yrs = {
                'year':year.admission_year.admission_year
            }
            years.append(yrs)

        data ={
            'admyr':years
        }
            
        return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = data,
            status_code=status.HTTP_200_OK,
            template_name='fee_defi.html'
                        )
 
        
class FeeDefinitionadd(ListAPIView):
    def post(self,request):
        programme_id = request.data.get('programme_id') 
        semester_id = request.data.get('semester_id')   
        prgsem = ProgrammeSemester.objects.filter(programme_id = programme_id, semester_id= semester_id).last()
        
        
        
        feedef = []
        fd = FeeDefinition.objects.filter(programme_semester = prgsem)
        for i in fd:
            if i.fee_parameter.name == SCRUTNY or i.fee_parameter.name == "Revaluation" or i.fee_parameter.name == "Application":
                
                cs = {
                    "parameter":i.fee_parameter.name,
                    "category":i.fee_category.name,
                    "normal":i.amount,
                    "concession":i.fee_concession_amount,
                }
                feedef.append(cs)
       

            
        data ={
            'prgsem':prgsem.semester.name
        }
        
        return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = data,
            status_code=status.HTTP_200_OK,  
            template_name='fee_defi.html'   
                        )
    
class FetchPreviousSem(ListAPIView):
    def post(self,request):
        programme_id = request.data.get('programme_id') 
        semester_id = request.data.get('semester_id')   
       
        
        prgsem = ProgrammeSemester.objects.filter(programme_id = programme_id, semester_id= semester_id).last()
        feeparameterall = FeeParameters.objects.all()
        feeparamidlist = []
        
        for  i in feeparameterall:
            feeparamidlist.append(i.pk)
        
        fdfn = FeeDefinition.objects.filter(programme_semester = prgsem)
        # print('feedefi is this',fdfn)
        for index, i in enumerate(fdfn):
            print(i.fee_parameter.name, i.fee_category.name, i.amount, i.fee_concession_amount)
            # else:
            #     print(index)    
            # if i.fee_parameter.name == "Application":
            #     print(i.fee_category.name, i.fee_parameter.name, i.amount, i.fee_concession_amount)
        
        # tblelsit =[]
        # mnwflist = []
        # for index, f in enumerate(fdfn):
        #     if f.fee_parameter.name == "Application":
               
        #         catgarr = {
                    
        #             "normal":f.amount,
        #             "concession":f.fee_concession_amount,
        #         }
                
        #         tblearr = {
        #                 "parameter":"Application",
        #                 "Regular":"",
        #                 "Improvement":"",
        #                 "Supplimentary":"",
        #                 "Notional":""
        #         }
                
        #         tblearr[f.fee_category.name] = catgarr
        #         tblelsit.append(tblearr)
        #         tblelsit[0][f.fee_category.name] = catgarr
                
            
        #     if f.fee_parameter.name == "Revaluation":
        #         catgarr = {
                    
        #             "normal":f.amount,
        #             "concession":f.fee_concession_amount,
        #         }
        #         tblearr = {
        #                 "parameter":"Revaluation",
        #                 "Regular":"",
        #                 "Improvement":"",
        #                 "Supplimentary":"",
        #                 "Notional":""
        #         }
                
        #         tblearr[f.fee_category.name] = catgarr
        #         tblelsit.append(tblearr)
        #         tblelsit[1][f.fee_category.name] = catgarr
        #         # print(tblelsit[0])
        #         tblearr = tblearr
                
        #     if f.fee_parameter.name == "Scrutiny":
        #         catgarr = {
                    
        #             "normal":f.amount,
        #             "concession":f.fee_concession_amount,
        #         }
        #         tblearr = {
        #                 "parameter":"Scrutiny",
        #                 "Regular":"",
        #                 "Improvement":"",
        #                 "Supplimentary":"",
        #                 "Notional":""
        #         }
                
        #         tblearr[f.fee_category.name] = catgarr
        #         tblelsit.append(tblearr)
        #         tblelsit[2][f.fee_category.name] = catgarr
            
            
            
        #     if f.fee_parameter.name == "Mark list":
                
        #         print('mark list')
        #         catgdict = {
        #             "normal":f.amount,
        #             "concession":f.fee_concession_amount,
        #         }
        #         tbledict = {
        #                 "parameter":"Mark list",
        #                 "Regular":"",
        #                 "Improvement":"",
        #                 "Supplimentary":"",
        #                 "Notional":""
        #         }
                
        #         if mnwflist[0]:
                    
        #             print('marklist2')
        #             # tbledict[f.fee_category.name] = catgdict
        #             # mnwflist.append(tbledict)
        #             # print(mnwflist[0])
        #             mnwflist[0][f.fee_category.name] = catgdict
        #             print('marklist3')
                    
        #         else:
                    
        #             print('marklist4')
        #             # tbledict[f.fee_category.name] = catgdict
        #             mnwflist.append(tbledict)
        #             # print(mnwflist[0])
        #             mnwflist[0][f.fee_category.name] = catgdict
        #             print('marklist5')
        #     else:
        #         try:
        #             print("marklisttry")
        #             tbledict = {
        #                             "parameter":"Mark list",
        #                             "Regular":"",
        #                             "Improvement":"",
        #                             "Supplimentary":"",
        #                             "Notional":""
        #                     }
        #             mnwflist[0] = tbledict
        #         except:
        #             print("marklistexcept")
        #             tbledict = {
        #                 "parameter":"Mark list",
        #                 "Regular":"",
        #                 "Improvement":"",
        #                 "Supplimentary":"",
        #                 "Notional":""
        #         }
        #         mnwflist.append(tbledict)
            
            
            
                
                
        # print(tblearr)
        # print('tblelsit is this',tblelsit[0])
        # print(tblelsit[1])
        # print(tblelsit[2])
        # print(mnwflist[0])
        # # print(mnwflist[1])
        # # print(mnwflist[2])
        # print(tblelsit[3])
        
        
       
        
        
        data ={
            # 'Fees':feedef,
            # 'FeeParameterList':FeeParameterList,
        }
        
        return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = data,
            status_code=status.HTTP_200_OK, 
            template_name='fee_defi.html'   
                        )
        
class FeeCreateUpdate(ListAPIView):
    def post(self,request):
        jsondata = request.data
        feeparameterlist = jsondata["course_list"]
        programme_id = request.data.get('programme_id')
        semester_id = request.data.get('semester_id')
        notional_amt = request.data.get('notional_amount')
        # print('notional_amount',notional_amount)
        if notional_amt == '':
            notional_amount = 0
        else :
            notional_amount = request.data.get('notional_amount')

        prgsem = ProgrammeSemester.objects.filter(programme_id = programme_id, semester_id= semester_id).last()
        
        
        NotionalParameter = FeeParameters.objects.filter(name="Notional registration fee").last()
        print("NotionalParameter",NotionalParameter)
        feecatregualr  = FeeCategory.objects.get(name = "Regular")
        feecatimprovement =FeeCategory.objects.get(name = "Improvement")
        feecatsupplimentary = FeeCategory.objects.get(name = "Supplementary")
        feecatnotional = FeeCategory.objects.get(name = "Notional Registration")
        print("feecatnotional",feecatnotional)
        for i in feeparameterlist:
            feeparameter = FeeParameters.objects.filter(name=i.get("parameter")).last()
            if i.get("regular_amount") == '':
                regualar_amount = 0
            else:
                regualar_amount = i.get("regular_amount")
            
            if i.get("regular_cocession") == '':
                regular_cocession = 0
            else:
                regular_cocession = i.get("regular_cocession")

            if i.get("improvement_amount") == '':
                improvement_amount = 0
            else:
                improvement_amount = i.get("improvement_amount")

            if i.get("improvement_cocession") == '':
                improvement_cocession = 0
            else:
                improvement_cocession = i.get("improvement_cocession")

            if i.get("supplimentary_amount") == '':
                supplimentary_amount = 0
            else:
                supplimentary_amount = i.get("supplimentary_amount")

            if i.get("supplimentary_cocession") == '':
                supplimentary_cocession = 0
            else:
                supplimentary_cocession = i.get("supplimentary_cocession")
                
            
            
            try:
                feeregobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = feeparameter.pk , fee_category_id = feecatregualr.pk).last()
                feeregobj.amount = regualar_amount
                feeregobj.fee_concession_amount = regular_cocession
                feeregobj.description = feeparameter.title
                feeregobj.updated_on = timezone.now() 
                feeregobj.updated_by = request.user
                feeregobj.save()
            except:
                feedefintion = FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = feeparameter.pk, fee_category_id = feecatregualr.pk, programme_semester_id = prgsem.pk, amount = regualar_amount, base_currency = "INR", fee_concession_amount = regular_cocession, status_id = 1, created_by_id = request.user.id, description = feeparameter.title)
        
            try:
                feeimpobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = feeparameter.pk , fee_category_id = feecatimprovement.pk).last()
                feeimpobj.amount = improvement_amount
                feeimpobj.fee_concession_amount = improvement_cocession
                feeimpobj.description = feeparameter.title
                feeimpobj.updated_on = timezone.now() 
                feeimpobj.updated_by = request.user
                feeimpobj.save()
            except:
                feedefintion = FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = feeparameter.pk, fee_category_id = feecatimprovement.pk, programme_semester_id = prgsem.pk, amount = improvement_amount, base_currency = "INR", fee_concession_amount = improvement_cocession, status_id = 1, created_by_id = request.user.id,description = feeparameter.title)
                

            try:
                feesupobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = feeparameter.pk , fee_category_id = feecatsupplimentary.pk).last()
                feesupobj.amount = supplimentary_amount
                feesupobj.fee_concession_amount = supplimentary_cocession
                feesupobj.description = feeparameter.title
                feesupobj.updated_on = timezone.now() 
                feesupobj.updated_by = request.user
                feesupobj.save() 
            except:
                feedefintion = FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = feeparameter.pk, fee_category_id = feecatsupplimentary.pk, programme_semester_id = prgsem.pk, amount = supplimentary_amount, base_currency = "INR", fee_concession_amount = supplimentary_cocession, status_id = 1, created_by_id = request.user.id, description = feeparameter.title) 
        
        try:
            feenotobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = NotionalParameter.pk , fee_category_id = feecatnotional.pk).last()
            feenotobj.amount = notional_amount
            feenotobj.description = NotionalParameter.title
            feenotobj.fee_concession_amount = 0
            feenotobj.updated_on = timezone.now() 
            feenotobj.updated_by = request.user
            feenotobj.save()  
        except:
            FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = NotionalParameter.pk, fee_category_id = feecatnotional.pk, programme_semester_id = prgsem.pk, amount = notional_amount, base_currency = "INR", status_id = 1, created_by_id = request.user.id, description = NotionalParameter.title, fee_concession_amount =0 )
                
        
              
        
        return format_response(
            True, 
            FETCH_SUCCESS_MSG, 
            data = {},
            status_code=status.HTTP_200_OK, 
            template_name='fee_defi.html'   
                        )
        
        
class FeePreviewExam(ListAPIView):
    def post(self,request):
        
        pgm_id=request.data.get('programme_id')
        scheme_id=request.data.get('scheme_id')
        sem_id=request.data.get('semester_id')


       
        exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).all()
        try:
            exmprgsem = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).last()
            print('exm_prg_sem is',exam_programme_semester_mapping_obj)
            exmprgstatus = exmprgsem.exam.status.label,
            print(exmprgstatus)
        except:
            exmprgstatus = 'NOT'
        exams=CampExmPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data
        
        data={
            "exams":exams,
            "examstatus":exmprgstatus,
        }
        # data=list(unique_everseen(data))
        print(data)
        return format_response(
        True, 
        FETCH_SUCCESS_MSG, 
        data =data,
        status_code=status.HTTP_200_OK,
        template_name='fee_defi.html'
        )
        
### fee defintion list(view and update fees)        
class FeeDefinitionList(ListAPIView):
    def get(self,request):

        program = Programme.objects.all()
        program = ProgrammeMasterSerializers(program,many=True)
        staffbase=StaffBase.objects.filter(user=request.user).first()           
        staffsection=StaffSection.objects.filter(staff=staffbase)
        
        subsection=[]
        subsection=[subsect.sub_section  for  subsect in staffsection]
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
        
        prgm_type=[]
        for subsectprg in subsectionprg:
            if subsectprg.programme.programme_type not in prgm_type:
                prgm_type.append(subsectprg.programme.programme_type)

        
        program_typ = ProgrammeTypeMasterSerializers(prgm_type,many=True)
        Feeparamters = FeeParameters.objects.all()  

        return format_response(
        True, 
        FETCH_SUCCESS_MSG, 
        data ={"pgm_types":program_typ.data,"fee_params":Feeparamters},
        status_code=status.HTTP_200_OK,
        template_name='fee_defi_list.html'
        
        )

class SemFeeParam(ListAPIView):
    def post(self,request):
        semesters = []
        feeparamlist = []
        prgsemlist = []

        feeregularlist = []
        feeimprovementlist = []
        feesupplimentarylist = []
        feenotionallist = []

        pgm_id=request.data.get('programme_id')
        programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
        feeparameterlist = []
        for sem in programme_semester_obj:
            semdetails = {
                "semId":sem.semester.id,
                "semTitle":sem.semester.title,
            }
            semesters.append(semdetails) 
            prgsemlist.append(sem.semester.id)
        programme_semester_obj = programme_semester_obj.filter(programme_id = pgm_id,semester_id__in =prgsemlist)
        
        programme_semester_obj_list =[]
        for i in programme_semester_obj:
            programme_semester_obj_list.append(i.id)
        
        notional = ['Notional registration fee']
        Feepara = FeeParameters.objects.all().exclude(name__in=notional).order_by('name')  
        for i in Feepara:
            feeparamarr = {
                "id":i.id,
                "name":i.title,
            }
            feeparameterlist.append(feeparamarr)
       
        Feedef = FeeDefinition.objects.filter(programme_semester_id__in = programme_semester_obj_list) 
        feedeflist = []
        for i in Feedef:
            if i.fee_category.name =="Regular":

                feedefreg ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feeregularlist.append(feedefreg)            

        
            if i.fee_category.name =="Improvement":
                feedefimp ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feeimprovementlist.append(feedefimp)      

        
            if i.fee_category.name =="Supplementary":
                feedefsup ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feesupplimentarylist.append(feedefsup)      

            if i.fee_category.name =="Notional Registration" and i.fee_parameter.name == "Notional registration fee":
                feedefnot ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feenotionallist.append(feedefnot)      
        
        # semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data   
        print(prgsemlist)
        data={
                "semesters":semesters,
                "feedeflist":feedeflist,
                "feeparameterlist":feeparameterlist,

                "feeregularlist":feeregularlist,
                "feeimprovementlist":feeimprovementlist,
                "feesupplimentarylist":feesupplimentarylist,
                "feenotionallist":feenotionallist,
            }
        return format_response(
        True, 
        FETCH_SUCCESS_MSG, 
        data =data,
        status_code=status.HTTP_200_OK,
        template_name='fee_defi_list.html'
        
        )


class FeeDefinitionUpdate(ListAPIView):
    def post(self,request):
        pgm_id=request.data.get('programme_id')
        sem_id=request.data.get('semester_id')
        programmesemester = ProgrammeSemester.objects.filter(programme_id = pgm_id, semester_id = sem_id).last()
        
        feeparameterlist = []

        feeregularlist =[]
        feeimprovementlist = []
        feesupplimentarylist = []
        feenotionallist = []

        notional = ['Notional registration fee']
        feecatnotional = FeeCategory.objects.get(name = "Notional Registration")
        notionalfeedef = FeeDefinition.objects.filter(programme_semester= programmesemester,) 
        Feepara = FeeParameters.objects.all().exclude(name__in=notional).order_by('name') 
        Feedef = FeeDefinition.objects.filter(programme_semester= programmesemester)
        # notionalfeeobj = Feedef.objects.filter(fee_category__name = "Notional Registration" , fee_parameter__name = "Notional registration fee")
        # print(notionalfeeobj)
        for i in Feepara:
            feeparamarr = {
                "id":i.id,
                "name":i.title,
            }
            feeparameterlist.append(feeparamarr)
        
        for i in Feedef:
            if i.fee_category.name =="Regular":

                feedefreg ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feeregularlist.append(feedefreg)            

        
            if i.fee_category.name =="Improvement":
                feedefimp ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feeimprovementlist.append(feedefimp)      

            if i.fee_category.name =="Supplementary":
                feedefsup ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feesupplimentarylist.append(feedefsup)      
        
            if i.fee_category.name =="Notional Registration" and i.fee_parameter.name == "Notional registration fee":
                feedefnot ={
                        "semester":i.programme_semester.semester.id,
                        "category":i.fee_category.name,
                        "parameter":i.fee_parameter.name,
                        "amount":i.amount,
                        "concession":i.fee_concession_amount,
                }
                feenotionallist.append(feedefnot)    

        
        try:
            exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesemester).last()
            
            examname = exam_prgm.exam.title
        except:
            exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesemester).last()
            
            examname ='NA'

        data = {"examname":examname,
                "feeparameterlist":feeparameterlist,

                "feeregularlist":feeregularlist,
                "feeimprovementlist":feeimprovementlist,
                "feesupplimentarylist":feesupplimentarylist,
                "feenotionallist":feenotionallist
        }
        return format_response(
        True, 
        FETCH_SUCCESS_MSG, 
        data = data,
        status_code=status.HTTP_200_OK,
        template_name='fee_defi_list.html'
        
        )

class FeeDefinitionUpdateSubmit(ListAPIView):
    def post(self,request):
        pgm_id=request.data.get('programme_id')
        sem_id=request.data.get('semesterid')
        notional_amt=request.data.get('notionalamount')
        if notional_amt == '':
            notional_amount = 0
        else :
            notional_amount = request.data.get('notionalamount')
       
        prgsem = ProgrammeSemester.objects.filter(programme_id = pgm_id, semester_id= sem_id).last()
       
        jsondata = request.data
        feeparameterlist = jsondata["fee_parameter_list"]
        NotionalParameter = FeeParameters.objects.filter(name="Notional registration fee").last()
        feecatregular  = FeeCategory.objects.get(name = "Regular")
        feecatimprovement =FeeCategory.objects.get(name = "Improvement")
        
        feecatsupplimentary = FeeCategory.objects.get(name = "Supplementary")
        feecatnotional = FeeCategory.objects.get(name = "Notional Registration")
        for i in feeparameterlist:
            feeparameter = FeeParameters.objects.filter(name=i.get("parameter")).last()
            if i.get("regular_amount") == '':
                regualar_amount = 0
            else:
                regualar_amount = i.get("regular_amount")

            if i.get("regular_cocession") == '':
                regular_cocession = 0
            else:
                regular_cocession = i.get("regular_cocession")

            if i.get("improvement_amount") == '':
                improvement_amount = 0
            else:
                improvement_amount = i.get("improvement_amount")

            if i.get("improvement_cocession") == '':
                improvement_cocession = 0
            else:    
                improvement_cocession = i.get("improvement_cocession")

            if i.get("supplimentary_amount") == '':
                supplimentary_amount = 0
            else:    
                supplimentary_amount = i.get("supplimentary_amount")
            
            if i.get("supplimentary_cocession") == '':
                supplimentary_cocession = 0
            else:  
                supplimentary_cocession = i.get("supplimentary_cocession")
            
            
            try:
                feeregobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = feeparameter.pk , fee_category_id = feecatregular.pk).last()
                feeregobj.amount = regualar_amount
                feeregobj.fee_concession_amount = regular_cocession
                feeregobj.description = feeparameter.title
                feeregobj.updated_on = timezone.now() 
                feeregobj.updated_by = request.user
                feeregobj.save()
            except:
                feedefintion = FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = feeparameter.pk, fee_category_id = feecatregular.pk, programme_semester_id = prgsem.pk, amount = regualar_amount, base_currency = "INR", fee_concession_amount = regular_cocession, status_id = 1, created_by_id = request.user.id, description = feeparameter.title)
        
            try:
                feeimpobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = feeparameter.pk , fee_category_id = feecatimprovement.pk).last()
                feeimpobj.amount = improvement_amount
                feeimpobj.fee_concession_amount = improvement_cocession
                feeimpobj.description = feeparameter.title
                feeimpobj.updated_on = timezone.now() 
                feeimpobj.updated_by = request.user
                feeimpobj.save()
            except:
                feedefintion = FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = feeparameter.pk, fee_category_id = feecatimprovement.pk, programme_semester_id = prgsem.pk, amount = improvement_amount, base_currency = "INR", fee_concession_amount = improvement_cocession, status_id = 1, created_by_id = request.user.id,description = feeparameter.title)
                

            try:
                feesupobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = feeparameter.pk , fee_category_id = feecatsupplimentary.pk).last()
                feesupobj.amount = supplimentary_amount
                feesupobj.fee_concession_amount = supplimentary_cocession
                feesupobj.description = feeparameter.title
                feesupobj.updated_on = timezone.now() 
                feesupobj.updated_by = request.user
                feesupobj.save() 
            except:
                feedefintion = FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = feeparameter.pk, fee_category_id = feecatsupplimentary.pk, programme_semester_id = prgsem.pk, amount = supplimentary_amount, base_currency = "INR", fee_concession_amount = supplimentary_cocession, status_id = 1, created_by_id = request.user.id, description = feeparameter.title) 
        
        try:
            feenotobj = FeeDefinition.objects.filter(programme_semester_id = prgsem.pk, fee_parameter_id = NotionalParameter.pk , fee_category_id = feecatnotional.pk).last()
            feenotobj.amount = notional_amount
            feenotobj.description = NotionalParameter.title
            feenotobj.fee_concession_amount = 0
            feenotobj.updated_on = timezone.now() 
            feenotobj.updated_by = request.user
            feenotobj.save()  
        except:
            FeeDefinition.objects.create(country_id = 1, region_code = "IN",fee_parameter_id = NotionalParameter.pk, fee_category_id = feecatnotional.pk, programme_semester_id = prgsem.pk, amount = notional_amount, base_currency = "INR", status_id = 1, created_by_id = request.user.id, description = NotionalParameter.title, fee_concession_amount =0 )
        
        # print(jsondata)
        # feeparameterlist = request.data.get('fee_parameter_list')
        # print(feeparameterlist)
        return format_response(
        True, 
        FETCH_SUCCESS_MSG, 
        data = {},
        status_code=status.HTTP_200_OK,
        template_name='fee_defi_list.html'
        
        )        
        