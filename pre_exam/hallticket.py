from pre_exam.serializers import CourseList, ExamcodeSerializer, PrintLogListSlzr
from django.shortcuts import render
from util.models import *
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
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
import random
from river.models import State
from river.utils.exceptions import RiverException   
import logging,traceback
from logging import *
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django_filters.rest_framework import DjangoFilterBackend
# from django.filters import rest_framework as filters

from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from iteration_utilities import unique_everseen #for remove dict
logger=logging.getLogger(__name__)
from datetime import datetime
from qr_code.qrcode.utils import QRCodeOptions
from qrcode.main import QRCode
from django.utils.encoding import force_text
from io import BytesIO
import itertools
#================================================================================#
#                               HALLTICKET VIEW                                  #
#================================================================================#
class HallticketView(APIView):
    def get(self,request):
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
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            
            
               
           
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"district":serializer_class.data},status_code=status.HTTP_201_CREATED,template_name='halticket_view.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='halticket_view.html')


    def post(self,request,qr_code_options=QRCodeOptions()):
        try:
           
            stud_list = request.data['stud']
            exam_code_id = request.data['exam_code_id']
            if stud_list:
                split_data = stud_list.split(',')
            
            
                temp_list =[]
                reg_type_list = []
                exm_reg_list =[]
                exam_reg = ExamRegistration.objects.filter(student_semester__in = split_data,status=HALLTICKET_GENERATE_STATE)
                # exam_course_map = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg).values_list('exam_type', flat=True).order_by('id').all()
               
                # exm_scdl_status = []
                # exam_schdl = ExaminationSchedule.objects.filter(exam_id=exam_code_id)
                # print(exam_schdl)
                # list(map(lambda x:exm_scdl_status.append(x.status.id),exam_schdl))
                
                # if 20 in exm_scdl_status or 2 in exm_scdl_status:
                #     htl_data = "false"
                #     return format_response(True,SCHEDULE_APPROVAL_NOT,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
                # else:
                
                if exam_reg:
                    exam_course_map = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg,exam_type=NOTIONAL_REG).values_list('exam_registration', flat=True).order_by('id').all()
                    
                    # exam_reg_final = ExamRegistration.objects.filter(id__in = exam_course_map,status=HALLTICKET_GENERATE_STATE)
                    exam_reg_final = ExamRegistration.objects.filter(student_semester__in = split_data,status=HALLTICKET_GENERATE_STATE).filter(~Q(id__in=exam_course_map))
                   
                    if exam_reg_final:
                        for exm_reg in exam_reg_final:
                            exm_reg_list.append(exm_reg.id)
                            temp_list.append(exm_reg.student_semester.id)

                        student_semesters = StudentSemester.objects.filter(id__in=temp_list).all().order_by('student_details__candidate_code')
                        serialized_data = HallticketStudentSemesterSerializer(student_semesters,many=True, context={"exam_id": exam_code_id})

                        testlist = list(unique_everseen(serialized_data.data))
                        for i in testlist:
                            print("\nprint",i)
                        exm_code = Examination.objects.get(id = exam_code_id)

                        # serialized_data = serialize_data.data
                        # serialized_data['exam_code']=exam_reg.exam_code
                        exam_type_id=serialized_data.data[0]["examregister"][0]["exam_type_id"]
                    

                        programme_id=serialized_data.data[0]["programme_id"]
                        
                        hallticket_template_data=HallticketTemplate.objects.filter(programme=programme_id).values_list('instruction_exclude_list').first()
                    
                        if hallticket_template_data == None:
                            hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).all()
                            general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)

                            prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                            prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)
                            ##################FOR QR_code###########
                            sel_data = serialized_data.data
                            
                            htl_data = "true"
                            
                            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"exam_code":exm_code.code,"monthandyear":f"{exm_code.month} {exm_code.year}","student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data,"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')

                        else:
                            exclude_list=hallticket_template_data[0].split(',')
                            
                            hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).exclude(id__in=exclude_list).all()

                            general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)
                            prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                            prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)

                            htl_data = "true"
                            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data,"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
                        # return Response({"my_options":a})
                    else:
                        
                        htl_data = "false"
                        return format_response(True,HALLTICKET_NOT_FOUND_MSG,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
                else:
                    htl_data = "false"
                    return format_response(True,HALLTICKET_NOT_FOUND_MSG,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
            else:
                htl_data = "false"
                return format_response(True,HALLTICKET_NOT_FOUND_MSG,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='halticket_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='halticket_view.html')


class HallticketPrint(APIView):
   
    def post(self,request):
        try:
            stud_list = request.data['stud_list']
            if stud_list:
                split_data = stud_list.split(',')

                temp_list =[]
                reg_type_list = []
                exm_reg_list =[]
                exam_reg = ExamRegistration.objects.filter(student_semester__in = split_data,status=HALLTICKET_GENERATE_STATE)

                if exam_reg:
                    exam_course_map = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg,exam_type=NOTIONAL_REG).values_list('exam_registration', flat=True).order_by('id').all()
                    # exam_reg_final = ExamRegistration.objects.filter(id__in = exam_course_map,status=HALLTICKET_GENERATE_STATE)
                    exam_reg_final = ExamRegistration.objects.filter(student_semester__in = split_data,status=HALLTICKET_GENERATE_STATE).filter(~Q(id__in=exam_course_map))

                    if exam_reg_final:
                        for exm_reg in exam_reg_final:
                            exm_reg_list.append(exm_reg.id)
                            temp_list.append(exm_reg.student_semester.id)
                        student_semesters = StudentSemester.objects.filter(id__in=temp_list).all().order_by('student_details__candidate_code')
                        
                        serialized_data = HallticketStudentSemesterSerializer(student_semesters,many=True)
                        sel_data = serialized_data.data

                        exam_type_id=serialized_data.data[0].get("exam_details")[0].get("exam_type_id")
                        
                        programme_id=serialized_data.data[0].get("programme_id")
                        hallticket_template_data=HallticketTemplate.objects.filter(programme=programme_id).values_list('instruction_exclude_list').first()
                        if hallticket_template_data == None:
                            hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).all()
                            general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)
                            
                            prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                            prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)

                            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')

                        else:
                            exclude_list=hallticket_template_data[0].split(',')
                            
                            hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).exclude(id__in=exclude_list).all()

                            general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)
                            prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                            prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)
                        return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
                    else:
                        htl_data = "false"
                        return format_response(True,HALLTICKET_NOT_FOUND_MSG,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
                else:
                    htl_data = "false"
                    return format_response(True,HALLTICKET_NOT_FOUND_MSG,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
            else:
                htl_data = "false"
                return format_response(True,HALLTICKET_NOT_FOUND_MSG,data={"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
        except Exception as e:
            logger.error(e,exc_info=True)
        
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='admit_card.html')



#================================================================================#
#                               HALLTICKET VIEW                                  #
#================================================================================#

#======================================================================================#
#                     GETTING ALL THE COLLEGES                                         #
#======================================================================================#
class GetAllColleges(APIView):
    def get(self,request):
        try:
            
            colleges = AffiliatedCollege.objects.all()
            college_data = CollegeSerializer(colleges,many=True)
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={"college_details":college_data.data},status_code=status.HTTP_201_CREATED,template_name='exam.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#======================================================================================#
#                    GETTING ALL THE DEPARTMENTS UNDER A COLLEGE                       #
#======================================================================================#
class GetCollegeDepartments(APIView):
    def post(self,request):
        try:
            college =request.data['college']
            depts = CollegeDepartment.objects.filter(college=college).all()
            dept_data = CollegeDepartmentSerializer(depts,many=True)
            return format_response(True,CLG_DEPTS_FETCH_SUCCESS_MSG,data={"dept_details":dept_data.data},status_code=status.HTTP_201_CREATED,template_name='exam.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#======================================================================================#
#                GETTING ALL THE PROGRAMMES UNDER A DEPT                               #
#======================================================================================#
class GetDeptPrgms(APIView):
    def post(self,request):
        try:
            college_dept_id =request.data['college_dept']
            prgms = CollegeProgramme.objects.filter(college_department=college_dept_id).all()
            prgm_data = CollegeProgrammeSerializer(prgms,many=True)
            return format_response(True,PROGRAM_FETCH_SUCCESS_MSG,data={"prgm_details":prgm_data.data},status_code=status.HTTP_201_CREATED,template_name='exam.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#======================================================================================#
#                           PRGM WISE COLLEGES START                                   #
#======================================================================================#

class PrgmwiseColleges(APIView):
    def post(self,request):
        try:
            programme_semester_id =request.data['programme_semester']
            scheme_id = request.data['scheme']
            prgms = ProgrammeSemester.objects.filter(programme_semester=programme_semester_id).all()
            prgm_data = HallticketProgrammeSemesterSerializer(prgms,many=True)
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={"prgm_list":prgm_data.data},status_code=status.HTTP_201_CREATED,template_name='exam.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#======================================================================================#
#                           PRGM WISE COLLEGES END                                     #
#======================================================================================#





#================================================================================#
#              PRGM SEMSTER WISE COLLEGE LIST  API START FOR LIST                #
#================================================================================# 

class PrgSemColleges(APIView):
    def get(self,request):
        try:
            programme_semester_id =request.GET.get('programme_sem_id')
           
            # scheme_id = request.data['scheme']
            prgms = ProgrammeSemester.objects.filter(id = programme_semester_id).all()
            prgm_data = HallticketProgrammeSemesterSerializer(prgms,many=True)
           
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={"college":prgm_data.data},status_code=status.HTTP_201_CREATED,template_name=None)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


#================================================================================#
#              PRGM SEMSTER WISE COLLEGE LIST  API END FOR LIST                  #
#================================================================================# 




#================================================================================#
#              DISTRICT WISE EXAM CENTERE LIST  API START FOR LIST               #
#================================================================================# 

class DisExamCenter(ListAPIView):

   
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            distinct_id = jsondata('district')
    
            
            # college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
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

            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district=distinct_id).all()

            college = CollegeSerializer(college_list,many=True)
            exam_center=ExaminationCenter.objects.filter(College_id__in=college_list).order_by('College__code')
            examcenterser=ExaminationCenterSerializer(exam_center,many=True)
           
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'examcenter':examcenterser.data,'college_list':college.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


#================================================================================#
#              DISTRICT WISE EXAM CENTERE LIST  API END FOR LIST                 #
#================================================================================#


#================================================================================#
#              EXAM CENTERE WISE EXAM LIST  API START FOR LIST                   #
#================================================================================# 

class ExamCenterMapping(ListAPIView):

   
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            exam_center_id = jsondata('exam_center_id')
    
            exam_id_list = []
            exam_map = ExaminationCenterExamMapping.objects.filter(exam_center=exam_center_id).all()
            for exam in exam_map:
                exam_id = exam.exam.id
                exam_id_list.append(exam_id)
            exam_data = Examination.objects.filter(id__in=exam_id_list,status=ACTIVE_STATE).all().order_by('code')
            exam_code = ExaminationSerializer(exam_data,many=True)
            
            # exam_code = ExamCenterMappingSerializer(exam,many=True)
            
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'exam_code':exam_code.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




#================================================================================#
#               EXAM CENTERE WISE EXAM LIST  API END FOR LIST                    #
#================================================================================#


#================================================================================#
#                      SINGLE EXAM GET API START                                 #
#================================================================================#

class ExamSingleGet(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            exam_id = jsondata('exam_id')
            exam_center_id = jsondata('exam_center_id')
            exam_obj=Examination.objects.prefetch_related('prgm_details').filter(id=exam_id, status_id=ACTIVE_STATE).first()
            serialize_data=ExamHallticketSerializer(exam_obj)
            #For stud_list


            stud_id_list = []
            
            exam_reg = ExamRegistration.objects.filter(exam_id = exam_id)
            
            # serializer_class = examregistrationSerializer(exam_reg,many=True)
            exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=exam_center_id)
            
            for i in exam_cener:

               
                stud_id_list.append({"dat":i.exam_registration.student_semester.id})
           
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={"exam_details":serialize_data.data,"stud_list":stud_id_list},status_code=status.HTTP_200_OK,template_name="exam.html")


        except Examination.DoesNotExist:
            return format_response(False,PRGM_NOT_FOUND_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#================================================================================#
#                      SINGLE EXAM GET API END                                   #
#================================================================================#


#================================================================================#
#                      HALL TICKET PUBLISH API START                             #
#================================================================================#
from datetime import timedelta
class HallticketPublish(APIView):
    def post(self,request):
        try:
            user =request.user
            created_by =user
            jsondata = request.data
            publish_time = timezone.now()
            publish_date = publish_time.strftime("%m/%d/%Y")
           
            exam_id =jsondata['exam_id']
            exam_type_id =jsondata['exam_type_id']
            exam_center_id =jsondata['exam_center_id']

            exam_cntr_map = ExamRegistrationCentreMapper.objects.filter(exam_center_id=exam_center_id)
            
            purpose = ExaminationDate.objects.filter(exam_id = exam_id,purpose_id =EXAM_WITH_SUPR_FINE).first()
            end_date = purpose.end_date
           
            end_dt =  end_date.strftime("%m/%d/%Y")
            
            Begindate = datetime.strptime(end_dt, "%m/%d/%Y")
            
            exam_reg_date = Begindate + timedelta(days=EXAM_PUBLISH_DATE)
            final_reg_date = exam_reg_date.strftime("%m/%d/%Y")
            
            # if publish_date>final_reg_date:
            for exm in exam_cntr_map:
                exam_reg = exm.exam_registration.id
                
                exam_course_map = ExamRegistrationCourseMapper.objects.filter(exam_registration=exam_reg,exam_type=NOTIONAL_REG).values_list('exam_registration', flat=True).order_by('id').all()

                status_change = ExamRegistration.objects.filter(pk = exam_reg,status=HALLTICKET_GENERATE_STATE).filter(~Q(id__in=exam_course_map)).update(status=HALLTICKET_PUBLISH_STATE, comments="Hallticket Published", updated_by = request.user, updated_on=timezone.now())

                # status_change = ExamRegistration.objects.filter(pk=exam_reg,status=HALLTICKET_GENERATE_STATE).update(status=HALLTICKET_PUBLISH_STATE)
            
            hall_ticket = HallTicket.objects.filter(exam=exam_id,exam_type=exam_type_id,exam_center=exam_center_id).first()
            
            if hall_ticket == None:
                    
                hallticket_data = HallTicket(exam_id=exam_id,exam_type_id=exam_type_id,exam_center_id = exam_center_id,created_by=created_by,description="NA")
                
                hallticket_data.save()
                return format_response(True,HALLTICKET_ADD_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='exam.html')
            else:

                return format_response(True,HALLTICKET_ADD_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='exam.html')
                
                
            # else:
            #     return format_response(False,EXAM_REG_NOT_COMPLETED,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


#================================================================================#
#                      HALL TICKET PUBLISH API END                               #
#================================================================================#


#================================================================================#
#                      COLLEGE & PRGMSEM API START                               #
#================================================================================#



class CollegeBtchPrgmSem(ListAPIView):
    def post(self,request):
        try:
            stud_id_list = []
            exam_id = request.data['id']
            
            exam_center_id = request.data['exam_center_id']
            exam_reg = ExamRegistration.objects.filter(exam_id = exam_id)
            
            # serializer_class = examregistrationSerializer(exam_reg,many=True)
            exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=exam_center_id)
            
            for i in exam_cener:

               
                stud_id_list.append({"stud_id":i.exam_registration.student_semester.id})
           
            return format_response(True,COLG_BTCH_PRGM_SUCCESS_MSG,data=stud_id_list,status_code=status.HTTP_201_CREATED,template_name='exam.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#================================================================================#
#                      COLLEGE & PRGMSEM API END                                 #
#================================================================================#


#================================================================================#
#                      STUDENT HALLTICKET API START                              #
#================================================================================#
#==========#
#   Row-1  #
#==========#
class ExamProgrammeSelect(ListAPIView):
    def get(self, request):
        try:
            programmegroup_id = int(request.GET.get('programmegroup_id'))
            programmetype_id = int(request.GET.get('programmetype_id'))
            programmeclass_id = int(request.GET.get('programmeclass_id'))

            if not programmeclass_id:
                pass
            else:
                staffbase=StaffBase.objects.filter(user=request.user).first()
             
                staffsection=StaffSection.objects.filter(staff=staffbase)
               
                subsection=[]
                for  subsect in staffsection:
                    subsection.append(subsect.sub_section)
                    
                subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_class=programmeclass_id,programme__programme_type=programmetype_id,programme__programme_group=programmegroup_id).order_by('programme__title')
              
                prgm=[]
                for subsectprg in subsectionprg:
                    if subsectprg.programme not in prgm:
                        prgm.append({"prgm_id":subsectprg.programme.id,"prgm_title":subsectprg.programme.title,"prg_class":subsectprg.programme.programme_class.title,"prgmcode":subsectprg.programme.code})
                programme = list(unique_everseen(prgm))
                
                return format_response(True,{},data={"prg":programme},status_code=status.HTTP_202_ACCEPTED,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/exam_reg_view.html')    

class PrgmWiseCollegeselect(ListAPIView):
    def get(self, request):
        try:


            programme_id = request.GET.get('programme_id')
            cp_obj = CollegeProgramme.objects.filter(programme=programme_id).order_by('college_department__college__code')
            colg_prgm = ProgrammeWiseColgSerializer(cp_obj,many=True)
            
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={'colleges':colg_prgm.data},status_code=status.HTTP_200_OK, template_name=None)    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/exam_reg_view.html')    

class PrgmwiseSchemeList(ListAPIView):
    permission_classes = (AllowAny,)
    def get(self,request):
      try:
        prgm_id= request.GET.get('programme_id')
        obj_data = UniversityRegulationSchemeProgramme.objects.filter(programme = prgm_id).all()        
        serialized_data = UniversityRegulationSchemeProgrammeSerializer(obj_data,many = True)
        return format_response(True,"success",data={"scheme_list":serialized_data.data},status_code=status.HTTP_201_CREATED,template_name='exam_scheme_ajax.html')
        
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam_scheme_ajax.html')

class SchemeWiseSemesterList(ListAPIView):

    def get(self, request):
        try:
            programme_id = request.GET.get('programme_id')
            scheme_id = request.GET.get('scheme_id')
            sem_list=[]
            sem=ProgrammeSemester.objects.filter(programme=programme_id).order_by('id')
            sem_serilaizer = ProgrammeSemesterExamAddSerializer(sem,many=True)
           
            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={'semesters':sem_serilaizer.data},status_code=status.HTTP_200_OK, template_name=None)    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')  


class SchemeSemesterWiseExamList(ListAPIView):

    def get(self, request):
        try:
            programme_id = request.GET.get('programme_id')
            scheme_id = request.GET.get('scheme_id')
            sem_id = request.GET.get('sem_id')
            exams = ExamProgrammeSemesterMapping.objects.filter(scheme_id=scheme_id, programme_semester__semester_id=sem_id, programme_semester__programme_id=programme_id)
            exam = ProgrammeSemesterSchemeExamSerializer(exams, many=True).data
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'exam':exam},status_code=status.HTTP_200_OK, template_name=None)    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')  

