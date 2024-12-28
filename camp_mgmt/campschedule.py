#Api for University Management
from ast import And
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
class SubCampLists1(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            # subcampsch=CampSchedule.objects.filter(Q(sub_camp__in=subcamdata),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            
            subcampmasterserializer=CampSubCampSerializers(subcamdata,many=True)

            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp_schedule/addcampschedule.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp_schedule/addcampschedule.html')



class CampConfigurationManagement(ListAPIView):
    
    def get(self,request):
        try:
            print("OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO")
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
            exmserializer =ExamNameSerializer(examobj,many=True)
            exm_prgm_list = ExamProgrammeSemesterMapping.objects.filter(exam__in=examobj).all()
            exm_prgmlistserializer = ExamPrgmSemSerializer(exm_prgm_list,many=True)
            campname=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            campnameserializer=CampMasterSerializers(campname,many=True)
        
            prgtypdata=Programme.objects.all()
            prgserializer=ProgrammeMasterSerializers(prgtypdata,many=True)
        
            degreetype=ProgrammeGroupMaster.objects.all()
            degserializer=ProgrammeGroupMasterSerializers(degreetype,many=True)
        
            pgdcourse=CourseMaster.objects.all()
            pgdcourseserializer=CourseMasterSerializer(pgdcourse,many=True)
        
            pgdprogram=ProgrammeTypeMaster.objects.all()
            pgdprogramserializer=ProgrammeTypeMasterSerializers(pgdprogram,many=True)

            course_type_list = [LANGUAGE_COURSE,FOUNDATION_COURSE,COMPLEMENTARY_COURSE,CORE_COURSE,OPEN_COURSE,ELECTIVE_COURSE,CORE_COUSE_PG,DISCIPLINE_SPECIFIC_ELECTIVE_PG,GENERIC_COURSE_PG,ADDITIONAL_LANGUAGE,CORE_COURSE_PART_I,CORE_COURSE_PART_II,FOUNDATION_COURSE_PART_I]
            # course_type_list = [200,201,202,203,204,205,209,210,211,213,214,215,216]
            course_codes = []
            pgdcoursetype=CourseTypeMaster.objects.filter(title__in = course_type_list) # change condition  only limited type
            # for x in pgdcoursetype:
            #     course_codes.append(x.code)
            # print(course_codes)
            pgdcoursetypeserializer=CourseTypeSerializer(pgdcoursetype,many=True)
            # examObj=Examination.objects.filter(status=State.objects.get(label=EXAM_COMPLETED_STATUS)).order_by('-created_on').first()
            examObj=Examination.objects.filter(status=State.objects.get(label=ACTIVE))   # change condition  select examination name   and based on user loggeed
            month_year = ExamSerializermonthyear(examObj,many=True)    

            userObj=User.objects.filter(groups__name=CHAIRMAN).all()  # change condition
            chairmanlist = UserListSerializers(userObj,many=True)
        

            campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE)).exclude(sub_camp__camp_closure='closed')
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            mainlist=[]
    
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"camp_schedule_list":mainlist,"campname":campnameserializer.data,"programtypedata":prgserializer.data,"degree":degserializer.data,"exam":exmserializer.data,"chairman":chairmanlist.data,"courselist":pgdcourseserializer.data,"coursetype":pgdcoursetypeserializer.data,"programtype":pgdprogramserializer.data,"subcamps":campserializer.data,"examprgmdata":exm_prgmlistserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule/addcampschedule.html')
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,CAMP_SCHEDULE_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
     
    @transaction.atomic
    def post(self,request):
        try:
            user =request.user
            created_by =user
            program_list=request.data["program_list"]
            course_and_chairman_list=request.data["course_and_chairman_list"]
            exam_list = request.data["examid"]
            examsch = Examination.objects.filter(id__in =exam_list,status=State.objects.get(label=ACTIVE)).first()
            exam_month = examsch.month
            exam_year =examsch.year
            groupid=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            camp_schedule = CampScheduleSerializers(data=request.data)
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            if camp_schedule.is_valid(raise_exception=True):
                camp_schedule = camp_schedule.save(created_by=created_by,status_id=statusid,month=exam_month,year=exam_year)
                for i in program_list:
                    camp_schedule_progm_mapping =CampScheduleProgrammappingSerializer(data=request.data)
                    if camp_schedule_progm_mapping.is_valid(raise_exception=True):
                        camp_schedule_progm_mapping.save(created_by=created_by,camp_schedule=camp_schedule,program_id=int(i),status_id=statusid)
                for j in course_and_chairman_list:
                    course_id=int(j.get("course_id"))
                    user_id=int(j.get("user_id"))
                    pgmcousem = ProgrammeCourseSemester.objects.filter(course=course_id).first()
                    exmschedule = ExaminationSchedule.objects.filter(programme_semester_course=pgmcousem.id).first()
                    camp_schedule_course_mapping =CampScheduleCourseMappingSerializer(data=request.data)
                    if camp_schedule_course_mapping.is_valid(raise_exception=True):
                        campcourseobj=camp_schedule_course_mapping.save(created_by=created_by,camp_schedule=camp_schedule,exam_schedule=exmschedule,status_id=statusid)
                        chairman = ChairmanAllocationSerializers(data=request.data)
                        if chairman.is_valid(raise_exception=True):
                            chairman.save(created_by=created_by,camp_schedule=camp_schedule,camp_group=groupid,camp_course=campcourseobj,camp_user_id=user_id,status_id=statusid,comments='NA')
                messages.success(request,CAMP_SCHEDULE_SUCCESS_ADD_MSG)
                return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp_schedule/addcampschedule.html') 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,CAMP_SCHEDULE_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)





    # def post(self,request):
    #     try:
    #         user =request.user
    #         created_by =user
    #         program_list=request.data["program_list"]
    #         course_and_chairman_list=request.data["course_and_chairman_list"]
    #         exam_list = request.data["examid"]
    #         examsch = Examination.objects.filter(id__in =exam_list,status=State.objects.get(label=ACTIVE)).first()
    #         exam_month = examsch.month
    #         exam_year =examsch.year
    #         groupid=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
    #         camp_schedule = CampScheduleSerializers(data=request.data)
    #         statusObj=State.objects.filter(label=PENDING).first()
    #         statusid=statusObj.id
    #         for j in course_and_chairman_list:
    #             course_id=int(j.get("course_id"))
    #             user_id=int(j.get("user_id"))
    #             pgmcousem = ProgrammeCourseSemester.objects.filter(course=course_id).first()
    #             exmschedule = ExaminationSchedule.objects.filter(programme_semester_course=pgmcousem.id).first()
    #             if exmschedule == '':
                    
    #                 messages.error(request,"no data avalible")
    #             else:

    #                 camp_schedule_course_mapping =CampScheduleCourseMappingSerializer(data=request.data)
    #                 if camp_schedule_course_mapping.is_valid(raise_exception=True):

    #                     campcourseobj=camp_schedule_course_mapping.save(created_by=created_by,camp_schedule=camp_schedule,exam_schedule=exmschedule,status_id=statusid)
    #                     chairman = ChairmanAllocationSerializers(data=request.data)
    #                     if chairman.is_valid(raise_exception=True):
    #                         chairman.save(created_by=created_by,camp_schedule=camp_schedule,camp_group=groupid,camp_course=campcourseobj,camp_user_id=user_id,status_id=statusid,comments='NA')

    #                 if camp_schedule.is_valid(raise_exception=True):
    #                     camp_schedule = camp_schedule.save(created_by=created_by,status_id=statusid,month=exam_month,year=exam_year)
    #                     for i in program_list:
    #                         camp_schedule_progm_mapping =CampScheduleProgrammappingSerializer(data=request.data)
    #                         if camp_schedule_progm_mapping.is_valid(raise_exception=True):
    #                             camp_schedule_progm_mapping.save(created_by=created_by,camp_schedule=camp_schedule,program_id=int(i),status_id=statusid)
    #                     for j in course_and_chairman_list:
    #                         course_id=int(j.get("course_id"))
    #                         user_id=int(j.get("user_id"))
    #                         pgmcousem = ProgrammeCourseSemester.objects.filter(course=course_id).first()
    #                         exmschedule = ExaminationSchedule.objects.filter(programme_semester_course=pgmcousem.id).first()
    #                         camp_schedule_course_mapping =CampScheduleCourseMappingSerializer(data=request.data)
    #                         if camp_schedule_course_mapping.is_valid(raise_exception=True):

    #                             campcourseobj=camp_schedule_course_mapping.save(created_by=created_by,camp_schedule=camp_schedule,exam_schedule=exmschedule,status_id=statusid)
    #                             chairman = ChairmanAllocationSerializers(data=request.data)
    #                             if chairman.is_valid(raise_exception=True):
    #                                 chairman.save(created_by=created_by,camp_schedule=camp_schedule,camp_group=groupid,camp_course=campcourseobj,camp_user_id=user_id,status_id=statusid,comments='NA')
    #             messages.success(request,CAMP_SCHEDULE_SUCCESS_ADD_MSG)
    #             return format_response(True,CAMP_SCHEDULE_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp_schedule/addcampschedule.html') 
    #     except ValidationError as err:
    #         logger.error(err,exc_info=True)
    #         return format_response(False,CAMP_SCHEDULE_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
    #     except Exception as e:
    #         logger.error(e,exc_info=True)
    #         return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        




