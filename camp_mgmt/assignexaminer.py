from django.shortcuts import render, redirect
from util.models import *
from util.serializers import *
from iteration_utilities import unique_everseen

from camp_mgmt.serializers import *
from datetime import datetime as dt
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
from django.contrib import auth
from django.contrib.auth.models import User,Group
from django.http import HttpResponseRedirect
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from django_filters import rest_framework as filters
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *


from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)

#=======================================Assign Examiner=======================================================================

class ExaminerAllocationManagement(ListAPIView):
    serializer_class = ChairmanlistAllocationSerializers
    def get(self,request):       
        try:
        
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            courseObj=CampScheduleCourse.objects.all()
            courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            collegedata = AffiliatedCollege.objects.all().order_by('code')
            collegeserializer = CollegeSerializer(collegedata,many=True)
            chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            chiefserializer = UserListSerializers(chiefuserObj,many=True)
            additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all()
            additionalserializer = UserListSerializers(additionaluserObj,many=True)
            group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            chiefObj = CampRoleAllocation.objects.filter(camp_group=group,status__label=PENDING).all() 
            mainlist=[]
            for i in chiefObj:
                scheduleid=i.id
                courseid=i.camp_course.exam_schedule.programme_semester_course.course.id
                coursename=i.camp_course.exam_schedule.programme_semester_course.course.name          
                a=i.camp_schedule.sub_camp.id
                additionalList=[]
                additionalObj=CampRoleAllocation.objects.filter(parent_id=scheduleid,status__label=PENDING).all()
                for j in additionalObj:
                    additional_name=j.camp_user.first_name
                    additionalList.append(additional_name)  
                scheduledict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_name":i.camp_schedule.sub_camp.name,"course_name":coursename,"course_id":courseid,"chief_examiner":i.camp_user.first_name,"additional_list":additionalList,"camp_rollallocation_id":scheduleid}
                mainlist.append(scheduledict)
            return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"examiner_list":mainlist,"camp_list":campserializer.data ,"course_list":courseserializer.data,"chiefexaminer_list":chiefserializer.data,"additionalexaminer_list":additionalserializer.data,"campdatas":campmasterserializer.data,"collegedata":collegeserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/add_examiners.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
    def post(self,request):
        try:
            
            created_by = request.user
            courseid=request.data["course_id"] 
            subcamp_id=request.data["subcamp_id"] 
            examinerlist=request.data["examiner_list"]
            schedule_id=request.data["schedule_id"]
            # courseObj=CampScheduleCourse.objects.filter(course_id=courseid).first()
            campschedule=CampSchedule.objects.filter(id=schedule_id).first()
            courseObj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__id=courseid,camp_schedule=campschedule).first() #change
            # campschedule=CampSchedule.objects.filter(sub_camp=subcamp_id).first()
            
            chief_examinerObj=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            additional_examinerObj=DesignationHierarchy.objects.filter(group__name=ADDITIONAL_EXAMINER).first()
            
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            for i in examinerlist:
                chief_examiner=i.get("chief_examiner")
                additional_examiner=i.get("additional_examiner")
                chiefparentObj=CampRoleAllocation.objects.filter(camp_schedule=campschedule,camp_course=courseObj).first()
                chiefAdd=CampRoleAllocation(created_by=created_by,camp_schedule=campschedule,camp_user_id=chief_examiner,camp_group=chief_examinerObj,camp_course=courseObj,parent=chiefparentObj,status_id=statusid,comments='NA')
                chiefAdd.save()
                for j in additional_examiner:
                    additionalfAdd=CampRoleAllocation(created_by=created_by,camp_schedule=campschedule,camp_user_id=int(j),camp_group=additional_examinerObj,camp_course=courseObj,parent=chiefAdd,status_id=statusid,comments='NA')
                    additionalfAdd.save()
                    messages.success(request,CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG)
                
                
            return format_response(True,CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_examiner/add_examiners.html') 
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,CAMP_EXAMINER_ALLOCATION_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
        

class ExaminerAllocationUpdate(ListAPIView):
    def get(self,request,pk):
        try:
            
            chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            chiefserializer = UserListSerializers(chiefuserObj,many=True)
            additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all()
            additionalserializer = UserListSerializers(additionaluserObj,many=True)
            Campschdl = CampRoleAllocation.objects.get(pk=pk)
            mainlist=[]
            additionalList=[]
            additionalObj=CampRoleAllocation.objects.filter(parent_id=pk,status__label=PENDING).all()
            for j in additionalObj:
                additional_name=j.camp_user.first_name
                additionalList.append(additional_name)  
            course_id = Campschdl.camp_course.exam_schedule.programme_semester_course.course.id
            programcourseObj=ProgrammeCourseSemester.objects.filter(course_id=course_id).first()
            clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem=programcourseObj).all()
            collegeserializer = CollegeProgrammeCourseSerializers(clgprgmcourseobj,many=True)
            # scheduledict = {"camp_id":Campschdl.camp_schedule.sub_camp.id,"camp_name":Campschdl.camp_schedule.sub_camp.name,"course_name":Campschdl.camp_course.course.name,"course_id":Campschdl.camp_course.course.id,"chief_examiner":Campschdl.camp_user.username,"additional_list":additionalList,"camp_rollallocation_id":pk}
            # mainlist.append(scheduledict)
            return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"camp_id":Campschdl.camp_schedule.sub_camp.camp.id,"camp_name":Campschdl.camp_schedule.sub_camp.camp.camp_name,
            "scdule_name":Campschdl.camp_schedule.camp_display_name,"scdule_id":Campschdl.camp_schedule.id,"sub_camp_id":Campschdl.camp_schedule.sub_camp.id,"sub_camp_name":Campschdl.camp_schedule.sub_camp.name,"course_name":Campschdl.camp_course.exam_schedule.programme_semester_course.course.name,"course_id":Campschdl.camp_course.exam_schedule.programme_semester_course.course.id,"chief_examiner":Campschdl.camp_user.first_name,"additional_examiner_list":additionalList,"camp_rollallocation_id":pk,"chiefexaminer_list":chiefserializer.data,"additionalexaminer_list":additionalserializer.data,"college_data":collegeserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/fetchexaminer.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    
    def put(self,request,pk):
        try:
            
            updated_by = request.user
            updated_on = timezone.now()
            courseid=request.data["course_id"] 
            subcamp_id=request.data["subcamp_id"] 
            examinerlist=request.data["examiner_list"]
            additional_examinerObj=DesignationHierarchy.objects.filter(group__name=ADDITIONAL_EXAMINER).first()
            # courseObj=CampScheduleCourse.objects.filter(course_id=courseid).first()
            courseObj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__id=courseid).first()#change
            campscheduleObj=CampSchedule.objects.filter(sub_camp_id=subcamp_id).first()
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            camprollallocationObj = CampRoleAllocation.objects.filter(pk=pk).first()
            
            camprollallocationObj.camp_course=courseObj
            camprollallocationObj.camp_schedule=campscheduleObj
            camprollallocationObj.updated_by=updated_by
            camprollallocationObj.updated_on=updated_on
            for i in examinerlist:
                chief=i.get("chief_examiner")
                additional_examiner=i.get("additional_examiner")
            camprollallocationObj.camp_user_id=chief

            chifobj =CampRoleAllocation.objects.filter(camp_user=chief).first()
            for i in chifobj:
                i.status_id = DELETE_STATE
                i.updated_on = timezone.now()
                i.updated_by_id = request.user.id
            # chifobj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))

            additionlobj=CampRoleAllocation.objects.filter(parent=camprollallocationObj).all()
            
            # for j in additionlobj:
            #     j.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            for k in additional_examiner:
                additionalfAdd=CampRoleAllocation(created_by=updated_by,camp_schedule=campscheduleObj,camp_user_id=int(k),camp_group=additional_examinerObj,camp_course=courseObj,parent=camprollallocationObj,status_id=statusid)
                additionalfAdd.save()

            
            return format_response(True,CAMP_EXAMINER_ALLOCATION_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_202_ACCEPTED,template_name='camp_management/assign_examiner/fetchexaminer.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
        
        
    def delete(self,request,pk):
        try:
            camprollObj = CampRoleAllocation.objects.get(pk=pk)
            user_chief = User.objects.get(id=camprollObj.camp_user.id)
            group_chief = Group.objects.get(name=CHIEF_EXAMINER)
            user_chief.groups.remove(group_chief)
            grp_list = [SECTION_OFFICER_REVALUATION,SECTION_OFFICER,CONTROLLER_OF_EXAMINER,SECTION_OFFICER_DATACELL,SECTION_OFFICER_M_AND_C,SECTION_OFFICER_M_AND_C_III,SECTION_OFFICER_Tabulation]
            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desg=[]
            for i in user_designation:
                desg.append(i.id)
            # additionalObj=CampRoleAllocation.objects.filter(parent=camprollObj).all()
            #     camp_user = i.camp_user.id
            #     user = User.objects.get(id=camp_user)
            #     group = Group.objects.get(name=ADDITIONAL_EXAMINER)
            #     user.groups.remove(group)
            #     i.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            # camprollObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            
            for des in grp_list:
                if (des in desg):
                    camprollObj.status_id = DELETE_STATE
                    camprollObj.updated_on = timezone.now()
                    camprollObj.updated_by_id = request.user.id
                    camprollObj.save()
                    messages.success(request,CAMP_EXAMINER_ALLOCATION_DELETE_MSG)
            return format_response(True,CAMP_EXAMINER_ALLOCATION_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,CAMP_EXAMINER_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)




#==================================================================================#
#                            End Of AssignExaminer                                 #
#==================================================================================#


class CampWiseSubCampList(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).exclude(camp_closure='closed').all()#subcamps
            subcampmasterserializer=CampSubCampSerializers(subcamdata,many=True)
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')



class SubCampCourseList(APIView): #subcamp wise schedule list
    def get(self,request):
        try:
            jsondata = request.GET.get
            subcamp = jsondata('subcampdata')
            subcamdata=CampSchedule.objects.filter(Q(sub_camp=subcamp),Q(status=State.objects.get(label=ACTIVE))).exclude(sub_camp__camp_closure='closed').all()#subcamps
            campcouseserializer = CampSchDataSerializers(subcamdata,many=True)
            # campcouse = CampScheduleCourse.objects.filter(camp_schedule__in=subcamdata)
            
            # campcouseserializer = CampScheduleCourseSerializers(campcouse,many=True)
            collegedata = AffiliatedCollege.objects.all()
            collegeserializer = CollegeSerializer(collegedata,many=True)
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"couse":campcouseserializer.data,"collegedata":collegeserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')


class ScheduleCourseList(APIView): #schedule wise course list
    def get(self,request):
        try:
            jsondata = request.GET.get
            schedule_data = jsondata('schedule_data')
            subcamdata=CampSchedule.objects.filter(Q(id=schedule_data),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            campcouse = CampScheduleCourse.objects.filter(camp_schedule__in=subcamdata)
            campcouseserializer = CampScheduleCourseSerializers(campcouse,many=True)
            collegedata = AffiliatedCollege.objects.all()
            collegeserializer = CollegeSerializer(collegedata,many=True)

            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"couse":campcouseserializer.data,"collegedata":collegeserializer.data},status_code=status.HTTP_201_CREATED,template_name='none')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='none')