class StudHallticket(ListAPIView):
    def get(self, request):
        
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
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            programmegroups  = ProgrammeGroupMasterSerializers(prgm_grp,many=True)
            programmeclasss = ProgrammeClassMasterSerializers(prgm_class,many=True)
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmegroups': programmegroups.data,'programmetypes': programmetypes.data,'programmeclasss': programmeclasss.data},status_code=status.HTTP_200_OK, template_name='hallticket_generation.html')
               
           
          
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#================================================================================#
#                      STUDENT HALLTICKET API END                                #
#================================================================================#

class GetStudents(ListAPIView):
 
    def post(self,request):
        try:
            jsondata = request.data
            
            program = jsondata['programme_id']
            semester = jsondata['semester_id']  
            scheme = jsondata['scheme_id']  
            college = jsondata['college_id']
            exam = jsondata['exam_id']
            status_data = [EXAM_CENTRE_ALLOCATED_STATE,ACTIVE_STATE,PENDING_STATE]


            exam_reg_status = [ACTIVE_STATE,PRINCIPAL_APPROVED,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE,HALLTICKET_WITHHELD_STATE]

            student_details =[]
            
            collobk=CollegeDepartment.objects.filter(college=college).all()
          
            colg_prgm=CollegeProgramme.objects.filter(college_department__in=collobk,programme=program).all()
          
            
            coll_batch_prgm=CollegeBatchProgramme.objects.filter(college_programm__in=colg_prgm).all()
           
            
            programme_sem=ProgrammeSemester.objects.filter(semester=semester,programme=program).first()
          
            
            coll_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__in=coll_batch_prgm,prgm_semester=programme_sem).all()
            
            programobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester=programme_sem,scheme=scheme)
            for prg in programobj:
                total_student=ExamRegistration.objects.filter(exam=exam).count()
                exreg=ExamRegistration.objects.filter(exam_id=exam,status__in=exam_reg_status)
                for reg in exreg:
                    exam_center = ExamRegistrationCentreMapper.objects.filter(exam_registration=reg,status__in=status_data).first()
                    
                    student=StudentSemester.objects.filter(id=reg.student_semester_id,colg_batch_prgm_sem__in=coll_batch_prgm_sem)
                    
                    # exam_reg=ExamRegistration.objects.filter(exam_id=prg.exam_id,student_semester__in=student)
                   
                    
                    
                    for stu in student:
                        stddet=StudentDetail.objects.filter(id=stu.student_details_id)       
                        
                        for det in stddet:
                            stdbase=StudentBase.objects.filter(id=det.student_id)
                            
                            for stub in stdbase:
                                detail=UserProfiles.objects.filter(user=stub.user_id)
                                
                                for stud in detail:
                                    examcoumap=ExamRegistrationCourseMapper.objects.filter(exam_registration=reg.id)
                                    coulist=ExamRegistrationCourseMappingSerializer(examcoumap,many=True)
                                    academic=[]
                                    acadict={'exam_name':reg.exam.title,'scheme':prg.scheme.title,'course':coulist.data} #,'program_name':prg.programme.title
                                    
                                    academic.append(acadict)

                                    student_dict={'name': stud.full_name,'candidate_code':det.candidate_code,'stud_id':stud.id,'academic':academic,'exam_center_status':exam_center.status.label,"exam_reg_status":reg.status.label,"exam_center_id":exam_center.id,"exam_reg_id":reg.id,"exam_reg_comts":reg.comments
                                    }
                                if student_dict not in student_details:
                                    student_details.append(student_dict)
            final_list = sorted(student_details, key = lambda i: i['candidate_code'])
            return format_response(True,EXAM_REG_SUCESS_FETCH_MSG,data={"stud_details":final_list},status_code=status.HTTP_200_OK,template_name="exam-registration_view/student.html")        
        except Exception as e:
           
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/student.html')


