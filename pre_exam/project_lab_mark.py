from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
from util.models import *
from django.db.models import F, FloatField, Prefetch, Q, Sum
from django.db.models.functions import Cast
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

def mark_decryption(encryp_mark):
    """
    Returns decrypted mark
    """

    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()

    f = Fernet(private_key.encode())
    lenth=len(encryp_mark) - 1
    mymark=encryp_mark[2:lenth]
    decrypted_message = f.decrypt((str(mymark).encode()))
    decry_mark = decrypted_message.decode()
    return decry_mark

def mark_encryption(mark):
    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
        f = Fernet(private_key.encode())
    encrypted_mark = f.encrypt(mark.encode())
    return encrypted_mark

def mark_regen_check_update(stud_sem_list,user,check=False,update=False):
    """Mark Change Check and Update for PG Dissertation."""

    try:
        plvf_update_list = []
        count = 0
        for stud_sem in stud_sem_list:

            programme_semester=stud_sem.colg_batch_prgm_sem.prgm_semester

            progm_cours_sem_list=ProgrammeCourseSemester.objects.filter(
                programme_semester=programme_semester,
                course__course_type__code__in=[206] #Course Type Dissertation
            ).order_by('course_order')
            for prgm_crs_sem in progm_cours_sem_list:
                
                studcours=StudentSemesterCourse.objects.filter(student_semester=stud_sem,prgm_sem_course=prgm_crs_sem).first()
                if studcours:
                
                    PLVFmark=PLVFMarkEntry.objects.filter(student_semester_course=studcours).first()
                    if PLVFmark:
                        
                        plvf_mrk = mark_decryption(PLVFmark.mark)
                        dfm_mrk_obj = FalseNumberMark.objects.filter(digital_false_no=PLVFmark.digital_false_no).first()
                        if dfm_mrk_obj:
                            dfm_mrk = dfm_mrk_obj.mark
                        else:
                            logger.warning("\nEvaluation Not Complete\n")
                            return False,0
                        
                        addtnl_plvf_obj = PLVFAdditionalMarkEntry.objects.filter(plvf_dfm_mrk = PLVFmark).first()

                        if addtnl_plvf_obj:
                            viva_mrk = mark_decryption(addtnl_plvf_obj.mark)
                        else:
                            logger.warning("\nAdditional Mark Not Found!!!\n")
                            return False,0
                        
                        ### viva mark is 'none' for students who are absent for viva ###
                        if viva_mrk == 'none':
                            new_plvf = mark_decryption(dfm_mrk)
                            pg_projviva_fail = True

                        else:
                            pg_projviva_fail = False
                            new_plvf = str(float(mark_decryption(dfm_mrk)) + float(viva_mrk))
                        
                        if new_plvf != plvf_mrk:
                            count += 1
                            if update:

                                ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=prgm_crs_sem.programme_semester.id).first()
                                programid=ProgrammeSemesterobj.programme.id
                                programtypeobj=Programme.objects.filter(id=programid).first()
                                programtype=programtypeobj.programme_type.id

                                coursparam=CourseParameters.objects.filter(code=ESA_PASS_MINIMUM_CODE).first()
                                coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=programtype).first()
                                maxMark=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course_id=prgm_crs_sem.course.id,status_id=ACTIVE_STATE).last().course_parmas_value

                                if not pg_projviva_fail:
                                    if new_plvf:
                                        pass_min_diff=float(maxMark)-float((round_off(new_plvf)))
                                    else:
                                        pass_min_diff=float(maxMark)
                                    
                                    if pass_min_diff < 0:
                                        pass_min_diff=0
                                    
                                    if pass_min_diff == 0:
                                        result_status=True
                                    else:
                                        result_status=False
                                else:
                                    result_status = False

                                encrypted_mark = mark_encryption(new_plvf)
                                
                                plvf = PLVFMarkEntry(pk=PLVFmark.id,created_on=PLVFmark.created_on,created_by=PLVFmark.created_by,comments="REGENERATED",updated_by=user,updated_on=timezone.now(),result_status=result_status,mark=encrypted_mark)
                                plvf_update_list.append(plvf)

        ### Updates with history and returns True and count ###  
        if update:
            update_plvf = bulk_update_with_history(plvf_update_list,PLVFMarkEntry,fields=["result_status","mark","comments","updated_by","updated_on"],batch_size=500)
            return True, count
        ### On check returns True and count if count not zero
        if check:
            if count != 0:
                return True, count
            else:
                return False, count            
                      

    except Exception as e:
        logger.error(e,exc_info=True)
        return None
    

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
            
            crs_code_typlist = [206,207,208,218,221]
           
            course = ProgrammeCourseSemester.objects.filter(programme_semester=ProgrammeSemesterobj,course__course_type__code__in=crs_code_typlist).all()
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
            course_id = request.data["course_id"]

            ### Course with different course param ###
            viva_courses = ["BAHE 114","BAHE 144"]
            ### The courses inside the list needs additional plvf marks. ###
            additnl_mrk_cors_lst = ["MMCJ C16",]

            course_code = CourseMaster.objects.filter(pk = course_id).first().code

            additnl_mrk = course_code in additnl_mrk_cors_lst
            viva_mrk = course_code in viva_courses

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

            course_obj = programcoursesem.course
            prgm_group_title = programcoursesem.programme_semester.programme.programme_group.title
            prgm_type_code = programcoursesem.programme_semester.programme.programme_type.code

            courseid=programcoursesem.course.id
            # CourseParametersobj=CourseParameters.objects.filter(code=MAX_ESA_COURSE_PARAM_CODE).first()
            ### Setup 
            
            CourseParametersobj=CourseParameters.objects.filter(
                code=MAX_VIVA_MARK if viva_mrk else MAX_ESA_COURSE_PARAM_CODE
                ).first()

            courseparameterid=CourseParametersobj.id
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=programcoursesem.programme_semester.id).first()
            programid=ProgrammeSemesterobj.programme.id
            programtypeobj=Programme.objects.filter(id=programid).first()
            CourseParametersProgrammeTypeobj=CourseParametersProgrammeType.objects.filter(course_parms_id=courseparameterid,programme_type_id=programtypeobj.programme_type.id).first()
            course_parampgmtyp_id=CourseParametersProgrammeTypeobj.id
            CourseParamsValueobj=CourseParamsValue.objects.filter(course_parms_programme_type_id=CourseParametersProgrammeTypeobj.id,course_id=courseid).first()
            # Course Param value here
            # TODO: If additional mark is True
            #       need an additional max esa course param
            # if additnl_mrk:
            #     # course param of additional "maximum_additional_value" = "None"
            #     pass

            course_parmas_value=CourseParamsValueobj.course_parmas_value
            
            stud_list = serializer_data.data
            final_stud_list = []
            ### For RegularPG and Newgen PG Dissertation only list students who have submitted the project ###
            if prgm_type_code in [PGM_TYPE_CODE_NEW_GEN,PGM_TYPE_CODE_PG_REG] and prgm_group_title == PG_PGM_TITLE and course_obj.course_type.id == COURSE_TYPE_DISSERTATION:
                for item in stud_list:
                    if DissertationUploadStatus.objects.filter(exam_registration_course = item['id'],status_id = COMPLETED_STATE).exists():
                        final_stud_list.append(item)
            else:
                final_stud_list = stud_list


            return format_response(True,STUDENT_LIST_FETCH_MSG,data={'student_list':final_stud_list,"maxmimum_value":course_parmas_value,"additional_marks":additnl_mrk},status_code=status.HTTP_201_CREATED,template_name='plvf_mark_entry.html')
        except Exception as e:
            logger.error(e,exc_info=True)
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

            ### Course with different course param ###
            viva_courses = ["BAHE 114"]
            ### The courses inside the list needs additional plvf marks. ###
            adtnl_intership_cors_lst = ["MMCJ C16",]
            

            programme_course_semester=request.data['programme_course_semester']
            college_batch_prgm_sem=request.data['college_batch_prgm_sem']
            exam_id=request.data['exam_id']

            user=request.user
            # created_by=user   
            created_on=timezone.now()
            
            prg_crs_sem_obj =ProgrammeCourseSemester.objects.filter(id=programme_course_semester).first()
            course_obj = prg_crs_sem_obj.course
            prgm_group_title = prg_crs_sem_obj.programme_semester.programme.programme_group.title
            prgm_class_code = prg_crs_sem_obj.programme_semester.programme.programme_class.code

            if prgm_group_title == PG_PGM_TITLE and course_obj.course_type.id == COURSE_TYPE_DISSERTATION:
                for item in marklistt:
                    if item['plvf_mark']=='':
                        item['plvf_mark'] = 'none'

                marklist = list(unique_everseen(marklistt))
                
            else:
                marklist=list(unique_everseen([x for x in marklistt if x['plvf_mark']!='']))

            # return format_response(False,"Project Test Break.",status_code=status.HTTP_201_CREATED,template_name=None)

            newinternallist=[]
            Markexsistancecheck=PLVFMarkEntryStatus.objects.filter(
                programme_course_semester_id=programme_course_semester,
                colg_batch_prgm_sem_id=college_batch_prgm_sem,
                exam_id=exam_id
            ).first()

            if not Markexsistancecheck :                
                for j in marklist:
                    student_semester_course=j.get('student_semester_course')
                    
                    if j.get('plvf_mark') != 'none':
                        PLVF_mark=float(j.get('plvf_mark'))
                        pg_projviva_fail = False
                    else:
                        PLVF_mark=0
                        pg_projviva_fail = True

                    digital_false_no=j.get('digital_false_no')
                    
                    ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=programme_course_semester).first()
                    ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=ProgrammeCourseSemesterobj.programme_semester.id).first()
                    programid=ProgrammeSemesterobj.programme.id
                    programtypeobj=Programme.objects.filter(id=programid).first()
                    programtype=programtypeobj.programme_type.id
                    coursparam=CourseParameters.objects.filter(
                        code=VIVA_PASS_MIN if course_obj.code in viva_courses else ESA_PASS_MINIMUM_CODE
                        ).first()
                    coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=programtype).first()
                    maxMark=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course_id=ProgrammeCourseSemesterobj.course.id,status_id=ACTIVE_STATE).last().course_parmas_value
                    
                    ### PG Dissertation viva marks are added with already submited Dissertation material evaluated marks ###
                    if prgm_group_title == PG_PGM_TITLE and prgm_class_code not in [PGM_CLASS_CODE_MBA, PGM_CLASS_CODE_MCA]:
                        if course_obj.course_type.id == COURSE_TYPE_DISSERTATION:
                            dfm_mark_obj = FalseNumberMark.objects.filter(digital_false_no_id = digital_false_no).first()

                            if not dfm_mark_obj:
                                dfm_obj = DigitalFalseNumber.objects.filter(id=digital_false_no).first()
                                dfm_mark_obj = FalseNumberMark.objects.filter(
                                    digital_false_no__exam_registration_course__student_semester_course = dfm_obj.exam_registration_course.student_semester_course
                                ).first()
                        

                            if dfm_mark_obj:
                                PLVF_mark += float(mark_decryption(dfm_mark_obj.mark))

                            else:
                                # # TEST
                                # proj_mark_encr = "b'gAAAAABi3nW7HbQFwDMUWMZK_f3mBplxjQIeg1BpDJKyRg5CNRzq4gjX4jJEwfJjLgfuYlLTjGC5i_ItapjM_9w9DCnwf_LKmw=='"
                                # proj_mark = mark_decryption(proj_mark_encr)
                                # print(f"\nPROJMARK:::: {proj_mark=}")
                                # PLVF_mark += float(proj_mark)
                                
                                return format_response(False,"Project Evaluation Not Complete.",status_code=status.HTTP_201_CREATED,template_name=None)
                        elif  course_obj.code in adtnl_intership_cors_lst:
                            PLVF_mark += float(j.get('addtnl_mark'))

                    ### For PG if student is absent for project viva, fails regardless the project mark ###
                    if not pg_projviva_fail:
                        if PLVF_mark:
                            pass_min_diff=float(maxMark)-float((round_off(str(PLVF_mark))))
                        else:
                            pass_min_diff=float(maxMark)
                        
                        if pass_min_diff < 0:
                            pass_min_diff=0
                        if pass_min_diff == 0:
                            result_status=True
                        else:
                            result_status=False
                    else:
                        result_status = False

                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    f = Fernet(private_key.encode())


                    if course_obj.code in adtnl_intership_cors_lst:
                        encrypted_mark = f.encrypt(j.get('plvf_mark').encode())
                    else:
                        encrypted_mark = f.encrypt(str(PLVF_mark).encode())

                    # encrypted_mark = f.encrypt(final_mark)
                    decrypted_message = f.decrypt(encrypted_mark)
        
                    internalmarkobj = PLVFMarkEntry(digital_false_no_id=digital_false_no,student_semester_course_id=student_semester_course,mark=encrypted_mark,created_by=user,created_on=created_on,is_locked=False,result_status=result_status)
                    newinternallist.append(internalmarkobj)

                notif_objs = bulk_create_with_history(newinternallist, PLVFMarkEntry, batch_size=500)
                
                ## PG PLVF mark entry ##
                if prgm_group_title == PG_PGM_TITLE and (course_obj.course_type.id == COURSE_TYPE_DISSERTATION or course_obj.code in adtnl_intership_cors_lst):
                    newaddtnllist = []
                    for i in range(len(notif_objs)):
                        if course_obj.course_type.id == COURSE_TYPE_DISSERTATION:
                            addtnl_mrk_type = PLVF_ADDITNL_TYPE_CODE_PROJECT_VIVA
                            addtnl_mrk = marklist[i]["plvf_mark"]
                            
                        elif course_obj.code in adtnl_intership_cors_lst:
                            addtnl_mrk_type = PLVF_ADDITNL_TYPE_CODE_INTERNSHIP
                            addtnl_mrk = marklist[i]["addtnl_mark"]
                        
                        encr_addtnl_mrk = f.encrypt(str(addtnl_mrk).encode())

                        if notif_objs[i].student_semester_course.id == int(marklist[i]['student_semester_course']):

                            plvf_type = PLVFAddtioanMarkType.objects.get(code=addtnl_mrk_type)
                            additionalmarkobj = PLVFAdditionalMarkEntry(created_by=user,created_on=created_on,plvf_dfm_mrk=notif_objs[i],plvf_addtnl_type=plvf_type,mark=encr_addtnl_mrk)
                            newaddtnllist.append(additionalmarkobj)

                        else:
                            return format_response(False,"Mark Entry couldn't be processed.",status_code=status.HTTP_201_CREATED,template_name=None)

                    addtnl_objs = bulk_create_with_history(newaddtnllist, PLVFAdditionalMarkEntry, batch_size=500)

                PLVFMarkEntryStatusSerializers=PLVFMarkEntryStatusSerializer(data=request.data)
                if PLVFMarkEntryStatusSerializers.is_valid(raise_exception=True):
                    stateid=State.objects.filter(label=ACTIVE).first()
                    PLVFMarkEntryStatusobj=PLVFMarkEntryStatusSerializers.save(created_by=user,programme_course_semester_id=programme_course_semester,colg_batch_prgm_sem_id=college_batch_prgm_sem,exam_id=exam_id,created_on=created_on,status_id=stateid.id)
                    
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
                # print(f"\n{Markexsistancecheck=}")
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

            exam_id = jsondata('exam_id')

            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desig=[]
            for i in user_designation:

                desig.append(i.name)
            
            flag=False
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(programme_id=prg,semester_id=sem).first()

            crs_code_typlist = [206,207,208,218,221]

            ProgrammeSemesterid=ProgrammeSemesterobj.id
            batchobj=Batch.objects.filter(academic_year_id=adm_id).first()
            CollegeDepartmentobj=CollegeDepartment.objects.filter(college_id=college_id).all()
            CollegeProgrammeobj=CollegeProgramme.objects.filter(programme_id=prg,college_department__in=CollegeDepartmentobj).first()
            CollegeBatchProgrammeobj=CollegeBatchProgramme.objects.filter(college_programm=CollegeProgrammeobj,batch=batchobj).first()
            # colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=ProgrammeSemesterid,college_batch_prgm=CollegeBatchProgrammeobj).all()
            
            
            # StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(prgm_sem_course__programme_semester__programme_id=prg,prgm_sem_course__programme_semester__semester_id=sem,student_semester__colg_batch_prgm_sem__in=colg_batch_prgm_sem).distinct('prgm_sem_course').count()
            # colg_batch_prgm=CollegeBatchProgrammeobj.id
            studentlist=[]
            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=ProgrammeSemesterobj.id,college_batch_prgm=CollegeBatchProgrammeobj).all()
            for clgbatchprgmsem in colg_batch_prgm_sem:
                studentlist.append(clgbatchprgmsem.id)
           
               
            student_semesters = StudentSemester.objects.filter(colg_batch_prgm_sem__in=studentlist).order_by('student_details__candidate_code')
            studsemlist=[]
            for i in student_semesters:
                studsemlist.append(i)
            
            plvf_mark_stud_serializer=PlvfMarkStudentSerializer(studsemlist,many=True, context={"exam_id":exam_id})

            prgm_group_title = ProgrammeSemesterobj.programme.programme_group.title
            if prgm_group_title == PG_PGM_TITLE:
                mark_regen,regen_count = mark_regen_check_update(studsemlist,user,check= True)
            else:
                mark_regen = False
                regen_count = 0

            studcours=StudentSemesterCourse.objects.filter(student_semester__in=studsemlist).all()
            studlistnew=[]
            for stud in studcours:
                studlistnew.append(stud.id)
            programmecoursesemester=ProgrammeCourseSemester.objects.filter(programme_semester=ProgrammeSemesterobj,course__course_type__code__in=crs_code_typlist).order_by('course_order')
            prg_cours_int_mark=ProjectProgrammeCourseSemesterInnternalmarkserializer(programmecoursesemester,many=True)
            
            ProgrammeSemesterid=ProgrammeSemesterobj.id
           
            
            ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(programme_semester_id=ProgrammeSemesterid,course__course_type__code__in=crs_code_typlist).all()
            programcoursesem=len(ProgrammeCourseSemesterobj)
           
            PLVFMarkEntryStatusobj=PLVFMarkEntryStatus.objects.filter(colg_batch_prgm_sem_id__in=studentlist,programme_course_semester__in=ProgrammeCourseSemesterobj).all()
           
            pvlfmark=len(PLVFMarkEntryStatusobj)
            
            
            if programcoursesem == pvlfmark :
                flag=True

            # NOTE: As scheme selection is not implemented the above condition is not met thus preventing
            ## approval.
            ## TODO: Change after scheme selection is implemented.
            if pvlfmark>=1:
                flag=True

            return format_response(True,'',data={'studentmarks': plvf_mark_stud_serializer.data,'prg_cours_int_mark':prg_cours_int_mark.data,"colg_batch_prgm":CollegeBatchProgrammeobj.id,"prgm_sem_id":ProgrammeSemesterid,'desig':desig,"studlistnew":studlistnew,"flag":flag,"markregen":mark_regen,"regencount":regen_count},status_code=status.HTTP_200_OK, template_name='project_mark_list.html')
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
        