class ExamWiseProgmList(ListAPIView):   #exam wise programme list
    def post(self,request):
        try:
            
            exam_list = request.data['examid']
           
            examobj = Examination.objects.filter(id__in=exam_list,status=State.objects.get(label=ACTIVE))
            exmserializer =ExamNameSerializer(examobj,many=True)
            
            exm_prgm_list = ExamProgrammeSemesterMapping.objects.filter(exam__in=examobj,status=State.objects.get(label=ACTIVE)).all()
            
            exm_prgmlistserializer = ExamPrgmSemSerializer(exm_prgm_list,many=True)
            
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={'examprglist':exm_prgmlistserializer.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Camp Schedule Master update api

class CampConfigurationUpdate(ListAPIView):
    serializer_class = CampScheduleSerializers
    def get_object(self,pk):
        Campschdl = CampSchedule.objects.get(pk=pk)
        return Campschdl
    def get(self,request,pk):
        try:
            campname=CampMaster.objects.all()
            campnameserializer=CampMasterSerializers(campname,many=True)
 
            pgdcourse=CourseMaster.objects.all()
            pgdcourseserializer=CourseMasterSerializer(pgdcourse,many=True)
 
            userObj=User.objects.filter(groups__name=CHAIRMAN).all()
            chairmanlist = UserListSerializers(userObj,many=True)
 
            subcampdata=SubCampMaster.objects.all()
            Subcampserializer=SubCampMasterSerializers(subcampdata,many=True)
            
            Campschdl = CampSchedule.objects.get(pk=pk)
            subcampid=Campschdl.sub_camp.id
            subcampobj=SubCampMaster.objects.filter(id=subcampid).first()
            courseList=[]
            campCousreObj=CampRoleAllocation.objects.filter(camp_schedule_id=pk)
            mainlist=[]
            for j in campCousreObj:
                examList=j.camp_course.exam_schedule.exam.title
                course_name=j.camp_course.exam_schedule.programme_semester_course.course.title
                courseobj=CourseMaster.objects.filter(name=course_name).first()
                chairman_name=j.camp_user.first_name
                courseList.append({"course_name":course_name,"chairman_name":chairman_name})
                prglist=[]
                programobj=CampScheduleProgramme.objects.filter(camp_schedule_id=pk).all()
                for i in programobj:
                    program=i.program.name
                    prglist.append(program)
                    prgobj=Programme.objects.filter(name=program).first()
                    programtype=prgobj.programme_type.title
                    degreetype=prgobj.programme_group.title
                    prgsemobj=ProgrammeSemester.objects.filter(programme_id=i.program.id).all()
                    for k in prgsemobj:
                        semesterid=k.id
                        examprgobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester_id=semesterid).order_by('-created_on').first()
                        # exammonth=examprgobj.exam.month
                        # examyear=examprgobj.exam.year
            exam =  examList  
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"scheduleid":pk,"program":prglist,"program_type":programtype,"degree_type":degreetype,"course_type":courseobj.course_type.title,"campname":subcampobj.camp.camp_name,"subcamp_id":Campschdl.sub_camp.id,"subcamp_name":Campschdl.sub_camp.name,"subcamp_display_name":Campschdl.sub_camp.display_name,"start_date":Campschdl.start_date,"end_date":Campschdl.end_date,"course_list":courseList,"chairman":chairmanlist.data,"courselist":pgdcourseserializer.data,"examlist":exam},status_code=status.HTTP_200_OK,template_name='camp_management/camp_schedule/fetchschedule.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)    
    def put(self,request,pk):
        try:
            updated_by = request.user
            updated_on = timezone.now() 
            course_and_chairman_list=request.data["course_and_chairman_list"]
            groupid=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            Campschdl = CampSchedule.objects.filter(pk=pk).first()
            camp_schedule = CampSchSerializers(Campschdl,data=request.data)
            if camp_schedule.is_valid(raise_exception=True):
                camscheduleobj=camp_schedule.save(updated_by=updated_by,updated_on=updated_on) 
                chairmanObj=CampRoleAllocation.objects.filter(camp_schedule=camscheduleobj).all()
                for chairman in chairmanObj:
                    
                    courseid=chairman.camp_course.exam_schedule.programme_semester_course.course.id
                    courseidlist=list(filter(lambda x:x.get("course_id")==courseid,course_and_chairman_list))[0]
                    chairman.camp_user_id=courseidlist.get("user_id")
                    chairman.save()
                messages.success(request,CAMP_SCHEDULE_UPDATE_SUCCESS_MSG)
                return format_response(True,CAMP_SCHEDULE_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_202_ACCEPTED,template_name='camp_management/camp_schedule/fetchschedule.html')
            else:
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status=status.HTTP_400_BAD_REQUEST)
        
        except CampSchedule.DoesNotExist:
            return format_response(False,CAMP_SCHEDULE_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    def delete(self,request,pk):
        try:
            deleted_by=request.user
            campschedule = CampSchedule.objects.get(pk=pk)
            chairmanObj=CampRoleAllocation.objects.filter(camp_schedule=campschedule).all() 
            for i in chairmanObj:
                camp_user =i.camp_user.id
                user = User.objects.get(id=camp_user)
                group = Group.objects.get(name=CHAIRMAN)
                user.groups.remove(group)

                i.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            campschedulecourseObj=CampScheduleCourse.objects.filter(camp_schedule=campschedule).all()
            for course in campschedulecourseObj:
                course.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            campsheduleprgObj=CampScheduleProgramme.objects.filter(camp_schedule=campschedule).all()
            for prg in campsheduleprgObj:
                prg.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            campschedule.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            return format_response(True,CAMP_SCHEDULE_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
        except CampSchedule.DoesNotExist:
            return format_response(False,CAMP_SCHEDULE_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#=================================================================#
#                   CAMP SCHEDULE API ENDS                        #
# ================================================================#



#schedule chairman list 

class ScheduledChairmanList(ListAPIView):
    def post(self,request):
        try:
            course_id=request.data["course_id"]
            camp_id = request.data["camp_id"]
            exam_list=request.data['exam_list']
            prolist=request.data['prolist']
            techer=TeacherBase.objects.all().order_by('user__first_name','user__last_name')
            serializerdata=TeacherSerialiser(techer,many=True)
            # examcenterexammapping=ExaminationCenterExamMapping.objects.filter(exam__in=exam_list).all()
            
            # exam_colg=[]
            # for exmcntr in examcenterexammapping:
            #     exam_colg.append(exmcntr.exam_center.College.id)
            # # examcenterexamserializer=ProgrammeSemesterExamCenterSerializers(examcenterexammapping,many=True)
            
            # colgprogm = CollegeProgramme.objects.filter(college_department__college__in=exam_colg,programme__in=prolist)
            
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__in=exam_colg).all()
            # techer_data=[]
            # clgtechprogm=CollegeTeacherProgramme.objects.filter(college_programm__in=colgprogm)

            # for techprg in clgtechprogm:
            #     techer_data.append({"techer_first":techprg.college_teacher.teacher.user.first_name,"techer_last":techprg.college_teacher.teacher.user.last_name,"techer_id":techprg.college_teacher.teacher.user.id})
            # f_data = list(unique_everseen(techer_data))
            
            # programcourseObj=ProgrammeCourseSemester.objects.filter(course_id=course_id).all()
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem__in=programcourseObj).all()
            # techcamppref = TeacherCampPreference.objects.filter(camp=camp_id).all()
            # college_tech = []
            # for clgtech in techcamppref:
            #     college_tech.append(clgtech.college_teacher.id)
            # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj,teacher_prgm__college_teacher_id__in=college_tech).all()
            # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj).all()    #collegeprg course techer
            # serializer = ScheduleTeacherSerializer(clgprgmcorsteacherobj,many=True)
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"techr_list_data":serializerdata.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)