class CourseCampCollegeCheifExaminerList(ListAPIView): #camp course college wise chief examiner
    def post(self,request):
        try:
        
            # course_id=request.data["course_id"]
            # camp_id = request.data["camp_id"]
            college_id = request.data['college_id']
            colgetech=CollegeTeacher.objects.filter(college=college_id).order_by('teacher__user__first_name','teacher__user__last_name')
            serializer_data=CollegeTeacherExaminer(colgetech,many=True)
            # programcourseObj=ProgrammeCourseSemester.objects.filter(course_id=course_id).all()
            
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem__in=programcourseObj,colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=college_id).all()
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=college_id).all()
        
            # techcamppref = TeacherCampPreference.objects.filter(camp=camp_id).all()
            
            # chief_list =[]
            # role_camp_user =[]
            # for clgtech in techcamppref:
            #     chief_list.append(clgtech.college_teacher.id)
            #     role_camp_user.append(clgtech.college_teacher.teacher.user.id)
                # camprol = CampRoleAllocation.objects.filter(camp_user = camp_role,camp_schedule__sub_camp__camp=camp_id)
            
                # if not camprol:
                    
                #     role_camp_user.append(camp_role)  

            # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj).all()

            # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj,teacher_prgm__college_teacher__teacher__user_id__in=role_camp_user).all()
            # serializer = ScheduleTeacherSerializer(clgprgmcorsteacherobj,many=True)
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"teacher_data":serializer_data.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




