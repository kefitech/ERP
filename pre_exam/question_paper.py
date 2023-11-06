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
from river.utils.exceptions import RiverException  
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from iteration_utilities import unique_everseen
import base64, hashlib
from cryptography.fernet import Fernet
from .serializers import *
from django.db import transaction
from django.core.exceptions import PermissionDenied
from util.loggings import logging
logger=logging.getLogger(__name__)
from rest_framework.generics import ListAPIView


import random
import tempfile
from util.file_storage import FileStorage
from django.conf import settings




def pr_uploads(doc_file,exm,qp_code):

    # fs = FileSystemStorage(location=f"pegado_portal/media/project_upload/{examcode}/{centercode}",base_url=f"media/project_upload/{examcode}/{centercode}")
    # name = fs.save(doc_file.name, doc_file)
    # urls = f"/{fs.url(name)}"
    # return urls
    # f, exam_code, bundle_code
    qp_code = qp_code.replace(" ", "")
    with tempfile.NamedTemporaryFile(dir="pegado/static") as temp_file:
        temp_file.write(doc_file.read())
        temp_file.seek(0)
        fs = FileStorage()
        file_path = (
            "questpaper_upload/" + exm + "/" + qp_code + "/" + str(doc_file.name)
        )
        logger.error(f"{file_path=}")
        destination = settings.FTP_BASE_FOLDER + file_path
        logger.error(f"{destination=}")
        fs.put_file(temp_file.name, destination)

        print(f"{file_path=}")
    return file_path



class QuestionPaperUploadPage(APIView):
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
           
            subsectionprg1=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgm_type)
           
            prgm_grp=[]
           
            
            for subsectprg in subsectionprg1:
                   
              prgm_grp.append(subsectprg.programme)
           
            program_group_data = ExamRegCountPrgmTypeSerializers(prgm_grp,many=True).data
            

            program_group_data  = list(unique_everseen(program_group_data))
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={"pgm_groups":program_group_data},
            status_code=status.HTTP_200_OK,
            template_name='quest_paper_upload.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='quest_paper_upload.html')    




class QuestionPaperPrgmGroup(ListAPIView):
    def post(self,request):
        try:
            
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_grp_id=request.data.get('programme_group_id')

            programme_obj=Programme.objects.filter(programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).order_by('code').all()
          
            programmes=ExamRegCountPrgmGroupSerializer(programme_obj,many=True).data
            

            data={
                "pgm_classes":programmes,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='quest_paper_upload.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='quest_paper_upload.html')
        

class QuestionPaperPrgmSchemes(ListAPIView):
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
            template_name='quest_paper_upload.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='quest_paper_upload.html')
        

class QuestionPaperExaminations(ListAPIView):
    def post(self,request):
        try:
            
            pgm_id=request.data.get('prg_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')

            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).all()
            exams=CampExmExamRegCountPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data

            data={
                "exams":exams
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='quest_paper_upload.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='quest_paper_upload.html')
        

class QPcodeCourse(APIView):
    def post(self,request):
        try:
            
            pgm_id=request.data.get('prg_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')
            exam_id=request.data.get('exam_id')
            
            qp_codeobj = QuestionPaperExamMapper.objects.filter(exam = exam_id).all().values("qp","qp__qp_code","qp__qp_pattern__course__name")
            


            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id).all()
            exams=CampExmExamRegCountPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data

            data={
                "exams":exams,
                "qp_list":qp_codeobj
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='quest_paper_upload.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='quest_paper_upload.html')
    

class QuestionPaperColleges(APIView):
    def post(self,request):
        try:

            pgm_id=request.data.get('prg')
            sem_id=request.data.get('sem')
            exam_id=request.data.get('exam')
            qp_id=request.data.get('qpcode')
            start_time = request.data.get('start-time')
            end_time = request.data.get('end-time')

            qp_obj = QuestionPaper.objects.filter(id = qp_id).first()
            qp_pattern = qp_obj.qp_pattern.id


            course = qp_obj.qp_pattern.course.id

            exam_sche_obj= ExaminationSchedule.objects.filter(exam_id = exam_id,programme_semester_course__course = course).first()


            exam_start_time = exam_sche_obj.start_time
            exam_end_time = exam_sche_obj.end_time

        
            # Check if start_time and end_time are later than exam_start_time
            if start_time > exam_start_time or end_time > exam_start_time:
                message = f"Start time and end time should be before the Exam start time"
                return format_response(False, message, status_code=status.HTTP_201_CREATED, template_name=None)


            qp_codeobj = QuestionPaperExamMapper.objects.filter(exam = exam_id).all().values("qp","qp__qp_code","qp__qp_pattern__course__name")



            examcntrmap = ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).all()
            # collegelist = [name.exam_center.College.name for name in examcntrmap]
            collegecode = [name.exam_center.College.code for name in examcntrmap]

            exam_reg = ExamRegistration.objects.filter(exam_id=exam_id, status_id=HALLTICKET_PUBLISH_STATE).all()
           
           
           
            if not exam_reg:
                return format_response(False, BAD_GATEWAY, {}, STUDENTS_NOT_REGISTERED, status_code=status.HTTP_400_BAD_REQUEST, template_name='quest_paper_upload.html')

            exam_reg_list = list(exam_reg)


            result_data = []
            for clg_code in collegecode:
                    examregg = ExamRegistrationCourseMapper.objects.filter(
                                exam_registration__exam__id=exam_id,
                                exam_registration__status_id=13,
                                student_semester_course__prgm_sem_course__course__id=course,
                                student_semester_course__prgm_sem_course__programme_semester__programme__id=pgm_id,
                                student_semester_course__prgm_sem_course__programme_semester__semester__id=sem_id,
                                exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code=clg_code
                            ).values('student_semester_course__prgm_sem_course__course__name','exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code','exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name','exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__district__title','exam_registration__student_semester__colg_batch_prgm_sem__id').order_by('student_semester_course__prgm_sem_course__course__code', 'student_semester_course__prgm_sem_course__course__name','exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code').annotate(reg_count=Count('exam_registration__id')).first()

           

                    if examregg:
                        data = {
                            'collegelist': examregg["exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name"].replace(',',''),
                            'college_code': examregg["exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code"],
                            'exam_reg_count': examregg['reg_count'],
                            'district': examregg["exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__district__title"],
                            'college_batch_program_sem_id':examregg["exam_registration__student_semester__colg_batch_prgm_sem__id"],
                            
                        }
                        result_data.append(data)
            
            return format_response(True, "success", data=result_data, status_code=status.HTTP_200_OK, template_name='quest_paper_upload.html')

        except Exception as e:
            # Handle exceptions or errors here
           
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='quest_paper_upload.html')
        