class PLVFMarkRegeneration(APIView):
    def post(self,request):
        try:
            user = request.user
            
            prg = request.data["prgm"]
            sem = request.data["sem"]
            adm_id=request.data["adm_id"]
            college_id=request.data["college_id"]

            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(programme_id=prg,semester_id=sem).first()
            
            batchobj=Batch.objects.filter(academic_year_id=adm_id).first()
            CollegeDepartmentobj=CollegeDepartment.objects.filter(college_id=college_id).all()
            CollegeProgrammeobj=CollegeProgramme.objects.filter(programme_id=prg,college_department__in=CollegeDepartmentobj).first()
            CollegeBatchProgrammeobj=CollegeBatchProgramme.objects.filter(college_programm=CollegeProgrammeobj,batch=batchobj).first()

            studentlist=[]
            colg_batch_prgm_sem = CollegeBatchProgrammeSemester.objects.filter(prgm_semester_id=ProgrammeSemesterobj.id,college_batch_prgm=CollegeBatchProgrammeobj).all()
            for clgbatchprgmsem in colg_batch_prgm_sem:
                studentlist.append(clgbatchprgmsem.id)
           
               
            student_semesters = StudentSemester.objects.filter(colg_batch_prgm_sem__in=studentlist).order_by('student_details__candidate_code')
            studsemlist=[]
            for i in student_semesters:
                studsemlist.append(i)


            regen_status,count = mark_regen_check_update(studsemlist,user,update=True)

            return format_response(True,f'Regeneration Successfull ({count})',data={},status_code=status.HTTP_200_OK, template_name='project_mark_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='project_mark_list.html')




class ProjectVivaReEntryMark(APIView): 

    def get(self,request):
        try:
            

            
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={},
                                   status_code=status.HTTP_200_OK, template_name='project_viva_reEntry.html')
   
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,
                                   status_code=status.HTTP_400_BAD_REQUEST,template_name='project_viva_reEntry.html')                  
    
    def post(self,request):
        try:
            
            candidatecode = request.data.get("candidatecode")
            

            candname_obj=UserProfiles.objects.filter(
                user__username=candidatecode
            ).first()
            candname=candname_obj.full_name

            return format_response(True,PRGTYPE_SUCCESS_FETCH_MSG,data={
                'candname':candname
            },status_code=status.HTTP_200_OK,template_name='project_viva_reEntry.html')
        
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,
                                   status_code=status.HTTP_400_BAD_REQUEST,template_name='project_viva_reEntry.html')
        