class AdditionalExaminerList(ListAPIView):  # camp course wise examiner list
    def post(self,request):
        try:
            
            techer=TeacherBase.objects.all().order_by('user__first_name','user__last_name')
            serializerdata=TeacherSerialiser(techer,many=True)


            # course_id=request.data["course_id"]
            # camp_id = request.data["camp_id"]
            # colg_id=request.data["college_wise_list"]
            # programcourseObj=ProgrammeCourseSemester.objects.filter(course_id=course_id).all()
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem__in=programcourseObj,colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__in=colg_id).all()
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__in=colg_id).all()
            # techcamppref = TeacherCampPreference.objects.filter(camp=camp_id).all()
            # teach_pref =[]
            # role_camp_examiner = []
            # for clgtech in techcamppref:
            #     teach_pref.append(clgtech.college_teacher.teacher.id)
                
            # service=TeacherServiceHistory.objects.filter(service_years__gte=0,teacher_id__in=teach_pref).all()
            # teach_data=[]
            # for service_years in service:
            #     teach_data.append(service_years.teacher.id)

            #     role_camp_examiner.append(service_years.teacher.user.id)
                # camprol = CampRoleAllocation.objects.filter(camp_user = camp_examiner,camp_schedule__sub_camp__camp=camp_id)
                # if not camprol:
                    
                #     role_camp_examiner.append(camp_examiner) 
            # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj,teacher_prgm__college_teacher__teacher__user_id__in=role_camp_examiner).all()
            # clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj).all()
            # serializer = ScheduleTeacherSerializer(clgprgmcorsteacherobj,many=True)
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"teacher_list":serializerdata.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CollegeList(ListAPIView):  # camp collegelist
    def post(self,request):
        try:
            # campid=request.data["subcamp_name"]
            # course_id = request.data['course_id']
            # programcourseObj=ProgrammeCourseSemester.objects.filter(course_id=course_id).first()
            # clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem=programcourseObj).all()
            # collegeserializer = CollegeProgrammeCourseSerializers(clgprgmcourseobj,many=True)
            college_list=AffiliatedCollege.objects.all().order_by("code")
            collegeserializer = CollegeSerializer(college_list,many=True)


            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"collegedata":collegeserializer.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


#------------------------------------------------CampExaminerApproval-----------------------------------------------------------------------------------------------------------------------------------------------

class ExaminerApprovalDataListing(ListAPIView):
    serializer_class = ChairmanlistAllocationSerializers
    def get(self,request):       
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            cousredata = CourseMaster.objects.all()
            cousredataserializer = CourseMasterSerializer(cousredata, many = True )
            campscheduleObj=CampSchedule.objects.all()
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            # courseObj=CampScheduleCourse.objects.all()
            # courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            chiefserializer = UserListSerializers(chiefuserObj,many=True)
            additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all()
            additionalserializer = UserListSerializers(additionaluserObj,many=True)
            group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            # chiefObj = CampRoleAllocation.objects.filter(camp_group=group).all()
            chiefObj = CampRoleAllocation.objects.filter(camp_group=group).filter(~Q(status=State.objects.get(label=DELETE))).order_by('-updated_on')
            mainlist=[]
            for i in chiefObj:
                scheduleid=i.id
                additionalList=[]
                # additionalObj=CampRoleAllocation.objects.filter(Q(parent_id=scheduleid) & ~Q(status==State.objects.get(label=DELETE))).all()

                additionalObj = CampRoleAllocation.objects.filter(parent_id=scheduleid).filter(~Q(status=State.objects.get(label=DELETE))).all()
                for j in additionalObj:
                    additional_name=j.camp_user.first_name+" "+j.camp_user.last_name
                    additionalList.append(additional_name) 
                if i.camp_course.exam_schedule.programme_semester_course.sub_course:
                    course_name='('+i.camp_course.exam_schedule.programme_semester_course.sub_course.code+')'+i.camp_course.exam_schedule.programme_semester_course.course.name+'('+i.camp_course.exam_schedule.programme_semester_course.sub_course.name+')'+'('+i.camp_course.exam_schedule.programme_semester_course.programme_semester.programme.code+')'
                    scheduledict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_disp_name":i.camp_schedule.camp_display_name,"camp_name":i.camp_schedule.sub_camp.camp.camp_name,"status":i.status_id,"id":i.id,"start_date":dt.strftime(i.camp_schedule.start_date,"%d-%m-%Y"),"end_date":dt.strftime(i.camp_schedule.end_date,"%d-%m-%Y"),"subcamp_name":i.camp_schedule.sub_camp.name,"course_name":course_name,"course_id":i.camp_course.exam_schedule.programme_semester_course.sub_course.id,"course_code":i.camp_course.exam_schedule.programme_semester_course.sub_course.code,"chief_examiner":i.camp_user.first_name+" "+i.camp_user.last_name,"additional_list":additionalList}

                else:

                    course_name='('+i.camp_course.exam_schedule.programme_semester_course.course.code+') '+i.camp_course.exam_schedule.programme_semester_course.course.name+'('+i.camp_course.exam_schedule.programme_semester_course.programme_semester.programme.code+')'

                    scheduledict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_disp_name":i.camp_schedule.camp_display_name,"camp_name":i.camp_schedule.sub_camp.camp.camp_name,"status":i.status_id,"id":i.id,"start_date":dt.strftime(i.camp_schedule.start_date,"%d-%m-%Y"),"end_date":dt.strftime(i.camp_schedule.end_date,"%d-%m-%Y"),"subcamp_name":i.camp_schedule.sub_camp.name,"course_name":course_name,"course_id":i.camp_course.exam_schedule.programme_semester_course.course.id,"chief_examiner":i.camp_user.first_name+" "+i.camp_user.last_name,"additional_list":additionalList}
                # scheduledict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_disp_name":i.camp_schedule.camp_display_name,"camp_name":i.camp_schedule.sub_camp.camp.camp_name,"status":i.status_id,"id":i.id,"start_date":dt.strftime(i.camp_schedule.start_date,"%d-%m-%Y"),"end_date":dt.strftime(i.camp_schedule.end_date,"%d-%m-%Y"),"subcamp_name":i.camp_schedule.sub_camp.name,"course_code":i.camp_course.exam_schedule.programme_semester_course.course.code,"course_name":i.camp_course.exam_schedule.programme_semester_course.course.name,"course_id":i.camp_course.exam_schedule.programme_semester_course.course.id,"chief_examiner":i.camp_user.first_name+" "+i.camp_user.last_name,"additional_list":additionalList}

                mainlist.append(scheduledict)

            li1 = []
            for j in mainlist:
                if j['camp_name'] not in li1:
                    li1.append(j['camp_name'])

            return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"camps":li1, "examiner_list":mainlist,"camp_list":campserializer.data ,"course_list":cousredataserializer.data,"chiefexaminer_list":chiefserializer.data,"additionalexaminer_list":additionalserializer.data,"designation":designation},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/examiners_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class ExaminerObjectData(ListAPIView):
    def get_object(self,pk):
        camp = CampSchedule.objects.get(pk=pk)
        return camp
    def get(self,request,pk):
        try:
            chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            chiefserializer = UserListSerializers(chiefuserObj,many=True)
            additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all()
            additionalserializer = UserListSerializers(additionaluserObj,many=True)
            Campschdl = CampRoleAllocation.objects.get(pk=pk)
            chairmanid=Campschdl.parent_id
            chairmanObj=CampRoleAllocation.objects.get(pk=chairmanid)
            chairman_id = chairmanObj.id
            mainlist=[]
            additionalList=[]
            additionalObj=CampRoleAllocation.objects.filter(parent_id=pk).filter(~Q(status=State.objects.get(label=DELETE))).all()
            aditionalexminerdata = ExaminerallocationDataobjectSerializers(additionalObj,many=True)
            new_record= CampRoleAllocation.history.filter(id=pk).all()       
            serializer= RoleHistorySerializer(new_record,many=True)
            Campschdl.camp_schedule.start_date,
            if chairmanObj.camp_user.groups.name == DEPUTY_CHAIRMAN :
                deputyobj=chairmanObj 
                deputydata=deputyobj.camp_user.first_name+" "+deputyobj.camp_user.last_name
            else :
                deputydata=NOTAVAILABLE
                chairmandata=chairmanObj
            camprole = CampRoleAllocation.objects.filter(parent=chairman_id,camp_group__group__name=DEPUTY_CHAIRMAN)
            if not camprole:
                camprole ="NA"
                if Campschdl.camp_course.exam_schedule.programme_semester_course.sub_course:

                    course_name='('+Campschdl.camp_course.exam_schedule.programme_semester_course.sub_course.code+') '+Campschdl.camp_course.exam_schedule.programme_semester_course.course.name+'('+Campschdl.camp_course.exam_schedule.programme_semester_course.sub_course.name+')'

                else:
                    course_name='('+Campschdl.camp_course.exam_schedule.programme_semester_course.course.code+') '+Campschdl.camp_course.exam_schedule.programme_semester_course.course.name
                return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"sub_camp_id":Campschdl.camp_schedule.sub_camp.id,"sub_camp_name":Campschdl.camp_schedule.sub_camp.name,"course_name":course_name,"course_id":Campschdl.camp_course.exam_schedule.programme_semester_course.course.id,"status":Campschdl.status_id,"chief_examiner":Campschdl.camp_user.first_name+" "+Campschdl.camp_user.last_name,"start_date":dt.strftime(Campschdl.camp_schedule.start_date,"%d-%m-%Y"),"end_date":dt.strftime(Campschdl.camp_schedule.end_date,"%d-%m-%Y"),
                "deputydata":camprole,"campdistrict":Campschdl.camp_schedule.sub_camp.camp.camp_district.title,"sub_district":Campschdl.camp_schedule.sub_camp.district.title,"camp_name":Campschdl.camp_schedule.sub_camp.camp.camp_name,"additional_examiner_list":aditionalexminerdata.data,"camp_rollallocation_id":pk,"chairman":chairmandata.camp_user.first_name+" "+chairmandata.camp_user.last_name,"deputy":deputydata,"additionalexaminer_list":additionalserializer.data,"historydata":serializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/examiners_approval.html')
            else:
                if Campschdl.camp_course.exam_schedule.programme_semester_course.sub_course:
                    course_name='('+Campschdl.camp_course.exam_schedule.programme_semester_course.sub_course.code+') '+Campschdl.camp_course.exam_schedule.programme_semester_course.course.name+'('+Campschdl.camp_course.exam_schedule.programme_semester_course.sub_course.name+')'
                else:
                    course_name='('+Campschdl.camp_course.exam_schedule.programme_semester_course.course.code+') '+Campschdl.camp_course.exam_schedule.programme_semester_course.course.name
                
                deputydataserializer = ExaminerallocationDataobjectSerializers(camprole,many=True)
                return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"sub_camp_id":Campschdl.camp_schedule.sub_camp.id,"sub_camp_name":Campschdl.camp_schedule.sub_camp.name,"course_name":course_name,"course_id":Campschdl.camp_course.exam_schedule.programme_semester_course.course.id,"status":Campschdl.status_id,"chief_examiner":Campschdl.camp_user.first_name+" "+Campschdl.camp_user.last_name,"start_date":dt.strftime(Campschdl.camp_schedule.start_date,"%d-%m-%Y"),"end_date":dt.strftime(Campschdl.camp_schedule.end_date,"%d-%m-%Y"),
                "deputydata":deputydataserializer.data,"campdistrict":Campschdl.camp_schedule.sub_camp.camp.camp_district.title,"sub_district":Campschdl.camp_schedule.sub_camp.district.title,"camp_name":Campschdl.camp_schedule.sub_camp.camp.camp_name,"additional_examiner_list":aditionalexminerdata.data,"camp_rollallocation_id":pk,"chairman":chairmandata.camp_user.first_name+" "+chairmandata.camp_user.last_name,"deputy":deputydata,"additionalexaminer_list":additionalserializer.data,"historydata":serializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/examiners_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)  

