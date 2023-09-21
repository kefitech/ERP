from rest_framework.generics import ListAPIView
from rest_framework.views import APIView 
from util.models import *
from rest_framework.response import Response
from django.http import HttpResponse
from util.constants import * 
from util.serializers import *
import logging,traceback
from django.shortcuts import render
import json
from rest_framework.permissions import AllowAny,IsAuthenticated
from river.utils.exceptions import RiverException   
from django.db.utils import IntegrityError

from django.contrib import messages
from django.http import HttpResponse
from rest_framework import status
from random import randint
from util import loggings
from django.contrib.auth.models import User,Group
from django.db.models.query_utils import Q
from django.utils import timezone
from rest_framework.exceptions import (
 APIException,               
 ValidationError
)
from django.db.models import Q
from operator import itemgetter
from django.db.models import Avg, Max, Min
from iteration_utilities import unique_everseen
logger=logging.getLogger(__name__)

#================================================================================#
#                PANEL RELATED DESIGNATIONS FETCH API START                      #
#================================================================================#

class PanelDesigView(ListAPIView): 
    def get(self, request,format=None):
        try: 
            paneldesig_det = PanelMaster.objects.filter(status_id=PENDING_STATE)
            panel=PanelMasterSelectSerializer(paneldesig_det,many=True)
            return format_response(True,PANEL_VIEW_FETCH_SUCCESS_MSG,data={"designations":panel.data},status_code=status.HTTP_200_OK,template_name='questionpaper_panel/assign_panel_members.html') 

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/assign_panel_members.html') 



#================================================================================#
#                PANEL RELATED DESIGNATIONS FETCH API ENDS                       #
#================================================================================#


#================================================================================#
#                   PANEL DATA FETCH API STARTS                                  #
#================================================================================#


class PanelData(ListAPIView):
    def post(self, request):
        try:
            panel_id = request.data['panel_id']
            paneldesig_det = PanelDesignation.objects.filter(panel_id=panel_id,status_id=PENDING_STATE).select_related("group","panel").all()       
            panel=PanelGroupFetchSerializer(paneldesig_det,many=True)
            panel_id = request.data['panel_id'] 
            designation_details = None
            panelmem_data  = PanelMember.objects.filter(status_id=PENDING_STATE,panel_desig__panel_id=panel_id)
            assigned_data = PanelMemberEditFetchSerializer(panelmem_data,many=True)
            if assigned_data.data:
                desig_data ={}
                for panel_desig in paneldesig_det:
                    desig_data[str(panel_desig.group.name)]=len(PanelMember.objects.filter(status_id=PENDING_STATE,panel_desig_id=panel_desig))
                designation_details = []
                for serial_data in panel.data:
                    if serial_data.get("no_of_members")-desig_data.get(serial_data.get("group_name")) <0:                        
                        designation_details.append({"desig_name":serial_data.get("group_name"),"count":0})
                    else:
                        designation_details.append({"desig_name":serial_data.get("group_name"),"count":serial_data.get("no_of_members")-desig_data.get(serial_data.get("group_name"))})  
            usr_data = User.objects.filter(groups__name='Teacher',is_active=True).all()
            userdata = UserListPanelSerializers(usr_data,many=True) 

            return format_response(True,PANEL_FETCH_SUCCESS_MSG,data={"designation_details":designation_details,"panels":panel.data,"users":userdata.data,"assigned_data":assigned_data.data},status_code=status.HTTP_200_OK,template_name='questionpaper_panel/assign_panel_members.html') 


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/assign_panel_members.html') 




#================================================================================#
#                PANEL DATA FETCH API ENDS                                       #
#================================================================================#



#================================================================================#
#                   ASSIGN PANEL MEMBER API START                                #
#================================================================================#
    
class AssignPanelMember(ListAPIView):
    def post(self,request):
        try:
            created_by = request.user
            panel_id = request.data["panel_id"]  
            assign_list = request.data["panel_details"]
            paneldesig_det = PanelMember.objects.filter(panel_desig__panel_id=panel_id,status_id=PENDING_STATE).all()
            if len(paneldesig_det)!=0:
                approved_by = request.user
                updated_on = timezone.now() 
                next_status = State.objects.get(id=DELETE_STATE) 
                received_data = assign_list
                panelmem_data  = PanelMember.objects.filter(status_id=PENDING_STATE,panel_desig__panel_id=panel_id)
                serialassigned_data = PanelMemberEditFetchSerializer(panelmem_data,many=True)
                assigned_data = []
                for assign_data in serialassigned_data.data:
                    assigned_data.append(dict(assign_data))
                delete_id = []
                to_Add = []
                exist_id = []
                for rcvd_data in received_data:
                    if not any(datas['user_id'] == rcvd_data.get('usr_id') for datas in assigned_data):
                        to_Add.append(rcvd_data)
                    else:
                        indexe = assigned_data.index(next(item for item in assigned_data if item["user_id"] == rcvd_data.get('usr_id')))       
                        if assigned_data[indexe].get('panel_desig_id') != int(rcvd_data.get('design_id')):        
                            delete_id.append(assigned_data[indexe].get('id'))
                            to_Add.append(rcvd_data)
                        else:
                            exist_id.append(assigned_data[indexe].get('id'))
                if delete_id:
                    panel_membr=PanelMember.objects.filter(pk__in=delete_id).all()                
                    for pnlmbr in panel_membr:
                        pnlmbr.river.status.approve(as_user=approved_by,next_state=next_status)
                        pnlmbr.updated_by=approved_by
                        pnlmbr.updated_on=updated_on
                        pnlmbr.save()
                panel_ids =PanelMember.objects.filter(panel_desig__panel_id=panel_id,status_id=PENDING_STATE).all() 
                for pnl_obj in panel_ids:
                    if pnl_obj.id not in exist_id:
                        pnl_obj.river.status.approve(as_user=approved_by,next_state=next_status)
                        pnl_obj.updated_by=approved_by
                        pnl_obj.updated_on=updated_on
                        pnl_obj.save()
                panel_exam = PanelExamination.objects.filter(panel_id = panel_id,status_id=PENDING_STATE ).all()
                if len(panel_exam) > 1:
                    panel_exam = None 
                else:
                    for exam in panel_exam:
                        panel_exam = exam
                for desig_data in to_Add:
                    panelmember = PanelMemberAssignSerializer(data=request.data)
                    if panelmember.is_valid(raise_exception=True):
                        panelmember.save(created_by=created_by,panel_exam=panel_exam,panel_desig_id=desig_data.get("design_id"),user_id=desig_data.get("usr_id"))
            else:
                panel_exam = PanelExamination.objects.filter(panel_id = panel_id,status_id=PENDING_STATE ).all()
                if len(panel_exam) > 1:
                    panel_exam = None 
                else:
                    for exam in panel_exam:
                        panel_exam = exam
                for desig_data in assign_list:
                    panelmember = PanelMemberAssignSerializer(data=request.data)
                    if panelmember.is_valid(raise_exception=True):
                        panelmember.save(created_by=created_by,panel_exam=panel_exam,panel_desig_id=desig_data.get("design_id"),user_id=desig_data.get("usr_id"))

            return format_response(True,PANEL_MEMBR_ALLOCATION_SUCCESS_MSG,{},status_code=status.HTTP_200_OK)  
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,PANEL_MEMBR_ALLOCATION_FAIL,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#================================================================================#
#                   ASSIGN PANEL MEMBER API ENDS                                 #
#================================================================================#
    

#================================================================================#
#              ASSIGN PANEL MEMBERS & DESIGN LIST API STARTS                     #
#================================================================================#


class AssignPanelMemberList(ListAPIView):
    def post(self,request):
        try:      
            panel_id =request.data[PANELID]
            paneldesig_det = PanelMember.objects.filter(panel_desig__panel_id=panel_id).select_related(PANEL_DESIG,USER).all()
            panel=PanelMemberFetchSerializer(paneldesig_det,many=True)
            return format_response(True,PANEL_DESIG_FETCH_SUCCESS_MSG,data={DESIGNATIONS:panel.data},template_name='questionpaper_panel/center_allocation Latest.html',status_code=status.HTTP_200_OK) 

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)   