class ProjectCourseList(APIView):
    def post(self, request):
        try:
            
            jsondata = request.POST.get
            candidatecode = request.POST.get("candcode")
            sem = jsondata("sem")
            acadamicyear = jsondata("acadamicyear")
            
            courseObject=StudentSemesterCourse.objects.filter(
                student_semester__student_details__candidate_code=candidatecode,
                prgm_sem_course__programme_semester__semester_id=sem,
                prgm_sem_course__course__course_type_id=7

            )

            course_list = []
            for crs in courseObject:
                course_list.append({
                    'courseId': crs.prgm_sem_course.course.id,
                    'courseName': f"{crs.prgm_sem_course.course.title} - {crs.prgm_sem_course.course.code}"
                })

        
            return format_response(
                True,
                EXAM_FETCH_SUCCESS_MSG,
                data={'course': course_list},
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            logger.error(request.data)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        


class StudentExamCodeFetch(APIView):

    def post(self,request):
        try:
            candid = request.data.get("candid")
            sem=request.data.get("sem")
            studet=StudentDetail.objects.filter(candidate_code=candid).last()
            studentname=studet.student.user.first_name + ' ' + studet.student.user.last_name 
            coursename = request.data.get("coursename")
            
            #To fetch coursename and coursecode from CourseMaster
            courseid = CourseMaster.objects.filter(id = coursename).first()
            course = {'coursename' :courseid.name , 
                    'coursecode' :courseid.code }
             

            #taking examcode from studentsemester. 

            check_can_sem=StudentSemester.objects.filter(
                student_details__candidate_code=candid,
            ).first()

            pgm_code=check_can_sem.colg_batch_prgm_sem.prgm_semester.programme.code 

            program_sem=check_can_sem.colg_batch_prgm_sem.prgm_semester.id
            
            ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(
                programme_semester_id=program_sem
            ).first()


            scheme=ProgrammeCourseSemesterobj.scheme.id

            exam_prgm_sem=ExamProgrammeSemesterMapping.objects.filter(
                programme_semester__programme__code = pgm_code,
                programme_semester__semester__title = sem,
                scheme_id=scheme
            )
            

            examcode=[]

            for i in exam_prgm_sem:
                examcode.append(i.exam.code)
            
            
            examregstatus_obj=ExamRegistration.objects.filter(
                exam__code__in=examcode,
                student_semester__student_details__candidate_code=candid
            ).values_list('exam__code', flat=True)

            examcodes = [code for code in examcode if code not in examregstatus_obj]
            
            result_publish_codes = ResultPublish.objects.filter(
                exam__code__in=examcode
            ).values_list('exam__code', flat=True)

            exam_code = [code for code in examcodes if code not in result_publish_codes]
            
            if len(exam_code) < 1:
                
                exam_code = [int(code) for code in examregstatus_obj]
                exam_code = max(exam_code)
            
                exam_code=[str(exam_code)]
            
                       
            return format_response(
            True,
            FETCH_SUCCESS_MSG,

            data={'examcode':exam_code,
                  'studname':studentname,
                  'course' :course},
            status_code=status.HTTP_200_OK,
            template_name="casupplementary.html"
        )
                     
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="casupplementary.html",
            )
        

