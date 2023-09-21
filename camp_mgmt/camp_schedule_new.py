#Api for University Management
from academic import course
from ast import And
from re import T
from scrutiny.serializers import ExaminationScheduleCourseSerializer
from django.shortcuts import render, redirect
from util.models import *
from util.serializers import *
from camp_mgmt.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from datetime import datetime as dt
from rest_framework import generics
import datetime
from datetime import datetime

from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
from django.contrib import auth
from django.contrib.auth.models import User,Group
from iteration_utilities import unique_everseen
from django.http import HttpResponseRedirect
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
from django.db import transaction  
import logging,traceback
from logging import *
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from django_filters import rest_framework as filters


from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
#================================================================================#
#                     CAMP SCHEDULE API START                                    #
#================================================================================# 
class CampScheduleAPI(APIView): 
    def get(self,request):
        try:
            # staffbase=StaffBase.objects.filter(user=request.user).first()
            # staffsection=StaffSection.objects.filter(staff=staffbase)
            # subsection=[]
            # for  subsect in staffsection:
            #     subsection.append(subsect.sub_section)
            # subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            # prgm=[]
            # for subsectprg in subsectionprg:
            #     if subsectprg.programme not in prgm:
            #         prgm.append(subsectprg.programme)
            # prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()
            campname=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            campnameserializer=CampMasterSerializers(campname,many=True)
            # campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
            # campserializer = CampScheduleCampSerializers(campscheduleObj,many=True).data
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"campname":campnameserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule.html')

    def post(self,request):
        try:
            camp_id = request.data['camp_id']
            subcamp_id = request.data['subcamp_id']
            display_name = request.data['display_name']
            start_date = request.data['start_date']
            end_date = request.data['end_date']
        
            
            camp_schedul_data = CampSchedule(
                camp_display_name = display_name,
                sub_camp_id = subcamp_id,
                start_date = start_date,
                end_date = end_date,
                status_id = PENDING_STATE,
                created_on=timezone.now(),
                created_by_id = request.user.id
                
                )
            camp_schedul_data.save()
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule.html')

class CampScheduleListAPI(APIView): 
    def get(self,request):
        try:
            user_id = request.user.id
            campscheduleObj=CampSchedule.objects.filter(status_id__in=[ACTIVE_STATE, PENDING_STATE],created_by_id = user_id).order_by('-created_on')
            # campscheduleObj=CampSchedule.objects.filter(created_by_id = user_id)
            camp_data = ScheduleFilterSerializers(campscheduleObj, many=True).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"camp_data":camp_data},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_list.html')


    def post(self,request):
        try:
            schedule_id = request.data['schedule_id']
            camp_data = CampSchedule.objects.filter(id = schedule_id).order_by('-created_on')
            camp_srl = ScheduleFilterSerializers(camp_data, many=True).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"camp":camp_srl},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_list.html')
class CampScheduleListApprovalAPI(APIView): 
    def post(self,request):
        try:
            schedule_id = request.data['schedule_id']
            grp_list = [SECTION_OFFICER,CONTROLLER_OF_EXAMINER,SECTION_OFFICER_DATACELL,SECTION_OFFICER_M_AND_C,SECTION_OFFICER_M_AND_C_III,SECTION_OFFICER_Tabulation]
            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desg=[]
            for i in user_designation:
                desg.append(i.id)
            camp_data = CampSchedule.objects.filter(id = schedule_id)
            statusObj=State.objects.filter(label=ACTIVE).first()
            statusid=statusObj.id
            for camp in camp_data:
                if any(i in desg for i in grp_list):

                    camp.status_id = statusid
                    camp.updated_by_id = request.user.id
                    camp.updated_on = timezone.now()
                    camp.save()
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_list.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_list.html')