#================================================================================#
#              ASSIGN PANEL MEMBERS & DESIGN LIST API ENDS                       #
#================================================================================#



#================================================================================#
#           PANEL MEMBER EXAMCENTER GET & CENTER ALLOC API START                 #
#================================================================================#


class PanelConfigExamCenterList(ListAPIView):
    def get(self,request):
        try:
            panel_data=PanelMaster.objects.filter(panel_type__name=SMP_PANEL_NAME).all().exclude(status_id=DELETE_STATE)#about approved?
            panel_serializer=PanelMasterSerializer(panel_data,many=True)
            exm_center=ExaminationCenter.objects.filter(status_id=ACTIVE_STATE).all()
            centr_serializer=ExaminationCenterSerializer(exm_center,many=True)
            queryset = ExaminationCenter.objects.all().prefetch_related(PANEL_MEMBR_EXM_CENTER,PANEL_MEBR_LIST).exclude(panel_membr_list=None)
            serialized_data = PanelExaminationCenterSerializer(queryset,many=True)
            serlzr_data=serialized_data.data
            for data in serlzr_data:
                data[PANEL_DETAILS]=list(filter(lambda x:x.get("status")!=DELETE,data[PANEL_DETAILS]))
                data[PANEL_DETAILS]=list(unique_everseen(data.get(PANEL_DETAILS),key=lambda x:(x.get(PANLNAME)+x.get(INSPECTION_START_DATE)+x.get(INSPECTION_END_DATE)))) 
            final_reslt=list(filter(lambda x:x.get(PANEL_DETAILS)!=[],serlzr_data))  
            return format_response(True,PANEL_FETCH_SUCCESS_MSG,data={PANELS:panel_serializer.data,CENTERS:centr_serializer.data,CENTER_LIST:final_reslt},template_name='questionpaper_panel/center_allocation Latest.html',status_code=status.HTTP_200_OK)  
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



    def post(self,request):
        try:
            created_by = request.user
            updated_on = timezone.now() 
            center_id=request.data[CENTER_ID]
            inspection_start_date=request.data[INSPECTION_START_DATE]
            inspection_end_date=request.data[INSPECTION_END_DATE]
            panel_member_list=request.data[PANEL_MEMBER_LIST]
            next_status = State.objects.get(id=PENDING_STATE) 
            for panel_membr in panel_member_list:
                if PanelMemberExamCentre.objects.filter(panel_membr_id = panel_membr,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date,status_id=DELETE_STATE).exists():
                    pnlmbrexmcntr = PanelMemberExamCentre.objects.filter(panel_membr_id = panel_membr,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date,status_id=DELETE_STATE).first()
                    pnlmbrexmcntr.river.status.approve(as_user=created_by,next_state=next_status)
                    pnlmbrexmcntr.created_by=created_by
                    pnlmbrexmcntr.created_on=updated_on
                    pnlmbrexmcntr.save() 
                else:    
                    panel_membr_cntr_alloc=PanelMemberExamCentre(created_by=created_by,panel_membr_id=panel_membr,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date)
                    panel_membr_cntr_alloc.save()
            return format_response(True,PANEL_MEMBR_CENTR_ALLOC_SUCCESS_MSG,{},status_code=status.HTTP_200_OK)  
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,VALIDATION_FAILS,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
        except IntegrityError as error:
            logger.error(error,exc_info=True)
            return format_response(False,PANEL_MEMBR_ALLOCATION_FAIL,{},INTEGRITY_ERROR_CODE,status_code=status.HTTP_202_ACCEPTED) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)




#================================================================================#
#           PANEL MEMBER EXAMCENTER GET & CENTER ALLOC API ENDS                  #
#================================================================================#


#================================================================================#
#                   QUESTION PAPER PANEL CONFIGURATION API START                 #
#================================================================================#
  

