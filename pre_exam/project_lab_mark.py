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
from util.loggings import logging
logger=logging.getLogger(__name__)


class ExaminationView(APIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            exam_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prgm_obj, status=ACTIVE_STATE).order_by('-exam__code')
                for exam in exam_prgm:
                    exam_list.append(exam.exam.id)
               

            
            final_list = list(dict.fromkeys(exam_list))
            exams = Examination.objects.filter(id__in=final_list, status=ACTIVE_STATE).order_by('code')
            serializer_class = ExaminationSerializers(exams,many=True).data
            
           
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"exam":serializer_class},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='plvf_mark_entry.html')
        
class ProjectViewExamView(APIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            exam_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prgm_obj).order_by('-exam__code')
                for exam in exam_prgm:
                    exam_list.append(exam.exam.id)
               

            
            final_list = list(dict.fromkeys(exam_list))
            exams = Examination.objects.filter(id__in=final_list, status=ACTIVE_STATE).order_by('code')
            serializer_class = ExaminationSerializers(exams,many=True).data
            
               
           
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"exam":serializer_class},status_code=status.HTTP_201_CREATED,template_name='project_mark_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='project_mark_list.html')


class DistrictExamCenter(APIView):
    
   
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            exam_id = jsondata('exam')
    
            exam_map_list = []
            exam_map = ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).distinct('exam_center__College__district__code')
            for exam in exam_map:
                exam_map_list.append(exam)
            exam_dist = ExaminationDistrictSerializer(exam_map_list, many = True).data
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'exam_dist':exam_dist},status_code=status.HTTP_200_OK,template_name='plvf_mark_entry.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='plvf_mark_entry.html')
        
class ProjectViewDistrictExamCenter(APIView):
    
   
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            exam_id = jsondata('exam')
    
            exam_map_list = []
            exam_map = ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).distinct('exam_center__College__district__code')
            for exam in exam_map:
                exam_map_list.append(exam)
            exam_dist = ExaminationDistrictSerializer(exam_map_list, many = True).data
           
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'exam_dist':exam_dist},status_code=status.HTTP_200_OK,template_name='project_mark_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='project_mark_list.html')
        
        
class ExamCenterCollegeList(APIView):
    
   
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            exam_center_id = jsondata('exam_id')
            district_id = jsondata('dist_id')
            colg_map_list = []
            exam_map = ExaminationCenterExamMapping.objects.filter(exam_id=exam_center_id, exam_center__College__district_id = district_id).all().order_by('exam_center__College__code')
            for exam in exam_map:
                colg_map_list.append(exam)
            college = ExaminationDistrictSerializer(colg_map_list, many = True).data
            
            
            # exam_code = ExamCenterMappingSerializer(exam,many=True)
            
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'college':college},status_code=status.HTTP_200_OK,template_name='plvf_mark_entry.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='plvf_mark_entry.html')

class ProjectViewExamCenterCollegeList(APIView):
    
   
    def get(self,request):
        try:
            jsondata = request.GET.get
            exam_center_id = jsondata('exam_id')
            district_id = jsondata('dist_id')
            colg_map_list = []
            exam_map = ExaminationCenterExamMapping.objects.filter(exam_id=exam_center_id, exam_center__College__district_id = district_id).all().order_by('exam_center__College__code')
            for exam in exam_map:
                colg_map_list.append(exam)
            college = ExaminationDistrictSerializer(colg_map_list, many = True).data
            
            
           
            
            # exam_code = ExamCenterMappingSerializer(exam,many=True)
            
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'college':college},status_code=status.HTTP_200_OK,template_name='project_mark_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='project_mark_list.html')

# class TeacherExamList(APIView):
#     def get(self,request):
#         return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
#     def get(self,request):
#         try:
#             user = request.user
#             usr_id=user.id
         
#             user_designation = Group.objects.filter(user=user).all()
#             staffbase=StaffBase.objects.filter(user=request.user).first()
           
#             StaffSectionobj=StaffSection.objects.filter(staff=staffbase).first()
           
#             SubsectionProgrammeobj = SubsectionProgramme.objects.filter(sub_section_id=StaffSectionobj.sub_section.id).all()
           
#             prglist=[]
#             for prg in SubsectionProgrammeobj:
#                 prglist.append(prg.programme.id)
           
#             ExamProgrammeSemesterMappingobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id__in=prglist).all()
           
#             examlist=[]
#             plist=[]
#             for i in ExamProgrammeSemesterMappingobj:
#                 examlist.append(i.exam_id)
#                 plist.append(i.programme_semester.programme.id)
           
#             Examinationobj=Examination.objects.filter(id__in=examlist,status__label="ACTIVE").all()
           
#             exam_serializer=TeacherExamListSerializer(Examinationobj,many=True)
#             templist=list(unique_everseen(exam_serializer.data))
           
#             return format_response(True,FETCH_SUCCESS_MSG,data={"exam_list":templist},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
#         except Exception as e:
#             print(e)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
        
# class PVLFTeacherViewExamList(APIView):
#     def get(self,request):
#         return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='project_mark_list.html')
#     def get(self,request):
#         try:
#             user = request.user
#             usr_id=user.id
#             user_designation = Group.objects.filter(user=user).all()
#             teacherbase=TeacherBase.objects.filter(user=request.user).first()
#             progmteacher = ProgrammeMentor.objects.filter(teacher=teacherbase).all()
#             prglist=[]
#             for prg in progmteacher:
#                 prglist.append(prg.programme.id)
#             ExamProgrammeSemesterMappingobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id__in=prglist).all()
#             examlist=[]
#             for i in ExamProgrammeSemesterMappingobj:
#                 examlist.append(i.exam_id)
#             Examinationobj=Examination.objects.filter(id__in=examlist,status__label="ACTIVE").all()
#             exam_serializer=TeacherExamListSerializer(Examinationobj,many=True)
#             templist=list(unique_everseen(exam_serializer.data))
#             return format_response(True,FETCH_SUCCESS_MSG,data={"exam_list":templist},status_code=status.HTTP_201_CREATED,template_name='project_mark_list.html')
#         except Exception as e:
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='project_mark_list.html')
        

                
class TeacherprogramList(APIView):
    def post(self,request):
        try:
            exam_id = request.data["exam_id"]
            ExamProgrammeSemesterMappingobj=ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id).first()
            prgmsemid=ExamProgrammeSemesterMappingobj.programme_semester.id
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=prgmsemid).first()
            prgsem_serializer=ProgrammeSemesterlistSerializer(ProgrammeSemesterobj)
            return format_response(True,FETCH_SUCCESS_MSG,data={"program_list":prgsem_serializer.data},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
class PLVFTeacherViewprogramList(APIView):
    def post(self,request):
        try:
            exam_id = request.data["exam_id"]
            ExamProgrammeSemesterMappingobj=ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id).first()
            prgmsemid=ExamProgrammeSemesterMappingobj.programme_semester.id
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=prgmsemid).first()
            prgsem_serializer=ProgrammeSemesterlistSerializer(ProgrammeSemesterobj)
            return format_response(True,FETCH_SUCCESS_MSG,data={"program_list":prgsem_serializer.data},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='project_mark_list.html')
        
        
class TeacherSemesterList(APIView):
    def post(self,request):
        try:
            exam_id = request.data["exam_id"]
           
            prg_id = request.data["prg_id"]
           
            ExamProgrammeSemesterMappingobj=ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id,programme_semester__programme_id=prg_id).first()
            prgmsemid=ExamProgrammeSemesterMappingobj.programme_semester.id
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=prgmsemid).first()
            prgsem_serializer=ProgrammeSemesterlistSerializer(ProgrammeSemesterobj)
            return format_response(True,FETCH_SUCCESS_MSG,data={"semester_list":prgsem_serializer.data},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
        
class PLVFTeacherViewSemesterList(APIView):
    def post(self,request):
        try:
            exam_id = request.data["exam_id"]
            prg_id = request.data["prg_id"]
            ExamProgrammeSemesterMappingobj=ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id,programme_semester__programme_id=prg_id).first()
            prgmsemid=ExamProgrammeSemesterMappingobj.programme_semester.id
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=prgmsemid).first()
            prgsem_serializer=ProgrammeSemesterlistSerializer(ProgrammeSemesterobj)
            return format_response(True,FETCH_SUCCESS_MSG,data={"semester_list":prgsem_serializer.data},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='project_mark_list.html')
        
        