#campschedule date and tear fetch
    
class CampScheduleDateAndYearFetch(ListAPIView):
    def get(self,request):       
        try:
            examObj=Examination.objects.filter(status__label=ACTIVE).all()
            serializer = ExamSerializermonthyear(examObj,many=True)
            return format_response(True,CAMP_SCHEDULE_DATE_FETCH_SUCCESS_MSG,data={"date":serializer.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#degreetypewiseprogramlist

class DegreeTypewiseProgramList(APIView):     
   
   def get(self,request):
      degreetype = ProgrammeGroupMaster.objects.all()
      serialized_data = ProgSerializer(degreetype,many=True)
      return format_response(True,CAMP_SCHEDULE_DATE_FETCH_SUCCESS_MSG,data={"prgm_group":serialized_data.data},status_code=status.HTTP_200_OK)
class ProgrammeList(APIView):    
   def get(self,request):
         try:
            jsondata = request.GET.get
            prgmgrp_id = jsondata("programmegroup_id")
            degreetype = Programme.objects.filter(programme_group=prgmgrp_id) 
            serialized_data = ProgSerializer(degreetype,many = True)
            return format_response(True,CAMP_SCHEDULE_DATE_FETCH_SUCCESS_MSG,data={"prgm":serialized_data.data},status_code=status.HTTP_200_OK)
         except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class PrgCoursetypeCourseSelect(ListAPIView):  #prgm course type wise course list 
    def post(self, request):
        try:
            programme_id = request.data['programme_ids']
            coursetypeid=request.data["course_type"]
            examlist_value=request.data["examlist_value"]
            f_datas=[]
            choichoice_datace =request.data["choice_data"]
            if choichoice_datace=='coursewise':

                prg_data=[]
                prg_cors=[]
                exmprgsem=ExamProgrammeSemesterMapping.objects.filter(exam__in=examlist_value)
                for exmpgm in exmprgsem:
                    prg_data.append(exmpgm.exam_id)
                exam_schdl = ExaminationSchedule.objects.filter(exam_id__in = prg_data)
                for i in exam_schdl:
                    prg_cors.append(i.programme_semester_course.programme_semester)

                prgcourse_Sem = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__in=prg_cors,course__course_type_id=coursetypeid).all().order_by('course_order')
                
                # for exmpgm in exmprgsem:
                #     prg_data.append(exmpgm.programme_semester.id)
                    
                # prgcourse_Sem = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__in=prg_data,course__course_type_id=coursetypeid).all().order_by('course_order')
                for prgs in prgcourse_Sem:
                    f_datas.append({"name":prgs.course.title,"id":prgs.course.id,"code":prgs.course.code}) 
                f_data = list(unique_everseen(f_datas))                     
                return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={'courses':f_data},status_code=status.HTTP_200_OK)

            elif choichoice_datace =='programmewise':
                camp_id = request.data['camp_id']
                course_data=[]
                prgm_data=[]
                prgm_cors=[]
                exmprgm=ExamProgrammeSemesterMapping.objects.filter(exam__in=examlist_value)
                for examm in exmprgm:
                    prgm_data.append(examm.exam_id)
                exam_schd = ExaminationSchedule.objects.filter(exam_id__in = prgm_data)
                for i in exam_schd:
                    prgm_cors.append(i.programme_semester_course.programme_semester)
                prgcourse = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__in=prgm_cors,course__course_type_id=coursetypeid).all().order_by('course_order')
                # prgcourse = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__in=prgm_data,course__course_type_id=coursetypeid).all().order_by('course_order')
                for prgs in prgcourse:
                    course_data.append({"name":prgs.course.title,"id":prgs.course.id,"code":prgs.course.code}) 
                cors_data = list(unique_everseen(course_data)) 
                techer=TeacherBase.objects.all().order_by('user__first_name','user__last_name')
                serializerdata=TeacherSerialiser(techer,many=True)
                # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem__in=prgcourse).all()
                # techcamppref = TeacherCampPreference.objects.filter(camp=camp_id).all()
                # college_tech = []
                # for clgtech in techcamppref:
                #     college_tech.append(clgtech.college_teacher.id)
                # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj,teacher_prgm__college_teacher_id__in=college_tech).all().distinct('teacher_prgm__college_teacher_id')
                # serializer = ScheduleTeacherSerializer(clgprgmcorsteacherobj,many=True)
                return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={'chiefdata':serializerdata.data,'courses':cors_data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
#-----------------------------CampScheduleApproval--------------------------------------------------------------------------------------------------------------------------------

class CampScheduleApprovalDataListing(ListAPIView):
    def get(self,request):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            campdata=SubCampMaster.objects.all()
            subcampserializers=SubCampMasterSerializers(campdata,many=True)
            # cousredata = CourseMaster.objects.all()
            # cousreserializer = CourseMasterSerializer(cousredata, many = True )
            campschedulecourse = CampScheduleCourse.objects.distinct('exam_schedule__programme_semester_course__course__title')
            campschedulecourseserializer = CampSecduleCouresSerializer(campschedulecourse,many=True)
            campScheduleObj = CampSchedule.objects.filter(~Q(status=State.objects.get(label=DELETE))).all().order_by('-updated_on')
            campscheduleList=[]
            mainlist=[]
            for i in campScheduleObj:
                scheduleid=i.id
                courseList=[]
                # campCousreObj=CampRoleAllocation.objects.filter(camp_schedule=scheduleid,camp_course__isnull=True).all()
                campCousreObj=CampRoleAllocation.objects.filter(camp_schedule=scheduleid).exclude(camp_course__isnull=True).all()
                for j in campCousreObj:
                    course_name=j.camp_course.exam_schedule.programme_semester_course.course.name
                    # chairman_name=j.camp_user.first_name
                    # chairman_lstname=j.camp_user.last_name
                    name=j.camp_user.first_name+' '+j.camp_user.last_name
                    courseList.append({"course_name":course_name,"chairman_name":name})
                scheduledict = {"camp_id":i.sub_camp.id,"campdisplay_name":i.sub_camp.camp.camp_name,"schedule_name":i.camp_display_name.title(),"start_date":dt.strftime(i.start_date,"%d-%m-%Y"),"end_date":dt.strftime(i.end_date,"%d-%m-%Y"),"status":i.status_id,"id":i.id,"course_list":courseList}
                mainlist.append(scheduledict)      
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"camp_schedule_list":mainlist,"campdata":subcampserializers.data,"coursedata":campschedulecourseserializer.data,"desgin":designation},status_code=status.HTTP_200_OK,template_name="camp_management/camp_schedule/camp_schedule_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="camp_management/camp_schedule/camp_schedule_approval.html") 

