from django.utils import timezone
from datetime import datetime, date, timedelta
from django.shortcuts import render
from util.models import *
from django.shortcuts import redirect, render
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
from .serializers import *
import datetime
from iteration_utilities import unique_everseen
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

import psycopg2
from psycopg2.extras import Json
from configparser import ConfigParser

from django.db.models import Count
from django.views.generic import ListView
from itertools import chain

# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
import csv, io
from django.db.models.functions import Substr
from calendar import month_name


#####---------------------------------------------------------------Functions-------------------------------------------------------------------------#####
def get_teacher_service_years(tchr_id, pgm_group_id):
    service_record = TeacherServiceHistory.objects.filter(teacher_id=tchr_id, programme_group_id=pgm_group_id).first()
    if service_record:
        return service_record.service_years, service_record.service_month
    return "NA", "NA"

def get_courses_by_semester(sem):
    return CourseMaster.objects.annotate(
        sem_char=Substr('code', 3, 1)  # Get the third character from the code
    ).filter(
        code__startswith='UK',
        sem_char=str(sem)
    )

def get_teacher_index_card_status(tchr_id):
    tchrindex = TeacherIndexCardStatus.objects.filter(teacher_id=tchr_id).first()
    if tchrindex:
        j_date = tchrindex.date_of_join
        r_date = tchrindex.date_of_relieve
        join_date = j_date.strftime('%d/%m/%Y')
        relieve_date = r_date.strftime('%d/%m/%Y')
        return join_date, relieve_date, tchrindex.subject_category.name
    return "NA", "NA", "NA"

def get_teacher_camp_preference(tchr_id):
    tchrcamp = TeacherCampPreference.objects.filter(college_teacher__teacher__id=tchr_id).first()
    if tchrcamp:
        return tchrcamp.camp.camp_name, tchrcamp.camp.camp_code
    return "NA", "NA"

def get_teacher_department(colgteacher):
    if colgteacher and colgteacher.department:
        return colgteacher.department.title
    return "NA"

def get_ce_approval_status(tchr_id,programme,acad_yr,sem_id):
    ce_approval = ControllerApprovedTeacherList.objects.filter(teacher_id = tchr_id, programme = programme, academic_year_id = acad_yr, semester_id = sem_id).all()
    if ControllerApprovedTeacherList.objects.filter(teacher_id = tchr_id, programme = programme, academic_year_id = acad_yr, semester_id = sem_id).exists():
        for i in ce_approval:
            if i.status_id == CONTROLLER_APPROVED:
                stat = '1'
            elif i.status_id == GENERATED:
                stat = '2'
    else:
        stat = '3'
    return stat

def get_student_count(tcr_cors,yrid,sem):
    try:
        clg = tcr_cors.teacher_prgm.college_programm.college_department.college
        clg_prgm = tcr_cors.teacher_prgm.college_programm
        prg_type = clg_prgm.programme.programme_type.id
        colg_btch_sem = None

        if prg_type == FYUGP:
            colg_btch_sem = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__college_programm__college_department__college = clg, prgm_semester__semester__id = sem).only('id')
            
        else:
            colg_btch_sem = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__college_programm = clg_prgm, prgm_semester__semester__id = sem).only('id')

        studs = StudentSemesterCourse.objects.filter(student_semester__colg_batch_prgm_sem__in = colg_btch_sem, student_semester__student_details__admission_year__id = yrid, prgm_sem_course__course = tcr_cors.colg_batch_cors.prgm_cors_sem.course).all()
        
        student_count = None
        if studs:
            student_count = studs.count()
        else:
            student_count = "NA"

        return student_count
    
    except Exception as e:
        logger.error(e,exc_info=True)
        return "NA"

def get_teacher_profile(usr_id):
    userprofile = UserProfiles.objects.get(user_id=usr_id)
    return userprofile.full_name, userprofile.mobile_number

def format_designations(designations):
    return ", ".join([desig['name'] for desig in designations])

def cs_determinator(usr_id):
    user = User.objects.filter(id = usr_id).first()
    stat = False
    if user.groups.filter(name__in = ['Chief Superintendent']).exists():
        stat = True
    else:
        stat = False

    return stat
#####-------------------------------------------------------------------End------------------------------------------------------------------------------#####