class FetchProjectMarks(APIView):

    def post(self, request):
        try:
            candidate_code = request.data.get("candid")
            exam_code = request.data.get('examcode')
            semester = request.data.get('sem')

            with open("public_key_certificate.pem", "r") as privatefile:
                private_key_cert = privatefile.read()
            f_cert = Fernet(private_key_cert.encode())

            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()

            f_mark = Fernet(private_key.encode())

           
            
            StudentSemesterCourse_obj=StudentSemesterCourse.objects.filter(
                student_semester__student_details__candidate_code=candidate_code,
                prgm_sem_course__status_id__in=ACTIVE_AND_CLOSED,
                prgm_sem_course__programme_semester__semester_id=semester,
                prgm_sem_course__course__course_type_id=7,
                
            )
            
            examregcousr = ExamRegistrationCourseMapper.objects.filter(
                student_semester_course__in=StudentSemesterCourse_obj
            )

            digitfalsenum = set(
                    DigitalFalseNumber.objects.filter(
                        exam_registration_course__in=examregcousr
                    ).values_list("id", flat=True)
            )

            FalseNumberMarkobj=FalseNumberMark.objects.filter(
                digital_false_no_id__in=digitfalsenum
            )
            
            project_esa=0

            project_marks_list=[]
            
            for mark in FalseNumberMarkobj:

                digi_mark = mark.digital_false_no
                plvf_value = 0
                lenth = len(mark.mark) - 1
                plvfmark = mark.mark[2:lenth]

                decrypted_message = f_mark.decrypt(
                    (str(plvfmark).encode())
                )
                plvf_mark_dict = {
                    "plvf_mark": decrypted_message.decode()
                }

                plvf_value = plvf_mark_dict["plvf_mark"]
                

                project_marks_list.append(float(plvf_value))
            
            
            if len(project_marks_list) > 1:

                project_esa=max(project_marks_list)
            else:
                project_esa=project_marks_list[0]
            


            examregstatus_obj=ExamRegistration.objects.filter(
                exam__code=exam_code,
                student_semester__student_details__candidate_code=candidate_code
            )

            examregstatus=False
            if examregstatus_obj:
                examregstatus=True
            
            

            return format_response(
                True,
                EXAM_FETCH_SUCCESS_MSG,
                data={'examregstatus':examregstatus,'project_esa':project_esa },
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            logger.error(request.data)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )


