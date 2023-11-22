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
from .serializers import*

import tempfile
from util.file_storage import FileStorage
from django.conf import settings

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from PyPDF2 import PdfReader, PdfWriter
import qrcode
import base64


logger=logging.getLogger(__name__)

def generate_qr(data):

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(str(data))
    qr.make(fit=True)
    img = qr.make_image(fill='black', back_color='white')

    return img

def qr_encrypt(exam_reg_crs):
    try:
        dfm_obj = DigitalFalseNumber.objects.filter(exam_registration_course = exam_reg_crs)
        dfm = dfm_obj.first()

        try:
            exm_prgm_sem =  ExamProgrammeSemesterMapping.objects.filter(programme_semester=dfm.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester).first()

            qp_ptrn = QuestionPaperBluePrintMaster.objects.filter(course=exam_reg_crs.student_semester_course.prgm_sem_course.course,scheme_id=exm_prgm_sem.scheme.id)
            qp = QuestionPaper.objects.filter(qp_pattern__in=qp_ptrn)
            qp_exam = QuestionPaperExamMapper.objects.filter(qp__in = qp, exam=exam_reg_crs.exam_registration.exam).first()
            qp_code = qp_exam.qp.qp_code

        except Exception as e:
            logger.error(e,exc_info=True)
            return None
        # qp_code = PROJECT_QP_CODE
        exm_cour_obj = dfm.exam_registration_course
        dfn_data = exm_cour_obj.id
        final_dfn = "|".join([str(dfn_data), str(qp_code)])

        with open ("public_key.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        encrypted_message = f.encrypt(str(final_dfn).encode())
        # decrypted_message = f.decrypt(encrypted_message)

        return encrypted_message
    
    except Exception as e:
        logger.error(e,exc_info=True)
        return None


def pr_uploads(upld_file,filepath):

    with tempfile.NamedTemporaryFile(dir="pegado/static") as temp_file:
        temp_file.write(upld_file.read())
        
        temp_file.seek(0)
        fs = FileStorage()
        file_path = (
            f"{filepath}"
        )

        logger.error(f"{file_path=}")
        destination = settings.FTP_BASE_FOLDER_SERVER + file_path
        # # TEST
        # destination = settings.FTP_TEST_FOLDER + file_path
        
        logger.error(f"{destination=}")
        fs.put_file(temp_file.name, destination)

        print(f"{file_path=}")
    return file_path


def proj_qr_embed(embed_details):

    file_url = embed_details["file_url"]
    qr_dt = embed_details["qr_dt"]
    course = embed_details["course"]

    det = file_url.split("/")
    exam_code = det[-3]
    center_code = det[-2]
    base_file_name = det[-1]

    upld_file_loc = f"{det[0]}/approved/{exam_code}/{center_code}/{base_file_name}"
    
    ### Temp files to store ####
    data_pdf_tmp = tempfile.NamedTemporaryFile(dir="pegado/static", suffix=".pdf")
    qr_tmp = tempfile.NamedTemporaryFile(dir="pegado/static", suffix=".png")
    canvas_tmp = tempfile.NamedTemporaryFile(dir="pegado/static", suffix=".pdf")
    upld_file_tmp = tempfile.NamedTemporaryFile(dir="pegado/static", suffix=".pdf") 

    fs = FileStorage()
    file_path = (
        f"{settings.FTP_BASE_FOLDER_SERVER}{file_url}"
    )
    logger.error(f"{file_path=}")
    # remote_path = f"{settings.FTP_TEST_FOLDER}{file_url}"
    remote_path = f"{settings.FTP_BASE_FOLDER_SERVER}{file_url}"

    ### Fetch file form server ###
    fs.get_file(remote_path, data_pdf_tmp.name)
    
    ### Generate QR code ###
    qr_img = generate_qr(qr_dt)
    qr_image_path = qr_tmp.name
    img_width = 120
    img_height = 120
    img_x = (A4[0] - img_width) / 2
    img_y= (A4[1] - img_height) / 2

    qr_img.save(qr_image_path)

    txt_height = 12
    txt_width1 = stringWidth(exam_code,'Helvetica',txt_height)
    txt_width2 = stringWidth(course,'Helvetica',txt_height)

    txt1_x = (A4[0] - txt_width1) / 2
    txt1_y = (A4[1] - txt_height) / 2 -60

    txt2_x = (A4[0] - txt_width2) / 2
    txt2_y = (A4[1] - txt_height) / 2 -80

    c = canvas.Canvas(canvas_tmp)
    c.drawImage(qr_image_path, img_x, img_y, width=img_width, height=img_height)
    c.drawString(txt1_x, txt1_y, exam_code)
    c.drawString(txt2_x, txt2_y , course)
    c.save()

    qr_file = PdfReader(canvas_tmp.name)
    output = PdfWriter()

    ### Creating a blank page ###
    input_pdf1 = PdfReader(data_pdf_tmp.name)
    blank_writer = PdfWriter()
    blank_writer.insert_blank_page(width=612, height=792, index=0)

    ### Add blank page to file ###
    for page_num in range(len(input_pdf1.pages)):
        blank_writer.add_page(input_pdf1.pages[page_num])

    blank_writer.write(data_pdf_tmp.name)
    # with open("pegado/static/temp_media/blnkout123.pdf", "wb") as blnkpg:
    #     print("\nBegin blank Write..")
    #     # data_pdf_tmp.seek(0)
    #     blnkpg.write(data_pdf_tmp.read())
    #     print("Write blank Successfull.....")

    ### Add QR details in the first blank page ###
    temp_reader = PdfReader(data_pdf_tmp.name)
    for page_number in range(len(temp_reader.pages)):
        # print(f"Page {page_number} of {len(temp_reader.pages)}")
        page = temp_reader.pages[page_number]
        if page_number == 0:  
            qr_file_page = qr_file.pages[0]
            qr_file_page.mediabox = page.mediabox
            page.merge_page(qr_file_page)
        output.add_page(page)

    output.write(upld_file_tmp.name)

    # with open("pegado/static/temp_media/newtest234.pdf", "wb") as stat_pdf:
    #     print("\nBegin Write..")
    #     upld_file_tmp.seek(0)
    #     # output.write(stat_pdf)
    #     stat_pdf.write(upld_file_tmp.read())
    #     print("Write Successfull.....")
        
    ### Uploading File to Server ###
    upld_file_tmp.seek(0)
    path = pr_uploads(upld_file_tmp,upld_file_loc)

    data_pdf_tmp.close()
    canvas_tmp.close()
    qr_tmp.close()
    upld_file_tmp.close()

    # print(f"{path=}")
    return path 

#####Project Report Approval######
class ProjectReportDetails(ListAPIView):
    def get(self, request):
        try:
            jsondata=request.data
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)

            programme_type_serializer=ExamProgrammeTypeSerializer(prgm_type,many=True)

            return format_response(True,"success",{"prgtype":programme_type_serializer.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="dissertation_project_list.html")


class ProgrammeGroupList(ListAPIView):
    def post(self, request):
        try:
            
            # prgmtype= request.data.get('prgmtype')
            # staffbase=StaffBase.objects.filter(user=request.user).first()
            # staffsection=StaffSection.objects.filter(staff=staffbase)
            # subsection=[subsect.sub_section  for  subsect in staffsection]
            # subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgmtype).order_by('programme__title')
            # (subsectionprg.query)
            # prgm_grp=[]
            # for subsectprg in subsectionprg:
            #     if subsectprg.programme.programme_group not in prgm_grp:
            #         prgm_grp.append(subsectprg.programme.programme_group)
            # programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)

            # jsondata=request.data
            prg_type=request.data.get('prgmtype')
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)

            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data

            prgm_type=request.data.get('prgmtype')
            prgm_group=request.data.get('prgmgroup')

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id__in=prgm_group,programme__programme_type_id=prgm_type).order_by('programme__title')

            prgm_cls=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_cls:
                    prgm_cls.append(subsectprg.programme.programme_class)
            programme_class_serializer=ExamProgrammeClassSerializer(prgm_cls,many=True)

            return format_response(True,"success",{"prgcls":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProgrammeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data

            prgm_type=request.data.get('prgmtype')
            prgm_group=request.data.get('prgmgroup')
            prgm_cls=request.data.get('prgmclass')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id__in=prgm_group,programme__programme_type_id=prgm_type,programme__programme_class_id__in=prgm_cls).order_by('programme__title')

            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm:
                    prgm.append(subsectprg.programme)
            programme=ProgrammeListSerializers(prgm,many=True)
            return format_response(True,"success",{"prgm":programme.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class CollegePrgm(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm=request.data.get('prgm')
            colgdata=CollegeProgramme.objects.filter(programme__id=prgm).order_by('college_department__college')
            college=ProgrammeWiseCollegeSerializer(colgdata,many=True)
            return format_response(True,"success",{"college":college.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProgrammeWiseSchemes(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('prgm')
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data

            data={
                "schemes":schemes,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='scrutiny_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')


class SemesterList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm=request.data.get('prgm')
            sem=ProgrammeSemester.objects.filter(programme__id=prgm).order_by('semester')
            semdata=ProgrammeSemesterExamSerializer(sem,many=True)
            return format_response(True,"success",{"semester":semdata.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')


class SchemeWiseExam(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm=jsondata.get('prgm')
            sem=jsondata.get('sem')
            scheme=jsondata.get('scheme')
            examdet=ExamProgrammeSemesterMapping.objects.filter(scheme__id=scheme,programme_semester__programme__id=prgm,programme_semester__semester__id=sem).order_by('exam')
            exam=ProgrammeSemesterSchemeExamSerializer(examdet,many=True)
            return format_response(True,"success",{"exam":exam.data},status_code=status.HTTP_200_OK,template_name="dissertation_project_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='dissertation_project_list.html"')

class ProjectUploadStudentList(APIView):
    def post(self, request):
        try:
            user = request.user
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')
            exam_id= request.data.get('exam_id')
            college= request.data.get('college')

            candidates_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(exam_registration__exam_id=exam_id).values_list("created_by", flat=True)
            std_base_lst = StudentBase.objects.filter(user__id__in = candidates_list)
            std_det_lst = StudentDetail.objects.filter(student__in = std_base_lst)

            std_sem_lst = StudentSemester.objects.filter(student_details__in=std_det_lst,colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id=college,
            colg_batch_prgm_sem__prgm_semester__programme__id=programme_id,colg_batch_prgm_sem__prgm_semester__semester__id=semester_id).values_list('student_details__student__user__id',flat=True)

            student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(exam_registration__exam_id=exam_id,created_by_id__in=std_sem_lst).all()

            # student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(exam_registration__exam_id=exam_id).all()


            student_details=[]
            for student_prjct in student_project_upload_list:
                student_semester=student_prjct.exam_registration.student_semester
                student_detail = student_semester.student_details
                full_name = UserProfiles.objects.filter(user=student_detail.student.user).first().full_name
                student_name=full_name
                candidate_code = student_detail.candidate_code
                upload_status=student_prjct.status.label
                project_url=student_prjct.file_url
                upload_date=student_prjct.created_on.strftime("%d-%m-%Y")
                upl_comments=student_prjct.comments if student_prjct.comments else "NA"

                student_details.append({
                                        'student_semester_id': student_semester.id, 
                                        'student_name': student_name,
                                        'candidate_code': candidate_code,
                                        "status":upload_status,
                                        "file_path":project_url,
                                        'upload_id':student_prjct.id,
                                        "date_of_upload":upload_date,
                                        'remarks':upl_comments
                                        })

            student_details.sort(key=lambda x:str(x.get("candidate_code")))

            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectStudentDetailsView(APIView):
    def post(self, request):
        try:
            user = request.user
            upload_id = request.data.get('upload_id')
            prgm = request.data.get('prgm')
            sem = request.data.get('sem')
            exam = request.data.get('exam')

            student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(id=upload_id).all()
            prgrmme=Programme.objects.filter(id=prgm).first()
            examination=Examination.objects.filter(id=exam).first()
            semester=SemesterMaster.objects.filter(id=sem).first()
            ctype=CourseTypeMaster.objects.filter(code__in=PROJECT_COURSE_CODE).first()
            cour=ProgrammeCourseSemester.objects.filter(programme_semester__programme__id=prgm,programme_semester__semester__id=sem,course__course_type__id=ctype.id).last()
            course_code=cour.course.code
            course_title=cour.course.title

            student_details=[]
            for std_prjct in student_project_upload_list:
                student_semester=std_prjct.exam_registration.student_semester
                student_detail = student_semester.student_details
                user_prof= UserProfiles.objects.filter(user=student_detail.student.user).first()
                student_name=user_prof.full_name
                photo=user_prof.photo_url
                candidate_code = student_detail.candidate_code
                student_details.append({ 'student_name': student_name, 'candidate_code': candidate_code,'upload_id':std_prjct.id,"prgm_code":prgrmme.code,"sem":semester.title,"prgm_name":prgrmme.title,"exam_name":examination.title,"course_code":course_code,"course_title":course_title,"exam_code":examination.code})#"course":cou.course.title,

            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectReportEndorsementUniversity(APIView):
    def post(self, request):
        try:
            user = request.user
            upload_id = request.data.get('upload_id')
            type=request.data.get('action')
            upl_comments=request.data.get('comments')
            exam = request.data.get("exam")
            sem = request.data.get("sem")
            pgm = request.data.get("programme")

            if type=="A":
                student_project_upload_list=DissertationUploadStatus.objects.filter(id=upload_id).first()

                file_url = student_project_upload_list.file_url
                
                # course_name = student_project_upload_list.exam_registration.exam.programme_semester_course
                # print(f"{course_name=}")
                # course_code = student_project_upload_list.exam_registration.exam.programme_semester_course.course.code
                # print(f"\nCourse:{course_name}({course_code})")

                # qr_det = "Encrypted QR"
                # course = "Course_name(course_code)"

                exam_reg_crs = student_project_upload_list.exam_registration_course
                # if exam_reg_crs:

                qr_det = qr_encrypt(exam_reg_crs)

                if qr_det == None:
                    return format_response(False,QP_CODE_NOT_FOUND,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')

                exm_crs = ExamRegistrationCourseMapper.objects.filter(id=exam_reg_crs.id).first()
                course_name = exm_crs.student_semester_course.prgm_sem_course.course.name 
                course_code = exm_crs.student_semester_course.prgm_sem_course.course.code
                course = f"{course_name}({course_code})"

                # qr_det = qr_encrypt(33894)
                # exm_crs = ExamRegistrationCourseMapper.objects.filter(id=33894).first()
                # course_name = exm_crs.student_semester_course.prgm_sem_course.course.name 
                # course_code = exm_crs.student_semester_course.prgm_sem_course.course.code
                # course = f"{course_name}({course_code})"

                
                embed_details = {   "file_url":file_url,
                                    "qr_dt":qr_det,
                                    "course" : course}
                
                try:
                    pdf_file_loc = proj_qr_embed(embed_details)

                    student_project_upload_list.updated_on=timezone.now()
                    student_project_upload_list.comments=upl_comments
                    student_project_upload_list.updated_by=user
                    student_project_upload_list.file_url=pdf_file_loc
                    student_project_upload_list.status_id=ACTIVE_STATE
                    student_project_upload_list.save()

                    return format_response(True,PROJECT_REPORT_APPR_MSG,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')

                except Exception as e:
                    logger.error(e,exc_info=True)
                    return format_response(False,"Upload Failed",data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')
                
            elif type=="R":
                student_project_upload_list=DissertationUploadStatus.objects.filter(id=upload_id).first()
                student_project_upload_list.updated_on=timezone.now()
                student_project_upload_list.comments=upl_comments
                student_project_upload_list.updated_by=user
                student_project_upload_list.status_id=REJECTED
                student_project_upload_list.save()

                return format_response(True,PROJECT_REPORT_RJCT_MSG,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')
            return format_response(False,BAD_GATEWAY,data={},status_code=status.HTTP_200_OK, template_name='dissertation_project_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectStudentDetailsViewUni(APIView):
    def post(self, request):
        try:
            user = request.user
            upload_id = request.data.get('upload_id')

            student_project_upload_list=DissertationUploadStatus.objects.select_related('exam_registration').filter(id=upload_id).all()

            student_details=[]
            for std_prjct in student_project_upload_list:

                student_semester=std_prjct.exam_registration.student_semester
                student_detail = student_semester.student_details
                full_name = UserProfiles.objects.filter(user=student_detail.student.user).first().full_name
                student_name=full_name
                candidate_code = student_detail.candidate_code
                upload_status=std_prjct.status.label


                project_url = f"{base_url_portal}media/{std_prjct.file_url}"
                # Test
                # project_url = f"{base_url_portal}media/testing/{std_prjct.file_url}"
    

                upload_date=std_prjct.created_on.strftime("%d-%m-%Y")
                upl_comments=std_prjct.comments if std_prjct.comments else "NA"

                student_details.append({'student_semester_id': student_semester.id, 'student_name': student_name, 'candidate_code': candidate_code,"status":upload_status,"file_path":project_url,'upload_id':std_prjct.id,"date_of_upload":upload_date,'remarks':upl_comments})


            return format_response(True,FETCH_SUCCESS_MSG,data={'student_details': student_details},status_code=status.HTTP_200_OK, template_name='diss_project_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class ProjectEnableOnscreen(APIView):
    def post(self,request):
        try:
            user = request.user
            created_on = timezone.now()

            diss_list = [int(x) for x in request.data.get("dissertations").split(',')]
            prg_id = request.data.get("programme_id")
            exam_id = request.data.get("exam_id")
            clg_id = int(request.data.get("college"))

            
            diss_obj = DissertationUploadStatus.objects.filter(id__in = diss_list)
            candidatelist = []
            sequencnumberlist = []
            for item in diss_obj:
                candidatelist.append(DigitalFalseNumber.objects.filter(exam_registration_course=item.exam_registration_course).first().id)
                sequencnumberlist.append(str(len(candidatelist)).zfill(3))

            diss = diss_obj.first()
            prg_sem_cours = diss.exam_registration_course.student_semester_course.prgm_sem_course.id

            exm_prgm_sem =  ExamProgrammeSemesterMapping.objects.filter(programme_semester=diss.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester).first()
            qp_ptrn = QuestionPaperBluePrintMaster.objects.filter(course=diss.exam_registration_course.student_semester_course.prgm_sem_course.course,scheme_id=exm_prgm_sem.scheme.id)
            qp = QuestionPaper.objects.filter(qp_pattern__in=qp_ptrn)
            qp_exam = QuestionPaperExamMapper.objects.filter(qp__in = qp, exam=diss.exam_registration_course.exam_registration.exam).first()
            qpcode = qp_exam.qp.qp_code

            collegecode = AffiliatedCollege.objects.filter(id = clg_id).first().code

            sequ = 0
            digital_false_number=DigitalFalseNumber.objects.filter(id__in=candidatelist).all()
            candidate_number_list=[int(x.exam_registration_course.student_semester_course.student_semester.student_details.candidate_code) for x in digital_false_number]
            sequ+=1
            bundlename="Bundle-"+collegecode+str(sequ).zfill(3)
            val=qpcode
            existance_check=BundleMaster.objects.filter(bundle_code__icontains=val).order_by('-bundle_code').first()
            if existance_check==None:
                val=val+"P"+"0001"
            else:
                val="".join([str(val),"P",str(int(existance_check.bundle_code[7:])+1).zfill(4)])

            packet_code=str(sequ).zfill(3)
            total_count=len(candidate_number_list)
            c_code_start_range=min(candidate_number_list)
            c_code_end_range=max(candidate_number_list)
            hall_details="NA"
            # bundle_data={"exam_code":examcode,"question_paper_code":qpcode,"college_code":collegecode,"answer_sheet_number":total_count,"c_code_start_range":c_code_start_range,"c_code_end_range":c_code_end_range,"bundle_name":bundlename,"bundle_code":val,"packet_code":packet_code}
            bundle_data = "OEProjBundle"
            # encryptedqrdata = txt_encrypt(bundle_data)
            # decryptedslipdata=txt_decrypt(encryptedqrdata)
            with open ("pbl_bnd_key.pem","r") as privatefile:
                private_key = privatefile.read()
            bundleAdd=BundleMaster(created_by=user,created_on=created_on,bundle_code=val,total_count=total_count,c_code_start_range=c_code_start_range,c_code_end_range=c_code_end_range,hall_details=hall_details,qp_code=qpcode,programme_course_semester_id=prg_sem_cours,qr_data="NA",bundle_name=bundlename,status_id=GENERATED,comments="Bundle created")
            bundleAdd.save()
            bundleid=BundleMaster.objects.get(id=bundleAdd.id)
            bundle_id=bundleid.id
            f = Fernet(private_key.encode())
            encrypted_message = f.encrypt(str(int(bundle_id)).encode())
            qrdata=str(encrypted_message)
            bundleid.qr_data=qrdata
            bundleid.save()

            bundleslipadd=BundleSlip(created_by=user,created_on=created_on,bundle=bundleAdd,slip_data=bundle_data,status_id=GENERATED)
            bundleslipadd.save()
            bundlecandidatemapper=[BundleCandidateMapper(created_by=user,created_on=created_on,bundle=bundleAdd,digital_false_no_id=i,sequence_no=j,status_id=ACTIVE_STATE) for i,j in zip(candidatelist,sequencnumberlist)]
            bundle_cand_objs = bulk_create_with_history(bundlecandidatemapper, BundleCandidateMapper, batch_size=500)

            exm_sch = ExaminationSchedule.objects.filter(exam_id = exam_id,programme_semester_course_id=prg_sem_cours,status_id=ACTIVE_STATE).first()

            for item in diss_obj:
                ScannedAnswersheet(
                    id = ScannedAnswersheet.objects.latest("id").id +1,
                    created_by=user,
                    comments="Dissertation/Project",
                    exam_schedule=exm_sch,
                    dfm= DigitalFalseNumber.objects.filter(exam_registration_course=item.exam_registration_course).first(),
                    answersheet_url = item.file_url,
                    bundle = bundleAdd,
                    status_id = ACTIVE_STATE
                ).save()
                item.status_id = COMPLETED_STATE
                item.save()


            return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK, template_name='diss_project_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,str(e),{},status_code=status.HTTP_400_BAD_REQUEST,template_name=None) 