class ExminersApproval(ListAPIView):
    def post(self,request):       
        try:
            approved_by = request.user
            roleId=request.data["role_id"]

            rervertstat=request.data["approvaloption"]
            comment = request.data["comments"]
            updated_on = timezone.now()
            grp_list = [SECTION_OFFICER_REVALUATION,SECTION_OFFICER,CONTROLLER_OF_EXAMINER,SECTION_OFFICER_DATACELL,SECTION_OFFICER_M_AND_C,SECTION_OFFICER_M_AND_C_III,SECTION_OFFICER_Tabulation]
            user=request.user
            user_designation = Group.objects.filter(user=user).all()
            desg=[]
            for i in user_designation:
                desg.append(i.id)
            chief = roleId.split(',')
            for camp_role in chief:
                camp = CampRoleAllocation.objects.get(pk=camp_role)
                # stat = str(camp.status) 
                users=camp.camp_user.id
                # campgroup=camp.camp_group.group.name
                user=User.objects.filter(id=users)
                # my_group = Group.objects.get(name=campgroup)
                serializer = RoleAllocationApprovalSerializers(camp,data=request.data)
                if serializer.is_valid(raise_exception=True):
                    serializer.save(comments=comment,updated_by=approved_by,updated_on=updated_on) 
                # if rervertstat == TRUE  and stat == APPROVED :
                #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                #     messages.success(request,CAMP_EXAMINER_APPROVEL_SUCCESS_MSG)
                # if rervertstat == TRUE and stat  == PENDING:
                #     my_group.user_set.add(users)
                #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                if any(i in desg for i in grp_list) and rervertstat == 'true':
                    camp.status_id = DELETE_STATE
                    camp.updated_on = timezone.now()
                    camp.updated_by_id = request.user.id
                    camp.save()
                    messages.success(request,CAMP_EXAMINER_REVERT_SUCCESS_MSG)
                else:
                    camp.status_id = ACTIVE_STATE
                    camp.updated_on = timezone.now()
                    camp.updated_by_id = request.user.id
                    camp.camp_user.groups.add(ADDITIONAL_EXAMINER_ID)
                    camp.save()
                    messages.success(request,CAMP_EXAMINER_APPROVEL_SUCCESS_MSG)
                
            # cousredata = CourseMaster.objects.all()
            # cousredataserializer = CourseMasterSerializer(cousredata, many = True )
            # campscheduleObj=CampSchedule.objects.all()
            # campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            # courseObj=CampScheduleCourse.objects.all()
            # courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            # chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            # chiefserializer = UserListSerializers(chiefuserObj,many=True)
            # additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all()
            # additionalserializer = UserListSerializers(additionaluserObj,many=True)
            group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            chiefObj = CampRoleAllocation.objects.filter(camp_group=group).all()
            mainlist=[]
            for i in chiefObj:
                scheduleid=i.id
                additionalList=[]
                additionalObj=CampRoleAllocation.objects.filter(parent_id=scheduleid).all()
                for j in additionalObj:
                    additional_name=j.camp_user.first_name+" "+j.camp_user.last_name
                    additionalList.append(additional_name)  
                scheduledict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_name":i.camp_schedule.sub_camp.camp.camp_name,"status":i.status_id,"id":i.id,"start_date":i.camp_schedule.start_date,"end_date":i.camp_schedule.end_date,"subcamp_name":i.camp_schedule.sub_camp.name,"course_name":i.camp_course.exam_schedule.programme_semester_course.course.name,"course_id":i.camp_course.exam_schedule.programme_semester_course.course.id,"chief_examiner":i.camp_user.first_name+" "+i.camp_user.last_name,"additional_list":additionalList}
                mainlist.append(scheduledict)
            return redirect('examiner-approval-datalist')

            # return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"examiner_list":mainlist,"camp_list":campserializer.data ,"course_list":cousredataserializer.data,"chiefexaminer_list":chiefserializer.data,"additionalexaminer_list":additionalserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/examiners_approval.html')
        # except RiverException as e:
        #     logger.error(e,exc_info=True)
        #     return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)
        