class QuestionPanelConfig(ListAPIView):
    def get(self,request):

        try:
            # user = User.objects.get(id=442)#only deploy when staff base created
            # staffsection = StaffSection.objects.filter(staff__user=user,status_id=ACTIVE_STATE).values('sub_section').distinct()
            # subsectionprggrp=SubsectionProgramme.objects.filter(sub_section_id__in=staffsection,status_id=ACTIVE_STATE).distinct('programme__programme_group')
            # prg_groupserializers=PanelSubsectionProgrammeSerializer(subsectionprggrp,many=True)
            # subsectionprgtype=SubsectionProgramme.objects.filter(sub_section_id__in=staffsection,status_id=ACTIVE_STATE).distinct('programme__programme_type')
            # typeserializers=PanelSubsectionProgrammetypeSerializer(subsectionprgtype,many=True)
            # subsectionprgclass=SubsectionProgramme.objects.filter(sub_section_id__in=staffsection,status_id=ACTIVE_STATE).distinct('programme__programme_class')
            # classserializers=PanelSubsectionProgrammeclassSerializer(subsectionprgclass,many=True)
            groupdata=Group.objects.filter(name__in=PANEL_ROLES).all()           
            groupserializers=GroupListSerializers(groupdata,many=True)
            prg_group=ProgrammeGroupMaster.objects.filter(status_id=ACTIVE_STATE).all()
            prg_groupserializers=ProgrammeGroupMasterPanelSerializers(prg_group,many=True)
            typedata=ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all()
            typeserializers=ProgrammeTypeMasterPanelSerializers(typedata,many=True)
            classdata=ProgrammeClassMaster.objects.filter(status_id=ACTIVE_STATE).all()
            classserializers=ProgrammeClassMasterPanelSerializers(classdata,many=True) 
            seasondata=ExaminationSeasonMaster.objects.filter(status_id=ACTIVE_STATE).all()
            seasonserializers=ExaminationSeasonMasterSerializer(seasondata,many=True)
            obj_data = PanelMaster.objects.filter(Q(status_id=PENDING_STATE) | Q(status_id=APPROVED_STATE))#.order_by('-id')[:5]
            serialized_data = PanelMasterListSerializer(obj_data,many=True) 
            paneltype = PanelTypeMaster.objects.filter(status_id=ACTIVE_STATE).all()
            paneltypeserializers = PanelTypeMasterSerializer(paneltype,many=True)  
            return format_response(True,PANEL_FETCH_SUCCESS_MSG,data={"paneltype":paneltypeserializers.data,"panellist":serialized_data.data,"designation":groupserializers.data,"season":seasonserializers.data,"groupdatas":prg_groupserializers.data,"typedatas":typeserializers.data,"classdatas":classserializers.data},template_name='questionpaper_panel/panel_config.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/panel_config.html')

    def post(self, request):
        try:            
            panel_name = request.data["name"]
            if PanelMaster.objects.filter(name = panel_name,status__pk__in=[PENDING_STATE,APPROVED_STATE]).exists():
                return format_response(False,PANEL_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)  
            user =request.user
            created_by =user     
            section = request.data["section"]
            code = ''.join(["{}".format(randint(1, 9)) for num in range(1, 9)])
            if PanelMaster.objects.filter(code = code).exists():
                code = ''.join(["{}".format(randint(1, 9)) for num in range(1, 9)])
            designation_list = request.data["desig_list"]
            if section == 1 :
                season_id = request.data["season"]       
                exam_list = Examination.objects.filter(status_id=ACTIVE_STATE,season_id=season_id).all()
                if not exam_list:
                    return format_response(False,EXAM_SHEDULE_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
                panel_data = PanelMasterSerializer(data=request.data)
                if panel_data.is_valid(raise_exception=True):
                        panel_data = panel_data.save(created_by=created_by,code=code)
                        for desig in designation_list:
                            PanelDesignation_ = PanelDesignationSerializer(data=request.data)
                            if PanelDesignation_.is_valid(raise_exception=True):
                                PanelDesignation_.save(created_by=created_by,panel=panel_data,group_id=desig.get('id'),order=desig.get('order'),no_of_members=desig.get('number'))
                        for exam_id in exam_list:                    
                            panelexam = PanelExaminationSerializer(data=request.data)
                            if panelexam.is_valid(raise_exception=True):
                                panelexam.save(created_by=created_by,panel=panel_data,exam=exam_id)  
            else:                     
                programme_ids = request.data["programme"]
                scheme_id = request.data["scheme"]
                exam_list = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,programme_semester__programme__pk__in=programme_ids,scheme_id=scheme_id).values('exam').distinct()
                if not exam_list:
                    return format_response(False,EXAM_SHEDULE_ERROR,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
                course_id = request.data["course"]        
                panel_data = PanelMasterSerializer(data=request.data)
                if panel_data.is_valid(raise_exception=True):
                        panel_data = panel_data.save(created_by=created_by,code=code)
                        for desig in designation_list:
                            PanelDesignation_ =PanelDesignationSerializer(data=request.data)
                            if PanelDesignation_.is_valid(raise_exception=True):
                                PanelDesignation_.save(created_by=created_by,panel=panel_data,group_id=desig.get('id'),order=desig.get('order'),no_of_members=desig.get('number'))
                        for exam in exam_list:
                            panelexam = PanelExaminationSerializer(data=request.data)
                            if panelexam.is_valid(raise_exception=True):
                                panel_exam = panelexam.save(created_by=created_by,panel=panel_data,exam_id=exam.get("exam"))
                                panelexamcouse = PanelExaminationCourseSerializer(data=request.data)
                                if panelexamcouse.is_valid(raise_exception=True):
                                    panelexamcouse = panelexamcouse.save(created_by=created_by,panel_exam=panel_exam,course_id=course_id)                                                
            return format_response(True,QUESTION_PAPER_PANEL_ADD_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
        

#================================================================================#
#                   QUESTION PAPER PANEL CONFIGURATION API ENDs                  #
#================================================================================#


#================================================================================#
#                   PANEL MEMBER EXAMCENTER UPDATE API STARTS                    #
#================================================================================#

class PanelConfigExamCenterUpdate(ListAPIView):
    def get(self,request,pk):
        try:

            panel_memobj = PanelMemberExamCentre.objects.filter(id=pk).first()
            sel_examcenter = panel_memobj.exam_center
            sel_panel = panel_memobj.panel_membr.panel_desig.panel
            start_date = panel_memobj.inspection_start_date
            end_date =panel_memobj.inspection_end_date
            sel_panelmembers = PanelMemberExamCentre.objects.filter(exam_center=sel_examcenter,inspection_start_date=start_date,inspection_end_date=end_date,status_id=PENDING_STATE).all()
            selmem_serilaizer = PanelSelectedMemberExamCentreSerializer(sel_panelmembers,many=True)
            paneldesig_det = PanelMember.objects.filter(panel_desig__panel=sel_panel).select_related(PANEL_DESIG,USER).all()
            panelmem_serilaizer=PanelMemberFetchSerializer(paneldesig_det,many=True)
            panel_data=PanelMaster.objects.filter(panel_type__name=SMP_PANEL_NAME).all().exclude(status_id=DELETE_STATE)
            panel_serializer=PanelMasterSerializer(panel_data,many=True)
            exm_center=ExaminationCenter.objects.filter(status_id=ACTIVE_STATE).all()
            centr_serializer=ExaminationCenterSerializer(exm_center,many=True)
            return format_response(True,PANEL_FETCH_SUCCESS_MSG,data={"end_date":end_date,"start_date":start_date,"sel_panel":sel_panel,"sel_examcenter":sel_examcenter,PANELS:panel_serializer.data,CENTERS:centr_serializer.data,PANEL_MEMBER_LIST:panelmem_serilaizer.data,"sel_members":selmem_serilaizer.data},template_name='questionpaper_panel/center_allocation update.html',status_code=status.HTTP_200_OK)  
    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



    def put(self,request,pk):
        try:
            updated_on = timezone.now() 
            approved_by = request.user
            created_by = request.user 
            center_id=request.data[CENTER_ID]
            inspection_start_date=request.data[INSPECTION_START_DATE]
            inspection_end_date=request.data[INSPECTION_END_DATE]
            panel_center_ids = request.data['panel_center_ids'] 
            panelmember_ids = request.data['panel_member_list'] 
            delete_status = State.objects.get(id=DELETE_STATE)
            pending_status = State.objects.get(id=PENDING_STATE)
            panel_memobj = PanelMemberExamCentre.objects.filter(id=panel_center_ids[0]).first()
            sel_examcenter = panel_memobj.exam_center.id
            start_date = panel_memobj.inspection_start_date
            end_date =panel_memobj.inspection_end_date 
            if int(center_id) != sel_examcenter:
                panelcenter_data = PanelMemberExamCentre.objects.filter(pk__in=panel_center_ids,status_id=PENDING_STATE).all()
                for pnl_data in panelcenter_data:
                    pnl_data.updated_by= created_by
                    pnl_data.updated_on = updated_on
                    pnl_data.exam_center_id = center_id
                    pnl_data.save() 
            if str(start_date) !=   inspection_start_date:
                panelcenter_data = PanelMemberExamCentre.objects.filter(pk__in=panel_center_ids,status_id=PENDING_STATE).all()
                for pnl_data in panelcenter_data:
                    pnl_data.updated_by= created_by
                    pnl_data.updated_on = updated_on
                    pnl_data.inspection_start_date = inspection_start_date
                    pnl_data.save() 
            if str(end_date) !=   inspection_end_date:
                panelcenter_data = PanelMemberExamCentre.objects.filter(pk__in=panel_center_ids,status_id=PENDING_STATE).all()
                for pnl_data in panelcenter_data:
                    pnl_data.updated_by= created_by
                    pnl_data.updated_on = updated_on
                    pnl_data.inspection_end_date = inspection_end_date
                    pnl_data.save()  
            for panel_centrdata in panel_center_ids:
                if PanelMemberExamCentre.objects.filter(id=panel_centrdata).first().panel_membr.id not  in panelmember_ids:
                    pnlcntr_obj = PanelMemberExamCentre.objects.filter(id =panel_centrdata,status_id=PENDING_STATE).first()
                    pnlcntr_obj.river.status.approve(as_user=approved_by,next_state=delete_status)
                    pnlcntr_obj.updated_by=approved_by
                    pnlcntr_obj.updated_on=updated_on
                    pnlcntr_obj.save() 
            for membrs in panelmember_ids:
                check = PanelMemberExamCentre.objects.filter(panel_membr_id = membrs,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date,status_id=PENDING_STATE).exists()
                if not check:
                    checks = PanelMemberExamCentre.objects.filter(panel_membr_id = membrs,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date,status_id=DELETE_STATE).exists()
                    if  checks:
                        pnlcntr_obj = PanelMemberExamCentre.objects.filter(panel_membr_id = membrs,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date,status_id=DELETE_STATE).first()
                        pnlcntr_obj.river.status.approve(as_user=approved_by,next_state=pending_status)
                        pnlcntr_obj.created_by=approved_by
                        pnlcntr_obj.created_on=updated_on
                        pnlcntr_obj.save() 
                    else:    
                        panel_membr_cntr_alloc=PanelMemberExamCentre(created_by=created_by,panel_membr_id=membrs,exam_center_id=center_id,inspection_start_date=inspection_start_date,inspection_end_date=inspection_end_date)
                        panel_membr_cntr_alloc.save()      
                   
            return format_response(True,PANEL_MEMBR_CENTR_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_200_OK)  
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,VALIDATION_FAILS,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 

        except IntegrityError as error:
            logger.error(error,exc_info=True)
            return format_response(False,PANEL_MEMBR_ALLOCATION_FAIL,{},INTEGRITY_ERROR_CODE,status_code=status.HTTP_202_ACCEPTED) 

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



    def delete(self,request,pk):
        try:

            approved_by = request.user
            updated_on = timezone.now() 
            delete_status = State.objects.get(id=DELETE_STATE)  
            panel_memobj = PanelMemberExamCentre.objects.filter(id=pk).first()
            sel_examcenter = panel_memobj.exam_center
            sel_panel = panel_memobj.panel_membr.panel_desig.panel
            start_date = panel_memobj.inspection_start_date
            end_date =panel_memobj.inspection_end_date
            pnlcenter_objs = PanelMemberExamCentre.objects.filter(exam_center=sel_examcenter,inspection_start_date=start_date,inspection_end_date=end_date,status_id=PENDING_STATE).all()
            for pnlcenter in pnlcenter_objs:
                pnlcenter.river.status.approve(as_user=approved_by,next_state=delete_status)
                pnlcenter.updated_by=approved_by
                pnlcenter.updated_on=updated_on
                pnlcenter.save()                        
            return format_response(True,PANEL_MEMBR_CENTR_DELETE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='questionpaper_panel/center_allocation Latest.html')

        except RiverException as e:
            logger.error(e,exc_info=True)            
            return format_response(False," ".join(e.args),{},RIVER_ERROR_CODE,status_code=status.HTTP_403_FORBIDDEN)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




#================================================================================#
#                   PANEL MEMBER EXAMCENTER UPDATE API ENDS                      #
#================================================================================#



#================================================================================#
#                   QUESTION PAPER PANEL PREVIEW API STARTS                      #
#================================================================================#



class PanelPreviewData(ListAPIView):
    def get(self,request,pk):
        try:
            panel_type = PanelMaster.objects.filter(id =pk).first().panel_type.name
            obj_data = PanelMaster.objects.filter(id =pk).first()
            serialized_data = PanelMastersingleSerializer(obj_data)
            serialized_datas = PanelMasterDesigSerializer(obj_data)
            paneldesig_det = PanelMember.objects.filter(status__pk__in=[PENDING_STATE,APPROVED_STATE],panel_desig__panel_id=pk).select_related(PANEL_DESIG,USER).all()
            panel=PanelMemberFetchSerializer(paneldesig_det,many=True)
            new_record= PanelMaster.history.filter(id=pk).all()       
            history_data= PanelHistorySerializer(new_record,many=True)
            if panel_type == SMP_PANEL_NAME:
                panel_season = PanelExamination.objects.filter(status__pk__in=[PENDING_STATE,APPROVED_STATE],panel_id=pk).first().exam.season.title
                programmes=prg_type=scheme=sel_course=None
            else:
                panel_exams = PanelExamination.objects.filter(status__pk__in=[PENDING_STATE,APPROVED_STATE],panel_id=pk).all()
                prg =[]
                for exam in panel_exams:
                    prg.append(ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,exam=exam.exam).first().programme_semester.programme.title)          
                programmes = list(unique_everseen(prg))           
                prg_type = Programme.objects.filter(title=prg[0],status_id=ACTIVE_STATE).first().programme_type.title            
                scheme = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,exam=panel_exams[0].exam,programme_semester__programme__title=programmes[0]).first().scheme.title      
                course = PanelExaminationCourse.objects.filter(status__pk__in=[PENDING_STATE,APPROVED_STATE],panel_exam__panel_id=pk).all()
                for cors in course:
                    sel_course = cors.course.title
                panel_season = None
            return format_response(True,PREVIEW_DATA_FETCH_SUCCESS_MSG,data={"course":sel_course,"scheme":scheme,"prg_type":prg_type,"panel_season":panel_season,"programmes":programmes,"primary_data":serialized_data.data,"desig_data":serialized_datas.data,"history_data":history_data.data},template_name='questionpaper_panel/panel_config.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)




#================================================================================#
#                   QUESTION PAPER PANEL PREVIEW API ENDS                        #
#================================================================================#




#================================================================================#
#                   QUESTION PAPER PANEL UPDATE API STARTS                       #
#================================================================================#



class PanelCongigurationUpdate(ListAPIView):
    def get(self,request,pk):
        try:
            panel_obj = PanelMaster.objects.filter(id = pk).first()
            panel_name = panel_obj.name
            description = panel_obj.description
            obj_data = PanelDesignation.objects.filter(panel_id=pk,status_id=PENDING_STATE)
            desigedit_data = PanelDesignationeditorSerializer(obj_data,many=True)
            groupdata=Group.objects.filter(name__in=PANEL_ROLES).all()       
            groupserializers=GroupListSerializers(groupdata,many=True) 
            seasondata=ExaminationSeasonMaster.objects.filter(status_id=ACTIVE_STATE).all()
            seasonserializers = ExaminationSeasonMasterSerializer(seasondata,many=True)
            prg_group=ProgrammeGroupMaster.objects.filter(status_id=ACTIVE_STATE).all()
            prg_groupserializers = ProgrammeGroupMasterPanelSerializers(prg_group,many=True)
            typedata=ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all()
            typeserializers = ProgrammeTypeMasterPanelSerializers(typedata,many=True)
            classdata=ProgrammeClassMaster.objects.filter(status_id=ACTIVE_STATE).all()
            classserializers = ProgrammeClassMasterPanelSerializers(classdata,many=True) 
            panel_typeid = panel_obj.panel_type.id
            panel_typename = panel_obj.panel_type.name
            if panel_typename == SMP_PANEL_NAME:
                section = 1
            else:
                section = 2    
            if section==1:
                exam_obj = PanelExamination.objects.filter(panel_id=pk,status_id=PENDING_STATE).first().exam.season
                exam_seasonid = exam_obj.id
                exam_season = exam_obj
                selected_scheme=selected_course=programme_select=f_data=schemes=programmes=prg_class=prg_class=prg_type=None   
            else:
                panel_exams = PanelExamination.objects.filter(panel_id=pk,status_id=PENDING_STATE).all()
                prg_id = []
                prg =[]
                prg_obj =[]
                for exam in panel_exams:
                    prgm = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,exam=exam.exam).first().programme_semester.programme
                    prg_obj.append(prgm)
                    prg_id.append(prgm.id)
                    prg.append(prgm.title)                              
                programme_select = list(unique_everseen(prg)) 
                prgm_obj =   list(unique_everseen(prg_obj))
                prgm_class =[]
                prgm_classid =[]
                for prg in prgm_obj :
                    prgm_class.append(prg.programme_class.title)
                    prgm_classid.append(prg.programme_class.id)
                prg_group = prg_obj[0].programme_group
                prg_type = prg_obj[0].programme_type
                scheme = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,exam=panel_exams[0].exam).first().scheme
                course = PanelExaminationCourse.objects.filter(status_id=PENDING_STATE,panel_exam=panel_exams[0]).first().course
                prg_class = list(unique_everseen(prgm_class))          
                programmegroup_id = prg_group.id
                programmetype_id = prg_type.id
                prgm_classids = list(unique_everseen(prgm_classid)) 
                prg_list =[]
                for prg_cls in prgm_classids:
                    prg_obj = Programme.objects.all().filter(status_id=ACTIVE_STATE,programme_group=programmegroup_id,programme_type=programmetype_id,programme_class=prg_cls)
                    for prg in prg_obj:
                        prg_list.append({"name":prg.title,"id":prg.id})
                programmes = list(unique_everseen(prg_list))            
                exam_obj = panel_exams[0]
                selected_course = PanelExaminationCourse.objects.filter(status_id=PENDING_STATE,panel_exam=exam_obj).first().course.title           
                programme_ids = list(unique_everseen(prg_id))
                if len(programme_ids) >1:
                    course_list = []
                    for prg in programme_ids:
                        prgcourse_Sem=ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__programme_id=prg).all() 
                        temp =[]
                        for prg_Sem in prgcourse_Sem:
                            temp.append(prg_Sem.course.title)   
                        course_list.append(list(unique_everseen(temp)))           
                    res = list(set.intersection(*map(set,course_list)))
                    f_data =[]
                    for sorted_data in res:
                        course_mastr=CourseMaster.objects.filter(status_id=ACTIVE_STATE,title=sorted_data).first()
                        f_data.append({"name":course_mastr.title,"id":course_mastr.id})                                     
                else:
                    f_datas=[]
                    prg =programme_ids[0]
                    prgcourse_Sem = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__programme_id=prg).all() 
                    for prgs in prgcourse_Sem:
                        f_datas.append({"name":prgs.course.title,"id":prgs.course.id}) 
                    f_data = list(unique_everseen(f_datas)) 
                selected_scheme = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,exam=panel_exams[0].exam).first().scheme.title 
                scheme = []
                for prg in programme_ids:
                    exprgsem_map = UniversityRegulationSchemeProgramme.objects.filter(status_id=ACTIVE_STATE,programme_id=prg).all()               
                    for prg_obj in exprgsem_map:
                        scheme.append({"name":prg_obj.scheme.title,"id":prg_obj.scheme.id}) 
                schemes = list(unique_everseen(scheme))
                exam_season=exam_seasonid=None
            ####
            # user = User.objects.get(id=442)#deploy when staff base created
            # staffsection = StaffSection.objects.filter(staff__user=user,status_id=ACTIVE_STATE).values('sub_section').distinct()
            # subsectionprggrp=SubsectionProgramme.objects.filter(sub_section_id__in=staffsection,status_id=ACTIVE_STATE).distinct('programme__programme_group')
            # prg_groupserializers=PanelSubsectionProgrammeSerializer(subsectionprggrp,many=True)
            # subsectionprgtype=SubsectionProgramme.objects.filter(sub_section_id__in=staffsection,status_id=ACTIVE_STATE).distinct('programme__programme_type')
            # typeserializers=PanelSubsectionProgrammetypeSerializer(subsectionprgtype,many=True)
            # subsectionprgclass=SubsectionProgramme.objects.filter(sub_section_id__in=staffsection,status_id=ACTIVE_STATE).distinct('programme__programme_class')
            # classserializers=PanelSubsectionProgrammeclassSerializer(subsectionprgclass,many=True)
            ####    
            return format_response(True,EDIT_DATA_FETCH_SUCCESS_MSG,data={"scheme_select":selected_scheme,"course_select":selected_course,"programme_select":programme_select,"groupdatas":prg_groupserializers.data,"course":f_data,"panel_typeid":panel_typeid,"section":section,"typedatas":typeserializers.data,"classdatas":classserializers.data,"schemes":schemes,"prg_class":prg_class,"prg_type":prg_type,"prg_group":prg_group,"programmes":programmes,"designation":groupserializers.data,"panel_id":pk,"exam_season":exam_season,"exam_seasonid":exam_seasonid,"panel_name":panel_name,"description":description,"desigedit_data":desigedit_data.data,"season":seasonserializers.data},status_code=status.HTTP_200_OK,template_name='questionpaper_panel/panel_config_update.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/panel_config.html')   


    def put(self,request,pk):
        try:
            panel_name = request.data["name"]
            panel_obj = PanelMaster.objects.filter(id =pk).first()
            panel_mstr = PanelMaster.objects.get(id =pk)
            panel_fetch = PanelMaster.objects.filter(id =pk)
            if PanelMaster.objects.get(id=pk).name !=  panel_name:
                if PanelMaster.objects.filter(status__pk__in=[PENDING_STATE,APPROVED_STATE],name = panel_name).exists():
                    return format_response(False,PANEL_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
            user =request.user

            updated_on = timezone.now() 
            section = request.data["section"]
            if section == 1 :
                season_id = request.data["season"]
                panel_data = PanelMasterSerializer(panel_obj,data=request.data)
                if panel_data.is_valid(raise_exception=True):
                    panel_data = panel_data.save(updated_by=user,updated_on=updated_on)
                panel_desig = PanelDesignation.objects.filter(panel_id=pk,status_id=PENDING_STATE)
                panel_list = []
                for paneldesig in panel_desig:
                    panel_list.append({"id":str(paneldesig.group.id),"number":str(paneldesig.no_of_members),"order":paneldesig.order}) 
                panel_data = request.data["desig_list"]
                if panel_data != panel_list: 
                    next_status = State.objects.get(id = DELETE_STATE)   
                    panel_desig=PanelDesignation.objects.filter(panel_id=pk,status_id=PENDING_STATE).all()
                    for pnldsg in panel_desig:
                        pnldsg.river.status.approve(as_user=user,next_state=next_status)
                        pnldsg.updated_by=user
                        pnldsg.updated_on=updated_on
                        pnldsg.save()
                    panelmem_data  = PanelMember.objects.filter(status_id=PENDING_STATE,panel_desig__panel_id=pk).all()
                    for pnl_obj in panelmem_data:
                        pnl_obj.river.status.approve(as_user=user,next_state=next_status)
                        pnl_obj.updated_by=user
                        pnl_obj.updated_on=updated_on
                        pnl_obj.save()    
                    for desig in panel_data:
                        PanelDesignation_ = PanelDesignationSerializer(data=request.data)
                        if PanelDesignation_.is_valid(raise_exception=True):
                            PanelDesignation_.save(created_by=user,panel=panel_mstr,group_id=desig.get('id'),order=desig.get('order'),no_of_members=desig.get('number'))   
                if PanelExamination.objects.filter(panel_id=pk,status_id=PENDING_STATE).first().exam.season.id != season_id: 
                    next_status = State.objects.get(id = DELETE_STATE)   
                    panel_exams=PanelExamination.objects.filter(panel_id=pk,status_id=PENDING_STATE).all()
                    for pnlexm in panel_exams:
                        pnlexm.river.status.approve(as_user=user,next_state=next_status)
                        pnlexm.updated_by=user
                        pnlexm.updated_on=updated_on
                        pnlexm.save()
                    exam_list = Examination.objects.filter(status_id=ACTIVE_STATE,season_id=season_id).all()  
                    for exam_id in exam_list:                    
                            panelexam = PanelExaminationSerializer(data=request.data)
                            if panelexam.is_valid(raise_exception=True):
                                panelexam.save(created_by=user,panel=panel_mstr,exam=exam_id)    
            else:
                panel_data = PanelMasterSerializer(panel_obj,data=request.data)
                if panel_data.is_valid(raise_exception=True):
                    panel_data = panel_data.save(updated_by=user,updated_on=updated_on)
                panel_desig = PanelDesignation.objects.filter(panel_id=pk,status_id=PENDING_STATE)
                panel_list = []
                for paneldesig in panel_desig:
                    panel_list.append({"id":str(paneldesig.group.id),"number":str(paneldesig.no_of_members),"order":paneldesig.order}) 
                panel_datas = request.data["desig_list"]
                if panel_datas != panel_list: 
                    next_status = State.objects.get(id = DELETE_STATE)   
                    panel_desig=PanelDesignation.objects.filter(panel_id=pk,status_id=PENDING_STATE).all()
                    for pnldsg in panel_desig:
                        pnldsg.river.status.approve(as_user=user,next_state=next_status)
                        pnldsg.updated_by=user
                        pnldsg.updated_on=updated_on
                        pnldsg.save()
                    panelmem_data  = PanelMember.objects.filter(status_id=PENDING_STATE,panel_desig__panel_id=pk).all()
                    for pnl_obj in panelmem_data:
                        pnl_obj.river.status.approve(as_user=user,next_state=next_status)
                        pnl_obj.updated_by=user
                        pnl_obj.updated_on=updated_on
                        pnl_obj.save()      
                    for desig in panel_datas:
                        PanelDesignation_ = PanelDesignationSerializer(data=request.data)
                        if PanelDesignation_.is_valid(raise_exception=True):
                            PanelDesignation_.save(created_by=user,panel=panel_mstr,group_id=desig.get('id'),order=desig.get('order'),no_of_members=desig.get('number'))
                r_programme = request.data["programme"]
                r_scheme = request.data["scheme"]
                exams_list = []
                for prg in r_programme:
                    exprgsem_map = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,programme_semester__programme_id=prg,scheme_id=r_scheme).all()#
                    for exm in exprgsem_map:
                        exams_list.append(exm.exam)
                exam_list = list(unique_everseen(exams_list)) 
                if not exam_list:
                    return format_response(False,EXAM_EMPTY_MESSAGE,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)#         
                panel_exams = PanelExamination.objects.filter(panel_id=pk,status=PENDING_STATE).all()
                prg_id = []
                prg_obj =[]
                for exam in panel_exams:
                    prgm = ExamProgrammeSemesterMapping.objects.filter(status_id=ACTIVE_STATE,exam=exam.exam).first().programme_semester.programme
                    prg_id.append(str(prgm.id))
                    prg_obj.append(prgm)                
                programme_ids = list(unique_everseen(prg_id))
                prgm_obj =   list(unique_everseen(prg_obj))
                prgm_classid =[]
                for prg in prgm_obj:
                    prgm_classid.append(str(prg.programme_class.id))
                prgm_classids = list(unique_everseen(prgm_classid)) 
                prg_groupid = str(prg_obj[0].programme_group.id)
                prg_typeid = str(prg_obj[0].programme_type.id)
                exam_obj = panel_exams[0]
                selected_course = str(PanelExaminationCourse.objects.filter(panel_exam=exam_obj,status_id=PENDING_STATE).first().course.id)
                selected_scheme = str(ExamProgrammeSemesterMapping.objects.filter(exam=exam_obj.exam,status_id=ACTIVE_STATE).first().scheme.id)

                r_prg_group = request.data["prg_group"]
                r_prg_type = request.data["prg_type"]
                r_prg_class = request.data["prg_class"]
                r_course = request.data["course"]
            
                if r_programme != programme_ids or r_prg_group != prg_groupid or r_prg_type != prg_typeid or r_prg_class != prgm_classids or  r_course != selected_course or r_scheme != selected_scheme: 
                    next_status = State.objects.get(id = DELETE_STATE)   
                    panel_exams=PanelExamination.objects.filter(panel_id=pk,status_id=PENDING_STATE).all()
                    for pnlexm in panel_exams:
                        pnlexm.river.status.approve(as_user=user,next_state=next_status)
                        pnlexm.updated_by=user
                        pnlexm.updated_on=updated_on
                        pnlexm.save()
                    exam_courses = []  
                    for panel_exam in panel_exams:
                        exam_courses.append(PanelExaminationCourse.objects.filter(panel_exam=panel_exam,status_id=PENDING_STATE).first())
                    for pnlexmcourse in exam_courses: 
                        pnlexmcourse.river.status.approve(as_user=user,next_state=next_status)
                        pnlexmcourse.updated_by=user
                        pnlexmcourse.updated_on=updated_on
                        pnlexmcourse.save() 
                    for exam in exam_list:
                        panelexam = PanelExaminationSerializer(data=request.data)
                        if panelexam.is_valid(raise_exception=True):
                            panel_exam = panelexam.save(created_by=user,panel=panel_mstr,exam=exam)
                            panelexamcouse = PanelExaminationCourseSerializer(data=request.data)
                            if panelexamcouse.is_valid(raise_exception=True):
                                panelexamcouse = panelexamcouse.save(created_by=user,panel_exam=panel_exam,course_id=r_course) 
            return format_response(True,QUESTION_PAPER_PANEL_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED) 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST) 
            



    def delete(self,request,pk):
     
        try:
            user =request.user
            approved_by = user
            updated_on = timezone.now() 
            next_status = State.objects.get(id=DELETE_STATE)          
            panel=PanelMaster.objects.filter(id=pk).first()      
            panel.river.status.approve(as_user=approved_by,next_state=next_status)
            panel.updated_by=approved_by
            panel.updated_on=updated_on
            panel.save() 
            #
            # panel_center=PanelMemberExamCentre.objects.filter(panel_membr__panel_desig__panel_id=pk,status_id=PENDING_STATE).all()
            # for pnl_centr in panel_center:
            #     pnl_centr.river.status.approve(as_user=approved_by,next_state=next_status)
            #     pnl_centr.updated_by=approved_by
            #     pnl_centr.updated_on=updated_on
            #     pnl_centr.save() 

            #   
            panel_desig=PanelDesignation.objects.filter(panel=pk,status_id=PENDING_STATE).all()
            for pnldsg in panel_desig:
                pnldsg.river.status.approve(as_user=approved_by,next_state=next_status)
                pnldsg.updated_by=approved_by
                pnldsg.updated_on=updated_on
                pnldsg.save()             
                panel_membr=PanelMember.objects.filter(panel_desig=pnldsg,status_id=PENDING_STATE).all()
                for pnlmbr in panel_membr:
                    pnlmbr.river.status.approve(as_user=approved_by,next_state=next_status)
                    pnlmbr.updated_by=approved_by
                    pnlmbr.updated_on=updated_on
                    pnlmbr.save()            
            panel_exam =PanelExamination.objects.filter(panel=pk,status_id=PENDING_STATE).all()
            for pnlexm in panel_exam:
                pnlexm.river.status.approve(as_user=approved_by,next_state=next_status)
                pnlexm.updated_by=approved_by
                pnlexm.updated_on=updated_on
                pnlexm.save()
                panel_examcourse=PanelExaminationCourse.objects.filter(panel_exam=pnlexm,status_id=PENDING_STATE).all()
                for pnlexmcrs in panel_examcourse:
                    pnlexmcrs.river.status.approve(as_user=approved_by,next_state=next_status)
                    pnlexmcrs.updated_by=approved_by
                    pnlexmcrs.updated_on=updated_on
                    pnlexmcrs.save()                                         
            return format_response(True,PANEL_DELETE_MSG,{},status_code=status.HTTP_201_CREATED,template_name='panel_config.html')

        except RiverException as e:
            logger.error(e,exc_info=True)            
            return format_response(False," ".join(e.args),{},RIVER_ERROR_CODE,status_code=status.HTTP_403_FORBIDDEN)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
 



