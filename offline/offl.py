import ast
#from asyncio.windows_events import NULL
import string
#from tkinter import Label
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
from datetime import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
import json
import pandas
from rest_framework.parsers import MultiPartParser
import csv, io
from django.shortcuts import render
from django import forms
from django.contrib.auth.models import User,Group

from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
from .serializers import *
from datetime import datetime,date
logger=logging.getLogger(__name__)
from django.contrib import messages

class OfflineLoad(APIView):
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
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK,template_name='offline_registration_new.html')
        except Exception as e:
            #print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')

class Programmesgrp(ListAPIView):
    def post(self,request):
        try:
            pgm_type=request.data.get('programme_type_id')

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=pgm_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:

                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            program_group_data =  ProgrammeGroupMasterSerializers(prgm_grp,many=True).data

            data={
                "pgm_groups":program_group_data,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
            )
        except Exception as e:
            #print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')

class ProgrammeGroupPrgcls(ListAPIView):
    def post(self,request):
        try:
            pgm_grp_id=request.data.get('programme_group_id')
            pgm_typ_id=request.data.get('programme_type_id')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=pgm_typ_id,programme__programme_group_id=pgm_grp_id).order_by('-programme__title')
            prgm_class=[]
            for subsectprg in subsectionprg:
                 if subsectprg.programme.programme_class not in prgm_class:
                     prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassMasterSerializers(prgm_class,many=True).data

            data={
                "pgm_classes":programme_class_serializer,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
            )
        except Exception as e:
            #print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')