class ExaminerApprovalData(ListAPIView):
    filter_backends= [DjangoFilterBackend,OrderingFilter]
    def post(self,request):
        try:
            jsondata =request.data
            sr=jsondata.getlist('data_serach')
            date_sr = jsondata.getlist('date_search')
            f,g = date_sr  
            group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group).all()  
            for n in sr:             
                query=n                       
                if query!= ZERO:
                        queryset=queryset.filter(
                            Q(camp_schedule__sub_camp__name__icontains=query)|
                            Q(camp_course__exam_schedule__programme_semester_course__course__name__icontains=query)                    
                        ).distinct()                          
            if f and g :
                queryset=queryset.filter(Q(camp_schedule__start_date__range=[f, g]) | Q(camp_schedule__end_date__range=[f,g])).distinct()
            queryset=self.filter_queryset(queryset) 
            filterdata =ExaminerFilterDataSerializers(queryset,many=True)
            # chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all()
            # chiefserializer = UserListSerializers(chiefuserObj,many=True)
            group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            chiefObj = CampRoleAllocation.objects.filter(camp_group=group).filter(~Q(status=State.objects.get(label=DELETE))).all()#
            cheifid=chiefObj[0].id
            additionalList=[]
            additionalObj=CampRoleAllocation.objects.filter(parent_id=cheifid).filter(~Q(status=State.objects.get(label=DELETE))).all()#

            for j in additionalObj:
                additional_name=j.camp_user.first_name+" "+j.camp_user.last_name
                additionalList.append(additional_name)
            dup_list=[]
            for examiner in filterdata.data:
                dup_list.append({"user_name":examiner["user_name"],"start_date":examiner["start_date"],"end_date":examiner["end_date"],"district":examiner["district"],"chief_examiner":examiner["chief_examiner"],"course_name":examiner["course_name"],"course_name":examiner["course_name"],"created_on":examiner["created_on"],"id":examiner["id"],"camp_name":examiner["camp_name"],"subcamp_name":examiner["subcamp_name"],"status":examiner["status"],"additional_list":additionalList})
            filterdata=dup_list 
            cousredata = CourseMaster.objects.all()
            cousredataserializer = CourseMasterSerializer(cousredata, many = True )
            campscheduleObj=CampSchedule.objects.all()
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            # courseObj=CampScheduleCourse.objects.all()
            # courseserializer = CampScheduleCourseSerializers(courseObj,many=True) 
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)                     
            return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"examiner_list":filterdata,"additional_list":additionalList,"camp_list":campserializer.data ,"course_list":cousredataserializer.data,"designation":designation},status_code=status.HTTP_200_OK,template_name="camp_management/assign_examiner/examiners_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/assign_examiner/examiners_approval.html")


class CollegeWiseProgrammeList(ListAPIView):
    def post(self, request):
        try:
            college_id=request.data['college_id']
            collegedept=CollegeDepartment.objects.filter(college_id=college_id)
            collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
            collegebatchprg=CollegeBatchProgramme.objects.filter(college_programm__in=collegeprg).distinct('college_programm__programme_id')
            Programmelist=[]
            for collbatch in collegebatchprg:
                programmeser=ProgrammeSerializers(collbatch.college_programm.programme)
                Programmelist.append(programmeser.data)
            return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'programme':Programmelist},status_code=status.HTTP_200_OK, template_name='none')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="none")


class TeacherListByCollegeProgramme(APIView):

    def post(self, request):
        try:
            grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]
            # grp_list1 = [ADDITIONAL_EXAMINER_ID, CHIEF_SUPERENTENDANT_ID]
            district_id = request.data['district_id']
            college_id = request.data['college_id']
            pgm_id = request.data['programme_id']
            programme_id = request.data['pgm_id'] ## Main Programme id

            dis_colg = CollegeTeacher.objects.filter(
                # teacher__user__groups__id__in = grp_list,
                college_id = college_id,
                status_id=  ACTIVE_STATE
            ).distinct('teacher_id').values_list('teacher_id')
            
            colg_prgm = ProgrammeMentor.objects.filter(
                programme_id=pgm_id,
                teacher_id__in=dis_colg
            ).distinct('teacher_id').values_list('teacher_id')

            chief_examinerObj=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            statusObj=[ACTIVE_STATE, PENDING_STATE]
            campcouse2 = CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=request.data['course_id'],
                exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                camp_schedule_id=request.data['shedule_id']
            ).first()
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


