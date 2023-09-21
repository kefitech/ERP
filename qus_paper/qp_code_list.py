from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from pre_exam.serializers import ProgrammeClassSerializer, ProgrammeGroupSerializer 
from util.models import *
from rest_framework.response import Response
from django.http import HttpResponse
from util.constants import *
from util.serializers import  CollegeSerializer, DistrictSerializers, ExamNameSerializer, ExamRecheduleListSerializer, ExamScheduleSerializer, ProgrammeMasterSerializers, ProgrammePanelSerializers, ProgrammeTypeMasterSerializers, SchemeMasterSerializer, SemesterMasterSerializer

from.serializers import *
from .serializers import QuestionpapernewSerializer
import logging,traceback
from django.shortcuts import render
import json
from django.utils import timezone
logger=logging.getLogger(__name__)
from random import randint

from django.contrib import messages
from django.http import HttpResponse
from rest_framework import status
from random import randint
from util import loggings
from iteration_utilities import unique_everseen




#================================================================================#
#                QP_CODE LGET AND POST  API STARTS                          #
#================================================================================#

class QpList(ListAPIView):

    
    def get(self,request):

        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            status_data = [ACTIVE_STATE]
            schedule_status_data = [ACTIVE_STATE,PENDING_STATE]
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)   
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()       
            prgm_cors = ProgrammeCourseSemester.objects.filter(programme_semester__in=prpg_sem)
            schld = ExaminationSchedule.objects.filter(programme_semester_course__in=prgm_cors,status__in=schedule_status_data).all()
            exam_dtls_list = []
            for x in schld:
                exam_dtls_list.append({"exam_title":x.exam.title,"exam_code":x.exam.code,"exam_id":x.exam.id,"prgm_name":x.programme_semester_course.programme_semester.programme.title,"sem_name":x.programme_semester_course.programme_semester.semester.title,"exam_name":x.exam.title,"schedule_status":x.status.label})         
            exam_data = list(unique_everseen(exam_dtls_list))
            exam_data = list(unique_everseen(exam_dtls_list))
            exam_data.sort(key=lambda x:x.get("exam_code"))
            return format_response(True,EXAM_DETAILS_FETCH_SUCCESS_MSG,data={"exam_data":exam_data},status_code=status.HTTP_202_ACCEPTED,template_name='qp_code_list.html')
            
        
            
                 
            
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class QpListtable(ListAPIView):      
    def post(self,request):
        
        try:
            data=request.data    
            exam= request.data["exm_code"] 
            scheme=request.data["scheme"]
            examdata=Examination.objects.get(id=int(exam))
            courses=[]
            examprogrammapping=ExamProgrammeSemesterMapping.objects.filter(exam=examdata)
            for exm in examprogrammapping:
            
                prgame=ProgrammeCourseSemester.objects.filter(programme_semester=exm.programme_semester)
            
                for prg in prgame:
                
                    courses.append(prg.course)
                
            quspaperuplad=[]
            qusmapper=[]
            srilazer=[]
            for cour in courses:

                QPblueprint=QuestionPaperBluePrintMaster.objects.filter(course=cour)
            
                
                for qpb in QPblueprint:
                
                    qpupload=QuestionPaper.objects.filter(qp_pattern=qpb)

                    for qb in qpupload:
                        
                        qsexam=QuestionPaperExamMapper.objects.filter(qp_id=qb.id,exam_id=examdata.id)
                        if qsexam:
                            for qs in qsexam:
                                qusmapper.append(qs)
                   
            Qus_status=[] 
            Qus_data=[]
            for qus in qusmapper:
                qpserializer=QuestionpapernewSerializer(qus.qp)
                
                qusdata=qpserializer.data    
                Qus_status.append(qusdata)
            for qus in  Qus_status:
                Qus_data.append({"coursename": qus["coursename"],"coursecode": qus["coursecode"],"qp_code": qus["qp_code"],"status": qus["status"]}) 
            
       
            Qus_data = list(unique_everseen(Qus_data))
            Qus_data.sort(key=lambda x:x.get("qp_code"))
            return format_response(True,QUESTION_PAPER_LIST_FETCHED,data={"data_list":Qus_data,"scheme":scheme,"exam":exam},status_code=status.HTTP_201_CREATED,template_name='qp_code_list.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class QplistPrgmSem(ListAPIView):
    def get(self,request):
        try:
            
            exam_id = request.GET.get("exam_id")
           
            exm_date = ExaminationDate.objects.filter(exam_id=exam_id,purpose=EXAM_WITH_PENALITY).first()
           
            exm_prgm_sem = ExamProgrammeSemesterMapping.objects.filter(exam_id=exam_id).first()
            serializer_data = ExamProgrammeSemesterMappingFetchSerializer(exm_prgm_sem)
           
            
            return format_response(True,EXAM_WISE_PRGM_SEM,data={"exm":serializer_data.data,"exm_date":exm_date.end_date},status_code=status.HTTP_202_ACCEPTED,template_name='qp_code_list.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
#================================================================================#


class ProgrammeTypeList(ListAPIView):
    
    def get(self,request):
        try:
            

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           
            prgm_type=[]
            prgm_grp=[]
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
                
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    


class ProgrammeGroupWithProgrammeType(ListAPIView):  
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
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="programme_wise_question_paper_count.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    

class ProgrammeClassWithProgrammeGroup(ListAPIView):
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
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="programme_wise_question_paper_count.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    

class ProgrammeList(APIView):
    
    def get(self, request):
        try:
            programmegroup_id = request.GET['programmegroup_id']
            programmetype_id = request.GET['programmetype_id']
            programmeclass_id = request.GET['programmeclass_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_class=programmeclass_id,programme__programme_type=programmetype_id,programme__programme_group=programmegroup_id).order_by('programme__code')
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            programme_serializer=ProgrammePanelSerializers(prgm,many=True)
            return format_response(True,"success",data={'programmes':programme_serializer.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')   

class SchemeWithProgrammeList(ListAPIView):
    def get(self, request):
        try:

            programme_id = request.GET.get('programmeid')
            scheme = SchemeMaster.objects.all()
            sch_list=[]

            unischeme=UniversityRegulationSchemeProgramme.objects.filter(programme=programme_id)
            for scheme in unischeme:
                sch = SchemeMaster.objects.filter(id=scheme.scheme_id).all()
                for sch in sch:
                    sch_list.append(sch)
            scheme_serializer=SchemeMasterSerializer(sch_list,many=True)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'scheme':scheme_serializer.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    
    
class SemesterWithSchemeList(ListAPIView):
    def get(self, request):
        try:
            programme_id = request.GET.get('programme_id')
            scheme_id = request.GET.get('scheme_id')
            sem_list=[]
            sem=ProgrammeSemester.objects.filter(programme=programme_id)
            for sem in sem:
                semester=SemesterMaster.objects.filter(id=sem.semester_id)
                for semester in semester:
                    sem_list.append(semester)
             
            semester_serializer=SemesterMasterSerializer(sem_list,many=True)
       
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'semesters':semester_serializer.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    
   
class ExamWithProgrammeSemList(ListAPIView):
    def get(self,request):
        try:
            program = int(request.GET.get('pgrm_id'))
            semester =int(request.GET.get('sem_id'))
            scheme = int(request.GET.get('scheme_id'))
            exam_list=[]
            examdata=[]
            states=[PRINCIPAL_APPROVED,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE,ACTIVE_STATE]

            programmesem=ProgrammeSemester.objects.filter(semester=semester,programme=program).first()
            programobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesem,scheme=scheme)
            for prg in programobj:
                examdata=Examination.objects.filter(id=prg.exam_id)
                for exam in examdata:
                    exam_list.append(exam)

            exam_serializer=ExamNameSerializer(exam_list,many=True)

       
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'exams':exam_serializer.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    

class DistrictWithExam(ListAPIView):
    def get(self,request):
        try:
            exam = int(request.GET.get('exam_id'))
            examcenter_list=[]
            district_list=[]
            exam_center_data=ExaminationCenterExamMapping.objects.filter(exam=exam)
            for center in exam_center_data:
                    examcenter_list=ExaminationCenter.objects.filter(id=center.exam_center.id)
                    for dis in examcenter_list:
                        district_list.append(dis.College.district.id)


            final_list = list(dict.fromkeys(district_list))
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'districtlist':serializer_class.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    
   
class CollegeWithDistrict(ListAPIView):
    def get(self,request):
        try:
            exam = int(request.GET.get('exam_id'))
            dis_data=request.GET.get('district')
            district_list=json.loads(dis_data)
            examcenter_list=[]
            clg_list=[]
            exam_center_data=ExaminationCenterExamMapping.objects.filter(exam=exam)
            for center in exam_center_data:
                examcenter_list=ExaminationCenter.objects.filter(id=center.exam_center.id)
                for clg in examcenter_list:
                    clg_list.append(clg.College.id)
            cl_list=[]
            for i in district_list.get("id"):
                college_list=AffiliatedCollege.objects.filter(district_id=i,id__in=clg_list).order_by('code').all()
                college = CollegeSerializer(college_list,many=True)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'collegelist':college.data},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')    
   
class ExamQpCodeCourseList(ListAPIView):
    def get(self,request):
        try:
            exam = int(request.GET.get('exam_id'))
            college_data=request.GET.get('college')
            pgrm=int(request.GET.get('programe'))
            semester=int(request.GET.get('semester'))
            college_list=json.loads(college_data)
            data_list=[]
            for i in college_list.get("id"):
                exam_center_data=ExaminationCenterExamMapping.objects.filter(exam_center__College_id=i,exam=exam,exam__prgm_sem__programme=pgrm,exam__prgm_sem__semester=semester).first()
                schedule_serializer=ExamCenterMappingQpcodeSerializer(exam_center_data)
                data_list.append (schedule_serializer.data)


            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'qppaper':data_list},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count.html')    

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count.html')       
   
class ExamQpPaperPrintView(ListAPIView):
    def get(self,request):
        try:
            exam = int(request.GET.get('exam_id'))
            college_data=request.GET.get('college')
            pgrm=int(request.GET.get('programe'))
            semester=int(request.GET.get('semester'))
            scheme=int(request.GET.get('scheme'))

            total=request.GET.get('total')
            regular=request.GET.get('regular')
            supply=request.GET.get('supply')

            college_list=json.loads(college_data)

            exam_obj=Examination.objects.get(id=exam)
            exam_name=exam_obj.title
            exam_code=exam_obj.code


            sem_obj=SemesterMaster.objects.get(id=semester)
            semester_name=sem_obj.title

            pgrm_obj=Programme.objects.get(id=pgrm)
            pgrm_name=pgrm_obj.title
            pcode=pgrm_obj.code

            scheme_obj=SchemeMaster.objects.get(id=scheme)
            scheme_name=scheme_obj.title
            data_list=[]
            for i in college_list.get("id"):
                exam_center_data=ExaminationCenterExamMapping.objects.filter(exam_center__College_id=i,exam=exam,exam__prgm_sem__programme=pgrm,exam__prgm_sem__semester=semester).first()
                schedule_serializer=ExamCenterMappingQpcodeSerializer(exam_center_data)
                data_list.append (schedule_serializer.data)

            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'total':total,'regular':regular,'supply':supply,'programe':pgrm_name,'pcode':pcode,'exam':exam_name,'ecode':exam_code,'semester':semester_name,'scheme':scheme_name,'qppaper':data_list},status_code=status.HTTP_200_OK, template_name='programme_wise_question_paper_count_print.html')    

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='programme_wise_question_paper_count_print.html')    
   