class CampScheduleExamAllocationAPI(APIView): 
    def get(self,request):
        try:
            # user_id = request.user.id
            
            # staffbase=StaffBase.objects.filter(user=request.user).first()
            # staffsection=StaffSection.objects.filter(staff=staffbase)
            # subsection=[]
            # for  subsect in staffsection:
            #     subsection.append(subsect.sub_section)
            
            # subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
        
            # prgm=[]
            # for subsectprg in subsectionprg:
            #     if subsectprg.programme not in prgm:
            #         prgm.append(subsectprg.programme)
        
            # prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()
            # exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester__in=prpg_sem).all()
        
            # exam_list = []
            # for exm in exam_prgm:
            #     exam_list.append(exm.exam.id)
            # examobj = Examination.objects.filter(id__in=exam_list,status=State.objects.get(label=ACTIVE)).order_by('code')
            # exam_szlr =ExamNameSerializer(examobj,many=True).data
            campname=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            campnameserializer=CampMasterSerializers(campname,many=True).data
            
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"camp":campnameserializer},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation .html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
    def post(self,request):
        try:
            camp_id = request.data['camp']
            sub_camp_id = request.data['subcamp']
            exam_id = request.data['exam']
            # pgdcourse=CourseMaster.objects.all()
            # corseslzr=CourseMasterSerializer(pgdcourse,many=True)
            # course_type_list = [LANGUAGE_COURSE,FOUNDATION_COURSE,COMPLEMENTARY_COURSE,CORE_COURSE,OPEN_COURSE,ELECTIVE_COURSE,CORE_COUSE_PG,DISCIPLINE_SPECIFIC_ELECTIVE_PG,GENERIC_COURSE_PG,ADDITIONAL_LANGUAGE,CORE_COURSE_PART_I,CORE_COURSE_PART_II,FOUNDATION_COURSE_PART_I]
            # course_codes = []
            cors = ExaminationSchedule.objects.filter(exam_id__in = exam_id).all()
            cors_szlr = ExaminationScheduleCourseSerializerNew(cors,many=True).data
            # pgdcoursetype=CourseTypeMaster.objects.filter(title__in = course_type_list) 
            
            # corsetypeslzer=CourseTypeSerializer(pgdcoursetype,many=True)
            # prgtypdata=Programme.objects.all()
            # prgmslzr=ProgrammeMasterSerializers(prgtypdata,many=True)
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"course_data":cors_szlr},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')

class CampScheduleExamDataAllocationAPI(APIView): 
    def post(self,request):
        try:
            camp_id = request.data['camp']
            sub_camp_id = request.data['subcamp']
            camp_schdl_id = request.data['camp_schdl']
            prgm_type = request.data['prgm_type']
            prgm_group = request.data['prgm_group']
            sem_id = request.data['sem_id']
            month = request.data['month']
            exam_code = request.data['exmcode']
            prgm_id = request.data['prgm'] 
            course_id= request.data['course']
            exm_year=month.split('-')[0]
            exm_month=month.split('-')[1]
            month_exm=datetime.strptime(exm_month, "%m").strftime("%B")
            
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            exam_schl = ExaminationSchedule.objects.filter(
                exam__code__in = exam_code,
                programme_semester_course__programme_semester__programme__id__in = prgm_id,
                programme_semester_course__programme_semester__semester__id = sem_id,
                programme_semester_course__course__id__in = course_id
                ).all()
            

            for i in exam_schl:
                camp_schedule = CampScheduleCourse(
                    created_by_id = request.user.id,
                    camp_schedule_id = camp_schdl_id,
                    exam_schedule_id = i.id,
                    status_id = statusid,
                    created_on = timezone.now()
                )
                camp_schedule.save()
            for i in prgm_id:
                camp_schl_prgm = CampScheduleProgramme(
                    created_by_id = request.user.id,
                    camp_schedule_id = camp_schdl_id,
                    program_id = i,
                    status_id = statusid,
                    created_on = timezone.now(),
                )
                camp_schl_prgm.save()
            camp_schedule=CampSchedule.objects.filter(id=camp_schdl_id).all()
            for i in camp_schedule:
                
                    i.year=exm_year,
                    i.month=month_exm
                    i.save()

                

            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
class ExamAllocationAPI(APIView): 
    def get(self,request):
        try:
            user_id = request.user.id
            
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
        
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
        
            prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()
            exam_prgm = ExamProgrammeSemesterMapping.objects.filter(programme_semester__in=prpg_sem).all()
        
            exam_list = []
            for exm in exam_prgm:
                exam_list.append(exm.exam.id)
            examobj = Examination.objects.filter(id__in=exam_list,status=State.objects.get(label=ACTIVE)).order_by('code')
            exam_szlr =ExamNameSerializer(examobj,many=True).data
            
            
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"exam": exam_szlr},status_code=status.HTTP_200_OK,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
 