#================================================================================#
#                   QUESTION PAPER PANEL UPDATE API ENDS                         #
#================================================================================#

     


#================================================================================#
#                         PROGRAMME SELECT API START                             #
#================================================================================# 
  
class ProgrammeSelect(ListAPIView):
    def get(self, request):
        try:
            programmegroup_id = request.GET.get('programmegroup_id')
            programmetype_id = request.GET.get('programmetype_id')
            programmeclass_ids = request.GET.getlist('prgclass_id[]')
            prg_obj = Programme.objects.all().filter(status_id=ACTIVE_STATE,programme_group=programmegroup_id,programme_type=programmetype_id,programme_class__pk__in=programmeclass_ids).distinct()
            programmes = ProgrammePanelSerializers(prg_obj,many=True)
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={'programmes':programmes.data},status_code=status.HTTP_200_OK, template_name='questionpaper_panel/panel_config.html') 

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/panel_config.html')    

                
                

#================================================================================#
#                         PROGRAMME SELECT API END                               #
#================================================================================# 

#================================================================================#
#                         COURSE SELECT API START                                #
#================================================================================# 

class CourseSelect(ListAPIView):
    def get(self, request):
        try:
            programme_ids = request.GET.getlist('programme_ids[]')
            if len(programme_ids) >1:
                course_list = []
                for prg in programme_ids:
                    prgcourse_Sem=ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__programme_id=prg).all() 
                    title_list =[]
                    for prg_Sem in prgcourse_Sem:
                        title_list.append(prg_Sem.course.title)   
                    course_list.append(list(unique_everseen(title_list)))             
                common_course = list(set.intersection(*map(set,course_list)))
                course_mastr=CourseMaster.objects.filter(title__in=common_course,status_id=ACTIVE_STATE).all()
                courses = CoursePanelSerializers(course_mastr,many=True)                                    
            else:
                prg =programme_ids[0]
                course_id = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester__programme_id=prg).values("course_id").distinct()
                course_obj = CourseMaster.objects.filter(pk__in=course_id)
                courses = CoursePanelSerializers(course_obj,many=True)                     
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={'courses':courses.data},status_code=status.HTTP_200_OK,template_name='questionpaper_panel/panel_config.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/panel_config.html')    
     