class AETeacherListByCollegeProgramme(APIView):

    def post(self, request):
        try:
            grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]
            # grp_list1 = [ADDITIONAL_EXAMINER_ID, CHIEF_SUPERENTENDANT_ID]
            district_id = request.data['district_id']
            college_id = request.data['college_id']
            pgm_id = request.data['programme_id']
            programme_id = request.data['prgm_id']
            if district_id:
                dis_colg = CollegeTeacher.objects.filter(
                    teacher__user__groups__in = grp_list,
                    college_id = college_id,
                    college__district__id = district_id,
                    status_id=  ACTIVE_STATE
                ).distinct('teacher_id').values_list('id')
            else:
                dis_colg = CollegeTeacher.objects.filter(
                    teacher__user__groups__in = grp_list,
                    college_id = college_id,
                    status_id=  ACTIVE_STATE
                ).distinct('teacher_id').values_list('id')
            colg_prgm = CollegeProgramme.objects.filter(
                college_department__college_id = college_id,
                programme_id=pgm_id
            ).distinct('programme_id').values_list('id')
            additional_examinerObj=DesignationHierarchy.objects.filter(group__name=ADDITIONAL_EXAMINER).first()
            statusObj=[ACTIVE_STATE, PENDING_STATE]
            campcouse2 = CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=request.data['course_id'],
                exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                camp_schedule_id=request.data['shedule_id']
            ).first()
            chiefList=CampRoleAllocation.objects.filter(
                camp_schedule=request.data['shedule_id'],
                camp_group=additional_examinerObj,
                camp_course=campcouse2.id,
                status_id__in=statusObj
            ).exclude(camp_user__groups__id=1).distinct('camp_user_id').values_list('camp_user_id')
            colg_tchr_progrm = CollegeTeacherProgramme.objects.filter(
                ~Q(college_teacher__teacher__user_id__in = chiefList),
                college_teacher_id__in = dis_colg,
                college_programm_id__in = colg_prgm
            ).all().order_by('college_teacher__teacher__user__first_name', 'college_teacher__teacher__user__last_name')
            teacher_list = []
            for d in colg_tchr_progrm:
                teacher_list.append(CourseByBeneficiaryIdSerializers(d.college_teacher.teacher).data)
            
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

class ScheduleCourseListNew(APIView): #schedule wise course list
    def get(self,request):
        try:
            jsondata = request.GET.get
            schedule_data = jsondata('schedule_data')

            subcamdata=CampSchedule.objects.filter(id=schedule_data,status=State.objects.get(label=ACTIVE)).all()#subcamps
            campcouse = CampScheduleCourse.objects.filter(
                camp_schedule__in=subcamdata
            ).distinct().order_by('exam_schedule__programme_semester_course__programme_semester__programme__code')
            campcouseserializer = CampScheduleCourseSerializers(campcouse, many=True).data
            
            statusObj=[ACTIVE_STATE, PENDING_STATE]
            for x in campcouseserializer:
                campcouse2 = CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=x['course_id'],
                    exam_schedule__programme_semester_course__programme_semester__programme__id=x['program_id'],
                    camp_schedule__in=subcamdata
                ).first()

                chiefExaminers=CampRoleAllocation.objects.filter(
                    camp_schedule=x['camp_schedule_id'],
                    camp_course=campcouse2.id,
                    status_id__in=statusObj,
                    camp_group__group__name=CHIEF_EXAMINER
                ).distinct('camp_user_id').count()

                chiefExaminerLast=CampRoleAllocation.objects.filter(
                    camp_schedule=x['camp_schedule_id'],
                    camp_course=campcouse2.id,
                    status_id__in=statusObj,
                    camp_group__group__name=CHIEF_EXAMINER
                ).last()

                if chiefExaminerLast:
                    addList = CampRoleAllocation.objects.filter(
                        camp_schedule=x['camp_schedule_id'],
                        camp_course=campcouse2.id,
                        status_id__in=statusObj,
                        camp_group__group__name=ADDITIONAL_EXAMINER,
                        parent_id=chiefExaminerLast.id
                    ).distinct('camp_user_id').count()

                chiefList=CampRoleAllocation.objects.filter(
                    ~Q(camp_group__group__name = CHAIRMAN),
                    camp_schedule=x['camp_schedule_id'],
                    camp_course=campcouse2.id,
                    status_id__in=statusObj
                ).order_by('created_on')

                x['cheif_examiners'] = CampRoleSerializers(chiefList, many=True).data
                x['cheif_examiners_count'] = chiefExaminers
                if chiefExaminerLast:
                    x['add_examiners_count'] = addList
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