class GetDictrict(ListAPIView):
 
    def post(self,request):
        try:
            
            district = District.objects.all()
            serializer_class = DistrictSerializers(district,many=True)
            
            
               
           
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"district":serializer_class.data},status_code=status.HTTP_201_CREATED,template_name='halticket_view.html')
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/student.html')

class AllocateStudents(ListAPIView):
    
    def post(self,request):
        try:
            user = request.user
            jsondata = request.data
            exam_reg = jsondata["exam_reg_list"]
            college_id =  jsondata["exam_center_id"]
            
            for exm in exam_reg:
               
                exam_center_map = ExamRegistrationCentreMapper.objects.filter(exam_registration_id=exm["exam_reg_id"],exam_center_id=college_id).first()
               
                stud_reg_cntr = ExamRegistrationCentreMapper.objects.filter(exam_registration_id=exm["exam_reg_id"])
            

                for i in stud_reg_cntr:
                    exam_cnt_id = i.exam_center.id
                    stud_exam_center_map =i.id
                    stud_prioty = i.priority
                   

                    if exam_center_map:
                        exam_reg_cntr_id = exam_center_map.id
                        if exam_cnt_id == exam_center_map.exam_center.id:
                            if stud_prioty == str(EXAM_CENTRE_PRIORITY):
                              
                                status_change = ExamRegistrationCentreMapper.objects.filter(pk=exam_reg_cntr_id).update(status_id=EXAM_CENTRE_ALLOCATED_STATE,comments=EXAM_CENTRE_ALLOCATE)
                            else:
                               
                              
                                status_change = ExamRegistrationCentreMapper.objects.filter(pk=exam_reg_cntr_id).update(status_id=DELETE_STATE,comments=EXAM_CENTRE_ALLOCATE_CHANGED)
                                
                               
                                exam_reg_cntr_map_one = ExamRegistrationCentreMapper(exam_registration_id=exm["exam_reg_id"],exam_center_id=college_id,priority="1",created_by=user,comments=EXAM_CENTRE_ALLOCATE,status_id=EXAM_CENTRE_ALLOCATED_STATE)
                                exam_reg_cntr_map_one.save()
                        else:
                          
                            status_change = ExamRegistrationCentreMapper.objects.filter(pk=stud_exam_center_map).update(comments=EXAM_CENTRE_ALLOCATE_CHANGED,status_id=DELETE_STATE)
                                
                    # if exam_center_map:
                    #     exam_reg_cntr_id = exam_center_map.id
                    #     center_priority = exam_center_map.priority

                        # if str(EXAM_CENTER_PRIORITY) != center_priority:
                        
                        #     status_change = ExamRegistrationCentreMapper.objects.filter(pk=exam_reg_cntr_id).update(comments=EXAM_CENTRE_ALLOCATE_CHANGED)
                        #     print(ExamRegistrationCentreMapper.objects.filter(pk=exam_reg_cntr_id))
                        #     # return format_response(True,EXAM_CENTRE_ALLOCATED,data={},status_code=status.HTTP_200_OK,template_name=None)
                        #     a = ExamRegistrationCentreMapper(exam_registration_id=exm["exam_reg_id"],exam_center_id=college_id,priority="1",created_by=user,comments=EXAM_CENTRE_ALLOCATE)
                        #     a.save()

                        # else:
                            
                        #     status_change = ExamRegistrationCentreMapper.objects.filter(pk=exam_reg_cntr_id).update(comments=EXAM_CENTRE_ALLOCATE)
                    else:
                      
                        status_change = ExamRegistrationCentreMapper.objects.filter(pk=stud_exam_center_map).update(status_id=DELETE_STATE,comments=EXAM_CENTRE_ALLOCATE_CHANGED)
                        exam_reg_cntr_map = ExamRegistrationCentreMapper(exam_registration_id=exm["exam_reg_id"],exam_center_id=college_id,priority="1",created_by=user,comments=EXAM_CENTRE_ALLOCATE,status_id=EXAM_CENTRE_ALLOCATED_STATE)
                        exam_reg_cntr_map.save()
                        #do save the center with given data
             
            return format_response(True,EXAM_CENTRE_ALLOCATED,data={},status_code=status.HTTP_200_OK,template_name=None)
            
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name=None)