#================================================================================#
#                            COURSE SELECT API END                               #
#================================================================================#




#================================================================================#
#                           SCHEME SELECT API END                                #
#================================================================================#




class SchemeSelect(ListAPIView):
    def get(self, request):
        try:  
            programme_ids = request.GET.getlist('prg_ids[]')
            scheme_ids = UniversityRegulationSchemeProgramme.objects.filter(status_id=ACTIVE_STATE,programme__pk__in=programme_ids).values("scheme_id").distinct()
            scheme_obj = SchemeMaster.objects.filter(pk__in=scheme_ids)
            schemes = SchemepanelMasterSerializers(scheme_obj,many=True)                        
            return format_response(True,SCHEME_FETCH_SUCCESS_MSG,data={'schemes':schemes.data},status_code=status.HTTP_200_OK, template_name='questionpaper_panel/panel_config.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='questionpaper_panel/panel_config.html')    
    
                




#================================================================================#
#                          SCHEME SELECT API END                                 #
#================================================================================#






#================================================================================#
#                * PANEL APPROVAL FILTER AND FETCH  API   START *                #
# #==============================================================================#

class PanelList(ListAPIView):
  permission_classes = (IsAuthenticated,)
  
  def get(self,request):
    try:
  
      panel_data = PanelMaster.objects.all()      
      serialized_data = PanelListSerializer(panel_data,many = True)
      panel_data = serialized_data.data
      dupli_exam   = []
      dupli_course = []
      dupli_status = []
      for panl_data in panel_data:
        dupli_status.append({"stats_data":panl_data["status"]})
        for exm in panl_data["panel_examination"] :
          exm_name = exm["exam_name"]
          dupli_exam.append({"exm_data":exm_name})
          for crs in exm["panel_exam_course"] :
            crs_title = crs["course_title"]
            dupli_course.append({"crse_data":crs_title})

      exm_list = list(unique_everseen(dupli_exam))
      corse_list = list(unique_everseen(dupli_course))
      stats_list = list(unique_everseen(dupli_status))     
      return format_response(True,PANEL_APPROVAL_SUCCESS_MSG,data ={"exam_list":exm_list,"course_list":corse_list,"status_list":stats_list},status_code=status.HTTP_201_CREATED,template_name='panel_approval.html')

    except Exception as e:  
        logger.error(e,exc_info=True)               
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='panel_approval.html')




  def post(self,request):
    try:
      
      jsondata =request.data
      user = request.user
     
      serch=jsondata.getlist('search')     
      queryset = PanelMaster.objects.all()    
      query = serch      
      for query in serch:
        if query != None:
                  queryset = queryset.filter(
                    Q(panel_examination__exam__title__icontains = query)|
                    Q(panel_examination__panel_exam_course__course__title__icontains = query)|
                    Q(status__label__icontains=query)|
                    Q(name__icontains = query)|
                    Q(code__icontains = query)|                    
                    Q(created_on__icontains=query)
                    ).distinct()
      
      query_set = self.filter_queryset(queryset).order_by('-id')  
      filter_serilized_data =PanelListSerializer(query_set,many=True)        
      group =  Group.objects.filter(id = GROUP_ID).values('name').first() 
    
      grp = group["name"]
      
      if user.groups.filter(name =grp).exists():
        usrdata = User.objects.filter(id = request.user.id).values('username').first()
        username_data = usrdata['username']
                     
        return format_response(True,PANEL_APPROVAL_SUCCESS_MSG,data = {"panel_data":filter_serilized_data.data,"user_data":usrdata},status_code=status.HTTP_201_CREATED,template_name='panel_approval.html')
      else:
        
        return format_response(True,PANEL_APPROVAL_SUCCESS_MSG,data = {"panel_data":filter_serilized_data.data},status_code=status.HTTP_201_CREATED,template_name='panel_approval.html')  
      
    except Exception as e:  
        
        logger.error(e,exc_info=True)               
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='panel_approval.html')