class CampScheduleApprovalData(ListAPIView):
    filter_backends= [DjangoFilterBackend,OrderingFilter]
    def post(self,request):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            campdata=SubCampMaster.objects.all()
            subcampserializers=SubCampMasterSerializers(campdata,many=True)
            cousredata = CourseMaster.objects.all()
            cousreserializer = CourseMasterSerializer(cousredata, many = True )
            jsondata =request.data
            sr=jsondata.getlist('data_serach')
            date_sr = jsondata.getlist('date_search')
            f,g = date_sr               
            queryset = CampSchedule.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()
            for n in sr:             
                query=n
                if query!= ZERO:
                        queryset=queryset.filter(
                            Q(sub_camp__name__icontains=query)
                            # Q(camp_course__exam_schedule__programme_semester_course__course__name__icontains=query)                    
                        ).distinct()   
                 

            # queryset = CampScheduleCourse.objects.all()
            # for n in sr:             
            #     query=n
            #     if query!= ZERO:
            #             queryset=queryset.filter(
                            
                            
            #                 Q(exam_schedule__programme_semester_course__course__name__icontains=query)
                                               
            #             ).distinct()
            #                                      
            if f and g :
                queryset=queryset.filter(Q(start_date__range=[f, g]) | Q(end_date__range=[f,g])).distinct()
                
            queryset=self.filter_queryset(queryset)  
                 
            filter_data =ScheduleFilterSerializers(queryset,many=True)
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"camp_schedule_list":filter_data.data,"campdata":subcampserializers.data,"coursedata":cousreserializer.data,"desgin":designation},status_code=status.HTTP_200_OK,template_name="camp_management/camp_schedule/camp_schedule_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/camp_schedule/camp_schedule_approval.html")  