class GenerateHallticket(ListAPIView):
    
    def post(self,request):
        try:
            user = request.user
            jsondata = request.data
            exam_reg = jsondata["exam_reg_list"]
          
                
            for exm in exam_reg:
                exam_reg_id = exm["exam_reg_id"]
                exm_reg = ExamRegistration.objects.filter(pk=exam_reg_id).first()
                exm_id = exm_reg.exam
                exm_schedule = ExaminationSchedule.objects.filter(exam=exm_id,status=ACTIVE_STATE).first()
                if exm_schedule:
                     status_change = ExamRegistration.objects.filter(pk=exam_reg_id).update(status=HALLTICKET_GENERATE_STATE, comments="Hallticket Generated", updated_by_id = request.user, updated_on=timezone.now())
                     
                else:
                    return format_response(False,SCHEDULE_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name=None)
            return format_response(True,HALLTICKET_GENRTD_ALLOCATED,data={},status_code=status.HTTP_200_OK,template_name=None)
            
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name=None)


class HallticketWithheld(ListAPIView):
    
    def post(self,request):
        try:
            user = request.user
            jsondata = request.data
            exam_reg = jsondata["exam_reg_list"]
            comments = jsondata["comments"]
            
          

            for exm in exam_reg:
                exam_reg_id = exm["exam_reg_id"]
                status_change = ExamRegistration.objects.filter(pk=exam_reg_id).update(status=HALLTICKET_WITHHELD_STATE,comments=comments)
            
            return format_response(True,HALLTICKET_WITHHELD,data={},status_code=status.HTTP_200_OK,template_name=None)
            
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name=None)