class QpcodeUpdate(ListAPIView):
    def get(self,request):
        try:
            created_by = request.user
            inactive_status = State.objects.get(id=INACTIVE_STATE)  
            active_status = State.objects.get(id=ACTIVE_STATE) 
            exam_id = request.GET.get('exam_id')
            scheme_id =request.GET.get('scheme_id') 
            old_qpcode = request.GET.get('old_qpcode')
            qp_code =request.GET.get('qp_code') 
            crscode=request.GET.get('coursecode')
            qpid_list=[]
            scheme = SchemeMaster.objects.filter(title=scheme_id).first()
            sche_id=scheme.id
            exam_type = ExaminationTypeMaster.objects.filter(id=2).first()
            course_obj=CourseMaster.objects.get(code=crscode)
            course_id=course_obj.id
            qp_obj=QuestionPaper.objects.filter(qp_code=old_qpcode,status_id=ACTIVE_STATE).all()
            for qp in qp_obj:
                    qp.status=inactive_status
                    qp.save() 
            
            for qpc in qp_obj:
                    qpid_list.append(qpc.id)
            
            exm_mapprquerys = QuestionPaperExamMapper.objects.filter(exam_id=exam_id,qp_id__in=qpid_list,status_id=ACTIVE_STATE).all()
            for qp_map in exm_mapprquerys:
                qp_map.status=inactive_status
                qp_map.save()
            qp_blueprint = QuestionPaperBluePrintMaster.objects.filter(scheme=sche_id,course = course_id).first()
            qn_paper = QuestionPaper.objects.create(qp_code=qp_code,qp_pattern=qp_blueprint,exam_type=exam_type,created_by=created_by,status=active_status)
            qpex_mapr = QuestionPaperExamMapper.objects.create(qp=qn_paper,exam_id=exam_id,created_by=created_by,status=active_status)
            return format_response(True,QP_CODE_SUCCESS_MSG,data={'msg':"updated"},status_code=status.HTTP_201_CREATED,template_name='qp_code_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{'msg':"error"},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='qp_code_list.html')