class QuestionPaperUploading(ListAPIView):
    def post(self,request):
        try:

            user = request.user
            pdata = request.data

            course_list = request.POST.getlist('course_list[]')

            newfile = request.FILES['flname']
            fixed_digits = 10
            temp=random.randrange(1111111111, 9999999999, fixed_digits)
            newfile._name = str(temp) +"."+ newfile._name.split('.')[-1]

            
            pgm_id= request.POST.get('programmes')
            exam_id=request.POST.get('_examination')
            qp_id=request.POST.get('qpcode')
            start_time = request.POST.get('start-time')
            end_time = request.POST.get('end-time')

            qp_obj = QuestionPaper.objects.filter(id = qp_id).first()
            qp_code = qp_obj.qp_code
            qp_pattern_id = qp_obj.qp_pattern
            course = qp_obj.qp_pattern.course.id
            

            syllabus_obj = SyllabusMaster.objects.filter(programme = pgm_id).first()
            syllabus_id = syllabus_obj


            exam_sche_obj = ExaminationSchedule.objects.filter(exam = exam_id,programme_semester_course__course = course,programme_semester_course__programme_semester__programme = pgm_id).first()
            exam_schedule_id = exam_sche_obj
            pgm_sem_course = exam_sche_obj.programme_semester_course


            examobj = Examination.objects.filter(id =exam_id ).first()
            exam = examobj.code

            qp_file_url = pr_uploads(newfile,exam,qp_code)

            qp_enabled = QuestionPaperEnabled.objects.create(created_on=timezone.now(),created_by=user,question_paper_pdf_url=qp_file_url,qp_pattern=qp_pattern_id,start_time=start_time,end_time=end_time,syllabus=syllabus_id,exam_schedule=exam_schedule_id,status_id= ACTIVE_STATE)
            qp_enabled_id = qp_enabled

            
            for college in course_list:
                college_batch_list = QuestionPaperEnabledCollege.objects.create(created_on=timezone.now(),created_by=user,colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.get(id=college),programme_semester_course=pgm_sem_course,question_paper_enabled=qp_enabled_id)
                
       

            
            return format_response(
            True,
            FILE_UPLOAD_SUCCESS_MSG,
            status_code=status.HTTP_200_OK,
            template_name='quest_paper_upload.html'
            )


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='quest_paper_upload.html')