class PrgmwiseAdmissionYearView(APIView):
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
        return format_response(True,FETCH_SUCCESS_MSG,data={"adm_list":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
      except Exception as e: 
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
    
        
class PLVFViewPrgmwiseAdmissionYearView(APIView):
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
        return format_response(True,FETCH_SUCCESS_MSG,data={"adm_list":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='project_mark_list.html')
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='project_mark_list.html')
                

        
class TeacherCoursesList(APIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prg = jsondata('prgm')
            sem = jsondata('sem')
            acadamicyear= jsondata('acadamicyear')
            college_id=jsondata('college_id')
          
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(programme_id=prg,semester_id=sem).first()
           
            course = ProgrammeCourseSemester.objects.filter(programme_semester=ProgrammeSemesterobj,course__course_type__code__in=[206,207,208,218]).all()
            # course = ProgrammeCourseSemester.objects.filter(programme_semester=ProgrammeSemesterobj).all()
            serializer_data = TeacherCourseListSerializers(course,many=True)
         
            batchobj=Batch.objects.filter(academic_year_id=acadamicyear).first()
           
            
            CollegeDepartmentobj=CollegeDepartment.objects.filter(college_id=college_id).all()
            
            CollegeProgrammeobj=CollegeProgramme.objects.filter(programme_id=prg,college_department__in=CollegeDepartmentobj).first()
            CollegeBatchProgrammeobj=CollegeBatchProgramme.objects.filter(college_programm=CollegeProgrammeobj,batch=batchobj).first()
            CollegeBatchProgrammeSemesterobj=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=ProgrammeSemesterobj,college_batch_prgm=CollegeBatchProgrammeobj).first()
            return format_response(True,FETCH_SUCCESS_MSG,data={"course":serializer_data.data,"prgmsem_id":ProgrammeSemesterobj.id,"colg_batch_prgm":CollegeBatchProgrammeSemesterobj.id},status_code=status.HTTP_200_OK,template_name='plvf_mark_entry.html')
        except Exception as e:
            logger.error(e,exc_info=True)

            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
            
class StudentsList(APIView):    #students list api
    def post(self,request):
        try:
            user=request.user
            created_by=user
            prgm_course_sem_id = request.data["prgm_course_sem_id"]
           
            exam_id=request.data["exam_id"]
           
            colg_batch_prgm_sem=request.data["colg_batch_prgm_sem"]
           
            college_id=request.data["college_id"]
           
            
            PLVFMarkEntryStatusobj=PLVFMarkEntryStatus.objects.filter(exam_id=exam_id,colg_batch_prgm_sem_id=colg_batch_prgm_sem,programme_course_semester_id=prgm_course_sem_id).first()
            #condition check needed uncomment after execution
            # if PLVFMarkEntryStatusobj:
            #     return format_response(False,PLVFMARK_ALREDAY_ADD_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
            # teacherbase=TeacherBase.objects.filter(user=request.user).first()
            # CollegeTeacherobj=CollegeTeacher.objects.filter(teacher=teacherbase).first()
            # College=CollegeTeacherobj.college.id
            ExaminationCenterobj=ExaminationCenter.objects.filter(College_id=college_id).first()
            stateid=State.objects.get(label="HALLTICKET PUBLISHED")
            status_id=stateid.id
            exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,status=stateid).all()
            examreglist=[]
            exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center=ExaminationCenterobj).all() 
             
            stud_cour_sem = StudentSemesterCourse.objects.filter(prgm_sem_course = prgm_course_sem_id).all()
           
            examcenterlist=[]
            for i in exam_cener:
                examcenterlist.append(i.exam_registration.id)
               
            exam_centr_cours = ExamRegistrationCourseMapper.objects.filter(exam_registration__in =examcenterlist,student_semester_course__in = stud_cour_sem).order_by('student_semester_course__student_semester__student_details__candidate_code')
          
            serializer_data =StudentListSerializer(exam_centr_cours,many=True)
            programcoursesem=ProgrammeCourseSemester.objects.filter(id=prgm_course_sem_id).first()
            courseid=programcoursesem.course.id
            CourseParametersobj=CourseParameters.objects.filter(code=MAX_ESA_COURSE_PARAM_CODE).first()
            courseparameterid=CourseParametersobj.id
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=programcoursesem.programme_semester.id).first()
            programid=ProgrammeSemesterobj.programme.id
            programtypeobj=Programme.objects.filter(id=programid).first()
            CourseParametersProgrammeTypeobj=CourseParametersProgrammeType.objects.filter(course_parms_id=courseparameterid,programme_type_id=programtypeobj.programme_type.id).first()
            course_parampgmtyp_id=CourseParametersProgrammeTypeobj.id
            CourseParamsValueobj=CourseParamsValue.objects.filter(course_parms_programme_type_id=CourseParametersProgrammeTypeobj.id,course_id=courseid).first()
            course_parmas_value=CourseParamsValueobj.course_parmas_value
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={'student_list':serializer_data.data,"maxmimum_value":course_parmas_value},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
        
        
def round_off(digit):
    res = digit
    if "." in digit:
        digi = digit.split(".")
        res = digi[0]+"."+digi[1][0]
        if res.split(".")[1] in ["1", "2", "3", "4"]:
            res = res.split(".")[0]+"."+"5"
        if res.split(".")[1] in ["6", "7", "8", "9"]:
            res = str(round(float(res)))
    if "." not in res:
        res = str(float(res))
    return res