class SectionLevelProgrammeTypeFetch(ListAPIView):
    def get(self, request):
        try:
            prog_type = ProgrammeTypeMaster.objects.filter(code__in = [14,16,20,21,22]).all()
            prg_type = []
            admn_year = AdmissionYearMaster.objects.all().order_by("-admission_year")
            acad_year = []
            for typ in prog_type:
                prg_type.append({"prgtyp_id":typ.id, "prgtyp_title":typ.title, "prgtyp_code":typ.code})
            
            for i in admn_year:
                acad_year.append({"acad_id":i.id, "admission_yr":i.admission_year, "academic_yr":i.academic_year})
            programmetype = list(unique_everseen(prg_type))
            academic_year = list(unique_everseen(acad_year))
            

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programmetype":programmetype, "academic_year":academic_year},status_code=status.HTTP_200_OK,template_name='cors_wise_tcr_report_section.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class ProgrammeTypeFetch(ListAPIView):
    def get(self, request):
        try:
            prog_type = ProgrammeTypeMaster.objects.filter(code__in = [14,16,20,21,22]).all()
            prg_type = []
            for typ in prog_type:
                prg_type.append({"prgtyp_id":typ.id, "prgtyp_title":typ.title, "prgtyp_code":typ.code})

            programmetype = list(unique_everseen(prg_type))

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programmetype":programmetype},status_code=status.HTTP_200_OK,template_name='tchr_cors_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ProgrammeGroupFetch(ListAPIView):
    def get(self,request):
        try:
            prg_type = request.GET.get('prg_type')
            
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prg_grp = []
            for grp in subsectionprg:
                if grp.programme.programme_group not in prg_grp:
                    prg_grp.append(grp.programme.programme_group)

            programme_group_serializer=ProgrammeGroupSerializer(prg_grp,many=True)

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programmegroup":programme_group_serializer.data},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ProgrammeClassFetch(ListAPIView):
    def get(self,request):
        try:
            prg_type = request.GET.get('prg_type')
            prg_grp = request.GET.get('prg_grp')
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type, programme__programme_group_id = prg_grp).order_by('-programme__title')
            prg_class = []
            for cls in subsectionprg:
                if cls.programme.programme_class not in prg_class:
                    prg_class.append(cls.programme.programme_class)

            programme_class_serializer=ProgrammeClassSerializer(prg_class,many=True)

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programmeclass":programme_class_serializer.data},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountProgrammeFetch(ListAPIView):
    def get(self,request):
        try:
            prg_type = request.GET.get('prg_type')
            prg_grp = request.GET.get('prg_grp')
            prg_cls = request.GET.get('prg_cls')

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type, programme__programme_group_id = prg_grp,programme__programme_class_id = prg_cls).order_by('programme__code')
            programme = []
            for prg in subsectionprg:
                if prg.programme not in programme:
                    programme.append(prg.programme)

            programme_serializer = ProgrammeFetchSerializer(programme,many=True)

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"programme":programme_serializer.data},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountSemesterFetch(ListAPIView):
    def get(self,request):
        try:
            prg = request.GET.get('prg')
            prg_sem = ProgrammeSemester.objects.filter(programme_id = prg).all()
            
            semester = []
            for sem in prg_sem:
                semester.append({"prgsem_id":sem.semester.id, "sem_id":sem.semester.title})

            sems = list(unique_everseen(semester))
            
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"semester":sems},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountAcademicYear(ListAPIView):
    def get(self,request):
        try:
            admis_yr = AdmissionYearMaster.objects.all().order_by("-admission_year")
            admissionyr = []
            for adyr in admis_yr:
                admissionyr.append({"yr_id":adyr.id, "acd_yr":adyr.academic_year, "admn_yr":adyr.admission_year})

            admission_year = list(unique_everseen(admissionyr))

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"admission_year":admission_year},status_code=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountCourseList(ListAPIView):
    def post(self,request):
        try:
            prg = int(request.data.get('prg'))
            yrid = int(request.data.get('year_id'))
            sem = int(request.data.get('sem_id'))

            prog = Programme.objects.filter(id = prg).first()
            
            Colg_prgm = CollegeProgramme.objects.filter(programme_id = prg).all()
            clg_prgm = []
            for clgprg in Colg_prgm:
                clg_prgm.append(clgprg.id)

            Teacherhis = TeacherIndexCardStatus.objects.filter(status_id = ACTIVE_STATE).all().order_by("id")
            teacherlist = []
            for tcr in Teacherhis:
                teacherlist.append(tcr.teacher.id)

            Colg_tcr_prgm = CollegeTeacherProgramme.objects.filter(
                college_programm_id__in=clg_prgm,
                college_teacher__teacher__id__in=teacherlist
            ).only('id').order_by("college_teacher__college__code","college_teacher__teacher__id")

            

            # Extract IDs
            colgtcr_prg = [clgtcrprg.id for clgtcrprg in Colg_tcr_prgm]
            print("\njjjsjjjs",Colg_tcr_prgm)

            # Fetch college programme course teacher records
            if prog.programme_type.id == FYUGP:
                courses = get_courses_by_semester(sem)
                
                Colg_tchr_prg_crs = CollegeProgrammeCourseTeacher.objects.filter(
                    teacher_prgm_id__in=colgtcr_prg,
                    academic_year_id=yrid,
                    colg_batch_cors__prgm_cors_sem__course__in = courses
                ).only('id').order_by("teacher_prgm__college_programm__college_department__college__code","teacher_prgm__college_teacher__teacher__id")
                
            else:
                # Fetch college programme course teacher records
                Colg_tchr_prg_crs = CollegeProgrammeCourseTeacher.objects.filter(
                    teacher_prgm_id__in=colgtcr_prg,
                    academic_year_id=yrid,
                    colg_batch_cors__prgm_cors_sem__programme_semester__semester__id=sem
                ).only('id').order_by("teacher_prgm__college_programm__college_department__college__code","teacher_prgm__college_teacher__teacher__id")

            colg_tcr_course = []
            processed_teachers = set()

            
            def fetch_teacher_info(i):
                tchr_id = i.teacher_prgm.college_teacher.teacher.id
                tchr_ug_years, tchr_ug_months = get_teacher_service_years(tchr_id, UG_PGM)
                tchr_pg_years, tchr_pg_months = get_teacher_service_years(tchr_id, PG_PGM)
                tchr_other_years, tchr_other_months = get_teacher_service_years(tchr_id, OTHER)
                tchr_join, tchr_relieve, tchr_subcat = get_teacher_index_card_status(tchr_id)
                tchr_camp, tchr_campcode = get_teacher_camp_preference(tchr_id)
                userprofile = UserProfiles.objects.get(user_id=i.teacher_prgm.college_teacher.teacher.user.id)
                tchr_designation = i.teacher_prgm.college_teacher.teacher.rank.name
                approv_status = get_ce_approval_status(tchr_id,prog,yrid,sem)
                stud_count = get_student_count(i,yrid,sem)
                cs_det = cs_determinator(userprofile.user.id)
                cs_stat = None
                if cs_det == True:
                    cs_stat = "Yes"
                else:
                    cs_stat = "No"

                return {
                    "teacher_id":tchr_id,
                    "colg_name": i.teacher_prgm.college_programm.college_department.college.name,
                    "colg_code": i.teacher_prgm.college_programm.college_department.college.code,
                    "prog_title": i.teacher_prgm.college_programm.programme.title,
                    "prog_code": i.teacher_prgm.college_programm.programme.code,
                    "crs_title": i.colg_batch_cors.prgm_cors_sem.course.title,
                    "crs_code": i.colg_batch_cors.prgm_cors_sem.course.code,
                    "teacher_dept": i.teacher_prgm.college_teacher.department.title,
                    "teacher_name": userprofile.full_name,
                    "teacher_mob": userprofile.mobile_number,
                    "tchr_email": i.teacher_prgm.college_teacher.teacher.user.email,
                    "tchrug_years": tchr_ug_years,
                    "tchrpg_years": tchr_pg_years,
                    "tchrother_years": tchr_other_years,
                    "tchrug_months": tchr_ug_months,
                    "tchrpg_months": tchr_pg_months,
                    "tchrother_months": tchr_other_months,
                    "tchr_camp": tchr_camp,
                    "tchr_campcode": tchr_campcode,
                    "tchr_joindate": tchr_join,
                    "tchr_relievedate": tchr_relieve,
                    "tchr_subcat": tchr_subcat,
                    "tchr_desig":tchr_designation,
                    "approve_status":approv_status,
                    "student_count":stud_count,
                    "cs_stat":cs_stat
                }

            def fetch_minimal_teacher_info(i):
                tchr_id = i.college_teacher.teacher.id
                tchr_ug_years, tchr_ug_months = get_teacher_service_years(tchr_id, UG_PGM)
                tchr_pg_years, tchr_pg_months = get_teacher_service_years(tchr_id, PG_PGM)
                tchr_other_years, tchr_other_months = get_teacher_service_years(tchr_id, OTHER)
                tchr_join, tchr_relieve, tchr_subcat = get_teacher_index_card_status(tchr_id)
                tchr_camp, tchr_campcode = get_teacher_camp_preference(tchr_id)
                colgteacher = CollegeTeacher.objects.filter(teacher_id=tchr_id).first()
                tchrdept = get_teacher_department(colgteacher)
                userprofile = UserProfiles.objects.get(user_id=i.college_teacher.teacher.user.id)
                tchr_designation = i.college_teacher.teacher.rank.name
                approv_status = get_ce_approval_status(tchr_id,prog,yrid,sem)
                cs_det = cs_determinator(userprofile.user.id)
                cs_stat = None
                if cs_det == True:
                    cs_stat = "Yes"
                else:
                    cs_stat = "No"

                return {
                    "teacher_id":tchr_id,
                    "colg_name": i.college_programm.college_department.college.name,
                    "colg_code": i.college_programm.college_department.college.code,
                    "prog_title": i.college_programm.programme.title,
                    "prog_code": i.college_programm.programme.code,
                    "crs_title": "Not Allocated",
                    "crs_code": "NA",
                    "teacher_dept": tchrdept,
                    "teacher_name": userprofile.full_name,
                    "teacher_mob": userprofile.mobile_number,
                    "tchr_email": i.college_teacher.teacher.user.email,
                    "tchrug_years": tchr_ug_years,
                    "tchrpg_years": tchr_pg_years,
                    "tchrother_years": tchr_other_years,
                    "tchrug_months": tchr_ug_months,
                    "tchrpg_months": tchr_pg_months,
                    "tchrother_months": tchr_other_months,
                    "tchr_camp": tchr_camp,
                    "tchr_campcode": tchr_campcode,
                    "tchr_joindate": tchr_join,
                    "tchr_relievedate": tchr_relieve,
                    "tchr_subcat": tchr_subcat,
                    "tchr_desig":tchr_designation,
                    "approve_status":approv_status,
                    "student_count":"NA",
                    "cs_stat":cs_stat
                }

            
            # Combine the detailed and minimal teacher information into one list
            for i in Colg_tchr_prg_crs:
                print("\njuuuauuu",i)
                tchr_id = i.teacher_prgm.college_teacher.teacher.id
                colg_tcr_course.append(fetch_teacher_info(i))
                processed_teachers.add(tchr_id)
            
            
            for i in Colg_tcr_prgm:
                tchr_id = i.college_teacher.teacher.id
                if tchr_id not in processed_teachers:
                    colg_tcr_course.append(fetch_minimal_teacher_info(i))
                    processed_teachers.add(tchr_id)

            # Remove duplicates
            colgtcr_course_data = list(unique_everseen(colg_tcr_course))
            
            
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"Teacher_data":colgtcr_course_data},status_code=status.HTTP_200_OK,template_name='tchr_cors_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountListReport(ListAPIView):
    def post(self,request):
        try:
            prg = int(request.data.get('prg'))
            yrid = int(request.data.get('year_id'))
            sem = int(request.data.get('sem_id'))
            tcr_ids = request.data.get('tchr_list')
            list_prg=json.loads(tcr_ids)
            tchr_id=list_prg.get('id')

            Prog = Programme.objects.filter(id = prg).first()
            programme_name = Prog.title
            programme_code = Prog.code

            Sem = SemesterMaster.objects.filter(id = sem).first()
            semester = Sem.title

            academic_year = AdmissionYearMaster.objects.filter(id = yrid).first()
            acad_year = academic_year.academic_year
            admn_year = academic_year.admission_year

            Colg_prgm = CollegeProgramme.objects.filter(programme_id = prg).all()
            clg_prgm = []
            for clgprg in Colg_prgm:
                clg_prgm.append(clgprg.id)

            Colg_tcr_prgm = CollegeTeacherProgramme.objects.filter(
                college_programm_id__in=clg_prgm,
                college_teacher__teacher__id__in=tchr_id
            ).order_by("college_teacher__college__code","college_teacher__teacher__id")

            # Extract IDs
            colgtcr_prg = [clgtcrprg.id for clgtcrprg in Colg_tcr_prgm]

            Colg_tchr_prg_crs = None

            if Prog.programme_type.id == FYUGP:
                courses = get_courses_by_semester(sem)
               
                Colg_tchr_prg_crs = CollegeProgrammeCourseTeacher.objects.filter(
                    teacher_prgm_id__in=colgtcr_prg,
                    academic_year_id=yrid,
                    colg_batch_cors__prgm_cors_sem__course__in = courses
                ).only('id').order_by("teacher_prgm__college_programm__college_department__college__code","teacher_prgm__college_teacher__teacher__id")
                
            else:
                # Fetch college programme course teacher records
                Colg_tchr_prg_crs = CollegeProgrammeCourseTeacher.objects.filter(
                    teacher_prgm_id__in=colgtcr_prg,
                    academic_year_id=yrid,
                    colg_batch_cors__prgm_cors_sem__programme_semester__semester__id=sem
                ).only('id').order_by("teacher_prgm__college_programm__college_department__college__code","teacher_prgm__college_teacher__teacher__id")

            colg_tcr_course = []
            processed_teachers = set()

            
            def fetch_teacher_info(i):
                tchr_id = i.teacher_prgm.college_teacher.teacher.id
                tchr_ug_years, tchr_ug_months = get_teacher_service_years(tchr_id, UG_PGM)
                tchr_pg_years, tchr_pg_months = get_teacher_service_years(tchr_id, PG_PGM)
                tchr_other_years, tchr_other_months = get_teacher_service_years(tchr_id, OTHER)
                tchr_join, tchr_relieve, tchr_subcat = get_teacher_index_card_status(tchr_id)
                tchr_camp, tchr_campcode = get_teacher_camp_preference(tchr_id)
                userprofile = UserProfiles.objects.get(user_id=i.teacher_prgm.college_teacher.teacher.user.id)
                tchr_designation = i.teacher_prgm.college_teacher.teacher.rank.name
                approv_status = get_ce_approval_status(tchr_id,Prog,yrid,sem)
                stud_count = get_student_count(i,yrid,sem)
                cs_det = cs_determinator(userprofile.user.id)
                cs_stat = None
                if cs_det == True:
                    cs_stat = "Yes"
                else:
                    cs_stat = "No"

                return {
                    "teacher_id":tchr_id,
                    "colg_name": i.teacher_prgm.college_programm.college_department.college.name,
                    "colg_code": i.teacher_prgm.college_programm.college_department.college.code,
                    "prog_title": i.teacher_prgm.college_programm.programme.title,
                    "prog_code": i.teacher_prgm.college_programm.programme.code,
                    "crs_title": i.colg_batch_cors.prgm_cors_sem.course.title,
                    "crs_code": i.colg_batch_cors.prgm_cors_sem.course.code,
                    "teacher_dept": i.teacher_prgm.college_teacher.department.title,
                    "teacher_name": userprofile.full_name,
                    "teacher_mob": userprofile.mobile_number,
                    "tchr_email": i.teacher_prgm.college_teacher.teacher.user.email,
                    "tchrug_years": tchr_ug_years,
                    "tchrpg_years": tchr_pg_years,
                    "tchrother_years": tchr_other_years,
                    "tchrug_months": tchr_ug_months,
                    "tchrpg_months": tchr_pg_months,
                    "tchrother_months": tchr_other_months,
                    "tchr_camp": tchr_camp,
                    "tchr_campcode": tchr_campcode,
                    "tchr_joindate": tchr_join,
                    "tchr_relievedate": tchr_relieve,
                    "tchr_subcat": tchr_subcat,
                    "tchr_desig":tchr_designation,
                    "approve_status":approv_status,
                    "student_count":stud_count,
                    "cs_stat":cs_stat
                }

            def fetch_minimal_teacher_info(i):
                tchr_id = i.college_teacher.teacher.id
                tchr_ug_years, tchr_ug_months = get_teacher_service_years(tchr_id, UG_PGM)
                tchr_pg_years, tchr_pg_months = get_teacher_service_years(tchr_id, PG_PGM)
                tchr_other_years, tchr_other_months = get_teacher_service_years(tchr_id, OTHER)
                tchr_join, tchr_relieve, tchr_subcat = get_teacher_index_card_status(tchr_id)
                tchr_camp, tchr_campcode = get_teacher_camp_preference(tchr_id)
                colgteacher = CollegeTeacher.objects.filter(teacher_id=tchr_id).first()
                tchrdept = get_teacher_department(colgteacher)
                userprofile = UserProfiles.objects.get(user_id=i.college_teacher.teacher.user.id)
                tchr_designation = i.college_teacher.teacher.rank.name
                approv_status = get_ce_approval_status(tchr_id,Prog,yrid,sem)
                cs_det = cs_determinator(userprofile.user.id)
                cs_stat = None
                if cs_det == True:
                    cs_stat = "Yes"
                else:
                    cs_stat = "No"

                return {
                    "teacher_id":tchr_id,
                    "colg_name": i.college_programm.college_department.college.name,
                    "colg_code": i.college_programm.college_department.college.code,
                    "prog_title": i.college_programm.programme.title,
                    "prog_code": i.college_programm.programme.code,
                    "crs_title": "Not Allocated",
                    "crs_code": "NA",
                    "teacher_dept": tchrdept,
                    "teacher_name": userprofile.full_name,
                    "teacher_mob": userprofile.mobile_number,
                    "tchr_email": i.college_teacher.teacher.user.email,
                    "tchrug_years": tchr_ug_years,
                    "tchrpg_years": tchr_pg_years,
                    "tchrother_years": tchr_other_years,
                    "tchrug_months": tchr_ug_months,
                    "tchrpg_months": tchr_pg_months,
                    "tchrother_months": tchr_other_months,
                    "tchr_camp": tchr_camp,
                    "tchr_campcode": tchr_campcode,
                    "tchr_joindate": tchr_join,
                    "tchr_relievedate": tchr_relieve,
                    "tchr_subcat": tchr_subcat,
                    "tchr_desig":tchr_designation,
                    "approve_status":approv_status,
                    "student_count":"NA",
                    "cs_stat":cs_stat
                }

            # Combine the detailed and minimal teacher information into one list
            for i in Colg_tchr_prg_crs:
                tchr_id = i.teacher_prgm.college_teacher.teacher.id
                colg_tcr_course.append(fetch_teacher_info(i))
                processed_teachers.add(tchr_id)

            

            for i in Colg_tcr_prgm:
                tchr_id = i.college_teacher.teacher.id
                if tchr_id not in processed_teachers:
                    colg_tcr_course.append(fetch_minimal_teacher_info(i))
                    processed_teachers.add(tchr_id)

            # Remove duplicates
            ce_report_data = list(unique_everseen(colg_tcr_course))
            
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={"Teacher_data":ce_report_data, "prog_name":programme_name, "prog_code":programme_code, "semester":semester, "acad_year":acad_year, "admn_year":admn_year},status_code=status.HTTP_200_OK,template_name='tchr_cors_list.html')


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountListCEApproval(ListAPIView):
    def post(self,request):
        try:
            updated_by = request.user
            updated_on = timezone.now()
            prg = int(request.data.get('prg'))
            yrid = int(request.data.get('year_id'))
            sem = int(request.data.get('sem_id'))
            tcr_ids = request.data.get('tchr_list')
            list_prg=json.loads(tcr_ids)
            tchr_id=list_prg.get('id')

            unique_teacher_ids = []
            for i in tchr_id:
                x = int(i)
                if x not in unique_teacher_ids:
                    unique_teacher_ids.append(x)
            
            Colg_prgm = CollegeProgramme.objects.filter(programme_id = prg).all()
            clg_prgm = []
            for i in Colg_prgm:
                clg_prgm.append(i.id)


            for i in unique_teacher_ids:
                Colg_tcr_prgm = CollegeTeacherProgramme.objects.filter(college_programm_id__in=clg_prgm,college_teacher__teacher__id=i).all()
                for clg_tcr_prg in Colg_tcr_prgm:
                    if clg_tcr_prg:
                        colgtcr_prg = clg_tcr_prg.id
                        Colg_tchr_prg_crs = CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm_id=colgtcr_prg, academic_year_id=yrid,colg_batch_cors__prgm_cors_sem__programme_semester__semester__id=sem).all()
                        
                        if CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm_id=colgtcr_prg, academic_year_id=yrid,colg_batch_cors__prgm_cors_sem__programme_semester__semester__id=sem).exists():
                            for j in Colg_tchr_prg_crs:
                                course = j.colg_batch_cors.prgm_cors_sem.course.id
                                ControllerApprovedTeacherList.objects.create(academic_year_id = yrid, 
                                                                            semester_id = sem, 
                                                                            teacher_id = i,
                                                                            course_allocated_id = course,
                                                                            created_by = updated_by,
                                                                            programme_id = prg,
                                                                            created_on = timezone.now(),
                                                                            status_id = CONTROLLER_APPROVED,
                                                                            comments = "Controller Approved!")
                        else:
                            ControllerApprovedTeacherList.objects.create(academic_year_id = yrid, 
                                                                        semester_id = sem, 
                                                                        teacher_id = i,
                                                                        course_allocated_id = None,
                                                                        created_by = updated_by,
                                                                        programme_id = prg,
                                                                        created_on = timezone.now(),
                                                                        status_id = CONTROLLER_APPROVED,
                                                                        comments = "Controller Approved!")    

            return format_response(True,CE_APPROVAL_COMPLETED,{},status_code=status.HTTP_200_OK,template_name='tchr_cors_list.html')
                
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountApprovedFinalReport(ListAPIView):
    def post(self,request):
        try:
            prg = int(request.data.get('prg'))
            acad_year = int(request.data.get('year_id'))
            semester = int(request.data.get('sem_id'))
            tcr_ids = request.data.get('tchr_list')
            list_prg=json.loads(tcr_ids)
            tchr_id=list_prg.get('id')

            programme = Programme.objects.filter(id = prg).first()
            prog_name = programme.title
            prog_code = programme.code

            Sem = SemesterMaster.objects.filter(id = semester).first()
            semes = Sem.title

            academic_year = AdmissionYearMaster.objects.filter(id = acad_year).first()
            aca_year = academic_year.academic_year
            admn_year = academic_year.admission_year

            ce_teacher = ControllerApprovedTeacherList.objects.filter(teacher_id__in = tchr_id, status_id = CONTROLLER_APPROVED).only('id')

            teacher_data = ControllerApprovedTeacherListSerializer(ce_teacher,many=True).data

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,{"Teacher_data":teacher_data, "prg_name":prog_name, "prg_code":prog_code, "semester":semes, "acad_year":aca_year,"admn_year":admn_year},status_code=status.HTTP_200_OK,template_name='tchr_cors_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

        
class TeacherCountFinalApprovedListSectionView(ListAPIView):
    def post(self,request):
        try:
            prgm_id = int(request.data.get('prg'))
            acad_year = int(request.data.get('year_id'))
            semester = int(request.data.get('sem_id'))

            programme = Programme.objects.filter(id = prgm_id).first()
            prog_name = programme.title
            prog_code = programme.code

            Sem = SemesterMaster.objects.filter(id = semester).first()
            semes = Sem.title

            academic_year = AdmissionYearMaster.objects.filter(id = acad_year).first()
            aca_year = academic_year.academic_year
            admn_year = academic_year.admission_year

            

            ce_teacher = ControllerApprovedTeacherList.objects.filter(programme_id = prgm_id, academic_year_id = acad_year, semester_id = semester, status_id__in = [CONTROLLER_APPROVED,GENERATED]).all()

            print("\nce_teacher",ce_teacher)

            teacher_data = ControllerApprovedTeacherListSerializer(ce_teacher,many=True).data

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,{"Teacher_data":teacher_data, "prg_name":prog_name, "prg_code":prog_code, "semester":semes, "acad_year":aca_year,"admn_year":admn_year},status_code=status.HTTP_200_OK,template_name='cors_wise_tcr_report_section.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountFinalApprovedSectionView(ListAPIView):
    def post(self,request):
        try:
            prgm_id = int(request.data.get('prg'))
            acad_year = int(request.data.get('year_id'))
            semester = int(request.data.get('sem_id'))
            tcr_ids = request.data.get('tchr_list')
            list_prg=json.loads(tcr_ids)
            tchr_id=list_prg.get('id')

            programme = Programme.objects.filter(id = prgm_id).first()
            prog_name = programme.title
            prog_code = programme.code

            Sem = SemesterMaster.objects.filter(id = semester).first()
            semes = Sem.title

            academic_year = AdmissionYearMaster.objects.filter(id = acad_year).first()
            aca_year = academic_year.academic_year
            admn_year = academic_year.admission_year

            ce_teacher = ControllerApprovedTeacherList.objects.filter(id__in = tchr_id,semester_id = semester).all()

            teacher_data = ControllerApprovedTeacherListSerializer(ce_teacher,many=True).data

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,{"Teacher_data":teacher_data, "prg_name":prog_name, "prg_code":prog_code, "semester":semes, "acad_year":aca_year,"admn_year":admn_year},status_code=status.HTTP_200_OK,template_name='cors_wise_tcr_report_section.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountReportGenerate(ListAPIView):
    def post(self,request):
        try:
            updated_by = request.user
            updated_on = timezone.now()
            prgm_id = int(request.data.get('prg'))
            acad_year = int(request.data.get('year_id'))
            semester = int(request.data.get('sem_id'))
            tcr_ids = request.data.get('tchr_list')
            list_prg=json.loads(tcr_ids)
            tchr_id=list_prg.get('id')

            programme = Programme.objects.filter(id = prgm_id).first()
            prog_name = programme.title
            prog_code = programme.code

            Sem = SemesterMaster.objects.filter(id = semester).first()
            semes = Sem.title

            academic_year = AdmissionYearMaster.objects.filter(id = acad_year).first()
            aca_year = academic_year.academic_year
            admn_year = academic_year.admission_year

            for i in tchr_id:
                
                ce_teacher = ControllerApprovedTeacherList.objects.filter(id = i,semester_id = semester).first()
                
                tcr = ce_teacher.teacher_id
                    
                ControllerApprovedTeacherList.objects.filter(id = i,semester_id = semester).update(status_id = GENERATED,
                    updated_on = updated_on,
                    updated_by = updated_by)
                    
            return format_response(True,TEACHER_LIST_GENERATED,{},status_code=status.HTTP_200_OK,template_name='cors_wise_tcr_report_section.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class TeacherCountGeneratedReport(ListAPIView):
    def post(self,request):
        try:
            prgm_id = int(request.data.get('prg'))
            acad_year = int(request.data.get('year_id'))
            semester = int(request.data.get('sem_id'))
            tcr_ids = request.data.get('tchr_list')
            list_prg=json.loads(tcr_ids)
            tchr_id=list_prg.get('id')

            programme = Programme.objects.filter(id = prgm_id).first()
            prog_name = programme.title
            prog_code = programme.code

            Sem = SemesterMaster.objects.filter(id = semester).first()
            semes = Sem.title

            academic_year = AdmissionYearMaster.objects.filter(id = acad_year).first()
            aca_year = academic_year.academic_year
            admn_year = academic_year.admission_year

            ce_teacher = ControllerApprovedTeacherList.objects.filter(id__in = tchr_id, status_id = GENERATED).all()

            teacher_data = ControllerApprovedTeacherListSerializer(ce_teacher,many=True).data

            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,{"Teacher_data":teacher_data, "prg_name":prog_name, "prg_code":prog_code, "semester":semes, "acad_year":aca_year,"admn_year":admn_year},status_code=status.HTTP_200_OK,template_name='cors_wise_tcr_report_section.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class YearlyTeacherTransferReport(ListAPIView):
    def post(self,request):
        try:
            acad_yr = request.data['acad_year']
            month = request.data['month']
            adm_yr =  AdmissionYearMaster.objects.filter(id = acad_yr).first()
            year = adm_yr.admission_year
            if month !="":
                transfers = TeacherTransferRequest.objects.filter(created_on__year=year, created_on__month = int(month)).order_by("-created_on")
                trans = transfers.first()
                mnth = trans.created_on.month
                mon_name = month_name[mnth]
            else:
                transfers = TeacherTransferRequest.objects.filter(created_on__year=year).order_by("-created_on")
                mon_name = "Not provided"
            year_transfers = YearlyTransferSerializer(transfers,many=True).data

            return format_response(True,"success",data={"transfers":year_transfers, "year":year, "month_name":mon_name},status_code=status.HTTP_200_OK,template_name='cors_wise_tcr_report_section.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
#####=========================================================== Index Card List =====================================================================#####
        
class ProfileUpdateListAcademicYear(ListAPIView):
    def get(self,request):
        try:
            acad_year = AdmissionYearMaster.objects.all().order_by("-admission_year")
            acad_yr = []
            for i in acad_year:
                acad_yr.append({"acad_id":i.id, "academic_year":i.academic_year, "admission_year":i.admission_year})

            academic_yr = list(unique_everseen(acad_yr))

            user1 = request.user
            user_group = user1.groups.filter(name__in = ["Section Officer(SLCM)"])
            access_status = False
            if user_group:
                access_status = True
            else:
                access_status = False

            return format_response(True,"success",data={"academic_year":academic_yr, "access_status":access_status},status_code=status.HTTP_200_OK,template_name='colg_index_card_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ProfileUpdateListTerm(ListAPIView):
    def post(self,request):
        try:
            acad_yr = request.data['acad_year']
            period = TeacherProfileUpdatePeriod.objects.filter(academic_year_id = acad_yr, status_id = ACTIVE_STATE).all()
            trm = []
            for i in period:
                trm.append(i.term.id)

            course_term = CourseTermMaster.objects.filter(id__in = trm).all()
            
            term = CourseTermCodeSerializer(course_term,many=True).data

            return format_response(True,"success",data={"term":term},status_code=status.HTTP_200_OK,template_name='colg_index_card_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
        
class ProfileUpdateListDistrict(ListAPIView):
    def post(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()

            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college
                    # colg_addr = CollegeAddress.objects.filter(college=colg).first()
                    if colg.district.id==15:
                        continue
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='colg_index_card_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class ProfileUpdateListCollege(ListAPIView):
    def post(self,request):
        try:           
            jsondata = request.POST.get
            distinct_id = jsondata('district_id')       
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college.id
                    
                    district_list.append(colg)       
            
            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district=distinct_id).order_by('code')
     
            # college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
            college = CollegeSerializer(college_list,many=True)
            
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'college_list':college.data},status_code=status.HTTP_200_OK,template_name="colg_index_card_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class ProfileUpdateListTeachers(ListAPIView):
    def post(self,request):
        try:
            acad_yr = request.data['acad_year']
            term_id = request.data['term']
            value = request.data['value']
            colg_id = request.data['col_id']

            update_period = TeacherProfileUpdatePeriod.objects.filter(academic_year_id = acad_yr, term_id = term_id, status_id__in = [ACTIVE_STATE]).first()
            colg_tchrs = CollegeTeacher.objects.filter(college_id = colg_id, status_id = ACTIVE_STATE).all()
            coltcr = colg_tchrs.values_list('teacher_id', flat=True).distinct()
            tcr_index = []
            tcr_updated = []
            tcr_ntupdate = []
            tcr_approved = []

            for i in coltcr:
                tcr_index.append(i)
                index_teachers = TeacherIndexCardStatus.objects.filter(teacher_id = i, status_id__in = [PENDING_STATE,ACTIVE_STATE]).first()
                
                if index_teachers:
                    up_date = index_teachers.updated_on.date() if index_teachers.updated_on else index_teachers.created_on.date()
                    is_active = index_teachers.status_id == ACTIVE_STATE
                else:
                    collg_tcrs = CollegeTeacher.objects.filter(teacher_id = i).first()
                    up_date = collg_tcrs.created_on.date()
                    is_active = False

            
                if update_period.start_date <= up_date <= update_period.end_date:
                    if not is_active:
                        tcr_updated.append(i)
                    else:
                        tcr_approved.append(i)
                else:
                    tcr_ntupdate.append(i)
            
            updated_list = ""
            if value == "1":
                colg_tcr = CollegeTeacher.objects.filter(teacher_id__in = tcr_ntupdate).all()
            elif value == "2":
                colg_tcr = CollegeTeacher.objects.filter(teacher_id__in = tcr_updated).all()
            elif value == "3":
                colg_tcr = CollegeTeacher.objects.filter(teacher_id__in = tcr_approved).all()
            else:
                colg_tcr = CollegeTeacher.objects.filter(teacher_id__in = tcr_index).all()
                
            updated_list = TeacherIndexSerializer(colg_tcr,many=True, context={'update_period': update_period}).data

            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'updated_list':updated_list},status_code=status.HTTP_200_OK,template_name="colg_index_card_list.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherPreferredCamp(ListAPIView):
    def post(self,request):
        try:
            user = User.objects.filter(Q(username=request.data['user']) | Q(email=request.data['user'])).first()
            
            teacher_profl = UserProfiles.objects.filter(user=user).first()
            teacher_name = teacher_profl.full_name
            teacher = TeacherBase.objects.filter(user=user).first()
            colg_teacher = CollegeTeacher.objects.filter(teacher = teacher).first()
            college_name = colg_teacher.college.name
            college_code = colg_teacher.college.code
            tchr_dept = colg_teacher.department.title

            first_name = user.first_name
            last_name = user.last_name
            user_email = user.email

            benf_id = None

            if teacher.beneficiary_id:
                benf_id = teacher.beneficiary_id
            else:
                benf_id = ""

            teacher_camp = TeacherCampPreference.objects.filter(college_teacher = colg_teacher).first()
            camps = CampMaster.objects.all()
            cmp = []
            for i in camps:
                cmp.append({"camp_id":i.id, "camp_name":i.camp_name, "camp_code":i.camp_code})

            camp = list(unique_everseen(cmp))
            teacher_id = teacher.id

            camp_name = teacher_camp.camp.camp_name
            camp_code = teacher_camp.camp.camp_code

            preffered_camp = camp_name +" ("+camp_code+")"
            college = college_name +" ("+college_code+")"

            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'teacher_name':teacher_name,'preferred_camp':preffered_camp, 'college':college,"camp":camp, "tchr_id":teacher_id, "first_name":first_name, "last_name":last_name, "user_email":user_email, "department":tchr_dept, "benficiary_id":benf_id},status_code=status.HTTP_200_OK,template_name="colg_index_card_list.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherPreferredCampChange(ListAPIView):
    def post(self,request):
        try:
            camp_id = request.data['camp']
            tchr_id = request.data['tcr_id']
            colg_tcr = CollegeTeacher.objects.filter(teacher_id = tchr_id).first()
            TeacherCampPreference.objects.filter(college_teacher= colg_tcr).update(camp_id = camp_id,
                                                                                   updated_by = request.user,
                                                                                   updated_on = timezone.now())

            return format_response(True,TEACHER_CAMP_ALLOCATED,{},status_code=status.HTTP_200_OK,template_name="colg_index_card_list.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class TeacherProfileChange(ListAPIView):
    def post(self,request):
        try:
            tchr_id = request.data['tcr_id']
            first_name = request.data.get('first_nm')
            last_name = request.data.get('last_nm')
            benef_id = request.data.get('benf_id')
            fullname = f"{first_name} {last_name}"
            teacher = TeacherBase.objects.filter(id = tchr_id).first()
            if benef_id != "":
                TeacherBase.objects.filter(id = tchr_id).update(beneficiary_id = benef_id, updated_by = request.user, updated_on = timezone.now())
                User.objects.filter(id = teacher.user.id).update(username = benef_id)

            if first_name != "" or last_name != "":
                User.objects.filter(id = teacher.user.id).update(first_name = first_name, last_name = last_name)
                UserProfiles.objects.filter(user = teacher.user).update(full_name = fullname, updated_by = request.user, updated_on = timezone.now())
    
            return format_response(True,TEACHER_DETAILS_CHANGED,{},status_code=status.HTTP_200_OK,template_name="colg_index_card_list.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class CollegeDepartmentWiseReport(ListAPIView):
    def get(self,request):
        try:
            districts = District.objects.all()
            dist = []
            for i in districts:
                dist.append({"district_code":i.code, "district":i.title, "dist_id":i.id})

            district = list(unique_everseen(dist, key=lambda x: tuple(x.items())))
            academic_year = AdmissionYearMaster.objects.all().order_by("-admission_year")
            
            acad_yr = []
            for adm in academic_year:
                acad_yr.append({"acad_yr":adm.academic_year, "admn_year":adm.admission_year, "adm_id":adm.id})
            academic_year = list(unique_everseen(acad_yr, key=lambda x: tuple(x.items())))

            return format_response(True,"success",data={'acad_year':academic_year,'district':district},status_code=status.HTTP_200_OK,template_name="colg_wise_teacher_report.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class DistrictwiseCollege(ListAPIView):
    def post(self, request):
        try:
            dist_id = request.data['district_id']

            college = AffiliatedCollege.objects.filter(district_id = dist_id).all().order_by("code")
            colg = []
            for clg in college:
                colg.append({"college_id":clg.id, "college_code":clg.code, "college_name":clg.name})

            college_list = unique_everseen(colg)

            return format_response(True,"success",data={'college_list':college_list},status_code=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class CollegeLevelDepartments(ListAPIView):
    def post(self,request):
        try:
            college_id = request.data['college_id']

            colg_dept = CollegeDepartment.objects.filter(college_id = college_id).all().order_by("department__code")
            no_dept = UniversityDepartmentMaster.objects.filter(code = "000").first()

            depts = []
            if no_dept:
                depts.append({"dept_id":no_dept.id, "dept_code":no_dept.code, "dept_title":no_dept.title})
            for dep in colg_dept:
                depts.append({"dept_id":dep.department.id, "dept_code":dep.department.code, "dept_title":dep.department.title})

            departments = unique_everseen(depts)
            

            return format_response(True,"success",data={'departments':departments},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
class DepartmentLevelTeachers(ListAPIView):
    def post(self, request):
        try:
            college_id = request.data['college']
            dept_id = request.data['dept']
            acad_yr = request.data['acad_yr']

            tcr_details = None
            department = None
            college = AffiliatedCollege.objects.filter(id = college_id).first()
            college_det = college.name+" ("+college.code+")"

            acad_year = AdmissionYearMaster.objects.filter(id = acad_yr).first()
            academic_year = acad_year.academic_year+" ("+str(acad_year.admission_year)+")"

            tr_ids = CollegeTeacher.objects.filter(college=college).values_list('teacher', flat=True)
            transfer_ids = TeacherTransferRequest.objects.filter(
                teacher__in=tr_ids, status_id=ACTIVE_STATE
            ).values_list('teacher__id', flat=True)

            filters = {'college_id': college_id}
            department = "All Departments"

            if dept_id != "NA":
                filters['department_id'] = dept_id
                department_obj = UniversityDepartmentMaster.objects.filter(id=dept_id).first()
                department = department_obj.title if department_obj else "Unknown"

            colg_tcr = CollegeTeacher.objects.filter(**filters).exclude(teacher__id__in=transfer_ids).order_by("department__code")
            tcr_details = CollegeDepartmentTeacherListSerializer(colg_tcr, context={"academic_year": acad_year}, many=True).data

            return format_response(True,"success",data={'tcr_details':tcr_details, 'college':college_det, 'department':department, 'academic_year':academic_year},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


            


        

        