#================================================================================#
#                       PANEL APPROVAL FILTER AND FETCH  API   END               #
#================================================================================#



#================================================================================#
#                    *  PANEL APPROVAL- PANEL PREVIEW   API   START  *           #
#================================================================================#
class PanelMasterPreviewData(ListAPIView):
    def get(self,request,pk):
        try:
          
            panel_type = PanelMaster.objects.filter(id =pk).first().panel_type.name
            obj_data = PanelMaster.objects.filter(id =pk).first()
            serialized_data = PanelMastersingleSerializer(obj_data)
            
            paneldesig_det = PanelMember.objects.filter(panel_desig__panel_id=pk).select_related(PANEL_DESIG,USER).all()
            panel=PanelMemberFetchSerializer(paneldesig_det,many=True)
            
            
            new_record= PanelMaster.history.filter(id=pk).all()       
            history_data= PanelHistorySerializer(new_record,many=True)
           
            if panel_type == SMP_PANEL_NAME:
                panel_season = PanelExamination.objects.filter(panel_id=pk).first().exam.season.title
                programmes=prg_type=scheme=course=None
            else:
                panel_exams = PanelExamination.objects.filter(panel_id=pk).all()
                prg =[]
                for exam in panel_exams:
                    prg.append(ExamProgrammeSemesterMapping.objects.filter(exam=exam.exam).programme_semester.programme.title).first()               
                programmes = list(unique_everseen(prg))            
                prg_type = Programme.objects.filter(title=prg[0] ).first().programme_type.title            
                scheme = ExamProgrammeSemesterMapping.objects.filter(exam=panel_exams[0].exam).first().scheme.title          
                course = PanelExaminationCourse.objects.filter(panel_exam=panel_exams[0]).first().course.title
                panel_season = None
                
            return format_response(True,PREVIEW_DATA_FETCH_SUCCESS_MSG,data={"course":course,"scheme":scheme,"prg_type":prg_type,"panel_season":panel_season,"programmes":programmes,"primary_data":serialized_data.data,"member_data":panel.data,"history_data":history_data.data},template_name='panel_approval.html')

             
            

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
  
  
#================================================================================#
#                      PANEL APPROVAL- PANEL PREVIEW   API   END                 #
#================================================================================#


       
#================================================================================#
#                   *   PANEL  APPROVAL-  APPROVE BUTTON API START  *            #
#================================================================================#