#===================================================================#
#               HALLTICKET LIST VIEW API START                      #                 
#===================================================================#

class HallticketList(ListAPIView):
    def get(self,request):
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
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            
            
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"district":serializer_class.data},status_code=status.HTTP_201_CREATED,template_name='halticket_print.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='halticket_print.html')
    
   

class HallticketStudListApi(ListAPIView):
    
    
    def get(self,request):
        try:
      
            program = int(request.GET.get('programme_id'))
            semester = int(request.GET.get('semester_id'))  
            scheme = int(request.GET.get('scheme_id'))  
            exm_center = int(request.GET.get('college_id'))
           
            student_details=[]
            states=[PRINCIPAL_APPROVED,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE,ACTIVE_STATE]

            exm_center = ExaminationCenter.objects.filter(id=exm_center).first()
            collobk=CollegeDepartment.objects.filter(college=exm_center.College).all()
            prgm=CollegeProgramme.objects.filter(college_department__in=collobk,programme=program).all()
            collbatchprgm=CollegeBatchProgramme.objects.filter(college_programm__in=prgm).all()
            programmesem=ProgrammeSemester.objects.filter(semester=semester,programme=program).first()
            collbatch_prgmsem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__in=collbatchprgm).all()
            programobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesem,scheme=scheme)
            for prg in programobj:
                total_student=ExamRegistration.objects.filter(exam=prg.exam_id).count()
                exreg=ExamRegistration.objects.filter(exam_id=prg.exam_id,status_id=HALLTICKET_PUBLISH_STATE)
                for reg in exreg:
                    student=StudentSemester.objects.filter(id=reg.student_semester_id,colg_batch_prgm_sem__in=collbatch_prgmsem)
                    for stu in student:
                        stddet=StudentDetail.objects.filter(id=stu.student_details_id)       
                        for det in stddet:
                            stdbase=StudentBase.objects.filter(id=det.student_id)
                            for stub in stdbase:
                                detail=UserProfiles.objects.filter(user=stub.user_id)
                                for stud in detail:
                                    examcoumap=ExamRegistrationCourseMapper.objects.filter(exam_registration=reg.id)
                                    coulist=ExamRegistrationCourseMappingSerializer(examcoumap,many=True)
                                    academic=[]
                                    acadict={'exam_name':prg.exam.title,'scheme':prg.scheme.title,'course':coulist.data} #,'program_name':prg.programme.title
                                    academic.append(acadict)
                                    if stub.community:
                                        cmt = stub.community.name
                                    else:
                                        cmt="NA"
                                    student_dict={'name': stud.full_name,'candidate_code':det.candidate_code,'admission_year':det.admission_year.admission_year,'status':reg.status,'reg_type':examcoumap.first().exam_type.name,'id':reg.id,'student_semester_id': reg.student_semester_id
                                    }
                                    student_details.append(student_dict)
            
            final_list = sorted(student_details, key = lambda i: i['candidate_code'])
            return format_response(True,EXAM_REG_SUCESS_FETCH_MSG,{"student_details":final_list},status_code=status.HTTP_200_OK,template_name="halticket_student_list.html")        
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='halticket_student_list.html')