class CampScheduleExamDataAllocationListAPI(APIView): 
    def get(self,request):
        try:
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"camp":campmasterserializer},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation_list .html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
    def post(self, request):
        try:
            camp = request.data['camp']
            sub_camp = request.data['sub_camp']
            camp_schedule = request.data['schedule_data']
            schedule = CampSchedule.objects.filter(id = camp_schedule).all()
            exm_schl = []
            for i in schedule:
                schl_course = CampScheduleCourse.objects.filter(camp_schedule_id =i).all()
                schldata = CampScheduleCourseSerializerNew(schl_course,many=True).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"cors_data":schldata},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation_list .html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
    


class SubCampLists(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            subcampmasterserializer=CampSubCampSerializers(subcamdata,many=True)

            return format_response(True,SUBCAMP_FETCH_SUCCESS_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')

class SubCampCourseList(APIView): 
    def get(self,request):
        try:
            jsondata = request.GET.get
            subcamp = jsondata('subcampdata')
            print("///////",subcamp)
            subcamdata=CampSchedule.objects.filter(sub_camp_id=subcamp,status=State.objects.get(label=ACTIVE)).all()
            campcouseserializer = CampSchDataSerializers(subcamdata,many=True)
            print("///////",campcouseserializer)
            return format_response(True,SUBCAMP_FETCH_SUCCESS_MSG,data={"campschedule":campcouseserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')

class CampScheduleExamDataAllocationApproveAPI(APIView): 
    def post(self,request):
        try:
            camp = request.data['camp']
            sub_camp = request.data['sub_camp']
            camp_schedule = request.data['schedule_data']
            camp_schl_cor_id = request.data['exam_schl_id']
            grp_list = [SECTION_OFFICER,CONTROLLER_OF_EXAMINER,SECTION_OFFICER_DATACELL,SECTION_OFFICER_M_AND_C,SECTION_OFFICER_M_AND_C_III,SECTION_OFFICER_Tabulation]
            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desg=[]
            for i in user_designation:
                desg.append(i.id)
            statusObj=State.objects.filter(label=ACTIVE).first()
            status_pending=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            status_id=status_pending.id
            schl_course = CampScheduleCourse.objects.filter(camp_schedule_id = camp_schedule,id__in=camp_schl_cor_id).all()
            for i in schl_course:
                if i.status_id == status_id:
                    camp_schl_course = CampScheduleCourse.objects.filter(camp_schedule_id = camp_schedule,id__in=camp_schl_cor_id).all()
                    for cors in camp_schl_course:
                        if any(i in desg for i in grp_list) and cors:
                        
                            cors.status_id = statusid
                            cors.updated_on = timezone.now()
                            cors.updated_by_id = request.user.id
                        
                            cors.save()
                    prgm = CampScheduleProgramme.objects.filter(camp_schedule_id = camp_schedule).all()
                    for data in prgm:
                        if any(i in desg for i in grp_list) and data:
                            
                            data.status_id = statusid
                            data.updated_on = timezone.now()
                            data.updated_by_id = request.user.id
                            

                            data.save()
                    return format_response(True,CAMP_SCHEDULE_EXAM_APPROVE_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='none')
                else:
                    return format_response(False,CAMP_SCHEDULE_EXAM_APPROVE_FAIL_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='none')

        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class DistrictAPI(APIView):
    def get(self,request):
        try:
            district = District.objects.all()
            district_slrz = DistrictSerializers(district,many=True).data
            
            return format_response(True,DISTRICT_SUCCESS_MSG,data={'district':district_slrz},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp_schedule_new/camp_schedule_chairman.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_chairman.html')
class CollegeAPI(APIView):
    def post(self,request):
        try:
            dis_id = request.data['district_id']
            colg = AffiliatedCollege.objects.filter(district_id = dis_id).all()
            college = CollegeSerializer(colg,many=True).data
            return format_response(True,COLLEGE_SUCCESS_MSG,data={'college':college},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class ProgrammeAPI(APIView):
    def post(self,request):
        try:
            college_id = request.data['college_id']
            dept = CollegeDepartment.objects.filter(college_id = college_id).all()
            for i in dept:
                prgm = CollegeProgramme.objects.filter(college_department_id = i).all()
                colg_prgm = CollegeProgrammeSerializer(prgm,many=True).data
            return format_response(True,COLLEGE_SUCCESS_MSG,data={'prgm':colg_prgm},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class CampChairmanAllocationAPI(APIView):
    def get(self,request):
        try:
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True).data
                
            district = District.objects.all()
            district_slrz = DistrictSerializers(district,many=True).data
            return format_response(True,CHAIRMAN_ALLOCATION_SUCCESS_MSG,data={"camp":campmasterserializer,"district":district_slrz},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp_schedule_new/camp_schedule_chairman.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_chairman.html')
    def post(self,request):
       
        try:
            schedule_data = request.data['schedule_data']

            subcamdata=CampSchedule.objects.filter(id=schedule_data,status=State.objects.get(label=ACTIVE)).all()#subcamps
            campcouse = CampScheduleCourse.objects.filter(
                camp_schedule__in=subcamdata
            ).distinct().order_by('exam_schedule__programme_semester_course__programme_semester__programme__code')
            campcouseserializer = CampScheduleCourseSerializers(campcouse, many=True).data
            statusObj=[ACTIVE_STATE, PENDING_STATE]
            for x in campcouseserializer:
                campcouse2 = CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=x['course_id'],
                    camp_schedule__in=subcamdata
                ).first()
                

                chiefExaminerLast=CampRoleAllocation.objects.filter(
                    camp_schedule=x['camp_schedule_id'],
                    camp_course=campcouse2.id,
                    status_id__in=statusObj,
                    camp_group__group__name=CHAIRMAN
                ).all()

                
                x['cheif_examiners'] = CampRoleSerializers(chiefExaminerLast, many=True).data
            return format_response(
                True,
                CAMP_EXAMINER_FETCH_SUCCESS_MSG,
                data={"chiefList":campcouseserializer},
                status_code=status.HTTP_201_CREATED,
                template_name='none'
            )
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class ChairmanListByCollegeProgramme(APIView):

    def post(self, request):
        try:
            # grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]
            # grp_list1 = [ADDITIONAL_EXAMINER_ID, CHIEF_SUPERENTENDANT_ID]
            district_id = request.data['district_id']
            college_id = request.data['college_id']
            pgm_id = request.data['programme_id']
            type = request.data['type']
            if 'course' in type:
                
                course_id = request.data['course_id']
                campcouse2 = CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=course_id,
                camp_schedule_id=request.data['shedule_id']
                ).first()
                
            else:
                program_id = request.data['course_id']
                # program_id = request.data['programme_id']
                campcouse2 = CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__programme_semester__programme__id=program_id,
                camp_schedule_id=request.data['shedule_id']
                ).first()
                # course_id = request.data['course_id']
                # campcouse2 = CampScheduleCourse.objects.filter(
                # exam_schedule__programme_semester_course__course__id=course_id,
                # camp_schedule_id=request.data['shedule_id']
                # ).first()
            dis_colg = CollegeTeacher.objects.filter(
                # teacher__user__groups__id__in = grp_list,
                college_id = college_id,
                status_id=  ACTIVE_STATE
            ).distinct('teacher_id').values_list('teacher_id')
            colg_prgm = ProgrammeMentor.objects.filter(
                programme_id=pgm_id,
                teacher_id__in=dis_colg
            ).distinct('teacher_id').values_list('teacher_id')

            chief_examinerObj=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            statusObj=[ACTIVE_STATE, PENDING_STATE]
            # campcouse2 = CampScheduleCourse.objects.filter(
            #     exam_schedule__programme_semester_course__course__id__in=course_id,
            #     camp_schedule_id=request.data['shedule_id']
            # ).first()
            chiefList=CampRoleAllocation.objects.filter(
                camp_schedule=request.data['shedule_id'],
                camp_group=chief_examinerObj,
                camp_course=campcouse2.id,
                status_id__in=statusObj
            ).distinct('camp_user_id').values_list('camp_user_id')
            colg_tchr_progrm = TeacherBase.objects.filter(
                ~Q(user_id__in = chiefList),
                pk__in = dis_colg
            ).all().order_by('user__first_name', 'user__last_name')
            teacher_list = CourseByBeneficiaryIdSerializers(colg_tchr_progrm, many=True).data

            return format_response(
                True, 
                "success", 
                data= {
                    'teacher_data':teacher_list 
                }, 
                status_code=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False, 
                BAD_GATEWAY, 
                {}, 
                BAD_GATEWAY_ERROR_CODE, 
                status_code=status.HTTP_400_BAD_REQUEST
            )
class ChairmanAllocation(APIView):

    def post(self, request):
        try: 
            ce_list = request.data['teachers']
            shedule = request.data['camp_shedule_id']
            course = request.data['course_id']
            
            type = request.data['type']
            if 'course' in type:
                campschedule=CampSchedule.objects.filter(id=shedule).first()
                courseObj=CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=course, 
                    camp_schedule=campschedule
                ).first()
               
                chairmanObj=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
                chairman=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
                statusObj=State.objects.filter(label=ACTIVE).first()
                statusid=statusObj.id
                chiefParent=CampRoleAllocation.objects.filter(
                    camp_schedule=campschedule,
                    camp_group=chairman,
                    camp_course=courseObj,
                    status_id__in=[PENDING_STATE, ACTIVE_STATE]
                ).first()
                for i in ce_list:
                    chairman=i
                    # chiefparentObj=CampRoleAllocation.objects.filter(camp_schedule=campschedule,camp_course=courseObj).first()
                    chiefAdd=CampRoleAllocation(
                        created_by=request.user,
                        camp_schedule=campschedule,
                        camp_user_id=chairman,
                        camp_group_id=chairmanObj.id,
                        camp_course=courseObj,
                        status_id=statusid,
                        comments='Created',
                        created_on=timezone.now(),
                        # parent_id=chiefParent.id
                    )
                    chiefAdd.save()
            else:
                ce_list = request.data['teachers']
                shedule = request.data['camp_shedule_id']
                course = request.data['course_id']
                campschedule=CampSchedule.objects.filter(id=shedule).first()
                courseObj=CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__programme_semester__programme__id=course, 
                    camp_schedule=campschedule
                ).all()
                course_Obj=CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__programme_semester__programme__id=course, 
                    camp_schedule=campschedule
                ).first()
                chairmanObj=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
                chairman=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
                statusObj=State.objects.filter(label=ACTIVE).first()
                statusid=statusObj.id
                # for x in courseObj:
                chiefParent=CampRoleAllocation.objects.filter(
                    camp_schedule=campschedule,
                    camp_group=chairman,
                    camp_course=course_Obj,
                    status_id__in=[PENDING_STATE, ACTIVE_STATE]
                ).first()
                for i in ce_list:
                    chairman=i
                    for j in courseObj:
                    # chiefparentObj=CampRoleAllocation.objects.filter(camp_schedule=campschedule,camp_course=courseObj).first()
                        chiefAdd=CampRoleAllocation(
                            created_by=request.user,
                            camp_schedule=campschedule,
                            camp_user_id=chairman,
                            camp_group_id=chairmanObj.id,
                            camp_course=j,
                            status_id=statusid,
                            comments='Created',
                            created_on=timezone.now(),
                            # parent_id=chiefParent.id
                        )
                        chiefAdd.save()
            return format_response(
                True,
                CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG,
                {},
                status_code=status.HTTP_201_CREATED,
                template_name='camp_management/camp_schedule_new/camp_schedule_chairman.html'
            ) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ChairmanAllocationByID(APIView):

    def post(self, request):
        try: 
            teacher_list = []
            b_id = request.data['ben_id']
            tchr = TeacherBase.objects.filter(beneficiary_id=b_id, status_id=ACTIVE_STATE).first()
            if not tchr:
                tchr = TeacherBase.objects.filter(user__email=b_id, status_id=ACTIVE_STATE).first()

            if tchr:
                subcamdata=CampSchedule.objects.filter(id=request.data['camp_shedule_id'],status=State.objects.get(label=ACTIVE)).first()#subcamps
                # grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]
                ChairmanObj=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
                statusObj=[ACTIVE_STATE, PENDING_STATE]
                campcouse2 = CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=request.data['course_id'],
                    camp_schedule_id=request.data['camp_shedule_id']
                ).first()
                chiefList=CampRoleAllocation.objects.filter(
                    camp_schedule=subcamdata,
                    camp_group=ChairmanObj,
                    camp_course=campcouse2.id,
                    status_id__in=statusObj
                ).distinct('camp_user_id').values_list('camp_user_id')
                dis_colg = CollegeTeacher.objects.filter(
                    ~Q(teacher__user_id__in = chiefList),
                    teacher_id = tchr.id
                ).first()   
                if dis_colg:        
                    teacher_list.append(CourseByBeneficiaryIdSerializers(dis_colg.teacher).data)
            return format_response(
                True, 
                "success", 
                data= {
                    'teacher_data':teacher_list 
                }, 
                status_code=status.HTTP_200_OK,
                template_name='none'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CampChairmanAllocationProgrmmeWiseAPI(APIView):
    def post(self, request):
        try:
            schedule_data = request.data['schedule_data']

            # subcamdata=CampSchedule.objects.filter(id=schedule_data,status=State.objects.get(label=ACTIVE)).all()#subcamps
            # campprgm = CampScheduleProgramme.objects.filter(
            #     camp_schedule__in=subcamdata
            # ).distinct()
            # campprgmserializer = CampScheduleProgrammeSerializers(campprgm, many=True).data
            # statusObj=[ACTIVE_STATE, PENDING_STATE]
            # for x in campprgmserializer:
            #     campprgm2 = CampScheduleProgramme.objects.filter(
            #         program_id=x['program_id'],
            #         camp_schedule__in=subcamdata
            #     ).first()
            #     # campcouse2 = CampScheduleCourse.objects.filter(
            #     #     exam_schedule__programme_semester_course__course__id=x['course_id'],
            #     #     camp_schedule__in=subcamdata
            #     # ).first()
            #     campcouse2 = CampScheduleCourse.objects.filter(
            #         camp_schedule_id=x['camp_schedule_id'],
            #         camp_schedule__in=subcamdata
            #     ).all()
            #     role_id=[]
            #     for i in campcouse2:
                    
            #         chiefExaminerLast=CampRoleAllocation.objects.filter(
            #         camp_schedule=x['camp_schedule_id'],
            #         # camp_prgm=campprgm2.id, #must have a field in camrole as camp_prgm now saved into camp_course_id
            #         camp_course=i,
            #         status_id__in=statusObj,
            #         camp_group__group__name=CHAIRMAN
            #         ).all()
            #         role_id.append(i.id)
            #     chairman=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()

            #     role=CampRoleAllocation.objects.filter(id__in=role_id,camp_group_id=chairman.id)
            #         # x['cheif_examiners'] = CampRoleSerializers(chiefExaminerLast, many=True).data
                
            #     camp_couse = CampScheduleCourse.objects.filter(
            #         camp_schedule_id=x['camp_schedule_id'],
            #         camp_schedule__in=subcamdata
            #     ).all()
            #     x['course'] = (camp_couse, many=True).data
            #     x['cheif_examiners'] = CampRoleSerializers(role, many=True).data
            schedule_data = request.data['schedule_data']

            subcamdata=CampSchedule.objects.filter(id=schedule_data,status=State.objects.get(label=ACTIVE)).all()#subcamps
            campcouse = CampScheduleCourse.objects.filter(
                camp_schedule__in=subcamdata
            ).distinct().order_by('exam_schedule__programme_semester_course__programme_semester__programme__code')
            campcouseserializer = CampScheduleCourseSerializers(campcouse, many=True).data
            statusObj=[ACTIVE_STATE, PENDING_STATE]
            for x in campcouseserializer:
                campcouse2 = CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=x['course_id'],
                    camp_schedule__in=subcamdata
                ).first()
                

                chiefExaminerLast=CampRoleAllocation.objects.filter(
                    camp_schedule=x['camp_schedule_id'],
                    camp_course=campcouse2.id,
                    status_id__in=statusObj,
                    camp_group__group__name=CHAIRMAN
                ).all()

                # x['course'] = CampScheduleCourseSerializers(campcouse, many=True).data
                x['cheif_examiners'] = CampRoleSerializers(chiefExaminerLast, many=True).data
            
            
            
            # for i in campcouseserializer:
                
            
            courselist=list(unique_everseen(obj['program_id'] for obj in campcouseserializer ))
            #coursenames=list(unique_everseen(obj['course_name'] for obj in od if (obj['program_id'] in courselist)))
            # coursename_list=[]
            # cheif_examiners_list=[]
            # coursename=[]
            # cheif_examiners=[]
            # program_name_list=[]
            # chiefList=[]
            # for programs in courselist:
            #     for i in campcouseserializer:
            #         if (i['program_id'] == programs):
            #             coursename=list(unique_everseen(obj['course_name'] for obj in campcouseserializer if (obj['program_id'] == programs)))
            #             course_code=list(unique_everseen(obj['course_code'] for obj in campcouseserializer if (obj['program_id'] == programs)))
            #             course_id=list(unique_everseen(obj['course_id'] for obj in campcouseserializer if (obj['program_id'] == programs)))
            #             #coursename_list.append(coursename)
            #             program_id=list(unique_everseen(obj['program_id'] for obj in campcouseserializer if (obj['program_id'] == programs)))
            #             program_name=list(unique_everseen(obj['program_name'] for obj in campcouseserializer if (obj['program_id'] == programs)))
            #             program_code=list(unique_everseen(obj['program_code'] for obj in campcouseserializer if (obj['program_id'] == programs)))

            #             cheif_examiners=list(unique_everseen(obj['cheif_examiners'] for obj in campcouseserializer if (obj['program_id'] == programs)))
            #             #cheif_examiners_list.append(cheif_examiners)
            #     coursename_list.append(coursename)
            #     cheif_examiners_list.append(cheif_examiners)
            #     program_name_list.append
            #     # courses={"name":coursename,"course_id":course_id,"course_code":course_code}
            #     y=zip(course_code,coursename,course_id)
            #     k={"course_code","course_name","course_id"}
            #     courses=[]
            #     for i in y:
            #         courses.append(dict(zip(k,i)))
            coursename_list=[]
            cheif_examiners_list=[]
            coursename=[]
            cheif_examiners=[]
            program_name_list=[]
            cors=[]
            chiefList=[]
            for programs in courselist:
                cors=[]
                for i in campcouseserializer:
                    if (i['program_id'] == programs):
                        cors.append({"coursename":i['course_name'],"coursecode":i['course_code'],"course_id":i['course_id'],"program":programs})
                        #coursename=list(unique_everseen(obj['course_name'] for obj in od if (obj['program_id'] == programs)))
                        #coursename_list.append(coursename)
                        program_id=list(unique_everseen(obj['program_id'] for obj in campcouseserializer if (obj['program_id'] == programs)))

                        program_name=list(unique_everseen(obj['program_name'] for obj in campcouseserializer if (obj['program_id'] == programs)))
                        program_code=list(unique_everseen(obj['program_code'] for obj in campcouseserializer if (obj['program_id'] == programs)))
                        program_class=list(unique_everseen(obj['program_class'] for obj in campcouseserializer if (obj['program_id'] == programs)))

                        cheif_examiners=list(unique_everseen(obj['cheif_examiners'] for obj in campcouseserializer if (obj['program_id'] == programs)))
                        #cheif_examiners_list.append(cheif_examiners)
                coursename_list.append(coursename)
                cheif_examiners_list.append(cheif_examiners)
                program_name_list.append
                chiefList.append({"prgm":{"program_id":program_id,"programme":program_name,"programme_code":program_code,"programme_class":program_class},"courses":cors,"cheif_examiners":cheif_examiners})
            
                # chiefList.append({"prgm":{"program_id":program_id,"programme":program_name,"programme_code":program_code},"course":courses,"cheif_examiners":cheif_examiners})


            return format_response(
                True,
                CAMP_EXAMINER_FETCH_SUCCESS_MSG,
                data=chiefList,
                status_code=status.HTTP_201_CREATED,
                template_name='none'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CampScheduleProgrammeTypeAPI(APIView):
    def get(self,request):
        try:
            pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"prgm_type":pgm_type},status_code=status.HTTP_200_OK,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class CampScheduleProgrammeGroupAPI(APIView):
    def get(self,request):
        try:
            
            pgm_group = ProgrammeGroupMasterSerializers(
                ProgrammeGroupMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"pgm_group":pgm_group},status_code=status.HTTP_200_OK,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class CampScheduleSemesterAPI(APIView):
    def get(self,request):
        try:
            jsondata = request.GET.get
            prgm_grp = jsondata('prgm_grp')
            prgm_type = jsondata('prgm_type')
            exam_pgm_sem = ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme__programme_type_id=prgm_type, programme_semester__programme__programme_group_id=prgm_grp).all()
            sem =[]
            for i in exam_pgm_sem:
                sem.append(i.programme_semester.semester.id)
            semester = []
            for j in sem:
                if j not in semester:
                    semester.append(j)
            prgm_sem = SemesterMaster.objects.filter(id__in=semester).all()
            pgm_sem = SemesterSerializer(prgm_sem,many=True).data   
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"sem":pgm_sem},status_code=status.HTTP_200_OK,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')