class CampSchduleApproval(ListAPIView):
    def post(self,request):       
        try:
            approved_by = request.user
            schduleId=request.data["scheduleid"]
            rervertstat=request.data["approvaloption"]
            comment = request.data["comments"]
            updated_on = timezone.now()
            camp = CampSchedule.objects.get(pk=schduleId)
            grp_list = [SECTION_OFFICER_REVALUATION,SECTION_OFFICER,CONTROLLER_OF_EXAMINER,SECTION_OFFICER_DATACELL,SECTION_OFFICER_M_AND_C,SECTION_OFFICER_M_AND_C_III,SECTION_OFFICER_Tabulation]
            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desg=[]
            for i in user_designation:
                desg.append(i.id)
            # user_list = request.user.groups.id
            camprole=CampRoleAllocation.objects.filter(camp_schedule=camp)
            for i in camprole:

                users=i.camp_user.id
                user=User.objects.filter(id=users)
                my_group = Group.objects.get(name=CHAIRMAN) 
                serializer = CampScheduleApprovalSerializers(camp,data=request.data)
                if serializer.is_valid(raise_exception=True):
                    serializer.save(comments=comment,updated_by=approved_by,updated_on=updated_on)

            stat = str(camp.status)
            # if rervertstat == TRUE  and stat ==APPROVED :
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,CAMPSCHEDULE_APPROVEL_SUCCESS_MSG) 
            
            # if rervertstat == TRUE and stat  == stateid=State.objects.filter(label=i.get('status_id')).first():
            # my_group.user_set.add(users)
            camprole=CampRoleAllocation.objects.filter(camp_schedule=camp)
            campschedulecourseObj=CampScheduleCourse.objects.filter(camp_schedule=camp).all()
            campsheduleprgObj=CampScheduleProgramme.objects.filter(camp_schedule=camp).all()

            if any(i in desg for i in grp_list) and rervertstat == 'true':
                camp.status_id = ACTIVE_STATE
                camp.updated_on = timezone.now()
                camp.updated_by_id = request.user.id
                camp.save()
                messages.success(request,CAMP_EXAMINER_APPROVEL_SUCCESS_MSG)
            else:
                camp.status_id = DELETE_STATE
                camp.updated_on = timezone.now()
                camp.updated_by_id = request.user.id
                camp.save()
                messages.success(request,CAMP_EXAMINER_REVERT_SUCCESS_MSG)
                # for camprol in camprole:
                    
                #     camprol.river.status.approve(as_user=request.user,next_state=State.objects.get(label=ACTIVE))
                # campschedulecourseObj=CampScheduleCourse.objects.filter(camp_schedule=camp).all()
                # for course in campschedulecourseObj:
                    
                #     course.river.status.approve(as_user=request.user,next_state=State.objects.get(label=ACTIVE))
                # campsheduleprgObj=CampScheduleProgramme.objects.filter(camp_schedule=camp).all()
                
                # for prg in campsheduleprgObj:
                    
                #     prg.river.status.approve(as_user=request.user,next_state=State.objects.get(label=ACTIVE))
                # # campschedule.river.status.approve(as_user=request.user,next_state=State.objecmy_groupts.get(label=DELETE))
                # camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                # messages.success(request,CAMPSCHEDULE_APPROVEL_SUCCESS_MSG) 
                # print("?////")
            # else:
            #     camprole=CampRoleAllocation.objects.filter(camp_schedule=camp)
            #     for camprol in camprole:
            #         camprol.river.status.approve(as_user=request.user,next_state=State.objects.get(label=REVERT))
                
            #     campschedulecourseObj=CampScheduleCourse.objects.filter(camp_schedule=camp).all()
            #     for course in campschedulecourseObj:
            #         course.river.status.approve(as_user=request.user,next_state=State.objects.get(label=REVERT))
            #     campsheduleprgObj=CampScheduleProgramme.objects.filter(camp_schedule=camp).all()
            #     for prg in campsheduleprgObj:
            #         prg.river.status.approve(as_user=request.user,next_state=State.objects.get(label=REVERT))
                
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=REVERT))
                
            #     messages.success(request,CAMPSCHEDULE_REVERT_SUCCESS_MSG)


            campdata=SubCampMaster.objects.all()
            subcampserializers=SubCampMasterSerializers(campdata,many=True)
            cousredata = CourseMaster.objects.all()
            cousreserializer = CourseMasterSerializer(cousredata, many = True )
            campScheduleObj = CampSchedule.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()
            campscheduleList=[]
            mainlist=[]
            for i in campScheduleObj:
                scheduleid=i.id
                courseList=[]
                # campCousreObj=CampRoleAllocation.objects.filter(camp_schedule=scheduleid,camp_course__isnull=True).all()
                campCousreObj=CampRoleAllocation.objects.filter(camp_schedule=scheduleid).exclude(camp_course__isnull=True).all()
                for j in campCousreObj:
                    course_name=j.camp_course.exam_schedule.programme_semester_course.course.name
                    # chairman_name=j.camp_user.first_name
                    # chairman_lstname=j.camp_user.last_name
                    name=j.camp_user.first_name+' '+j.camp_user.last_name
                    courseList.append({"course_name":course_name,"chairman_name":name})
                scheduledict = {"camp_id":i.sub_camp.id,"campdisplay_name":i.sub_camp.camp.camp_name,"schedule_name":i.camp_display_name,"start_date":dt.strftime(i.start_date,"%d-%m-%Y"),"end_date":dt.strftime(i.end_date,"%d-%m-%Y"),"status":i.status_id,"id":i.id,"course_list":courseList}
                mainlist.append(scheduledict)
            return redirect('schedule-approval-datalist')
            # return format_response(True,CAMPSCHEDULE_APPROVEL_SUCCESS_MSG,data={"camp_schedule_list":mainlist,"campdata":subcampserializers.data,"coursedata":cousreserializer.data},status_code=status.HTTP_201_CREATED,template_name="camp_management/camp_schedule/camp_schedule_approval.html")
        # except RiverException as e:
        #     print(e)
        #     logger.error(e,exc_info=True)
        #     return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/camp_schedule/camp_schedule_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/camp_schedule/camp_schedule_approval.html")     
            