class SingleHalticketApi(ListAPIView):
    def get(sekf,request):
        try:
            stud_sem_id = request.GET.get('student_semester_id')
            
            

            student_semesters = StudentSemester.objects.filter(id=stud_sem_id).all().order_by('student_details__candidate_code')
            serialized_data = HallticketStudentSemesterSerializer(student_semesters,many=True)
        
        
            
            exam_type_id=serialized_data.data[0].get("exam_details")[0].get("exam_type_id")
            
            programme_id=serialized_data.data[0].get("programme_id")
            
            hallticket_template_data=HallticketTemplate.objects.filter(programme=programme_id).values_list('instruction_exclude_list').first()
        
            if hallticket_template_data == None:
                hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).all()
                general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)

                prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)
                ##################FOR QR_code###########
                sel_data = serialized_data.data
                
                htl_data = "true"
                # print(serialized_data.data)
                return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data,"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')

            else:
                exclude_list=hallticket_template_data[0].split(',')
                
                hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).exclude(id__in=exclude_list).all()

                general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)
                prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)

                htl_data = "true"
                return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data,"htl_data":htl_data},status_code=status.HTTP_201_CREATED,template_name='admit_card.html')
            # return Response({"my_options":a})
                   
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='halticket_student_list.html')
        
class HalticketSinglePrint(ListAPIView):
    def post(self,request):
        try:
           
            stud_list = request.data['stud_list']
            

            temp_list =[]
           
            student_semesters = StudentSemester.objects.filter(id=stud_list).all().order_by('student_details__candidate_code')
            
            serialized_data = HallticketStudentSemesterSerializer(student_semesters,many=True)
        
        
            sel_data = serialized_data.data
        
            exam_type_id=serialized_data.data[0].get("exam_details")[0].get("exam_type_id")
            
            programme_id=serialized_data.data[0].get("programme_id")
            hallticket_template_data=HallticketTemplate.objects.filter(programme=programme_id).values_list('instruction_exclude_list').first()
            if hallticket_template_data == None:
                hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).all()
                general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)
                
                prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)

                return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data},status_code=status.HTTP_201_CREATED,template_name='admit_card_single.html')

            else:
                exclude_list=hallticket_template_data[0].split(',')
                
                hallticket_data = HallTicketInstructionMaster.objects.filter(exam_type=exam_type_id).exclude(id__in=exclude_list).all()

                general_instrns=HallTicketInstructionMasterSerializer(hallticket_data,many=True)
                prgmwise_data=ProgrammeSpecificInstructionMaster.objects.filter(programme=programme_id,exam_type=exam_type_id).all()
                prgmwise_instrns=ProgrammeSpecificInstructionMasterSerializer(prgmwise_data,many=True)
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={"student_details":serialized_data.data,"general_instrns":general_instrns.data,"prgmwise_instrns":prgmwise_instrns.data},status_code=status.HTTP_201_CREATED,template_name='admit_card_single.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
        
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='admit_card_single.html')