class AllProgramme(ListAPIView):
    def post(self,request):
        try:

            pgm_grp_id=request.data.get('programme_group_id')
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_class_id=request.data.get('programme_class_id')
            programme_obj=Programme.objects.filter(programme_class_id=pgm_class_id,programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).all()
            programmes=ProgrammeSerializers(programme_obj,many=True).data

            data={
                "programmes":programmes
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            #print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')

class AllSchemes(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data
            programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
            semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data
            data={
                "schemes":schemes,
                "semesters":semesters
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')

class SchemeWiseExaminations(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('programme_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')


            scheme_id=request.data.get('scheme_id')
            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme__id=scheme_id).all()
            exams=CampExmPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data
            data={
                "exams":exams
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')


class ExaminationWiseDistrict(ListAPIView):
    def post(self,request):
        try:
            exam=request.data.get('exam')
            prgm=request.data.get('prgm')
            sem=request.data.get('sem')
            examcenter=ExaminationCenterExamMapping.objects.filter(exam__id=exam,exam__prgm_sem__programme__id=prgm,exam__prgm_sem__semester__code=sem).all()
           
            dist=[]
            for e in examcenter:
                distid=e.exam_center.College.district.id
                disttitle=e.exam_center.College.district.title
                dist.append({"distid":distid,"disttitle":disttitle})
            
            data={
                "dist":dist
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')


class DistrictWiseCollege(ListAPIView):
    def post(self,request):
        try:
            exam=request.data.get('exam')
            prgm=request.data.get('prgm')
            sem=request.data.get('sem')
            dist=request.data.get('dist')
            examcenter=ExaminationCenterExamMapping.objects.filter(exam__id=exam,exam__programme_semester_course__programme_semester__programme__id=prgm,exam__programme_semester_course__programme_semester__semester__code=sem,exam_center__College__district__id=dist).all()
           
            college=[]
            for e in examcenter:
                colgid=e.exam_center.College.id
                colgtitle=e.exam_center.College.name
                college.append({"colgid":colgid,"colgtitle":colgtitle})
            data={
                "college":college
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')

class CollegeWiseStudent(ListAPIView):
    def post(self,request):
        try:
            exam=request.data.get('exam')
            prgm=request.data.get('prgm')
            sem=request.data.get('sem')
            colg=request.data.get('colg')
            studsem=StudentSemester.objects.filter(colg_batch_prgm_sem__prgm_semester__programme__id=prgm,colg_batch_prgm_sem__prgm_semester__semester__id=sem,colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=colg).distinct('student_details__student__user__id')
            stud1=[]
            for s in studsem:
                stud1.append(s)#

            examstud=ExamRegistration.objects.filter(exam__id=exam,exam__programme_semester_course__programme_semester__programme__id=prgm,exam__programme_semester_course__programme_semester__semester__id=sem,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=colg).distinct('student_semester__student_details__student__user__id')
            stud2=[]
            for e in examstud:
                stud2.append(e.student_semester)#

            stud3=set(stud1)-set(stud2)
            student=[]
            for st in stud3:
                fname=st.student_details.student.user.first_name
                lname=st.student_details.student.user.last_name
                candidate_code=st.student_details.candidate_code
                student.append({"name":fname+" "+lname,"candidate_code":candidate_code})

            data={
                "student":student
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')


class StudentData(ListAPIView):
    def post(self,request):
        try:
            exam=request.data.get('exam')
            prgm=request.data.get('prgm')
            sem=request.data.get('sem')
            scheme=request.data.get('scheme')
            candidate=request.data.get('candidate')
            colg=request.data.get('colg')
            studsem=StudentSemester.objects.filter(colg_batch_prgm_sem__prgm_semester__programme__id=prgm,colg_batch_prgm_sem__prgm_semester__semester__id=sem,student_details__candidate_code=candidate).distinct('student_details__student__user__id')
            studdata=[]
            for st in studsem:
                userid=st.student_details.student.user.id
                prf=UserProfiles.objects.filter(user__id=userid).last()
                addr=UserAddress.objects.filter(user_profile__id=prf.id,address_type__title="Permanent").last()
                name=prf.full_name
                dob=prf.date_of_birth.strftime("%d-%m-%Y")
                email=st.student_details.student.user.email
                phone=prf.mobile_number
                gender=prf.gender.name
                if prf.caste== None:
                    caste="NA"
                    religion="NA"
                else:
                    caste=prf.caste.name
                    religion=prf.caste.religion.name
                if st.student_details.student.community==None:
                    community="NA"
                else:
                    community=st.student_details.student.community.name
                fee_conc=st.student_details.student.fee_concession_status
                address1=addr.address_line_1
                address2=addr.address_line_2
                address3=addr.address_line_3
                district=addr.district.title
                province=addr.province.title
                city_name=addr.city_name
                zip_code=addr.zip_code
                coun=addr.country.title
                studdata.append({"name":name,"dob":dob,"email":email,"phone":phone,"gender":gender,"caste":caste,"religion":religion,"community":community,"fee_conc":fee_conc,"address1":address1,"address2":address2,"address3":address3,"district":district,"province":province,"city_name":city_name,"zip_code":zip_code,"coun":coun})
            examdat=ExamProgrammeSemesterMapping.objects.filter(scheme__id=scheme,exam__id=exam).last()
            schemecode=examdat.scheme.code
            admnyear=ExaminationAdmissionYear.objects.filter(exam__id=exam).last().admission_year.admission_year
            colgcode=AffiliatedCollege.objects.filter(id=colg).last()
            cocode=colgcode.code
            
            #ex=Examination.objects.filter(programme_semester_course__programme_semester__programme__id=prgm,programme_semester_course__programme_semester__semester__id=sem,id=exam).distinct('programme_semester_course__programme_semester__programme')
            cour=ProgrammeCourseSemester.objects.filter(programme_semester__programme__id=prgm,programme_semester__semester__id=sem)
            courselist=[]
            for c in cour:
                title=c.course.title
                code=c.course.code
                type=c.course.course_type.title
                courselist.append({"ctitle":title,"ccode":code,"type":type})
            data={
                "studdata":studdata,
                "schemecode":schemecode,
                "candidate":candidate,
                "admnyear":admnyear,
                "code":cocode,
                "courselist":courselist
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='offline_registration_new.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')


class RegisterStudent(ListAPIView):
     def post(self,request):
         try:
             user = request.user
             exam=request.data.get('exam')
             prgm=request.data.get('prgm')
             sem=request.data.get('sem')
             scheme=request.data.get('scheme')
             candidate=request.data.get('candidate')
             colg=request.data.get('colg')
             receiptno=request.data.get('receiptno')
             receiptdate=request.data.get('receiptdate')
             amount=request.data.get('amount')
             active_status = State.objects.get(id=ACTIVE_STATE)
             examobj=Examination.objects.filter(id=exam).first()
             studprgm=Programme.objects.filter(id=prgm).first()
             studprgmcode=studprgm.code
             stusem=StudentSemester.objects.filter(student_details__candidate_code=candidate,colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=colg,prgm_semester__programme__id=prgm,prgm_semester__semester__id=sem)
             examreg = ExamRegistration.objects.create(created_on=timezone.now(),created_by=user,exam=exam,student_semester=stusem.id,status=active_status)
             ecenter=ExaminationCenter.objects.filter(College__id=colg)
             examcenter=ExamRegistrationCentreMapper.objects.create(created_on=timezone.now(),created_by=user,exam_registration=examreg.id,exam_center=ecenter.id,priority=1)
             studsemcou=StudentSemesterCourse.objects.filter(student_semester__student_details__candidate_code=candidate,
             prgm_sem_course__programme_semester__programme__id=prgm, prgm_sem_course__programme_semester__semester__id=sem).all()
             reg_date_string = datetime.now().strftime("%Y%m%d%H%M%S")
             for s in studsemcou:
                 examregcou=ExamRegistrationCourseMapper.objects.create(created_on=timezone.now(),created_by=user,exam_registration=examreg.id,student_semester_course=s.id,exam_type=1)

                 dfn_data = { "ccode":candidate, "ecode":examobj.code, "cencode":examcenter.exam_center.code, "crscode":s.prgm_sem_course.course.code, "pgmcode":studprgmcode, "datetime":reg_date_string }
                 false_num =txt_encrypt(json.dumps(dfn_data))
                 digital_false_num = DigitalFalseNumber(exam_registration_course=examregcou, false_number=false_num, description="NA", created_by=user)
                 digital_false_num.save()
             #pymtexam=PaymentExamination.objects.create(created_on=timezone.now(),created_by=user,)
             pymt_type=PaymentTypeMaster.objects.filter(code=102)
             examregpymt=ExamRegistrationPaymentType.objects.create(created_on=timezone.now(),created_by=user,exam_registration=examreg,payment_type=pymt_type,amount_to_paid=amount,status_id=22)
             kucash=kucash_receipt_master.objects.create(created_on=timezone.now(),created_by=user,rcpt_num=receiptno,exam_registration=examreg,rcpt_date_time=timezone.now(),pay_nums=1,
             rcpt_type="E",amount=amount,candidate_code=candidate,source="ONLINE_PAYMENT",dateofinsertion=timezone.now(),payment_status_id=22)



             data={

             }
             return format_response(
             True,
             FETCH_SUCCESS_MSG,
             data =data,
             status_code=status.HTTP_200_OK,
             template_name='offline_registration_new.html'
         )
         except Exception as e:
             logger.error(e,exc_info=True)
             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='offline_registration_new.html')