class ExaminerAllocationManagementNew(ListAPIView):
    serializer_class = ChairmanlistAllocationSerializers
    def get(self,request):       
        try:
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            # campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
            # campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            # courseObj=CampScheduleCourse.objects.filter(status_id=ACTIVE_STATE).distinct('exam_schedule__programme_semester_course__course_id')
            # courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            # collegedata = AffiliatedCollege.objects.all()
            # collegeserializer = CollegeSerializer(collegedata,many=True)
            # chiefuserObj=User.objects.filter(groups__name=CHIEF_EXAMINER).all().order_by('first_name', 'last_name')
            # chiefserializer = UserListSerializers(chiefuserObj,many=True)
            # additionaluserObj=User.objects.filter(groups__name=ADDITIONAL_EXAMINER).all().order_by('first_name', 'last_name')
            # additionalserializer = UserListSerializers(additionaluserObj,many=True)
            # group=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            # chiefObj = CampRoleAllocation.objects.filter(camp_group=group,status_id__in=[ACTIVE_STATE, PENDING_STATE]).all().order_by('camp_user__first_name', 'camp_user__last_name')
            
            districts = DistrictSerializers(
                District.objects.filter(status_id=ACTIVE_STATE).distinct(),
                many = True
            ).data

            programmetypes = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).distinct(),
                many = True
            ).data

            # mainlist=[]
            # for i in chiefObj:
            #     scheduleid=i.id
            #     courseid=i.camp_course.exam_schedule.programme_semester_course.course.id
            #     coursename=i.camp_course.exam_schedule.programme_semester_course.course.name          
            #     a=i.camp_schedule.sub_camp.id
            #     additionalList=[]
            #     additionalObj=CampRoleAllocation.objects.filter(parent_id=scheduleid,status_id__in=[ACTIVE_STATE, PENDING_STATE]).all().order_by('camp_user__first_name', 'camp_user__last_name')
            #     for j in additionalObj:
            #         additional_name=j.camp_user.first_name
            #         additionalList.append(additional_name)  
            #     scheduledict = {
            #         "camp_id":i.camp_schedule.sub_camp.id,
            #         "camp_name":i.camp_schedule.sub_camp.name,
            #         "course_name":coursename,
            #         "course_id":courseid,
            #         "chief_examiner":i.camp_user.first_name,
            #         "additional_list":additionalList,
            #         "camp_rollallocation_id":scheduleid,
            #     }
            #     mainlist.append(scheduledict)

            return format_response(
                True,
                CAMP_EXAMINER_FETCH_SUCCESS_MSG,
                data={
                    # "examiner_list":mainlist,
                    # "camp_list":campserializer.data ,
                    # "course_list":courseserializer.data,
                    # "chiefexaminer_list":chiefserializer.data,
                    # "additionalexaminer_list":additionalserializer.data,
                    "campdatas":campmasterserializer.data,
                    # "collegedata":collegeserializer.data,
                    "districts": districts,
                    "programmetypes": programmetypes
                },
                status_code=status.HTTP_200_OK,
                template_name='camp_management/assign_examiner/examiner_allocation_new.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


# class CheifExaminersFetch(APIView):

#     def post(self, request):
#         try:
#             shedule = request.data['camp_shedule_id']
#             course = request.data['course_id']
#             campschedule=CampSchedule.objects.filter(id=shedule).first()
#             courseObj=CampScheduleCourse.objects.filter(
#                 exam_schedule__programme_semester_course__course__id=course, 
#                 camp_schedule=campschedule
#             ).first()
#             chief_examinerObj=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
#             statusObj=State.objects.filter(label=ACTIVE).first().id
#             chiefList=CampRoleAllocation.objects.filter(
#                 camp_schedule=campschedule,
#                 camp_group=chief_examinerObj,
#                 camp_course=courseObj,
#                 parent=chiefparentObj,
#                 status_id=statusObj
#             ).order_by('camp_user__first_name').distinct('camp_user__first_name').values_list('camp_user_id')
#             print(chiefList)
#             return format_response(
#                 True,
#                 CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG,
#                 {
#                     "teachers": CourseByBeneficiaryIdSerializers(chiefList, many=True).data
#                 },
#                 status_code=status.HTTP_200_OK,
#                 template_name='camp_management/assign_examiner/add_examiners.html'
#             ) 
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CheifExaminerAllocation(APIView):

    def post(self, request):
        try: 
            ce_list = request.data['teachers']
            shedule = request.data['camp_shedule_id']
            course = request.data['course_id']
            programme_id = request.data['programme_id']

            campschedule=CampSchedule.objects.filter(id=shedule).first()

            courseObj=CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=course,
                exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                camp_schedule=campschedule
            ).first()

            chief_examinerObj=DesignationHierarchy.objects.filter(group__name=CHIEF_EXAMINER).first()
            chairman=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            chiefParent=CampRoleAllocation.objects.filter(
                camp_schedule=campschedule,
                camp_group=chairman,
                camp_course=courseObj,
                status_id__in=[PENDING_STATE, ACTIVE_STATE]
            ).first()
            if not chiefParent:
                return format_response(False,"Chairman not allocated.",status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_examiner/add_examiners.html')
            for i in ce_list:
                chief_examiner=i
                # chiefparentObj=CampRoleAllocation.objects.filter(camp_schedule=campschedule,camp_course=courseObj).first()
                chiefAdd=CampRoleAllocation(
                    created_by=request.user,
                    camp_schedule=campschedule,
                    camp_user_id=chief_examiner,
                    camp_group=chief_examinerObj,
                    camp_course=courseObj,
                    status_id=statusid,
                    comments='Created',
                    created_on=timezone.now(),
                    parent_id=chiefParent.id
                )
                chiefAdd.save()

            return format_response(
                True,
                CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG,
                {},
                status_code=status.HTTP_201_CREATED,
                template_name='camp_management/assign_examiner/add_examiners.html'
            ) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExaminerDeletion(APIView):

    def post(self, request):
        try: 
            user_id = request.data['user_id']
            shedule = request.data['camp_shedule_id']
            course = request.data['course_id']
            programme_id = request.data['programme_id']

            if request.data['role'] == 2:
                role = ADDITIONAL_EXAMINER
            else:
                role = CHIEF_EXAMINER
            campschedule=CampSchedule.objects.filter(id=shedule).first()
            courseObj=CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=course,
                exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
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
                template_name='camp_management/assign_examiner/add_examiners.html'
            )  
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AdditionalExaminerAllocation(APIView):

    def post(self, request):
        try: 
            ce_list = request.data['teachers']
            shedule = request.data['camp_shedule_id']
            course = request.data['course_id']
            programme_id = request.data['programme_id']

            campschedule=CampSchedule.objects.filter(id=shedule).first()
            courseObj=CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=course,
                exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                camp_schedule=campschedule
            ).first()
            
            additional_examinerObj=DesignationHierarchy.objects.filter(group__name=ADDITIONAL_EXAMINER).first()
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id

            chief=CampRoleAllocation.objects.filter(
                camp_schedule=campschedule,
                camp_group__group__name=CHIEF_EXAMINER,
                camp_course=courseObj,
                status_id__in=[PENDING_STATE, ACTIVE_STATE]
            ).last()
            if chief.status_id == statusid:
                for i in ce_list:
                    chief_examiner=i
                    # chiefparentObj=CampRoleAllocation.objects.filter(camp_schedule=campschedule,camp_course=courseObj).first()
                    additionalAdd=CampRoleAllocation()
                    additionalAdd.created_by=request.user
                    additionalAdd.camp_schedule=campschedule
                    additionalAdd.camp_user_id=chief_examiner
                    additionalAdd.camp_group=additional_examinerObj
                    additionalAdd.camp_course=courseObj
                    additionalAdd.status_id=statusid
                    additionalAdd.comments='Created'
                    additionalAdd.created_on=timezone.now()
                    if request.data['chief']:
                        additionalAdd.parent_id=request.data['chief']
                    else:
                        additionalAdd.parent_id=chief.id
                    additionalAdd.save()
            # chief_exists=CampRoleAllocation.objects.filter(
            #     camp_schedule=campschedule,
            #     camp_group__group__name=CHIEF_EXAMINER,
            #     camp_course=courseObj,
            #     status_id=ACTIVE_STATE
            # ).last()
            statusObj=State.objects.filter(label=ACTIVE).first()
            status_id=statusObj.id
            
            if chief.status_id == status_id:
                
                for i in ce_list:
    
                    chief_examiner = i
                    additionalAdd=CampRoleAllocation(
                        created_by=request.user,
                        camp_schedule=campschedule,
                        camp_user_id=chief_examiner,
                        camp_group=additional_examinerObj,
                        camp_course=courseObj,
                        status_id=status_id,
                        comments='Created',
                        created_on=timezone.now(),
                        parent_id=chief.id
                    )
                    additionalAdd.save()
                
                    data = CampRoleAllocation.objects.filter(
                        camp_schedule=campschedule,
                        camp_group__group__name=ADDITIONAL_EXAMINER,
                        camp_course=courseObj,
                        status_id__in=[ACTIVE_STATE]
                        ).last()
                    if data:
                        data.camp_user.groups.add(ADDITIONAL_EXAMINER_ID)
                        data.camp_user.save()
            return format_response(
                True,
                CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG,
                {},
                status_code=status.HTTP_201_CREATED,
                template_name='camp_management/assign_examiner/add_examiners.html'
            ) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AdditionalExaminerAllocationByID(APIView):

    def post(self, request):
        try: 
            teacher_list = []
            b_id = request.data['ben_id']
            programme_id = request.data['programme_id']

            tchr = TeacherBase.objects.filter(beneficiary_id=b_id, status_id=ACTIVE_STATE).first()
            if not tchr:
                tchr = TeacherBase.objects.filter(user__email=b_id, status_id=ACTIVE_STATE).first()

            if tchr:
                subcamdata=CampSchedule.objects.filter(id=request.data['camp_shedule_id'],status=State.objects.get(label=ACTIVE)).first()#subcamps
                grp_list = [TEACHER_ID, HEAD_OF_DEPARTMENT_ID, PRINCIPAL_ID, LECTURE_ID]
                additional_examinerObj=DesignationHierarchy.objects.filter(group__name=ADDITIONAL_EXAMINER).first()
                statusObj=[ACTIVE_STATE, PENDING_STATE]
                campcouse2 = CampScheduleCourse.objects.filter(
                    exam_schedule__programme_semester_course__course__id=request.data['course_id'],
                    exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                    camp_schedule_id=request.data['camp_shedule_id']
                ).first()
                chiefList=CampRoleAllocation.objects.filter(
                    camp_schedule=subcamdata,
                    camp_group=additional_examinerObj,
                    camp_course=campcouse2.id,
                    status_id__in=statusObj
                ).exclude(camp_user__groups__id=1).distinct('camp_user_id').values_list('camp_user_id')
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
                template_name='camp_management/assign_examiner/add_examiners.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExminersBulkApproval(ListAPIView):
    def post(self,request):       
        try:
            approved_by = request.user
            roleId=request.data["role_list"]
            for x in roleId:
                role_data = CampRoleAllocation.objects.filter(id=x).first()
                role_data1 = CampRoleAllocation.objects.filter(parent_id=x).all()
                if role_data:
                    role_data.status_id = ACTIVE_STATE
                    role_data.updated_on = timezone.now()
                    role_data.updated_by_id = request.user.id
                    role_data.save()
                    role_data.camp_user.groups.add(CHIEF_EXAMINER_ID)
                    role_data.camp_user.save()
                for data in role_data1:
                    data.status_id = ACTIVE_STATE
                    data.updated_on = timezone.now()
                    data.updated_by_id = request.user.id
                    data.save()
                    data.camp_user.groups.add(ADDITIONAL_EXAMINER_ID)
                    data.camp_user.save()
                    
                   
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/examiners_approval.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)
 

