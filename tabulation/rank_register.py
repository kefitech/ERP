from modulefinder import packagePathMap
from re import template
from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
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
from iteration_utilities import unique_everseen #for remove dict
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth
from datetime import datetime
from river.utils.exceptions import RiverException  
from rest_framework.generics import ListAPIView
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.pagination import *
from .serializers import *
from datetime import date
from django.db.models import F
logger=logging.getLogger(__name__)
from configparser import ConfigParser
import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser
from django.db.models import Q
from iteration_utilities import unique_everseen
from cryptography.fernet import Fernet
from operator import itemgetter
import math

def round_to_nearest_integer(number):
    if number - int(number) < 0.5:
        return int(number)
    else:
        return int(number) + 1


class RankGenerateview(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='rank_generate.html')
        except Exception as e: 
                    
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')
        
    def post(self, request):
        try:
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype'] 
            pgm=request.data['prgm_id']
            

            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).first()

            if rslt_pblish:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    

             
                # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                # print(schemesyallabus.admission_year)
                # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem] 

                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []

            # for i in colg_batch_prgm_sem:
            
                #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #stud_sem_list=[y.id for y in stud_sem]
                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                grcmrkexmreg = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                grc_mrk = StudentGraceMark.objects.filter(
                    digital_false_no__exam_registration_course__in=grcmrkexmreg,
                    status_id = 1
                ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                grc_mrk_stud_det = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grc_mrk]
                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in grc_mrk_stud_det and i not in failedstudents]

                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]

                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]
                
            
                for x in stud_sem_exam_reg_list:
                    with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                    if with_held is False:
                        serializer_data =StudentRankSerializer(x).data
                        student_list.append(serializer_data)
                new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
                #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
                rank_postion=1
                student_list=[]
                for unique_mark in unique_marks[:3]:
                    for item in new_student_data:
                        #if unique_mark==round_to_nearest_integer(item['mark_details']):
                        if unique_mark==item['mark_details']:
                            final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm) 
                            item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                            student_list.append(item)
                    rank_postion+=1
            
                                              
                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_generate.html')
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='rank_generate.html'
                )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')

class FetchPgrmGroup(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            programmeobj=Programme.objects.filter(programme_type_id=prg_type).distinct('programme_group')
            programme_group_list=[i.programme_group  for i in programmeobj]
            programme_group_serializer=ProgmGrupSerializer(programme_group_list,many=True)

            return format_response(True,"success",data={"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="rank_generate.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')    

        
class ProgrammeFetch(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prgtype=jsondata['prgtype']
            programmeobj=Programme.objects.filter(programme_group_id=prggrp,programme_type_id=prgtype).all()
            prgms = ProgrammeSerializers(programmeobj, many=True).data
            return format_response(
                True,
                PROGRAMME_FETCH_SUCCESS_MSG,
                data={"prg": prgms},
                status_code=status.HTTP_200_OK,
                template_name="rank_generate.html",
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html') 
          
class FetchSchemeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prg_id=jsondata['prg_id']
            programmeobj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=prg_id)
            programme_serializer=UniversityRegulationSchemeProgrammeSerializer(programmeobj,many=True)
            return format_response(True,"success",{"prg":programme_serializer.data},status_code=status.HTTP_200_OK,template_name="rank_generate.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')    

class FetchSemesterList(ListAPIView):
    def post(self, request):
        try:
            programme_id = request.POST.get('prg_id')
            sem=ProgrammeSemester.objects.filter(programme=programme_id).order_by('semester__id')
            sem_list=[i.semester for i in sem]

            sem_ser=SemesterMasterSerializer(sem_list,many=True)
            
            return format_response(True,"success",data={'semesters':sem_ser.data[-1]},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  

class FetchExamyearList(ListAPIView):
    def get(self, request):
        try:
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            examobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prg,programme_semester__semester=sem)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  
        
class FetchExamlist(ListAPIView):
    def get(self, request):
        try:
            month = request.GET.get('month_id')
            year = request.GET.get('year_id')
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            examobj=ExamProgrammeSemesterMapping.objects.filter(exam__month=month,exam__year=year,programme_semester__programme=prg,programme_semester__semester=sem)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  

def find_class(agr_total,gnd_total,pgmtype,pgm):
    per=float(gnd_total)/float(agr_total)*100

    if pgmtype=='8' and pgm in ('20','21','22','23','24'):
        if per >= 75:
            return 'D'
        elif per >= 60 and per < 75:
            return 'I'
        elif per >= 50 and per < 60:
            return 'II'
        else:
            return ''
    elif pgmtype=='8' and pgm=='92':
        if per >= 80:
            return 'D'
        elif per >= 60 and per < 80:
            return 'I'
        elif per >= 50 and per < 60:
            return 'II'
        else:
            return ''
    else:
        if per >= 60.0:
            return "I"
        elif per >= 59 and per <= 50:
            return "II"
        else:
            return ""

class RankGeneratePrint(ListAPIView):

    def post(self, request):
           
            try:
                jsondata=request.data
                exam_id=request.data['exam_id']
                prgm_id=request.data['prgm_id']
                scheme_id=request.data['scheme_id']
                sem_id=request.data['semester_id']
                pgmtype=request.data['pgmtype']
                pgm=request.data['prgm_id']

                rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED).first()

                if rslt_pblish:
                    schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

                  
                    examObj=Examination.objects.filter(id=exam_id).first()
                    month_year = ExamSerializermonthyear(examObj).data    
                    
                    # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                    # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                    # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                    # student_list=[]
                    # for i in colg_batch_prgm_sem:
                    #     stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                    #     stud_sem_list=[y.id for y in stud_sem]
                    schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                    admission_year_list=[i.admission_year for i in schemesyallabus]
                    exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                    exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                    colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                    colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                    student_list=[]
                    student_details_list = []
                    stud_sem_exam_reg_list = []

                # for i in colg_batch_prgm_sem:
                
                    #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                    #stud_sem_list=[y.id for y in stud_sem]
                    stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                    stud_sem_list=[y.id for y in stud_sem]
                    stud_details_list=[y.student_details for y in stud_sem]
                    failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                    failedstudents = [i.student_semester.student_details for i in failedstudents]
                    suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                                ).select_related('student_semester_course__student_semester__student_details'
                                ).distinct('student_semester_course__student_semester__student_details')
                    supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                    grcmrkexmreg = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course__student_semester__student_details__in = stud_details_list ,
                                ).select_related('student_semester_course__student_semester__student_details'
                                ).distinct('student_semester_course__student_semester__student_details')
                    grc_mrk = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__in=grcmrkexmreg,
                        status_id = 1
                    ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                    grc_mrk_stud_det = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grc_mrk]
                    student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in grc_mrk_stud_det and i not in failedstudents] 
            
                    student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                    student_sem_list=[y.id for y in student_sem]
                    exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                    stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]               
                    
                    for x in stud_sem_exam_reg_list:
                        with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                        if with_held is False:
                            serializer_data =StudentRankSerializer(x).data
                            student_list.append(serializer_data)
                    new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True) 
                    #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                    unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
                    rank_postion=1
                    student_list=[]
                    for unique_mark in unique_marks[:3]:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                        rank_postion+=1
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_reg_pg_print.html')
                else:
                    return format_response(
                        False,
                        RES_NOT_PUBLISH_MSG,
                        data={},
                        status_code=status.HTTP_201_CREATED,
                        template_name='rank_generate.html'
                    )
            except Exception as e: 
                         
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')