class CampScheduleObjectData(ListAPIView):
    def get_object(self,pk):
        camp = CampSchedule.objects.get(pk=pk)
        return camp
    def get(self,request,pk):
        try:
            campScheduleObj = CampSchedule.objects.filter(pk=pk).first()
            campscheduleList=[]
            mainlist=[]
            scheduleid=campScheduleObj.id
            courseList=[]
            group=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            campCousreObj=CampRoleAllocation.objects.filter(camp_schedule=scheduleid,camp_group=group).all()
            for j in campCousreObj:
                course_name=j.camp_course.exam_schedule.programme_semester_course.course.name
                prgm_name = j.camp_course.exam_schedule.programme_semester_course.programme_semester.programme.name
                name=j.camp_user.first_name+' '+j.camp_user.last_name
                courseList.append({"course_name":course_name,"prgm_name":prgm_name,"chairman_name":name})
            scheduledict = {"camp_id":campScheduleObj.sub_camp.id,"camp_name":campScheduleObj.camp_display_name,"subcamp_name":campScheduleObj.sub_camp.name,"start_date":dt.strftime(campScheduleObj.start_date,"%d-%m-%Y"),"end_date":dt.strftime(campScheduleObj.end_date,"%d-%m-%Y"),"status":campScheduleObj.status_id,"id":campScheduleObj.id,"course_list":courseList}
            mainlist.append(scheduledict)
            new_record= CampSchedule.history.filter(id=pk).all()       
            serializer= ScheduleHistorySerializer(new_record,many=True)
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"schedule_data":mainlist,"historydata":serializer.data},status_code=status.HTTP_200_OK,template_name="camp_management/camp_schedule/camp_schedule_approval.html")
        except CampSchedule.DoesNotExist:
            return format_response(False,CAMPOFFICIAL_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name="camp_management/camp_schedule/camp_schedule_approval.html")
            
