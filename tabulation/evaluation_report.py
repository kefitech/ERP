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


def config_uat(filename=procedure_db, section='postgresql'):
    # create a parser
    parser = ConfigParser()
    # read config file
    parser.read(filename)

    # get section, default to postgresql
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, filename))

    return db
def config(filename=procedure_db, section='postgresql'):
    # create a parser
    parser = ConfigParser()
    # read config file
    parser.read(filename)

    # get section, default to postgresql
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, filename))

    return db


class ProgrammeClassList(ListAPIView):
    def get(self, request):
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
            year = timezone.now().year
            date_list=[]
            date_list.extend([int(year)-1,year,int(year)+1])
            return format_response(True,"success",{"prg_type_ser":prg_type_ser.data,"datelist":date_list},status_code=status.HTTP_200_OK,template_name="evaluation_completion_report.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            programmeobj=Programme.objects.filter(programme_type_id=prg_type).distinct('programme_group')
            programme_group_list=[i.programme_group  for i in programmeobj]
            programme_group_serializer=ProgrammeGroupSerializer(programme_group_list,many=True)

            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="programme_management.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class ProgrammeGroup(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prgtype=jsondata['prgtype']
            programmeobj=Programme.objects.filter(programme_group_id=prggrp,programme_type_id=prgtype).distinct('programme_class')
            programme_class_list=[i.programme_class for i in programmeobj]
            programme_class_serializer=ProgrammeClassSerializer(programme_class_list,many=True)

            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class ProgrammeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.POST.get
            prg_type=jsondata('prg_typ_id')
            prg_group=jsondata('prggrp')
            prg_class=jsondata('prg_class_id')
            programmeobj=Programme.objects.filter(programme_type_id=prg_type,programme_group_id=prg_group,programme_class_id=prg_class)
            programme_serializer=ss(programmeobj,many=True)
            return format_response(True,"success",{"prg":programme_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class SchemeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            print(jsondata)
            prg_id=jsondata['prg_id']
            # prggrp=jsondata['prggrp']
            # prgtype=jsondata['prgtype'],
            # prgclassid=jsondata['prgclassid']

            if prg_id=="All":
                prgm_detail=Programme.objects.filter(programme_class_id=15)
                programmeobj_dd=UniversityRegulationSchemeProgramme.objects.filter(programme__id__in=prgm_detail)
                programmeobj = list({obj.scheme: obj for obj in programmeobj_dd}.values())
            else:
                programmeobj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=prg_id)
            programme_serializer=UniversityRegulationSchemeProgrammeSerializer(programmeobj,many=True)
            return format_response(True,"success",{"prg":programme_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class SemesterList(ListAPIView):
    def post(self, request):
        try:
            # prggrp=request.POST.get('prggrp')
            # prgtype=request.POST.get('prgtype'),
            # prgclassid=request.POST.get('prgclassid')
            programme_id = request.POST.get('prg_id')
            if programme_id =="All":
                prgm_detail=Programme.objects.filter(programme_class_id=15)
                programmeobj_dd=ProgrammeSemester.objects.filter(programme__id__in=prgm_detail)
                sem = list({obj.semester: obj for obj in programmeobj_dd}.values())
            else :              
                sem=ProgrammeSemester.objects.filter(programme=programme_id).order_by('semester')
            sem_list=[i.semester for i in sem]
            sem_ser=SemesterMasterSerializer(sem_list,many=True)
            return format_response(True,"success",data={'semesters':sem_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
class Examlist(ListAPIView):
    def get(self, request):
        try:
            month = request.GET.get('month_id')
            year = request.GET.get('year_id')
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            if prg == 'All' :
                prgdet=Programme.objects.filter(programme_class_id=15)
                examobj=ExamProgrammeSemesterMapping.objects.filter(exam__month=month,exam__year=year,programme_semester__programme__id__in=prgdet,programme_semester__semester=sem)
                # print(examobj,'examobj==>')
                #examobj = list({obj.exam: obj for obj in examobj_id}.values())
            else :
                examobj=ExamProgrammeSemesterMapping.objects.filter(exam__month=month,exam__year=year,programme_semester__programme=prg,programme_semester__semester=sem)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')  

class ExamyearList(ListAPIView):
    def get(self, request):
        try:
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            if prg == 'All' :
                # print('all')
                prgm_detail=Programme.objects.filter(programme_class_id=15)
                examobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme__id__in=prgm_detail,programme_semester__semester=sem)
                # print('examobj===>',examobj)
            else :
                examobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prg,programme_semester__semester=sem)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')  

class Subcamplist(ListAPIView):
    def get(self, request):
        try:
            exam_id = request.GET.get('examid')
            campschcourseobj=CampScheduleCourse.objects.filter(exam_schedule__exam_id=exam_id).distinct('camp_schedule__sub_camp__camp')
            camplist=[i.camp_schedule.sub_camp.camp for i in campschcourseobj]
            campsert_ser=CampMasterSerializers(camplist,many=True)
            return format_response(True,"success",data={'camps':campsert_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
          
class Campcourselist(ListAPIView):
    def get(self, request):
        try:
            subcamp_id = request.GET.get('subcampid')
            exam_id = request.GET.get('examid')
            if subcamp_id!="All":
                campschcourseobj=CampScheduleCourse.objects.filter(camp_schedule__sub_camp__camp_id=subcamp_id,exam_schedule__exam_id=exam_id)
                examschlist=[i.exam_schedule for i in campschcourseobj]
                course_ser=ExaminationScheduleTabulationSerailizer(unique_everseen(examschlist),many=True)
                return format_response(True,"success",data={'courses':course_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    
            else:
                campschcourseobj=CampScheduleCourse.objects.filter(exam_schedule__exam_id=exam_id).distinct('camp_schedule__sub_camp')
                subcamplist=[i.camp_schedule.sub_camp for i in campschcourseobj]
                campschcourseobj=CampScheduleCourse.objects.filter(camp_schedule__sub_camp__in=subcamplist)
                examschlist=[i.exam_schedule for i in campschcourseobj]
                course_ser=ExaminationScheduleTabulationSerailizer(unique_everseen(examschlist),many=True)
                return format_response(True,"success",data={'courses':course_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html') 

class Evaluationtypelist(ListAPIView):
    def get(self, request):
        try:
            evaluation_type=EvaluationType.objects.all()
            evaluation_type_ser=EvaluationTypeSerializer(evaluation_type,many=True)
            return format_response(True,"success",data={'evaluationtype':evaluation_type_ser.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class EvaluationReportFetch(ListAPIView):
    def post(self,request):
        try:
            input_data=(request.data['data_col'])
            params = config()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            cur.execute("CALL uok.evaluation_report_proc(%s,%s);",[Json(input_data),'res'])
            cur2 = conn.cursor('res')
            result = cur2.fetchall()



            return format_response(True,"success",{"evaluation_report":result},status_code=status.HTTP_200_OK,template_name="pass_percentage_analysis.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    




class PassPercentageAnalysis(ListAPIView):
    def get(self, request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first() 
            # print("staffbase",staffbase)          
            staffsection=StaffSection.objects.filter(staff=staffbase)
            # print("staffsection",staffsection)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            # print("subsection",subsection)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            # print("subsectionprg",subsectionprg)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                    # print("prgm_type",prgm_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            # print("prg_type_ser",prg_type_ser)
            return format_response(True,"success",{"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name="result_analysis.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
    def post(self, request):
        try:
            params = config_uat()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            data_col=request.data['data_col']
            # print(data_col,'data')
            # data_col={"programme_type":[7],"programme_group":[4],"programme_class":[5],"programme":[8],"scheme":[1],"semester":[1],"exam_year":["2021"],"exam_month":["November"],"exam_code":["63420101"],"course_type":[1,2],"course":[39,40]}
            cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(data_col),'res'])
            cur2 = conn.cursor('res')
            result = cur2.fetchall()
            # print(result)
            return format_response(True,"success",{"result":[x[0] for x in result]},status_code=status.HTTP_200_OK,template_name="result_analysis.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
class PassPercentageAnalysisPrint(ListAPIView):
    def post(self, request):
        try:
            params = config_uat()
            conn = psycopg2.connect(**params)
            cur = conn.cursor()
            data_col=request.POST.get('data_col')
            json_data=json.loads(data_col)
            
            if json_data['programme_class'] == ['6'] :
                # print('btrch')
                cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(json_data),'res'])
                cur2 = conn.cursor('res')
                result = cur2.fetchall()
                # print(result)
                return format_response(True,"success",{"result":[x[0] for x in result]},status_code=status.HTTP_200_OK,template_name="result_analysis_btech_print.html")
            elif json_data['programme_type'] == ['7'] and json_data['programme_group'] == ['3'] :
                cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(json_data),'res'])
                cur2 = conn.cursor('res')
                result = cur2.fetchall()
                # print(result)
                return format_response(True,"success",{"result":[x[0] for x in result]},status_code=status.HTTP_200_OK,template_name="result_analysis_newgen_ug_print.html")
            elif json_data['programme_type'] == ['8'] and json_data['programme_class'] == ['15'] :
                cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(json_data),'res'])
                cur2 = conn.cursor('res')
                result = cur2.fetchall()
                res = [x[0] for x in result]
                tot_app = 0
                tot_reg = 0
                total_result_without_mod=0
                total_one_mark_pass=0
                total_one_mark_no=0
                total_two_mark=0
                total_two_mark_no=0
                total_three_mark=0
                total_three_mark_no=0
                total_four_mark=0
                total_four_mark_no=0
                total_five_mark=0
                total_five_mark_no=0

                for x in res:
                    tot_app += x['total_appeared']
                    tot_reg += x['total_registered']
                    total_result_without_mod += x['actual_pass']
                    total_one_mark_pass += x['one_mark']
                    total_one_mark_no += x['one_mark_no']
                    total_two_mark += x['two_mark']
                    total_two_mark_no += x['two_mark_no']
                    total_three_mark += x['three_mark']
                    total_three_mark_no += x['three_mark_no']
                    total_four_mark += x['four_mark']
                    total_four_mark_no += x['four_mark_no']
                    total_five_mark += x['five_mark']
                    total_five_mark_no += x['five_mark_no']
                overall_pass = (total_result_without_mod/tot_app)*100
                return format_response(True,"success",{"result":[x[0] for x in result],"total_registerd":tot_reg,"total_appeared":tot_app,"total_result_without_mod":total_result_without_mod,"overall_pass":overall_pass,
                "total_one_mark":total_one_mark_pass,"total_one_mark_no":total_one_mark_no,
                "total_two_mark":total_two_mark,"total_two_mark_no":total_two_mark_no,
                "total_three_mark":total_three_mark,"total_three_mark_no":total_three_mark_no,
                "total_four_mark":total_four_mark,"total_four_mark_no":total_four_mark_no,
                "total_five_mark":total_five_mark,"total_five_mark_no":total_five_mark_no},
                status_code=status.HTTP_200_OK,template_name="result_analysis_print_bed.html")
            elif json_data['programme_type'] == ['8'] and json_data['programme_class'] == ['16'] :
                cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(json_data),'res'])
                cur2 = conn.cursor('res')
                result = cur2.fetchall()
                res = [x[0] for x in result]
                return format_response(True,"success",{"result":[x[0] for x in result]},status_code=status.HTTP_200_OK,template_name="result_analysis_print_MCA.html")
            elif json_data['programme_type'] == ['8'] and (json_data['programme_class'] == ['11'] or json_data['programme_class'] == ['12'] or json_data['programme_class'] == ['13']) :
                cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(json_data),'res'])
                cur2 = conn.cursor('res')
                result = cur2.fetchall()
                # print(result,'reee')
                return format_response(True,"success",{"result":[x[0] for x in result]},status_code=status.HTTP_200_OK,template_name="result_book_print_llb.html")
            else :
                # print(json_data,'jj')
                cur.execute("CALL uok.pass_percentage_analysis_report_proc(%s,%s);",[Json(json_data),'res'])
                cur2 = conn.cursor('res')
                result = cur2.fetchall()
                # print(result,'reee')
                return format_response(True,"success",{"result":[x[0] for x in result]},status_code=status.HTTP_200_OK,template_name="result_analysis_print.html")
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class CourseTypeList(ListAPIView):
    def get(self, request):
        try:
            exam_id=request.GET.get('exam_id')
            coursetypeids=ExaminationSchedule.objects.filter(exam_id=exam_id).\
                values_list('programme_semester_course__course__course_type_id',flat=True)
            course_type_obj=CourseTypeMaster.objects.filter(id__in=coursetypeids)
            course_type_ser=CourseTypeMasterSerializer(course_type_obj,many=True)
            return format_response(True,"success",{"course_type_ser":course_type_ser.data},status_code=status.HTTP_200_OK,template_name="pass_percentage_analysis.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

            
class Courselist(ListAPIView):
    def get(self, request):
        try:
            exam=request.GET.get('exam')
            coursetype=request.GET.get('coursetype')
            if coursetype=="All":
                examschobj=ExaminationSchedule.objects.filter(exam_id=exam,status__label=ACTIVE)            
            else:
                examschobj=ExaminationSchedule.objects.filter(exam_id=exam,programme_semester_course__course__course_type_id=coursetype,status__label=ACTIVE)
            exam_sch_ser=ExaminationScheduleTabulationSerailizer(examschobj,many=True)
            return format_response(True,"success",{"courses":exam_sch_ser.data},status_code=status.HTTP_200_OK,template_name="pass_percentage_analysis.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    


class EvaluationreportList(ListAPIView):
    def get(self, request):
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
            return format_response(True,"success",{"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name="evaluation_completion_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class DisExamCenter(ListAPIView):   
    def post(self,request):
        try:            
            jsondata = request.data
            distinct_id = jsondata['district_id']
            exam_id = jsondata['exam_id']       
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college.id    
                    district_list.append(colg)       
            examcenter=ExaminationCenterExamMapping.objects.filter(exam_id=exam_id)
            collegelist=[i.exam_center.College.id for i in examcenter]
            college_id_newlist=list(set(district_list) & set(collegelist))
            college_list=AffiliatedCollege.objects.filter(id__in=college_id_newlist,district=distinct_id).order_by('code')
            college = CollegeSerializer(college_list,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'college_list':college.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