class RankGenerateTop10(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
        except Exception as e: 
                     
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate_top10.html')
        
    def post(self, request):
        try:
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype']
            pgm=request.data['prgm_id']

            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).first()

            if rslt_pblish:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    
             
                # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                # student_list=[]
                # for i in colg_batch_prgm_sem:
                #     stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #     stud_sem_list=[y.id for y in stud_sem]
                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []

            # for i in colg_batch_prgm_sem:
            
                #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #stud_sem_list=[y.id for y in stud_sem]
                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                grcmrkexmreg = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                grc_mrk = StudentGraceMark.objects.filter(
                    digital_false_no__exam_registration_course__in=grcmrkexmreg,
                    status_id = 1
                ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                grc_mrk_stud_det = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grc_mrk]
                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in grc_mrk_stud_det and i not in failedstudents]
        
                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]               
                
                for x in stud_sem_exam_reg_list:
                    with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                    if with_held is False:
                        serializer_data =StudentRankSerializer(x).data
                        student_list.append(serializer_data)
                new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
                #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)

                rank_postion=1
                student_list=[]
                for unique_mark in unique_marks[:10]:
                    for item in new_student_data:
                        #if unique_mark==round_to_nearest_integer(item['mark_details']):
                        if unique_mark==item['mark_details']:
                            final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                            item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                            student_list.append(item)
                    rank_postion+=1

                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
             
                #return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={'ranklist':new_student_data[:10]},#status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='rank_generate_top10.html'
                )
        except Exception as e: 
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate_top10.html')



class RankGenerateTop10Print(ListAPIView):

    def post(self, request):
        try:
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype']
            pgm=request.data['prgm_id']

            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).first()

            if rslt_pblish:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    
             
                # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                # print(schemesyallabus.admission_year)
                # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                # student_list=[]
                # for i in colg_batch_prgm_sem:
                #     stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #     stud_sem_list=[y.id for y in stud_sem]
                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []

            # for i in colg_batch_prgm_sem:
            
                #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #stud_sem_list=[y.id for y in stud_sem]
                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                failedstudents = StudentSemesterCourse.objects.filter(
                student_semester__student_details__in = stud_details_list,
                status_id = 49
                ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                grcmrkexmreg = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                grc_mrk = StudentGraceMark.objects.filter(
                    digital_false_no__exam_registration_course__in=grcmrkexmreg,
                    status_id = 1
                ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                grc_mrk_stud_det = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grc_mrk]
                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in grc_mrk_stud_det and i not in failedstudents]
           

                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]               
                for x in stud_sem_exam_reg_list:
                    with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                    if with_held is False:
                        serializer_data =StudentRankSerializer(x).data
                        student_list.append(serializer_data)
                new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
                #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)

                rank_postion=1
                student_list=[]
                for unique_mark in unique_marks[:10]:
                    for item in new_student_data:
                        #if unique_mark==round_to_nearest_integer(item['mark_details']):
                        if unique_mark==item['mark_details']:
                            final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                            item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                            student_list.append(item)
                    rank_postion+=1
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_reg_pg_print_top10.html')
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='rank_generate_top10.html'
                )
        except Exception as e: 
                    
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate_top10.html')