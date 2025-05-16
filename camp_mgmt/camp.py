#Api for camp Management
from django.shortcuts import render
from util.models import *
from util.serializers import *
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

from river.utils.exceptions import (
    RiverException
)
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)

#=============================Camp management====================================================================================

#=============================Camp master======================================

#camp master add
class CampMasterManagement(ListAPIView):
    def get(self,request,format=None, *args, **kwargs):
        try:
            campdata=CampMaster.objects.filter(status=State.objects.get(label=PENDING))
            Campserializers=CampMasterSerializers(campdata,many=True)
            camptype=CampTypeMaster.objects.all()
            camptypeserializer=CampTypeMasterSerializers(camptype,many=True)            
            dist=District.objects.all()
            campdistrict=DistrictSerializers(dist,many=True)
            return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"camps":camptypeserializer.data,"campdatas":Campserializers.data,"district":campdistrict.data},template_name='camp_management/camp-master/addcampmaster.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    def post(self,request):
        try:
            
            created_by = request.user
            camp = CampMasterSerializers(data=request.data)
            if camp.is_valid(raise_exception=True):
                campdata=CampMaster.objects.filter(status=State.objects.get(label=PENDING))
                camptype=CampTypeMaster.objects.all()
                dist=District.objects.all()
                camptypeserializer=CampTypeMasterSerializers(camptype,many=True)
                campdataserilaizer=CampMasterSerializers(campdata,many=True)
                campdistrict=DistrictSerializers(dist,many=True)
                 
                statusObj=State.objects.filter(label=PENDING).first()
                statusid=statusObj.id
                campdata=CampMaster.objects.last()
                if campdata == None:
                    cmcode=str(100)
                else:
                    sub_code =campdata.camp_code
                    code = str(sub_code) 
                    cmcode = int(code) + 1
                campaddresses=camp.save(created_by=created_by,status_id=statusid,camp_code=cmcode,comments='NA')
                campaddressObj=campaddresses.id
                campaddr=CampMaster.objects.filter(id=campaddressObj).first()
                campaddress=CampaddressSerializer(data=request.data)  
                addr=AddressTypeMaster.objects.filter(title="Permanent").first()
                district=request.data["camp_district"]
                distrct=District.objects.filter(id=district).first()
                dis=Province.objects.filter(id=distrct.province.id).first()
                country=Country.objects.filter(id=dis.country.id).first()


                
                if campaddress.is_valid(raise_exception=True):
                   campaddress.save(created_by=created_by,status_id=statusid,camp=campaddr,district=distrct,province=dis,country=country,address_type=addr,comments='NA')

                # camp.save(created_by=created_by,status_id=statusid,comments='NA')
                messages.success(request,CAMP_MASTER_SUCCESS_ADD_MSG)
                return format_response(True,CAMP_MASTER_SUCCESS_ADD_MSG,data={"camps":camptypeserializer.data,"campdatas":campdataserilaizer.data,"district":campdistrict.data,"campaddr":campaddress.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp-master/addcampmaster.html')       
        except ValidationError as err:
            logger.error(err,exc_info=True)
            campdata=CampMaster.objects.filter(status=State.objects.get(label=PENDING))
            Campserializers=CampMasterSerializers(campdata,many=True)
            camptype=CampTypeMaster.objects.all()
            camptypeserializer=CampTypeMasterSerializers(camptype,many=True)
            dist=District.objects.all()
            campdistrict=DistrictSerializers(dist,many=True)
            messages.error(request,CAMP_MASTER_EXISTS)
            return format_response(False,CAMP_MASTER_EXISTS,data={"camps":camptypeserializer.data,"campdatas":Campserializers.data,"district":campdistrict.data},status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp-master/addcampmaster.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class CampMasterList(ListAPIView):
    def get(self,request,format=None, *args, **kwargs):
        try:
            campdata=CampMaster.objects.filter(status=State.objects.get(label=PENDING))
            Campserializers=CampMasterSerializers(campdata,many=True)
            
            return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"campdatas":Campserializers.data},template_name='camp_management/camp-master/camp_master.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

#camp master update

class CampMasterUpdate(ListAPIView):
    serializer_class = CampMasterSerializers
    def get_object(self,pk):
        camp = CampMaster.objects.get(pk=pk)
        return camp
    
    def get(self,request,pk):
        try:
            camp = self.get_object(pk)
            serializer = CampMasterSerializers(camp)
            campaddr = CampMasterAddress.objects.filter(camp=pk)
            campaddrserializer = CampAddrSerializers(campaddr,many=True)
            serializer_data=serializer.data
            camptype=CampTypeMaster.objects.all()
            dist=District.objects.all()
            return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={'campdata':serializer_data,'camptype':camptype,'district':dist,"campaddr":campaddrserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/camp-master/fetchcamp.html')
        except CampMaster.DoesNotExist:
            return format_response(False,CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def put(self,request,pk):
        try:
            updated_by = request.user
            updated_on = timezone.now()  
            camp = CampMaster.objects.filter(pk=pk).first()
            serializer = CampMasterSerializers(camp,data=request.data)
            campaddr_data = CampMasterAddress.objects.filter(camp=pk).first()
            campaddressdataserializer =CampaddressSerializer(campaddr_data,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(updated_by=updated_by,updated_on=updated_on) 
                district = request.data['camp_district']
                dist = District.objects.filter(id=district).first()
                if campaddressdataserializer.is_valid(raise_exception=True):
                    campaddressdataserializer.save(updated_by=updated_by,updated_on=updated_on,district=dist)
                messages.success(request,CAMP_MASTER_UPDATE_SUCCESS_MSG)
                return format_response(True,CAMP_MASTER_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
            else:
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status=status.HTTP_400_BAD_REQUEST)
        except CampMaster.DoesNotExist:
            return format_response(False,CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
            
    def delete(self,request,pk):
        try:
            deleted_by=request.user
            campmasterObj = CampMaster.objects.get(pk=pk)
            comment = request.data["comments"]
            updated_on = timezone.now()
            serializer = CampMasterApprovalSerializers(campmasterObj,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(comments=comment,updated_by=deleted_by,updated_on=updated_on)
            # subcampmasterObj = SubCampMaster.objects.filter(camp=campmasterObj).first()
            # print(subcampmasterObj,"subcampmasterObj")
            
            # if subcampmasterObj!=None:
            #     subcampmasterObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            
            campmasterObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            
            return format_response(True,CAMP_MASTER_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
        except CampMaster.DoesNotExist:
            return format_response(False,CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

        
        

        
        
#=============================Camp type management===================================================================================  

#camptype master add  
        
class CampTypeMasterManagement(ListAPIView):
    queryset = CampTypeMaster.objects.all()
    serializer_class = CampTypeMasterSerializers
    pagination_class = LimitPagination
    
 
    def get(self,request,format=None, *args, **kwargs):
        try:
            data=self.paginate_queryset(self.queryset)
            serializer=self.serializer_class(data,many=True)
            data=self.get_paginated_response(serializer.data)
            return pagination_response(True,CAMP_TYPE_MASTER_FETCH_SUCCESS_MSG,{"next":data.get("next",None),"previous":data.get("previous",None)},data={"camp":data.get("data",{})})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
 
    def post(self,request):
        try:
            created_by = request.user
            camptype = CampTypeMasterSerializers(data=request.data)
            if camptype.is_valid(raise_exception=True):
                camptype.save(created_by=created_by)
                return format_response(True,CAMP_MASTER_SUCCESS_ADD_MSG,{},status_code=status.HTTP_201_CREATED)
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,CAMP_MASTER_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)               
#-----------------------------------CampMasterApproval----------------------------------------------------------
class CampMasterApproval(ListAPIView):
    
    def post(self,request):      
        try:
            approved_by = request.user
            campID=request.data["campid"]
            rervertstat=request.data["approvaloption"]
            comment = request.data["comments"]
            updated_on = timezone.now()
            
            camp = CampMaster.objects.get(pk=campID)
            serializer = CampMasterApprovalSerializers(camp,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(comments=comment,updated_by=approved_by,updated_on=updated_on) 
            stat = str(camp.status)              
            # if rervertstat == TRUE  and stat ==APPROVED :
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,CAMP_MASTER_APPROVEL_SUCCESS_MSG)
            if rervertstat == TRUE and stat  == PENDING:
                try:
                    camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                    camp.refresh_from_db()  
                    messages.success(request,CAMP_MASTER_REVERT_SUCCESS_MSG)
                except RiverException as e:
                    if camp.status.label == "PENDING":
                        active_state = State.objects.get(pk=1)  
                        camp.status = active_state 
                        camp.save()
                        messages.success(request,CAMP_MASTER_REVERT_SUCCESS_MSG)
            # if rervertstat == TRUE and stat  == PENDING:

            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,CAMP_MASTER_APPROVEL_SUCCESS_MSG)
            else:
                camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=REVERT))
                messages.success(request,CAMP_MASTER_REVERT_SUCCESS_MSG)
            districtdata = District.objects.all()
            district_serializer =DistrictSerializers(districtdata, many = True ) 
            CampMasterFilterobj = CampMaster.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()
            serializer = CampMasterApprovalDataSerializers(CampMasterFilterobj,many=True)

            return format_response(True,CAMP_MASTER_APPROVEL_SUCCESS_MSG,data={"district":district_serializer.data,"campmasterdata":serializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/camp-master/camp_addition_approval.html')
        except RiverException as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/camp-master/camp_addition_approval.html')
        except Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/camp-master/camp_addition_approval.html')   

class CampMasterApprovalDataListing(ListAPIView):
    def get(self,request,pk=id):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            districtdata = District.objects.all()
            district_serializer =DistrictSerializers(districtdata, many = True ) 
            CampMasterFilterobj = CampMaster.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()
            serializer = CampMasterApprovalDataSerializers(CampMasterFilterobj,many=True)
            return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"district":district_serializer.data,"campmasterdata":serializer.data,"deignation":designation},status_code=status.HTTP_200_OK,template_name='camp_management/camp-master/camp_addition_approval.html')
        except CampMaster.DoesNotExist:
            return format_response(False,CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/camp-master/camp_addition_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/camp-master/camp_addition_approval.html')

class CampMasterObjectData(ListAPIView):
    serializer_class = CampSerializers
    def get_object(self,pk):
        camp = CampMaster.objects.get(pk=pk)
        return camp    
    def get(self,request,pk):
        try:
            camp = self.get_object(pk)
            campserializer = CampSerializers(camp)
            new_record= CampMaster.history.filter(id=pk).all()       
            serializer= UpdateSerializer(new_record,many=True)
            campsche = SubCampMaster.objects.filter(camp=pk,status=State.objects.get(label=ACTIVE)).all()
        
            if not campsche:
                campsche='NA'
                return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"campdata":campserializer.data,"historydata":serializer.data,"subcampdata":campsche},status_code=status.HTTP_200_OK,template_name='camp_management/camp-master/camp_addition_approval.html')
            else:
                serializer_data= SubcampData(campsche,many=True)
                return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"campdata":campserializer.data,"historydata":serializer.data,"subcampdata":serializer_data.data},status_code=status.HTTP_200_OK,template_name='camp_management/camp-master/camp_addition_approval.html')
        except CampMaster.DoesNotExist:
            return format_response(False,CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/camp-master/camp_addition_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/camp-master/camp_addition_approval.html')

class CampMasterApprovalData(ListAPIView):
    filter_backends= [DjangoFilterBackend,OrderingFilter]  
    def post(self,request):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            districtdata = District.objects.all()
            district_serializer =DistrictSerializers(districtdata, many = True ) 
            jsondata =request.data
            sr=jsondata.getlist('search')
            # date_sr = jsondata.getlist('date_search')
            # if date_sr != ['','']:
            #    f,g = date_sr               
            queryset = CampMaster.objects.filter(~Q(status=State.objects.get(label=DELETE))).all() 
            for n in sr:
                query=n
                if query!=ZERO:
                        queryset=queryset.filter(
                            Q(camp_district__title__icontains=query)|
                            Q(status__label__icontains=query)                             
                        ).distinct()
            # if date_sr != ['','']:
            #     queryset=queryset.filter(
            #              Q(created_on__date__range=(f,g))
            #         ).distinct()
            queryset=self.filter_queryset(queryset) 
            filter_data =CampMasterFilterSerializers(queryset,many=True)
            return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"campmasterdata":filter_data.data,"district":district_serializer.data,"deignation":designation},status_code=status.HTTP_200_OK,template_name="camp_management/camp-master/camp_addition_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/camp-master/camp_addition_approval.html")



#-----------------------------CampOfficialsApproval--------------------------------------------------------------------------------------------------------------------------------

class CampOfficialsApprovalDataListing(ListAPIView):
    def get(self,request):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            group=DesignationHierarchy.objects.filter((Q(group__name = CAMP_OFFICER)|Q(group__name =CAMP_ASSISTANT))).all()
            queryset = CampRoleAllocation.objects.filter(camp_group__in=group).filter(~Q(status=State.objects.get(label=DELETE))).all()
            serializer_officials = OfficialsAllocationSerializers(queryset,many=True)
            return format_response(True,DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG,data={"officials_data":serializer_officials.data,"design":designation},status_code=status.HTTP_200_OK,template_name='camp_management/assign_campofficials/camp_officials_approval.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_campofficials/camp_officials_approval.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_campofficials/camp_officials_approval.html')

class CampOfficialsObjectData(ListAPIView):
    serializer_class = CampRoleAllocationSerializer
    def get_object(self,pk):
        camp = CampRoleAllocation.objects.get(pk=pk)
        return camp
    def get(self,request,pk):
        try:           
            deputy = self.get_object(pk)
            deputydataserializer = OfficialsAllocationSerializers(deputy)
            new_record= CampRoleAllocation.history.filter(id=pk).filter(~Q(status=State.objects.get(label=DELETE))).all()       
            serializer= RoleHistorySerializer(new_record,many=True)
            return format_response(True,CAMP_OFFICIALS_ALLOCATION_FETCH_SUCCESS_MSG,data={"officialsdata":deputydataserializer.data,"historydata":serializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_campofficials/camp_officials_approval.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,CAMPOFFICIAL_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/assign_campofficials/camp_officials_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_campofficials/camp_officials_approval.html')

class CampRolesApproval(ListAPIView):
    def post(self,request):       
        try:
            approved_by = request.user
            roleId=request.data["role_id"]
            design=request.data["design"]
            rervertstat=request.data["approvaloption"]
            comment = request.data["comments"]
            updated_on = timezone.now()
            camp = CampRoleAllocation.objects.get(pk=roleId)
            stat = str(camp.status) 
            users=camp.camp_user.id
            user=User.objects.filter(id=users)
            my_group = Group.objects.get(name=design) 
            serializer = RoleAllocationApprovalSerializers(camp,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(comments=comment,updated_by=approved_by,updated_on=updated_on) 
            # if rervertstat == TRUE  and stat == APPROVED :
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,CAMPOFFICIAL_APPROVEL_SUCCESS_MSG)
            if rervertstat == TRUE and stat  == PENDING:
                try:
                    camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                    camp.refresh_from_db()  
                    messages.success(request, CAMPOFFICIAL_APPROVEL_SUCCESS_MSG)
                except RiverException as e:
                    if camp.status.label == "PENDING":
                        active_state = State.objects.get(pk=1)  
                        camp.status = active_state 
                        camp.save()
                        messages.success(request, CAMPOFFICIAL_APPROVEL_SUCCESS_MSG)  
            else:
                camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=REVERT))
                messages.success(request,CAMPOFFICIAL_REVERT_SUCCESS_MSG)
            group=DesignationHierarchy.objects.filter((Q(group__name = CAMP_OFFICER)|Q(group__name =CAMP_ASSISTANT))).all()
            queryset = CampRoleAllocation.objects.filter(camp_group__in=group).all()
            serializer_officials = OfficialsAllocationSerializers(queryset,many=True)
            return format_response(True,CAMPOFFICIAL_APPROVEL_SUCCESS_MSG,data={"officials_data":serializer_officials.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_campofficials/camp_officials_approval.html')
        except RiverException as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_campofficials/camp_officials_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/assign_campofficials/camp_officials_approval.html')

class CampOfficialsApprovalData(ListAPIView):
    filter_backends= [DjangoFilterBackend,OrderingFilter]
    def post(self,request):
        try:
            jsondata =request.data
            date_sr = jsondata.getlist('date_search')
            f,g = date_sr  
            group=DesignationHierarchy.objects.filter(group__name=CAMP_OFFICER).first()
            queryset = CampRoleAllocation.objects.filter(camp_group=group).all()             
            for n in date_sr:
                query=n
            if f and g :
                queryset=queryset.filter(Q(camp_schedule__start_date__range=[f, g]) | Q(camp_schedule__end_date__range=[f,g])).distinct()
            queryset=self.filter_queryset(queryset) 
            filter_data =RoleAllocationFilterDataSerializers(queryset,many=True)
            return format_response(True,CAMP_OFFICIALS_ALLOCATION_FETCH_SUCCESS_MSG,data={"officials_data":filter_data.data},status_code=status.HTTP_200_OK,template_name="camp_management/assign_campofficials/camp_officials_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/assign_campofficials/camp_officials_approval.html")       
          
#-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------        



#-------------------------------------------------------------------------------------------------------------------------------------------------------------
       
#program class wise program list fetch 

class ProgramClassWiseProgramList(ListAPIView):
    serializer_class = ProgramClassProgramListSerializers
    
    def get(self,request,pk):
        try:
            programclass = ProgrammeClassMaster.objects.get(pk=pk)
            programclassid=programclass.pk
            program = Programme.objects.filter(programme_class=programclassid).all()
            serializer = ProgramClassProgramListSerializers(program,many=True)
            return format_response(True,PGRM_LIST_FETCH_SUCCESS_MSG,data={"program_list":serializer.data},status_code=status.HTTP_200_OK)
        except CampSchedule.DoesNotExist:
            return format_response(False,PRGM_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
# program ,coursetype wise course list fetch        
        
class ProgramCourseTypeWiseCourseList(ListAPIView):
    serializer_class = ProgramCourseListSerializers
    def post(self,request):
        try:
            programid=request.data["programme"]
            coursetypeid=request.data["course_type"]
            ProgramSemesterMappingobj = ProgrammeSemesterMapping.objects.get(programme=programid)
            progmsemid=ProgramSemesterMappingobj.id
            ProgrammeCourseSemesterObj = ProgrammeCourseSemester.objects.filter(program_semester=progmsemid,course__course_type=coursetypeid).all()
            serializer = ProgramCourseListSerializers(ProgrammeCourseSemesterObj,many=True)
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"cousre_list":serializer.data},status_code=status.HTTP_200_OK)
        except CampSchedule.DoesNotExist:
            return format_response(False,COURSE_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
#Chairman list
       
class ChairmanList(ListAPIView):
    serializer_class = UserListSerializers
    def get(self,request):
        try:
            userObj=User.objects.filter(groups__name=CHAIRMAN).all()
            serializer = UserListSerializers(userObj,many=True)
            return format_response(True,CHAIRMAN_FETCH_SUCCESS_MSG,data={"chairman_list":serializer.data},status_code=status.HTTP_200_OK)
        except User.DoesNotExist:
            return format_response(False,CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
 


#program list

class ProgramList(ListAPIView):
    def get(self,request):
        try:
            prgObj = Programme.objects.all()
            serializer = UserListSerializers(prgObj,many=True)
            return format_response(True,PROGRAM_FETCH_SUCCESS_MSG,data={"program_list":serializer.data},status_code=status.HTTP_200_OK)
        except Programme.DoesNotExist:
            return format_response(False,PRGM_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
# program wise course list fetch        
        
class ProgramWiseCourseList(ListAPIView):
    serializer_class = ProgramCourseListSerializers
    def post(self,request):
        try:
            programid=request.data["programme"]
            ProgramSemesterMappingobj = ProgrammeSemester.objects.get(programme=programid)
            progmsemid=ProgramSemesterMappingobj.id
            ProgrammeCourseSemesterObj = ProgrammeCourseSemester.objects.filter(program_semester=progmsemid).all()
            serializer = ProgramCourseListSerializers(ProgrammeCourseSemesterObj,many=True)
            return format_response(True,COURSE_FETCH_SUCCESS_MSG,data={"course_list":serializer.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
              
# Scheduled camp list 

class ScheduledCampList(ListAPIView):
    def get(self,request):
        try:
            campscheduleObj=CampSchedule.objects.all()
            serializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            return pagination_response(True,CAMP_FETCH_SUCCESS_MSG,data={"camp_list":serializer.data},status_code=status.HTTP_200_OK)
        except CampSchedule.DoesNotExist:
            return format_response(False,CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    
#scheduled coures list

class ScheduledCourseList(ListAPIView):
    def get(self,request):
        try:
            courseObj=CampScheduleCourse.objects.all()
            serializer = CampScheduleCourseSerializers(courseObj,many=True)
            return pagination_response(True,COURSE_FETCH_SUCCESS_MSG,data={"course_list":request.data.get("data",{})},status_code=status.HTTP_200_OK)
        except CampScheduleCourse.DoesNotExist:
            return format_response(False,COURSE_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
# #campschedule date and tear fetch
    
# class CampScheduleDateAndYearFetch(ListAPIView):
#     def get(self,request):       
#         try:
#             examObj=Examination.objects.filter(status__label=ACTIVE).all()
#             serializer = ExamSerializermonthyear(examObj,many=True)
#             return format_response(True,CAMP_SCHEDULE_DATE_FETCH_SUCCESS_MSG,data={"date":serializer.data},status_code=status.HTTP_200_OK)
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


#=======================================Assign Camp official=======================================================================

#Camp official Add

class Campsectionuser(ListAPIView):

    def post(self,request):
        try:
            section_id = request.data['section_id']
            staffsec = StaffSection.objects.filter(sub_section_id=section_id,status_id=ACTIVE_STATE).values("staff")
            staffbase = StaffBase.objects.filter(pk__in=staffsec)
            campdetail_serializ = StaffBaseuserSerializer(staffbase,many=True) 
            return format_response(True,CAMP_OFFICALS_ALLOCATION_SUCCESS_MSG,data={"staffbase":campdetail_serializ.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_campofficials/add_officials.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class SubCampLists(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usercamp = jsondata('campdata')
            subcamdata=SubCampMaster.objects.filter(Q(camp=usercamp),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            subcampsch=CampSchedule.objects.filter(Q(sub_camp__in=subcamdata),Q(status=State.objects.get(label=ACTIVE))).all()#subcamps
            subcampmasterserializer=CampScheduleCampSerializers(subcampsch,many=True)

            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='add_officals.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='add_officials.html')


class SubCampsheduleList(APIView): #camp wise subcamp list
    def get(self,request):
        try:
            jsondata = request.GET.get
            usersubcamp = jsondata('subcampdata')
            campschedule=CampSchedule.objects.filter(Q(sub_camp_id=usersubcamp),Q(status=State.objects.get(label=ACTIVE))).all()
            subcampmasterserializer=CampScheduleSubcampSerializers(campschedule,many=True)
            return format_response(True,STUDENT_LIST_FETCH_MSG,data={"subcampdatas":subcampmasterserializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_campofficials/add_officials.html')
        except  Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/assign_campofficials/add_officials.html')


class CampOfficialsAllocationManagement(ListAPIView):
    queryset = CampRoleAllocation.objects.all()
    serializer_class = CampRoleAllocationSerializers
    pagination_class = LimitPagination

    def get(self,request):       
        try:
            designation=Group.objects.filter(Q(name = CAMP_OFFICER)|Q(name =CAMP_ASSISTANT)).all()
            designationserializer=GroupListSerializers(designation,many=True)
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            # subcamdata=SubCampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            # subcampmasterserializer=SubCampMasterSerializers(subcamdata,many=True)
            campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
            # campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
            sectiondata=SubsectionMaster.objects.filter().exclude(name="SUPR")
            sectiondataserializer=SubsectionMasterSerializers(sectiondata,many=True)
            officials=User.objects.all()
            officialserializer=UserListSerializers(officials,many=True)
            # group=DesignationHierarchy.objects.filter(group__name='Camp officer').filter(group__name='Camp assistant').all()
            group=DesignationHierarchy.objects.filter(Q(group__name = CAMP_OFFICER)|Q(group__name =CAMP_ASSISTANT)).all()
            
            queryset = CampRoleAllocation.objects.filter(camp_group__in=group).all()
            serializer = CampOfficialAllocationSerializers(queryset,many=True)
            # return format_response(True,CAMP_OFFICALS_ALLOCATION_SUCCESS_MSG,data={"desig":designationserializer.data ,"campname":campmasterserializer.data,"officials":officialserializer.data,"camp_officials_list":serializer.data},status_code=status.HTTP_200_OK,template_name='assign_camp_officials.html')
            return format_response(True,CAMP_OFFICALS_ALLOCATION_SUCCESS_MSG,data={"desig":designationserializer.data ,"campname":campmasterserializer.data,"sectiondata":sectiondataserializer.data,"officials":officialserializer.data,"camp_officials_list":serializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_campofficials/add_officials.html')

            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

    
    def post(self,request):
        try:
            created_by = request.user
            campid=request.data["subcamp_id"]
            scheduleid=request.data["schedule_id"]
            # desig=request.data["group_id"]
            groupid=request.data["group_id"]
            campuserid=request.data["camp_user_id"]
            # subcamObj=SubCampMaster.objects.filter(camp_id=campid).first()#subcamp id
            # subcampid=subcamObj.id
            campschedule=CampSchedule.objects.filter(id=scheduleid).first()
            # campschedule=CampSchedule.objects.filter(Q(sub_camp_id=campid),Q(status=State.objects.get(label=ACTIVE))).all()
            subcampmasterserializer=CampScheduleSubcampSerializers(campschedule,many=True)
            role_hierarchy=DesignationHierarchy.objects.filter(group_id=groupid).first()#status check
            roleid=role_hierarchy.id
            created_on = timezone.now()
            data={"camp_user":campuserid,"camp_schedule":scheduleid,"camp_group_id":roleid}
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
            camp = CampRoleAllocationSerializers(data=data)             
            if camp.is_valid(raise_exception=True):

                
                camp.save(created_by=created_by,camp_group=role_hierarchy,camp_schedule=campschedule,created_on=created_on,comments='NA',status_id=statusid)
                messages.success(request,CAMP_OFFICIALS_ALLOCATION_SUCCESS_ADD_MSG)
                designation=Group.objects.filter(Q(name = CAMP_OFFICER)|Q(name =CAMP_ASSISTANT)).all()
                designationserializer=GroupListSerializers(designation,many=True)
                campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
                campmasterserializer=CampMasterSerializers(campdata,many=True)
                campscheduleObj=CampSchedule.objects.filter(status=State.objects.get(label=ACTIVE))
                campserializer = CampScheduleCampSerializers(campscheduleObj,many=True)
                sectiondata=SubsectionMaster.objects.filter().exclude(name="SUPR")
                sectiondataserializer=SubsectionMasterSerializers(sectiondata,many=True)
                officials=User.objects.all()
                officialserializer=UserListSerializers(officials,many=True)
                group=DesignationHierarchy.objects.filter(Q(group__name = CAMP_OFFICER)|Q(group__name =CAMP_ASSISTANT)).all()
                
                queryset = CampRoleAllocation.objects.filter(camp_group__in=group).all()
                serializer = CampOfficialAllocationSerializers(queryset,many=True)
                return format_response(True,CAMP_OFFICIALS_ALLOCATION_SUCCESS_ADD_MSG,data={"desig":designationserializer.data ,"campname":campmasterserializer.data,"sectiondata":sectiondataserializer.data,"officials":officialserializer.data,"camp_officials_list":serializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_campofficials/add_officials.html') 
                # return HttpResponseRedirect(self.request.path_info)      
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,CAMP_OFFICALS_ALLOCATION_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class DesignationCheck(ListAPIView):
    def post(self,request):
        try:
            scheduleid = request.data["schedule_id"]
            desig = request.data["desig"]
            desigchck=CampRoleAllocation.objects.filter(camp_group__group__name=CAMP_OFFICER,camp_schedule=scheduleid).exists()
            return format_response(True,CAMP_OFFICIALS_ALLOCATION_SUCCESS_ADD_MSG,data={"desigchck":desigchck},status_code=status.HTTP_201_CREATED,template_name='camp_management/assign_campofficials/add_officials.html')  
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,CAMP_OFFICALS_ALLOCATION_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
# ----- Single fetch for camp officials ------------------#






class CampOfficialsEdit(ListAPIView):
    serializer_class = CampOfficialAllocationSerializers
    def get_object(self,pk):
        official = CampRoleAllocation.objects.get(pk=pk)
        return official
    def get(self,request):

        designation=Group.objects.all()
        designationserializer=GroupListSerializers(designation,many=True)
        campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
        campmasterserializer=CampMasterSerializers(campdata,many=True)
        officials=User.objects.all()
        officialserializer=UserListSerializers(officials,many=True)
        pk=request.GET.get('camp_pk')
        official = self.get_object(pk)
        serializer = CampOfficialAllocationSerializers(official)
        return format_response(True,CAMP_MASTER_FETCH_SUCCESS_MSG,data={"desig":designationserializer.data ,"campname":campmasterserializer.data,"officials":officialserializer.data,"camp_official_detail":serializer.data},status_code=status.HTTP_200_OK,template_name='fetchcampofficials.html')
class CampOfficialAllocationUpdate(ListAPIView):
    serializer_class = CampOfficialAllocationSerializers
    def get_object(self,pk):
        official = CampRoleAllocation.objects.get(pk=pk)
        return official
    
    def get(self,request,pk):
        try:
            official = self.get_object(pk)
            serializer = CampOfficialAllocationSerializers(official)
            Campofficial = CampRoleAllocation.objects.get(pk=pk)
            designation=Group.objects.filter(Q(name = CAMP_OFFICER)|Q(name =CAMP_ASSISTANT)).all()
            designationserializer=GroupListSerializers(designation,many=True)
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            campmasterserializer=CampMasterSerializers(campdata,many=True)
            sectiondata=SubsectionMaster.objects.filter().exclude(name="SUPR")
            sectiondataserializer=SubsectionMasterSerializers(sectiondata,many=True)
            # Campschdl = CampSchedule.objects.get(pk=pk)
            # subcampid=Campschdl.sub_camp.id
            # subcampobj=SubCampMaster.objects.filter(id=subcampid).first()
            # subcampobj=SubCampMaster.objects.filter(id=subcampid).first()
            officials=User.objects.all()
            officialserializer=UserListSerializers(officials,many=True)
            # group=DesignationHierarchy.objects.filter(group__name='Camp officer').filter(group__name='Camp assistant').all()
            # group=DesignationHierarchy.objects.filter(Q(group__name = CAMP_OFFICER)|Q(group__name =CAMP_ASSISTANT)).all()
            
            return format_response(True,CAMP_OFFICIALS_ALLOCATION_FETCH_SUCCESS_MSG,data={"camp":Campofficial.camp_schedule.sub_camp.camp.camp_name,"subcamp":Campofficial.camp_schedule.sub_camp.name,"campschedule":Campofficial.camp_schedule.camp_display_name,"sectiondata":sectiondataserializer.data,'campoffidata':serializer.data,'desginationz':designationserializer.data,"camp_rollallocation_id":pk,'campdata':campmasterserializer.data,'officials':officialserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/assign_campofficials/fetchcampofficials.html')
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,CAMPOFFICIAL_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def put(self,request,pk):
        try:
            updated_by = request.user
            updated_on = timezone.now()  
            userid = request.data["camp_user"]
            desigid = request.data["group_id"]
            designation=DesignationHierarchy.objects.filter(group_id=desigid).first()
            des=designation.id
            official = CampRoleAllocation.objects.filter(pk=pk).first()
            serializer = CampOfficialAllocationUpdateSerializers(official,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(updated_by=updated_by,updated_on=updated_on,camp_user_id=userid,camp_group_id=des) 
                messages.success(request,CAMP_OFFICIAL_ALLOCATION_UPDATE_SUCCESS_MSG)
                return format_response(True,CAMP_OFFICIAL_ALLOCATION_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
            else:
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,CAMPOFFICIAL_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
            
    def delete(self,request,pk):
        try:
            deleted_by=request.user
            camproleallocationObj = CampRoleAllocation.objects.get(pk=pk)
            group_id =camproleallocationObj.camp_group.group.id
            user = User.objects.get(id=camproleallocationObj.camp_user.id)
            group = Group.objects.get(id=group_id)
            # if group == (Q(name = CAMP_OFFICER)|Q(name =CAMP_ASSISTANT)):
            # print(group,"grp")
            user.groups.remove(group)
            camproleallocationObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
            # official = self.get_object(pk)
            # official.delete()
            return format_response(True,CAMPOFFICIAL_ALLOCATION_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
        except CampRoleAllocation.DoesNotExist:
            return format_response(False,CAMPOFFICIAL_ROLE_ALLOCATION_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#------------------------------------Camp official APIs end ------------------------------------------------------