#===================================================================#
#               HALLTICKET LIST VIEW API END                        #                 
#===================================================================#


class HallticketPrintLog(APIView):
    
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
    
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={'pgmt':programmetypes.data},status_code=status.HTTP_201_CREATED,template_name='hall_ticket_print_log.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
        
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='hall_ticket_print_log.html')

class StickerPrintLog(APIView):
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
    
            return format_response(True,HALLTICKET_FETCH_SUCCESS_MSG,data={'pgmt':programmetypes.data},status_code=status.HTTP_201_CREATED,template_name='sticker_sheet_print_log.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
        
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='sticker_sheet_print_log.html')


class PgmWiseExamcodeList(ListAPIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prg = jsondata('prg')
            sem = jsondata('sem')
            exam_id = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=prg,programme_semester__semester_id=sem).values_list('exam_id',flat=True)
            exams=Examination.objects.filter(id__in=exam_id)
            examlist=ExamcodeSerializer(exams,many=True)
            #print(examlist.data)
            return format_response(True,"success",data={'exam':examlist.data},status_code=status.HTTP_201_CREATED,template_name='hall_ticket_print_log.html')
        except Exception as e:
            logger.error(e,exc_info=True)
        
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='hall_ticket_print_log.html')

class ExamwiseCourse(ListAPIView):
    def get(self, request):
        try:
            #print("CL")
            jsondata= request.GET.get
            exam_id= jsondata('exam')
            #print(exam_id)
            courselist=ExamRegistrationCourseMapper.objects.filter(exam_registration__exam_id=exam_id).values_list('student_semester_course__prgm_sem_course__course__id','student_semester_course__prgm_sem_course__course__title')
            #courselist=ExamRegistrationCourseMapper.objects.filter(exam_registration__exam_id=exam_id)
            courses=list(unique_everseen(courselist))
           
            
            return format_response(True,"success",data={'course':courses},status_code=status.HTTP_201_CREATED,template_name='sticker_sheet_print_log.html')
        except Exception as e:
            logger.error(e,exc_info=True)
        
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)            


class StickerList(ListAPIView):
    def post(self, request):
        try:
            
            pgmid=request.data['pgm']
            semid=request.data['sem'] 
            courseid= request.data['course']  
            examid=request.data['exam']
            #print("course",courseid)
            colleges=NominalRolePrintStatus.objects.filter(exam_schedule__exam__id=examid,
                                                           exam_schedule__programme_semester_course__course__id=courseid,
                                                        exam_schedule__programme_semester_course__programme_semester__programme__id=pgmid)
            
            loglist=PrintLogListSlzr(colleges,many=True).data
            print(loglist)
            loglist.sort(key=lambda x: x.get("code"))
           
            
            
            
            return format_response(True,"success",data={'log':loglist},status_code=status.HTTP_201_CREATED,template_name='sticker_sheet_print_log.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)            