class ProjectMarkSave(APIView):

    def post(self,request):
        try:
            user_id=request.user.id

            candidate_code = request.data.get("candidatecode")
            exam_code = request.data.get('examcode')
            semester = request.data.get('semester')
            projectEsa = request.data.get('esamark')
            vivamark = request.data.get('vivamark')
            course = request.data.get('course')
            

           

            dfm_object=ExamRegistrationCourseMapper.objects.filter(
                exam_registration__exam__code=exam_code,
                student_semester_course__prgm_sem_course__programme_semester__semester_id=semester,
                exam_registration__student_semester__student_details__candidate_code=candidate_code,
                student_semester_course__prgm_sem_course__course__course_type_id='7'
            )

            digitfalsenum =DigitalFalseNumber.objects.filter(
                        exam_registration_course__in=dfm_object
                    ).first()
            
            
            # marking absent for all other registrations
            exmregcours=ExamRegistrationCourseMapper.objects.filter(
                
                student_semester_course__prgm_sem_course__programme_semester__semester_id=semester,
                exam_registration__student_semester__student_details__candidate_code=candidate_code,
                student_semester_course__prgm_sem_course__course__course_type_id='7'
            ).exclude(exam_registration__exam__code=exam_code).update(status_id=25)

            


            plvf_total_mark=float(projectEsa)+float(vivamark)

            crs_prms_pass_min = (
                        CourseParamsValue.objects.filter(
                            course_id=course,
                            course_parms_programme_type__course_parms__title="Course Pass Minimum",
                            # course_parms_programme_type__programme_type_id='7',
                        )
                        .values("course__code")
                        .order_by("course__code")
                        .annotate(
                            mrk_flt=Cast("course_parmas_value", FloatField())
                        )
                        .annotate(max_mark=Sum("mrk_flt"))
                    )
            
            coursepassmin = crs_prms_pass_min[0]['mrk_flt']
            

            result_status=False
            if  plvf_total_mark >= coursepassmin:
                result_status=True


            plvf_total_mark=mark_encryption(str(plvf_total_mark))


            
            
            StudentSemesterCourse_obj=StudentSemesterCourse.objects.filter(
                student_semester__student_details__candidate_code=candidate_code,
                prgm_sem_course__status_id__in=ACTIVE_AND_CLOSED,
                prgm_sem_course__programme_semester__semester_id=semester,
                prgm_sem_course__course__course_type_id=7,
                
            )
            
            
            PLVFMarkEntry_obj=PLVFMarkEntry.objects.create(
                digital_false_no=digitfalsenum,
                result_status=result_status,
                student_semester_course_id=StudentSemesterCourse_obj[0].id,
                mark=plvf_total_mark,
                created_by_id=user_id,
                created_on=timezone.now()
            )
            

            vivamark=mark_encryption(str(vivamark))

            PLVFAdditionalMarkEntry_obj=PLVFAdditionalMarkEntry.objects.create(
                plvf_dfm_mrk=PLVFMarkEntry_obj,
                plvf_addtnl_type_id=1,
                mark=vivamark,
                created_by_id=user_id,
                result_status="",
                created_on=timezone.now()
            )

            
            

            return format_response(
                True,
                EXAM_FETCH_SUCCESS_MSG,
                data={'msg':1},
                status_code=status.HTTP_200_OK,
                template_name="casupplementary.html",
            )
        
        except Exception as e:
            logger.error(e,exc_info=True)
            logger.error(request.data)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