class ProgrammeWiseCollegeList(APIView):

    def post(self,request):       
        try:
            programme = request.data['prgm']
            colg_prgm = CollegeProgramme.objects.filter(programme_id=programme).values_list('college_department__college', flat=True)
            colg_dept = CollegeSerializer(AffiliatedCollege.objects.filter(pk__in=colg_prgm).distinct('id'),many=True).data
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data=colg_dept,status_code=status.HTTP_200_OK,template_name='camp_management/assign_examiner/add_examiners.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name=None)
        
class CollegeListByDistrict(APIView):

    def post(self, request):
        try:
            jsondata = request.data
            district_id = jsondata['district_id']
            if district_id == "all":
                colg = AffiliatedCollege.objects.filter(
                    status_id = ACTIVE_STATE
                ).distinct().order_by('code')
                college_data = CollegeSerializer(colg, many=True).data
            else:
                colg = AffiliatedCollege.objects.filter(
                    district__id = district_id,
                    status_id = ACTIVE_STATE
                ).distinct().order_by('code')
                college_data = CollegeSerializer(colg, many=True).data
            return format_response(
                True, 
                "success", 
                data = {
                    'college_data': college_data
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
class DepartmentByColllege(APIView):

    def post(self, request):
        try:
            jsondata = request.data
            college_id = jsondata['college_id']
            if college_id == "all":
                colg = UniversityDepartmentMaster.objects.filter(
                    status_id = ACTIVE_STATE
                ).distinct().order_by('title')
                college_data = CollegeDeprtmantAllSerializer(colg, many=True).data
                
            else:
                colg = CollegeDepartment.objects.filter(
                    college_id = college_id,
                    status_id = ACTIVE_STATE
                ).distinct().order_by('college__code')
                college_data = CollegeDeprtmantSerializer(colg, many=True).data
            return format_response(
                True, 
                "success", 
                data = {
                    'college_data': college_data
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
class TeachersByDepartment(APIView):

    def post(self, request):
        try:
            jsondata = request.data
            department = jsondata['department']
            course_id = jsondata['course_id']
            shedule_id = jsondata['shedule_id']
            programme_id = jsondata['programme_id']

            tchr_list=[]
            colg_dept=[]
            colg_prg=[]
            tchr = CollegeDepartment.objects.filter(
                department_id = department,
                status_id =  ACTIVE_STATE
            ).all()
            
            for i in tchr:
                colg_dept.append(i.id)
            colg_prgm = CollegeProgramme.objects.filter(
                college_department_id__in = colg_dept,
                status_id =  ACTIVE_STATE
            ).all()
            for x in colg_prgm: 
                colg_prg.append(x.id)
            data = CollegeTeacherProgramme.objects.filter(
                college_programm_id__in = colg_prg,
                status_id =  ACTIVE_STATE
            ).all()
            for i in data:
                tchr_list.append(i.college_teacher.teacher.user_id)
            campcouse2 = CampScheduleCourse.objects.filter(
                exam_schedule__programme_semester_course__course__id=course_id,
                exam_schedule__programme_semester_course__programme_semester__programme__id=programme_id,
                camp_schedule_id=shedule_id
            ).first()
            
            
            teacher_list = []
            for i in tchr_list:
                roleList=CampRoleAllocation.objects.filter(
                camp_schedule=shedule_id,
                camp_course=campcouse2.id,
                camp_user_id=i
                
                ).first()
                if roleList == None:
                    tchr = TeacherBase.objects.filter(
                        user_id = i,
                        status_id =  ACTIVE_STATE
                    ).first()
                    teacher_list.append(CollegeDeprtmantTeacherSerializer(tchr).data)
            return format_response(
                True, 
                "success", 
                data = {
                    'prgm_data': teacher_list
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