class PanelListApproval(ListAPIView):
     
    def post(self,request):
        
        approved_by = request.user
        updated_on = timezone.now() 
        try:
            jsondata = request.data
            panel_id=jsondata.get('pnl_id')
            text=jsondata.get('comments')
            stats=jsondata.get('next_status')
           
            
            if stats == APPROVE_STATUS:              
              next_status = State.objects.get(label=stats)     
                 
              panel=PanelMaster.objects.filter(id=panel_id).first()      
             
              my_model_objects = PanelMaster.river.status.get_available_approvals(as_user=request.user) 
              panel.river.status.approve(as_user=approved_by,next_state=next_status)
              panel.comments=text
              panel.updated_by=approved_by
              panel.updated_on=updated_on
              panel.save()   

              panel_desig=PanelDesignation.objects.filter(panel=panel_id).all()
              for pnldsg in panel_desig:
                  pnldsg.river.status.approve(as_user=approved_by,next_state=next_status)
                  pnldsg.comments=text
                  pnldsg.updated_by=approved_by
                  pnldsg.updated_on=updated_on
                  pnldsg.save()
                  
                  desig_group = PanelDesignation.objects.filter(id = pnldsg.id).values('group_id')
                  

                  panel_membr=PanelMember.objects.filter(panel_desig=pnldsg,).all()
                 
                  for pnlmbr in panel_membr:
                    pnlmbr.river.status.approve(as_user=approved_by,next_state=next_status)
                    pnlmbr.comments=text
                    pnlmbr.updated_by=approved_by
                    pnlmbr.updated_on=updated_on
                    pnlmbr.save()
                    user_id = PanelMember.objects.filter(id = pnlmbr.id).values('user_id')
                   
                    for u_id in user_id:                    
                      user = User.objects.get(id = u_id["user_id"])
                      
                      for g_id in desig_group:

                        group_id = Group.objects.get(id = g_id["group_id"])
                        
                        user_group = user.groups.add(group_id)
                    
                      panel_membexmcntre=PanelMemberExamCentre.objects.filter(panel_membr=pnlmbr).all()
                    
                      for pnlmbrexmcntr in panel_membexmcntre:
                          pnlmbrexmcntr.river.status.approve(as_user=approved_by,next_state=next_status)
                          pnlmbrexmcntr.comments=text
                          pnlmbrexmcntr.updated_by=approved_by
                          pnlmbrexmcntr.updated_on=updated_on
                          pnlmbrexmcntr.save()  
              
              panel_exam =PanelExamination.objects.filter(panel=panel_id).all()
              
              for pnlexm in panel_exam:
                pnlexm.river.status.approve(as_user=approved_by,next_state=next_status)
                pnlexm.comments=text
                pnlexm.updated_by=approved_by
                pnlexm.updated_on=updated_on
                pnlexm.save()
                panel_examcourse=PanelExaminationCourse.objects.filter(panel_exam=pnlexm).all()
               
                for pnlexmcrs in panel_examcourse:
                  pnlexmcrs.river.status.approve(as_user=approved_by,next_state=next_status)
                  pnlexmcrs.comments=text
                  pnlexmcrs.updated_by=approved_by
                  pnlexmcrs.updated_on=updated_on
                  pnlexmcrs.save()        


                                    
              return format_response(True,PANEL_APPROVAL_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='panel_approval.html')


            elif stats == PENDING_STATUS:
              next_status = State.objects.get(label=stats)     
                  
              panel=PanelMaster.objects.filter(id=panel_id).first()      
              
              my_model_objects = PanelMaster.river.status.get_available_approvals(as_user=request.user) 
              panel.river.status.approve(as_user=approved_by,next_state=next_status)
              panel.comments=text
              panel.updated_by=approved_by
              panel.updated_on=updated_on
              panel.save()   

              panel_desig=PanelDesignation.objects.filter(panel=panel_id).all()
              for pnldsg in panel_desig:
                  pnldsg.river.status.approve(as_user=approved_by,next_state=next_status)
                  pnldsg.comments=text
                  pnldsg.updated_by=approved_by
                  pnldsg.updated_on=updated_on
                  pnldsg.save()

                  desig_group = PanelDesignation.objects.filter(id = pnldsg.id).values('group_id')
                  

                  panel_membr=PanelMember.objects.filter(panel_desig=pnldsg,).all()
                 
                  for pnlmbr in panel_membr:
                    pnlmbr.river.status.approve(as_user=approved_by,next_state=next_status)
                    pnlmbr.comments=text
                    pnlmbr.updated_by=approved_by
                    pnlmbr.updated_on=updated_on
                    pnlmbr.save()

                    user_id = PanelMember.objects.filter(id = pnlmbr.id).values('user_id')
                 
                    for u_id in user_id:                    
                      user = User.objects.get(id = u_id["user_id"])
                      
                      for g_id in desig_group:

                        group_id = Group.objects.get(id = g_id["group_id"])
                        
                        user_group = user.groups.remove(group_id)

                    
                    panel_membexmcntre=PanelMemberExamCentre.objects.filter(panel_membr=pnlmbr).all()
                   
                    for pnlmbrexmcntr in panel_membexmcntre:
                      pnlmbrexmcntr.river.status.approve(as_user=approved_by,next_state=next_status)
                      pnlmbrexmcntr.comments=text
                      pnlmbrexmcntr.updated_by=approved_by
                      pnlmbrexmcntr.updated_on=updated_on
                      pnlmbrexmcntr.save()  
              
              panel_exam =PanelExamination.objects.filter(panel=panel_id).all()
             
              for pnlexm in panel_exam:
                pnlexm.river.status.approve(as_user=approved_by,next_state=next_status)
                pnlexm.comments=text
                pnlexm.updated_by=approved_by
                pnlexm.updated_on=updated_on
                pnlexm.save()
                panel_examcourse=PanelExaminationCourse.objects.filter(panel_exam=pnlexm).all()
               
                for pnlexmcrs in panel_examcourse:
                  pnlexmcrs.river.status.approve(as_user=approved_by,next_state=next_status)
                  pnlexmcrs.comments=text
                  pnlexmcrs.updated_by=approved_by
                  pnlexmcrs.updated_on=updated_on
                  pnlexmcrs.save()                                            
              return format_response(True,PANEL_APPROVAL_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='panel_approval.html')

            else:
           
              next_status = State.objects.get(label=stats)     
                  
              panel=PanelMaster.objects.filter(id=panel_id).first()      
              
              my_model_objects = PanelMaster.river.status.get_available_approvals(as_user=request.user) 
              panel.river.status.approve(as_user=approved_by,next_state=next_status)
              panel.comments=text
              panel.updated_by=approved_by
              panel.updated_on=updated_on
              panel.save()   

              panel_desig=PanelDesignation.objects.filter(panel=panel_id).all()
              for pnldsg in panel_desig:
                  pnldsg.river.status.approve(as_user=approved_by,next_state=next_status)
                  pnldsg.comments=text
                  pnldsg.updated_by=approved_by
                  pnldsg.updated_on=updated_on
                  pnldsg.save()
                               

                  panel_membr=PanelMember.objects.filter(panel_desig=pnldsg,).all()
                  
                  for pnlmbr in panel_membr:
                    pnlmbr.river.status.approve(as_user=approved_by,next_state=next_status)
                    pnlmbr.comments=text
                    pnlmbr.updated_by=approved_by
                    pnlmbr.updated_on=updated_on
                    pnlmbr.save()
                    
                    panel_membexmcntre=PanelMemberExamCentre.objects.filter(panel_membr=pnlmbr).all()
                   
                    for pnlmbrexmcntr in panel_membexmcntre:
                      pnlmbrexmcntr.river.status.approve(as_user=approved_by,next_state=next_status)
                      pnlmbrexmcntr.comments=text
                      pnlmbrexmcntr.updated_by=approved_by
                      pnlmbrexmcntr.updated_on=updated_on
                      pnlmbrexmcntr.save()  
              
              panel_exam =PanelExamination.objects.filter(panel=panel_id).all()
             
              for pnlexm in panel_exam:
                pnlexm.river.status.approve(as_user=approved_by,next_state=next_status)
                pnlexm.comments=text
                pnlexm.updated_by=approved_by
                pnlexm.updated_on=updated_on
                pnlexm.save()
                panel_examcourse=PanelExaminationCourse.objects.filter(panel_exam=pnlexm).all()
               
                for pnlexmcrs in panel_examcourse:
                  pnlexmcrs.river.status.approve(as_user=approved_by,next_state=next_status)
                  pnlexmcrs.comments=text
                  pnlexmcrs.updated_by=approved_by
                  pnlexmcrs.updated_on=updated_on
                  pnlexmcrs.save()                                            
              return format_response(True,PANEL_APPROVAL_SUCCESS_MSG,{},status_code=status.HTTP_201_CREATED,template_name='panel_approval.html')


        except RiverException as e:
            logger.error(e,exc_info=True)            
            return format_response(False," ".join(e.args),{},RIVER_ERROR_CODE,status_code=status.HTTP_403_FORBIDDEN)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    
#================================================================================#
#                       PANEL  APPROVAL-  APPROVE BUTTON API END                 #
#================================================================================#