class PLVFMarkEntryUpload(APIView):
    @transaction.atomic
    def post(self,request):
        try:
            marklistt=request.data['mark_list']
            marklist=list(unique_everseen([x for x in marklistt if x['plvf_mark']!='']))
            programme_course_semester=request.data['programme_course_semester']
            college_batch_prgm_sem=request.data['college_batch_prgm_sem']
            exam_id=request.data['exam_id']
          
            user=request.user
            created_by=user   
            created_on=timezone.now()

            newinternallist=[]
            Markexsistancecheck=PLVFMarkEntryStatus.objects.filter(programme_course_semester_id=programme_course_semester,colg_batch_prgm_sem_id=college_batch_prgm_sem).first()
            if not Markexsistancecheck :                
                for j in marklist:
                    student_semester_course=j.get('student_semester_course')
                   
                    PLVF_mark=j.get('plvf_mark')
                    digital_false_no=j.get('digital_false_no')
                    
                    ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=programme_course_semester).first()
                    ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=ProgrammeCourseSemesterobj.programme_semester.id).first()
                    programid=ProgrammeSemesterobj.programme.id
                    programtypeobj=Programme.objects.filter(id=programid).first()
                    programtype=programtypeobj.programme_type.id
                    coursparam=CourseParameters.objects.filter(code=ESA_PASS_MINIMUM_CODE).first()
                    coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=programtype).first()
                    maxMark=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course_id=ProgrammeCourseSemesterobj.course.id,status_id=ACTIVE_STATE).last().course_parmas_value
                    if PLVF_mark:
                        pass_min_diff=float(maxMark)-float(round_off(PLVF_mark))
                    else:
                        pass_min_diff=float(maxMark)
                    
                    if pass_min_diff < 0:
                        pass_min_diff=0
                    if pass_min_diff == 0:
                        result_status=True
                    else:
                        result_status=False
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    f = Fernet(private_key.encode())
                    encrypted_mark = f.encrypt(PLVF_mark.encode())
                    decrypted_message = f.decrypt(encrypted_mark)

                    internalmarkobj = PLVFMarkEntry(digital_false_no_id=digital_false_no,student_semester_course_id=student_semester_course,mark=encrypted_mark,created_by=user,created_on=created_on,is_locked=False,result_status=result_status)
                    newinternallist.append(internalmarkobj)
               
                notif_objs = bulk_create_with_history(newinternallist, PLVFMarkEntry, batch_size=500)
                PLVFMarkEntryStatusSerializers=PLVFMarkEntryStatusSerializer(data=request.data)
                if PLVFMarkEntryStatusSerializers.is_valid(raise_exception=True):
                    stateid=State.objects.filter(label=ACTIVE).first()
                    PLVFMarkEntryStatusobj=PLVFMarkEntryStatusSerializers.save(created_by=created_by,programme_course_semester_id=programme_course_semester,colg_batch_prgm_sem_id=college_batch_prgm_sem,exam_id=exam_id,created_on=created_on,status_id=stateid.id)
                    
                for i in list(unique_everseen(marklistt)):    
                    student_semester_course=i.get('student_semester_course')
                    statusname = i.get('status_id')
                    ExmRegCrsMapobj = ExamRegistrationCourseMapper.objects.filter(student_semester_course_id = student_semester_course)
                    stateid=State.objects.filter(label=i.get('status_id')).first()
                    for examobj in ExmRegCrsMapobj:
                        if examobj:
                            examobj.status_id = stateid.id
                            examobj.updated_on = timezone.now()
                            examobj.updated_by_id = request.user.id
                            examobj.save()
                return format_response(True,PLVFMARK_ADD_SUCCESS_MSG,status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')                
            else:
                return format_response(False,PLVFMARK_ALREDAY_ADD_MSG,status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='plvf_mark_entry.html')
        
        
        
        
  
class PLVFMarkView(APIView):
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            prg = jsondata('prgm')
            sem = jsondata('sem')
            adm_id=jsondata('adm_id')
            college_id=jsondata('college_id')
            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desig=[]
            for i in user_designation:
            
                desig.append(i.name)
            
            flag=False
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(programme_id=prg,semester_id=sem).first()
           
            ProgrammeSemesterid=ProgrammeSemesterobj.id
            batchobj=Batch.objects.filter(academic_year_id=adm_id).first()
            CollegeDepartmentobj=CollegeDepartment.objects.filter(college_id=college_id).all()
            CollegeProgrammeobj=CollegeProgramme.objects.filter(programme_id=prg,college_department__in=CollegeDepartmentobj).first()
            CollegeBatchProgrammeobj=CollegeBatchProgramme.objects.filter(college_programm=CollegeProgrammeobj,batch=batchobj).first()
            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=ProgrammeSemesterid,college_batch_prgm=CollegeBatchProgrammeobj).all()
            
            
            StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(prgm_sem_course__programme_semester__programme_id=prg,prgm_sem_course__programme_semester__semester_id=sem,student_semester__colg_batch_prgm_sem__in=colg_batch_prgm_sem).distinct('prgm_sem_course').count()
            colg_batch_prgm=CollegeBatchProgrammeobj.id
            studentlist=[]
            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=ProgrammeSemesterobj.id,college_batch_prgm=CollegeBatchProgrammeobj).all()
            for clgbatchprgmsem in colg_batch_prgm_sem:
                studentlist.append(clgbatchprgmsem.id)
           
               
            student_semesters = StudentSemester.objects.filter(colg_batch_prgm_sem__in=studentlist).order_by('student_details__candidate_code')
            studsemlist=[]
            for i in student_semesters:
                studsemlist.append(i)
            plvf_mark_stud_serializer=PlvfMarkStudentSerializer(studsemlist,many=True)

            

           
            studcours=StudentSemesterCourse.objects.filter(student_semester__in=studsemlist).all()
            studlistnew=[]
            for stud in studcours:
                studlistnew.append(stud.id)
            programmecoursesemester=ProgrammeCourseSemester.objects.filter(programme_semester=ProgrammeSemesterobj,course__course_type__code__in=[206,207,208]).order_by('course_order')
            prg_cours_int_mark=ProjectProgrammeCourseSemesterInnternalmarkserializer(programmecoursesemester,many=True)
            
            ProgrammeSemesterid=ProgrammeSemesterobj.id
           
            
            ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(programme_semester_id=ProgrammeSemesterid,course__course_type__code__in=[206,207,208]).all()
            programcoursesem=len(ProgrammeCourseSemesterobj)
           
            PLVFMarkEntryStatusobj=PLVFMarkEntryStatus.objects.filter(colg_batch_prgm_sem_id__in=studentlist,programme_course_semester__in=ProgrammeCourseSemesterobj).all()
           
            pvlfmark=len(PLVFMarkEntryStatusobj)
            
            
            if programcoursesem == pvlfmark :
                flag=True
            return format_response(True,'',data={'studentmarks': plvf_mark_stud_serializer.data,'prg_cours_int_mark':prg_cours_int_mark.data,"colg_batch_prgm":CollegeBatchProgrammeobj.id,"prgm_sem_id":ProgrammeSemesterid,'desig':desig,"studlistnew":studlistnew,"flag":flag},status_code=status.HTTP_200_OK, template_name='project_mark_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
        
                
class PLVFMarkPublish(APIView):
    def get(self,request):
        try:
            try:
                jsondata = request.GET.get
                colg_batch_prgm = jsondata('colg_batch_prgm')
            
                prgm_sem_id = jsondata('prgm_sem_id')
                exam_id=jsondata('exam_id')

                todaydate=timezone.now()
                datereq=todaydate.strftime('%d-%m-%Y')
                user=request.user
                created_by=user
                created_on=timezone.now()
                user_designation = Group.objects.filter(user=user).all()
                desg=[]
                for i in user_designation:
                    desg.append(i.name)
                CollegeBatchProgrammeSemesterobj=CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=prgm_sem_id,college_batch_prgm_id=colg_batch_prgm).first()
                newlist=[]
                programmecoursesemesterobj=ProgrammeCourseSemester.objects.filter(programme_semester_id=prgm_sem_id).all()
                for i in programmecoursesemesterobj:
                    newlist.append(i.id)
                
            
                PLVFMarkEntryStatuschkobj=PLVFMarkEntryStatus.objects.filter(colg_batch_prgm_sem_id=CollegeBatchProgrammeSemesterobj.id,exam_id=exam_id,programme_course_semester_id__in=newlist).all()
                for mark in PLVFMarkEntryStatuschkobj:
                    
                    mark.river.status.approve(as_user=user,next_state=State.objects.get(label="ASO APPROVED"))
                    mark.comments="ASO Approved"
                    mark.updated_by=created_by
                    mark.updated_on=created_on
                                    
                bulk_update_with_history(PLVFMarkEntryStatuschkobj, PLVFMarkEntryStatus, ['status','comments','updated_by','updated_on'], batch_size=500)
               
            except RiverException as e: 
                try:
                
                    
                    
                    newlist=[]
                    programmecoursesemesterobj=ProgrammeCourseSemester.objects.filter(programme_semester_id=prgm_sem_id).all()
                    for i in programmecoursesemesterobj:
                        newlist.append(i.id)
            
                    PLVFMarkEntryStatuschkobj=PLVFMarkEntryStatus.objects.filter(colg_batch_prgm_sem_id=CollegeBatchProgrammeSemesterobj.id,exam_id=exam_id,programme_course_semester_id__in=newlist).all()
                    
                    for mark in PLVFMarkEntryStatuschkobj:
                        mark.river.status.approve(as_user=user,next_state=State.objects.get(label="SO APPROVED"))
                        mark.comments="SO Approved"
                        mark.updated_by=created_by
                        mark.updated_on=created_on
                                        
                    bulk_update_with_history(PLVFMarkEntryStatuschkobj, PLVFMarkEntryStatus, ['status','comments','updated_by','updated_on'], batch_size=500)
                    
                except RiverException as e: 
                
                   
                       
                   
                        
                    user=request.user
                    created_by=user
                
                    user_designation = Group.objects.filter(user=user).all()
                    desg=[]
                    for i in user_designation:
                        desg.append(i.name)
                        
                    if("Section Officer" in desg):
                        stateid=State.objects.filter(label="ACTIVE").first()
                       
                        
                    
                    
                        PLVFMarkEntryStatuschkobj=PLVFMarkEntryStatus.objects.filter(colg_batch_prgm_sem_id=CollegeBatchProgrammeSemesterobj.id,exam_id=exam_id,programme_course_semester_id__in=newlist).first()
                        
                        if PLVFMarkEntryStatuschkobj.status==stateid:
                            
                            return format_response(False,ASO_NOT_APPROVED,{},status_code=status.HTTP_201_CREATED, template_name='exam-registration/exam-registration-approval.html')
                            
                        else:
                                
                            return format_response(False,PLVFMARK_ALREDAY_APPROVED,{},status_code=status.HTTP_201_CREATED, template_name='exam-registration/exam-registration-approval.html') 
                            
                    else:
                        
                        asostateid=State.objects.filter(label="ASO APPROVED").first()
                        
                        PLVFMarkEntryStatuschkobj=PLVFMarkEntryStatus.objects.filter(colg_batch_prgm_sem_id=CollegeBatchProgrammeSemesterobj.id,exam_id=exam_id,programme_course_semester_id__in=newlist).first()
                        
                        if PLVFMarkEntryStatuschkobj.status==asostateid:
                            return format_response(False,PLVFMARK_ALREDAY_APPROVED,{},status_code=status.HTTP_201_CREATED, template_name='exam-registration/exam-registration-approval.html') 
                        
                            
                       

            return format_response(True,PLVF_APPROVE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK, template_name='project_mark_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