class CampSchedulePrgmSemExamAPI(APIView): 
    def post(self,request):
        try:
            # jsondata = request.GET.get
            camp_id = request.data['camp']
            sub_camp_id = request.data['subcamp']
            camp_schdl_id = request.data['camp_schdl']
            prgm_type = request.data['prgm_type']
            prgm_group = request.data['prgm_group']
            sem_id = request.data['sem_id']
            month = request.data['month']
            exm_year=month.split('-')[0]
            exm_month=month.split('-')[1]
            month_exm=datetime.strptime(exm_month, "%m").strftime("%B") 
            exam_prgm = ExamProgrammeSemesterMapping.objects.filter(
                programme_semester__semester_id = sem_id,
                programme_semester__programme__programme_type_id = prgm_type,
                programme_semester__programme__programme_group_id = prgm_group,
                exam__month = month_exm,
                exam__year = exm_year

            )
            srlzr_data = ExamProgrammeSemesterSerializer(exam_prgm,many=True,context={'camp_schdl_id':camp_schdl_id}).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"course":srlzr_data},status_code=status.HTTP_200_OK,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')
class CampScheduleExamAllocationNewAPI(APIView): 
    def get(self,request):
        try:
            campname=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            campnameserializer=CampMasterSerializers(campname,many=True).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"camp":campnameserializer},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule_new/camp_schedule_exam_allocation.html')



