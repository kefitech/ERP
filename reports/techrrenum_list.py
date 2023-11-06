import ast

import pytz
from cryptography.fernet import Fernet
from django.utils import timezone
from iteration_utilities import unique_everseen
from rest_framework import status  # basically sent back status
from rest_framework.generics import ListAPIView
from river.models import State
from django.core.mail import EmailMessage
import threading
from reports.serializers import (
    
    
    ExamineWebCampScheduleSerializer,
  
)
from util.constants import (
    ACTIVE,
    ACTIVE_STATE,
    PROCESSING,
    
    SUBMITTED,
    CAMP_FETCH_MSG,
    BAD_GATEWAY,
    BAD_GATEWAY_ERROR_CODE,
    APPROVE_SUCCS_MSG,
    
    INTERNAL_SERVER_ERROR,
    

    
    PERMISSION_DENIED,
   
   
    
    
    format_response,
    logger,
    pagination_response,
)
from util.models import (
    
    BundleExaminer,
    
    CampRoleAllocation,
    CampSchedule,
    
    
    TeacherRemuneration
    
)
class TchrCampfetch(ListAPIView):
    def get(self, request):
        try:
            user = request.user
            
            today = timezone.now().date()
            camp_rol_obj = (
                CampRoleAllocation.objects.select_related("camp_schedule")
                .filter(
                    camp_user=user,
                    
                )
                .all()
            )
        
            camp_schedules = ExamineWebCampScheduleSerializer(
                camp_rol_obj, many=True
            ).data
            
            camp_schedules = unique_everseen(camp_schedules)
            
            return format_response(
                True,
                CAMP_FETCH_MSG,
                data={"camp_schedules": camp_schedules},
                status_code=status.HTTP_200_OK,
                template_name="techrrenum_list.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class TchrCampSubmit(ListAPIView):
    def post(self, request):
        try:
            user = request.user
            camp_schedule_id = request.data.get("campschedule")
        

            camp_nameobj = CampSchedule.objects.filter(id=camp_schedule_id)
            
            for camp in camp_nameobj:
                camp_name = camp.camp_display_name

            camp_group_ids = [3, 5, 6]
            camprolobj = CampRoleAllocation.objects.filter(camp_schedule_id=camp_schedule_id, camp_group_id__in=camp_group_ids).all()
            print("//////", camprolobj)
            datalist = []

            for camprol in camprolobj:
                camprolid = camprol.id
                

                bundexamobj = BundleExaminer.objects.filter(camp_rol_allo_id=camprolid).all()
                

                for bundexam in bundexamobj:
                    bundexam_id=bundexam.id
                    techrrenumobj = TeacherRemuneration.objects.filter(bundle_examiner=bundexam_id).first()
                    

                    if techrrenumobj:
                        state=techrrenumobj.status_id
                        
                        if state==SUBMITTED:
                            new_state="submitted"
                        elif state==PROCESSING:
                            new_state="processing"
                        else:
                            new_state="pending"
                        camp_name = techrrenumobj.campname
                        role = techrrenumobj.camprole
                        evaluatecount = techrrenumobj.evaluated_papers
                        amount = techrrenumobj.Amount
                        bunexamid = techrrenumobj.bundle_examiner
                        Name_of_examiner = techrrenumobj.Name_of_examiner
                        
                        
                        datalist.append({"campname": camp_name, "camprole": role, "evaluated": evaluatecount, "amount": amount, "bunexamid": bunexamid, "Name_of_examiner": Name_of_examiner,"new_state":new_state})

            return format_response(
                True,
                APPROVE_SUCCS_MSG,
                data=datalist,
                status_code=status.HTTP_200_OK,
                template_name="techrrenum_list.html",
            )

        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )



class Tchrapprove(ListAPIView):
     def post(self, request):
        try:
            user = request.user
            bundexamid=request.data.get('bunexamid')
            
            camp_schedule_id = request.data.get("campschedule")
          

        

            camp_nameobj=CampSchedule.objects.filter(id=camp_schedule_id).first()
            campname=camp_nameobj.camp_display_name
            
            
            tchpymntobj=TeacherRemuneration.objects.filter(bundle_examiner=bundexamid,campname=campname).first()
            
            
            tchpymntobj.status_id = PROCESSING
            tchpymntobj.save()
            
            return format_response(
                True,
                APPROVE_SUCCS_MSG,
                data={"bunexamid":bundexamid},
                status_code=status.HTTP_200_OK,
                template_name="techrrenum_list.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
