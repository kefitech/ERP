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
from rest_framework import permissions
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

#----------------------BEGIN Deputy Chairman API s ---------------------------------------------------------------




# Deputy chairman add
class DeputyChairmanAllocationManagement(ListAPIView):
    serializer_class = UserListSerializers
    serializer_cls = ChairmanlistAllocationSerializers
    
    def get(self,request):
        try:
            courseObj=CampScheduleCourse.objects.all()
            courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            pgm=CampScheduleProgramme.objects.all()
            pgmserializer = CampScheduleProgrammeSerializers(pgm,many=True)
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            subcamdata=SubCampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#subcamps
            subcampmasterserializer=SubCampMasterSerializers(subcamdata,many=True)
            group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group,status=State.objects.get(label=PENDING)).all()
            mainlist=[]
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"campdatas":campmasterserializer.data,"subcampdatas":subcampmasterserializer.data,"coursedatas":courseserializer.data,"pgmdatas":pgmserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except CampSchedule.DoesNotExist:
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/add_deputychairman.html')
    def post(self,request):
        try:
            created_by = request.user
            camp_id=request.data["subcamps_id"] 
            deputy_chairman_list=request.data["deputy_chairman_list"]
            # campschedule=CampSchedule.objects.filter(sub_camp=camp_id).first()
            schedule_id=request.data["schedule_id"]
            campschedule=CampSchedule.objects.filter(id=schedule_id).first()
            role_hierarchy=DesignationHierarchy.objects.filter(group__name=CHAIRMAN).first()
            role_group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
            for i in deputy_chairman_list:
                course_id=i.get("course_id")
                user_id=i.get("user_id")
                courseObj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__id=course_id,camp_schedule=campschedule).first()
                check = CampRoleAllocation.objects.filter(camp_course=courseObj,camp_schedule=campschedule,camp_group=role_hierarchy).first()
                if check==None:
                    deputychairmanAdd=CampRoleAllocation(parent_id=None,created_by=created_by,camp_schedule=campschedule,camp_user_id=user_id,camp_group=role_hierarchy,camp_course=courseObj,comments='NA')
                else:
                    deputychairmanAdd=CampRoleAllocation(parent_id=check.id,created_by=created_by,camp_schedule=campschedule,camp_user_id=user_id,camp_group=role_group,camp_course=courseObj,comments='NA')
                messages.success(request,DEPUTY_CHAIRMAN_ALLOCATION_SUCCESS_ADD_MSG)
                deputychairmanAdd.save()
            userObj=User.objects.filter(groups__name=DEPUTY_CHAIRMAN).all()
            serializer_data = UserListSerializers(userObj,many=True)
            courseObj=CampScheduleCourse.objects.all()
            courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
            pgm=CampScheduleProgramme.objects.all()
            pgmserializer = CampScheduleProgrammappingSerializer(pgm,many=True)
            campscheduleObj=CampSchedule.objects.all()
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group).all()
            return format_response(True,DEPUTY_CHAIRMAN_ALLOCATION_SUCCESS_ADD_MSG,data={"deputyChairmanList":serializer_data.data,"campdatas":campserializer.data,"coursedatas":courseserializer.data,"pgmdatas":pgmserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/add_deputychairman.html')
            # return HttpResponseRedirect(self.request.path_info)
            
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/add_deputychairman.html')










# Deputy chairman update  
class DeputyChairmanUpdate(ListAPIView):
    def get_object(self,pk):
        deputy = CampRoleAllocation.objects.get(pk=pk)
        return deputy
    def get(self,request,pk):
        try:
            pgm=CampScheduleProgramme.objects.all()
            pgmserializer = CampScheduleProgrammeSerializers(pgm,many=True)
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#camps
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            subcamdata=SubCampMaster.objects.filter(status=State.objects.get(label=ACTIVE))#subcamps
            subcampmasterserializer=SubCampMasterSerializers(subcamdata,many=True)
            Campschdl = CampRoleAllocation.objects.get(pk=pk)
            userObj=User.objects.filter(groups__name=DEPUTY_CHAIRMAN).all()
            serializer_data = UserListSerializers(userObj,many=True)
            courseObj=CampScheduleCourse.objects.all()
            courseserializer = CampScheduleCourseSerializers(courseObj,many=True)#serilizer changed(cource changed)
            pgm=CampScheduleProgramme.objects.all()
            pgmserializer = CampScheduleProgrammeSerializers(pgm,many=True)
            campscheduleObj=CampSchedule.objects.all()
            campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"campdata":campmasterserializer.data,"subcampdatas":subcampmasterserializer.data,"sub_camp_id":Campschdl.camp_schedule.sub_camp.id,"camp_name":Campschdl.camp_schedule.sub_camp.camp.camp_name,"sub_camp_name":Campschdl.camp_schedule.sub_camp.name,"campschedule":Campschdl.camp_schedule.camp_display_name,"course_name":Campschdl.camp_course.camp_schedule,"course_id":Campschdl.camp_course.camp_schedule,"chief_examiner":Campschdl.camp_user.first_name,"camp_rollallocation_id":pk,"deputyChairmanList":serializer_data.data,"campdatas":campserializer.data,"coursedatas":courseserializer.data,"pgmdatas":pgmserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/fetchdeputy.html')
            #course changed
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    def put(self,request,pk):
        try:
            updated_by = request.user
            updated_on = timezone.now() 
            courseid=request.data["camp_course"]
            subcampid=request.data["name"]
            userid=request.data["camp_user"]
            scheduleid=request.data["schedule_id"]
            campschedule=CampSchedule.objects.filter(sub_camp_id__name=subcampid).first()
            courseObj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__id=courseid).first()
            deputychairmanObj = CampRoleAllocation.objects.filter(id=pk).first()
            deputychairmanObj.camp_course=courseObj
            deputychairmanObj.camp_schedule=campschedule
            deputychairmanObj.camp_user_id=userid
            deputychairmanObj.updated_by=updated_by
            deputychairmanObj.updated_on=updated_on
            messages.success(request,DEPUTY_CHAIRMAN_UPDATE_SUCCESS_MSG)
            deputychairmanObj.save()
            return format_response(True,DEPUTY_CHAIRMAN_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_deputy/fetchdeputy.html')
        except ValidationError as err:
            logger.error(err,exc_info=True)
    def delete(self,request,pk):
        try:
            deleted_by=request.user
            camproleallocationObj = CampRoleAllocation.objects.get(pk=pk)
            user = User.objects.get(id=camproleallocationObj.camp_user.id)
            group = Group.objects.get(name=DEPUTY_CHAIRMAN)
            user.groups.remove(group)
            camproleallocationObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            
            return format_response(True,DEPUTY_CHAIRMAN_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#----------------------END Deputy Chairman API s -----------------------------------------------------------------


class SubCampList(APIView): #camp wise subcamp list(1)
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            # subcampsch=CampSchedule.objects.filter(Q(sub_camp__in=subcamdata),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            # subcampmasterserializer=CampScheduleCampSerializers(subcampsch,many=True)
            subcampmasterserializer=CampSubCampSerializers(subcamdata,many=True)
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/add_deputychairman.html')

class SubCampsheduleList(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usersubcamp = jsondata('subcampdata')
            campschedule=CampSchedule.objects.filter(Q(sub_camp_id=usersubcamp),Q(status=State.objects.get(label=ACTIVE))).all()
            # subcampschedule=CampSchedule.objects.all()
            # campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
            # subcamdata=SubCampMaster.objects.filter(Q(camp=usersubcamp),Q(status=State.objects.get(label=ACTIVE))).all()
            # subcampsch=CampSchedule.objects.filter(Q(sub_camp__in=subcamdata),Q(status=State.objects.get(label=ACTIVE))).all()
            subcampmasterserializer=CampScheduleSubcampSerializers(campschedule,many=True)
            # subcampmasterserializer=CampScheduleSubcampSerializers(campscheduleObj,many=True)

            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/add_deputychairman.html')


class SubCampCourseList(APIView): #subcamp wise course list(2) 
    def get(self,request):
        try:
            jsondata = request.GET.get
            subcamp = jsondata('subcampdata')
            subcamdata=CampSchedule.objects.filter(Q(sub_camp=subcamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            campcouse = CampScheduleCourse.objects.filter(camp_schedule__in=subcamdata).all()
            campcouseserializer = CampScheduleCourseSerializers(campcouse,many=True)
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"couse":campcouseserializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/add_deputychairman.html')

class ScheduleCourseLists(APIView): #schedule wise course list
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

class ScheduledDeputyChairmanList(ListAPIView): #couser camp experience wise deputychairman list(3)
    def post(self,request):
        try:
            course_id=request.data["course_id"]
            camp_id = request.data["camp_id"]
            years=int(request.data["experienceinfo"])
            programcourseObj=ProgrammeCourseSemester.objects.filter(course_id=course_id).all()
            clgprgmcourseobj=CollegeProgrammeCourse.objects.filter(prgm_cors_sem__in=programcourseObj).all()
            subcamp_id = request.data["subcamp_id"]
            campshed_ids = CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__id=course_id).values_list("camp_schedule__id")
            service_tchrids = TeacherServiceHistory.objects.exclude(service_years__in=[str(data) for data in range(0,years)]).values("teacher__user") 
            usr_ids = CampRoleAllocation.objects.filter(camp_user__pk__in=service_tchrids,camp_schedule__pk__in=campshed_ids).values_list("camp_user__id")
            usr_queryset = User.objects.filter(pk__in=usr_ids)
            techcamppref = TeacherCampPreference.objects.filter(camp=camp_id).all()
            role_camp_userdeputy=[]
            for clgtech in techcamppref:
                clg_techer = clgtech.college_teacher
                camp_role = clgtech.college_teacher.teacher.user.id
                camprol = CampRoleAllocation.objects.filter(camp_user = camp_role,camp_schedule__sub_camp__camp=camp_id).all()

                if not camprol:
                    
                    role_camp_userdeputy.append(camp_role)        
            clgprgmcorsteacherobj=CollegeProgrammeCourseTeacher.objects.filter(colg_batch_cors__in=clgprgmcourseobj,teacher_prgm__college_teacher__teacher__user_id__in=role_camp_userdeputy).all()
            serializer = ScheduleTeacherSerializer(clgprgmcorsteacherobj,many=True)
            usrserializer = UserListSerializers(usr_queryset,many=True)
            return format_response(True,CAMP_SCHEDULE_FETCH_SUCCESS_MSG,data={"teacher_list":serializer.data,"usrserializer":usrserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/add_deputychairman.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/add_deputychairman.html')



#------------------------DeputyChairmanApproval---------------------------------------------------------------------------------------------------------------------------------

class DeputyChairmanApprovalDataListing(ListAPIView):
    def get(self,request):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
            # group=DesignationHierarchy.objects.filter(Q(group__name=CHAIRMAN) | Q(group__name=DEPUTY_CHAIRMAN)).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group).filter(~Q(status=State.objects.get(label=DELETE))).all()
            serializer_chairman = DeputyChairmanlistAllocationSerializers(queryset,many=True)
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"deputy_chairman_data":serializer_chairman.data,"deignation":designation},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')

class DeputyChairmanObjectData(ListAPIView):
    serializer_class = CampRoleAllocationSerializer
    def get_object(self,pk):
        camp = CampRoleAllocation.objects.get(pk=pk)
        return camp
    def get(self,request,pk):
        try:
            deputy = self.get_object(pk)
            deputydataserializer = DeputyChairmanlistAllocationSerializers(deputy)
            new_record= CampRoleAllocation.history.filter(id=pk).filter(~Q(status=State.objects.get(label=DELETE))).all()       
            serializer= RoleHistorySerializer(new_record,many=True)
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"deputydata":deputydataserializer.data,"historydata":serializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')

class DeputyChairmanApproval(ListAPIView):
    def post(self,request):      
        try:
            approved_by = request.user
            deputyID=request.data["role_id"]
            rervertstat=request.data["approvaloption"]
            comment = request.data["comments"]
            updated_on = timezone.now()
            camp = CampRoleAllocation.objects.get(pk=deputyID)
            users=camp.camp_user.id
            user=User.objects.filter(id=users)
            my_group = Group.objects.get(name=DEPUTY_CHAIRMAN) 
            serializer = RoleAllocationApprovalSerializers(camp,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(comments=comment,updated_by=approved_by,updated_on=updated_on) 
            stat = str(camp.status)              
            # if rervertstat == TRUE  and stat ==APPROVED :
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,DEPUTY_CHAIRMAN_APPROVEL_SUCCESS_MSG)
            if rervertstat == TRUE and stat  == PENDING:
                my_group.user_set.add(users)
                camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                messages.success(request,DEPUTY_CHAIRMAN_APPROVEL_SUCCESS_MSG)
            else:
                camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=REVERT))       
                messages.success(request,DEPUTY_CHAIRMAN_REVERT_SUCCESS_MSG)
            group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group).all()
            serializer_chairman = DeputyChairmanlistAllocationSerializers(queryset,many=True)
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"deputy_chairman_data":serializer_chairman.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except RiverException as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')

class DeputyChairmanApprovalData(ListAPIView):
    def post(self,request):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            jsondata =request.data
            date_sr = jsondata.getlist('date_search')
            f,g = date_sr  
            group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group).filter(~Q(status=State.objects.get(label=DELETE))).all()             
            for n in date_sr:
                query=n
            if f and g :
                queryset=queryset.filter(Q(camp_schedule__start_date__range=[f, g]) | Q(camp_schedule__end_date__range=[f,g])).distinct()
            queryset=self.filter_queryset(queryset) 
            filter_data =DeputyChairmanlistAllocationSerializers(queryset,many=True)      
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"deputy_chairman_data":filter_data.data,"deignation":designation},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/deputy_chairman_approval.html')






































# from django.shortcuts import render
# from util.models import *
# from util.serializers import *
# from django.http import HttpResponse,Http404 # witten httpresponse
# from django.shortcuts import get_object_or_404 # 404 if object is not exists
# from rest_framework.views import APIView # normal view can written API data
# from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
# from rest_framework import status # basically sent back status
# from django.contrib import messages
# from django.contrib.auth.models import User
# import json
# from util.constants import *
# from rest_framework import generics
# import datetime
# from django.utils import timezone
# from django.db.models import Q
# from rest_framework.exceptions import APIException
# from util.pagination import *
# from rest_framework.pagination import PageNumberPagination
# from rest_framework.generics import ListAPIView
# from rest_framework import renderers,viewsets
# from django.contrib import auth
# from django.contrib.auth.models import User,Group
# from django.http import HttpResponseRedirect
# from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
# from rest_framework.filters import (
#     SearchFilter,
#     OrderingFilter
# )
# from django_filters import rest_framework as filters
# # from rest_framework.reverse import reverse

# # logger = logging.getLogger('django')
    
# import logging,traceback
# from logging import *


# from rest_framework.exceptions import (
#  APIException,               #for api exception
#  ValidationError
# )

# logger=logging.getLogger(__name__)

# #----------------------BEGIN Deputy Chairman API s ---------------------------------------------------------------
# # Deputy chairman add
# class DeputyChairmanAllocationManagement(ListAPIView):
#     serializer_class = UserListSerializers
#     serializer_cls = ChairmanlistAllocationSerializers
    
#     def get(self,request):
#         try:
#             userObj=User.objects.filter(groups__name=DEPUTY_CHAIRMAN).all()
#             serializer_data = UserListSerializers(userObj,many=True)
#             courseObj=CampScheduleCourse.objects.all()
#             courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
#             pgm=CampScheduleProgramme.objects.all()
#             pgmserializer = CampScheduleProgrammeSerializers(pgm,many=True)
#             campscheduleObj=CampSchedule.objects.all()
#             campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
#             group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
#             queryset = CampRoleAllocation.objects.filter(camp_group=group,status=State.objects.get(label=PENDING)).all()
#             mainlist=[]
#             for i in queryset:
#                 coursename=i.camp_course.course.name
#                 deputydict = {"camp_id":i.camp_schedule.sub_camp.id,"camp_name":i.camp_schedule.sub_camp.name,"course_name":i.camp_course.course.name,"course_id":i.camp_course.course.id,"deputy_chairman":i.camp_user.first_name,"camp_rollallocation_id":i.id}
#                 mainlist.append(deputydict)
#             return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"deputyChairmanList":serializer_data.data,"campdatas":campserializer.data,"coursedatas":courseserializer.data,"pgmdatas":pgmserializer.data,"deputy_chairman_data":mainlist},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#         except CampSchedule.DoesNotExist:
#             return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#         except Exception as e:
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#     def post(self,request):
#         try:
#             created_by = request.user
#             courseid=request.data["course_id"] 
#             deputy_chairman_list=request.data["deputy_chairman_list"]
            
#             course_id=CampScheduleCourse.objects.filter(course__id=courseid).first()
            
            
#             role_hierarchy=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
#             for i in deputy_chairman_list:
#                 subcamp_id=i.get("subcamp_id")
#                 # campschedule=CampSchedule.objects.filter(sub_camp=subcamp_id).first()
                
#                 user_id=i.get("user_id")
                
           
#                 campschedule=CampSchedule.objects.filter(sub_camp_id=subcamp_id).first()
#                 deputychairmanAdd=CampRoleAllocation(created_by=created_by,camp_schedule=campschedule,camp_user_id=user_id,camp_group=role_hierarchy,camp_course=course_id)
#                 messages.success(request,DEPUTY_CHAIRMAN_ALLOCATION_SUCCESS_ADD_MSG)
#                 deputychairmanAdd.save()
#             userObj=User.objects.filter(groups__name=DEPUTY_CHAIRMAN).all()
#             serializer_data = UserListSerializers(userObj,many=True)
#             courseObj=CampScheduleCourse.objects.all()
#             courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
#             pgm=CampScheduleProgramme.objects.all()
#             pgmserializer = CampScheduleProgrammappingSerializer(pgm,many=True)
#             campscheduleObj=CampSchedule.objects.all()
#             campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
#             group=DesignationHierarchy.objects.filter(group__name=DEPUTY_CHAIRMAN).first()
#             queryset = CampRoleAllocation.objects.filter(camp_group=group).all()
#             return format_response(True,DEPUTY_CHAIRMAN_ALLOCATION_SUCCESS_ADD_MSG,data={"deputyChairmanList":serializer_data.data,"campdatas":campserializer.data,"coursedatas":courseserializer.data,"pgmdatas":pgmserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#             # return HttpResponseRedirect(self.request.path_info)
            
#         except ValidationError as err:
#             logger.error(err,exc_info=True)
#             return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
# # Deputy chairman update  
# class DeputyChairmanUpdate(ListAPIView):
#     def get_object(self,pk):
#         deputy = CampRoleAllocation.objects.get(pk=pk)
#         return deputy
#     def get(self,request,pk):
#         try:
#             Campschdl = CampRoleAllocation.objects.get(pk=pk)
#             userObj=User.objects.filter(groups__name=DEPUTY_CHAIRMAN).all()
#             serializer_data = UserListSerializers(userObj,many=True)
#             courseObj=CampScheduleCourse.objects.all()
#             courseserializer = CampScheduleCourseSerializers(courseObj,many=True)
#             pgm=CampScheduleProgramme.objects.all()
#             pgmserializer = CampScheduleProgrammeSerializers(pgm,many=True)
#             campscheduleObj=CampSchedule.objects.all()
#             campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
           
#             return format_response(True,CAMP_EXAMINER_FETCH_SUCCESS_MSG,data={"sub_camp_id":Campschdl.camp_schedule.sub_camp.id,"sub_camp_name":Campschdl.camp_schedule.sub_camp.name,"course_name":Campschdl.camp_course.course.name,"course_id":Campschdl.camp_course.course.id,"chief_examiner":Campschdl.camp_user.first_name,"camp_rollallocation_id":pk,"deputyChairmanList":serializer_data.data,"campdatas":campserializer.data,"coursedatas":courseserializer.data,"pgmdatas":pgmserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_deputy/fetchdeputy.html')
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
#     def put(self,request,pk):
#         try:
            
#             updated_by = request.user
#             updated_on = timezone.now() 
#             courseid=request.data["camp_course"] 
#             subcampid=request.data["subcamp_id"]
#             userid=request.data["camp_user"]
#             campschedule=CampSchedule.objects.filter(sub_camp_id=subcampid).first()
#             courseObj=CampScheduleCourse.objects.filter(course_id=courseid).first()
#             deputychairmanObj = CampRoleAllocation.objects.filter(id=pk).first()
#             deputychairmanObj.camp_course=courseObj
#             deputychairmanObj.camp_schedule=campschedule
#             deputychairmanObj.camp_user_id=userid
#             deputychairmanObj.updated_by=updated_by
#             deputychairmanObj.updated_on=updated_on
#             messages.success(request,DEPUTY_CHAIRMAN_UPDATE_SUCCESS_MSG)
#             deputychairmanObj.save()
#             return format_response(True,DEPUTY_CHAIRMAN_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_deputy/fetchdeputy.html')
#         except ValidationError as err:
#             logger.error(err,exc_info=True)
#     def delete(self,request,pk):
#         try:
            
#             camproleallocationObj = CampRoleAllocation.objects.get(pk=pk)
#             camproleallocationObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            
#             return format_response(True,DEPUTY_CHAIRMAN_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#         except CampRoleAllocation.DoesNotExist:
#             return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_deputy/assign_deputy_chairman.html')
# #----------------------END Deputy Chairman API s -----------------------------------------------------------------