class ChairmanDeletion(APIView):

    def post(self, request):
        try: 
            user_id = request.data['user_id']
            shedule = request.data['camp_shedule_id']
            course = request.data['course_id']
            if request.data['role'] == 2:
                role = CHAIRMAN
                
            type = request.data['type']
            campschedule=CampSchedule.objects.filter(id=shedule).first()
            if 'course' in type:
                
                courseObj=CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=course, 
                    camp_schedule=campschedule
                ).first()
            else:
                
                courseObj=CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__programme_semester__programme__id=course, 
                    camp_schedule=campschedule
                ).first()
            chief_examinerObj=DesignationHierarchy.objects.filter(group__name=role).first()
            chief=CampRoleAllocation.objects.filter(
                camp_schedule=campschedule,
                camp_user_id=user_id,
                camp_group=chief_examinerObj,
                camp_course=courseObj,
                status_id__in=[ACTIVE_STATE, PENDING_STATE]
            ).first()
            if chief:
                chief.status_id = DELETE_STATE
                chief.updated_by = request.user
                chief.updated_on = timezone.now()
                chief.comments = 'Deleted'
                chief.save()
                msg = CAMP_EXAMINER_ALLOCATION_DELETE_MSG
                stat = True
            else:
                msg = CAMP_EXAMINER_ROLE_ALLOCATION_NOT_FOUND
                stat = False
            return format_response(
                stat,
                msg,
                {},
                status_code=status.HTTP_201_CREATED,
                template_name='camp_management/camp_schedule_new/chairman_allocation_chairman.html'
            )  
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class ChairmanListApproval(APIView):

    def get(self, request):
        try: 
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True).data
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={"camp":campmasterserializer},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/chairman_allocation_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    def post(self, request):
        try: 
            
            shedule = request.data['schedule_id']
            camp_schedule_id=CampSchedule.objects.filter(id=shedule,status_id=ACTIVE_STATE).first()#subcamps
            ChairmanObj=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            cmp_data=CampRoleAllocation.objects.filter(
                camp_schedule=camp_schedule_id,
                camp_group=ChairmanObj,
            ).all
            
            cmp_data_szlr=CampRoleAllocationChairmanSerializer(cmp_data,many=True).data
            
            return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,data={},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule_new/chairman_allocation_list.html')
        except Exception as e:
           
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
