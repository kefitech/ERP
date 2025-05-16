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
from django.contrib import auth
from django.contrib.auth.models import User,Group
from django.http import HttpResponseRedirect
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from river.utils.exceptions import (
    RiverException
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
#===========================Sub Camp Master begins =========================================================================================#
class SubCampMasterManagement(ListAPIView):
    def get(self,request,format=None,*args,**kwargs):
        try:
            subcampdata=SubCampMaster.objects.filter(status=State.objects.get(label=PENDING))
            Subcampserializer=SubCampMasterSerializers(subcampdata,many=True)
            campdata=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE))
            Campserializers=CampMasterSerializers(campdata,many=True)
            dist=District.objects.all()
            campdistrict=DistrictSerializers(dist,many=True)
            return format_response(True,SUB_CAMP_MASTER_FETCH_SUCCESS_MSG,data={"subcamps":Subcampserializer.data,"Maincampdatas":Campserializers.data,"district":campdistrict.data},template_name='camp_management/subcamp-master/addsubcampmaster.html') #
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    def post(self,request):
        try:
            created_by = request.user
            subcamp = SubCampMasterSerializers(data=request.data)
            if subcamp.is_valid(raise_exception=True):
                subcampdata=SubCampMaster.objects.all()
                Subcampserializer=SubCampMasterSerializers(subcampdata,many=True)
                campdata=CampMaster.objects.all()
                Campserializers=CampMasterSerializers(campdata,many=True)
                dist=District.objects.all()
                campdistrict=DistrictSerializers(dist,many=True)
                statusObj=State.objects.filter(label=PENDING).first()
                statusid=statusObj.id
                subcampdata=SubCampMaster.objects.last()
                if subcampdata == None:
                    sbcode=str(100)
                else:
                    sub_code =subcampdata.code
                    code = str(sub_code) 
                    sbcode = int(code) + 1
                details=subcamp.save(created_by=created_by,status_id=statusid,code=sbcode)
                subcamp_id=details.id
                sub_camp_data = SubCampMaster.objects.filter(id=subcamp_id).first()
                district = request.data['district']
                dist = District.objects.filter(id=district).first()
                province = Province.objects.filter(id=dist.province.id).first()
                county = Country.objects.filter(id=province.country.id).first()
                addr_type = AddressTypeMaster.objects.filter(title=PERMANENT).first()
                subcampaddr=SubCampMasterAddressSerializers(data=request.data)
                if subcampaddr.is_valid(raise_exception=True):
                    subcampaddr.save(created_by=created_by,status_id=statusid,sub_camp=sub_camp_data,district=dist,address_type=addr_type,province=province,country=county)
                messages.success(request,SUB_CAMP_MASTER_SUCCESS_ADD_MSG)
                return format_response(True,SUB_CAMP_MASTER_SUCCESS_ADD_MSG,data={"Maincampdatas":Campserializers.data,"district":campdistrict.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/subcamp-master/addsubcampmaster.html')  #
        except ValidationError as err:
            logger.error(err,exc_info=True)
            return format_response(False,SUB_CAMP_MASTER_EXISTS,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/subcamp-master/addsubcampmaster.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/subcamp-master/addsubcampmaster.html')
class SubCampMasterUpdate(ListAPIView):
    serializer_class = SubCampMasterSerializers
    def get_object(self,pk):
        subcamp = SubCampMaster.objects.get(pk=pk)
        return subcamp
    
    def get(self,request,pk):
        try:
            subcamp = self.get_object(pk)
            subcampserializer = SubCampMasterSerializers(subcamp)
            subcampaddr = SubCampMasterAddress.objects.filter(sub_camp=pk)
            subcampaddrserializer = SubCampAddrSerializers(subcampaddr,many=True)
            serializer_data=subcampserializer.data
            campdata=CampMaster.objects.all()
            dist=District.objects.all()
            return format_response(True,SUB_CAMP_MASTER_FETCH_SUCCESS_MSG,data={'subcampdata':serializer_data,'campdata':campdata,'district':dist,'subcampaddr':subcampaddrserializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/subcamp-master/fetchsubcamp.html')
        except CampMaster.DoesNotExist:
            return format_response(False,SUB_CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def put(self,request,pk):
        try:
            
            updated_by = request.user
            updated_on = timezone.now()  
            subcamp = SubCampMaster.objects.filter(pk=pk).first()
            serializer = SubCampMasterSerializers(subcamp,data=request.data)
            subcampaddr_data = SubCampMasterAddress.objects.filter(sub_camp=pk).first()
            subcampaddressdataserializer =SubCampMasterAddressSerializers(subcampaddr_data,data=request.data)
            
            if serializer.is_valid(raise_exception=True):
                serializer.save(updated_by=updated_by,updated_on=updated_on) 
                district = request.data['district']
                dist = District.objects.filter(id=district).first()
                if subcampaddressdataserializer.is_valid(raise_exception=True):
                    subcampaddressdataserializer.save(updated_by=updated_by,updated_on=updated_on,district=dist)

                messages.success(request,SUB_CAMP_MASTER_UPDATE_SUCCESS_MSG)
                return format_response(True,SUB_CAMP_MASTER_UPDATE_SUCCESS_MSG,serializer.data,status_code=status.HTTP_202_ACCEPTED)
            else:
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status=status.HTTP_400_BAD_REQUEST,template_name='camp_management/subcamp-master/fetchsubcamp.html')
        except SubCampMaster.DoesNotExist:
            return format_response(False,SUB_CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/subcamp-master/fetchsubcamp.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/subcamp-master/sub_camp_master.html')
            
    def delete(self,request,pk):
            try:
                deleted_by=request.user
                subcampmasterObj = SubCampMaster.objects.get(pk=pk)
                comment = request.data["comments"]
                updated_on = timezone.now()
                serializer = SubCampMasterApprovalSerializers(subcampmasterObj,data=request.data)
                if serializer.is_valid(raise_exception=True):
                    serializer.save(comments=comment,updated_by=deleted_by,updated_on=updated_on)
                subcampmasterObj.river.status.approve(as_user=request.user,next_state=State.objects.get(label=DELETE))
                return format_response(True,SUB_CAMP_MASTER_DELETE_MSG,{},status_code=status.HTTP_202_ACCEPTED)
            except SubCampMaster.DoesNotExist:
                return format_response(False,SUB_CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
#===========================Sub Camp Master ends=========================================================================================#       


#----------------------------------------SubCampMasterApproval---------------------------------------------------------------------------------------------------------------------------------          

class SubCampMasterApprovalDataListing(ListAPIView):
    def get(self,request,pk=id):
        try:
            user = request.user.id
            userid = User.objects.get(pk=user)
            user_designation = Group.objects.filter(user=userid).first()
            designation = str(user_designation)
            districtdata = District.objects.all()
            district_serializer =DistrictSerializers(districtdata, many = True ) 
            SubCampMasterFilterobj = SubCampMaster.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()
            serializer = SubCampMasterApprovalDataSerializers(SubCampMasterFilterobj,many=True)
            return format_response(True,SUB_CAMP_MASTER_FETCH_SUCCESS_MSG,data={"district":district_serializer.data,"campmasterdata":serializer.data,"deignation":designation},status_code=status.HTTP_200_OK,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
        except CampMaster.DoesNotExist:
            return format_response(False,SUB_CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')

class SubCampMasterObjectData(ListAPIView):
    serializer_class = SubCampSerializers
    def get_object(self,pk):
        camp = SubCampMaster.objects.get(pk=pk)
        return camp    
    def get(self,request,pk):
        try:
            camp = self.get_object(pk)
            campserializer = SubCampSerializers(camp)
            new_record= SubCampMaster.history.filter(id=pk).all()       
            serializer= SubCampHistorySerializer(new_record,many=True)
            return format_response(True,SUB_CAMP_MASTER_FETCH_SUCCESS_MSG,data={"campdata":campserializer.data,"historydata":serializer.data},status_code=status.HTTP_200_OK,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
        except CampMaster.DoesNotExist:
            return format_response(False,SUB_CAMP_MASTER_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')

class SubCampMasterApproval(ListAPIView):
    def post(self,request):       
        try:
            approved_by = request.user
            campID=request.data["campid"]
            rervertstat=request.data["approvaloption"]
            comment = request.data["comments"]
            updated_on = timezone.now()
            camp = SubCampMaster.objects.get(pk=campID)
            serializer = SubCampMasterApprovalSerializers(camp,data=request.data)
            if serializer.is_valid(raise_exception=True):
                serializer.save(comments=comment,updated_by=approved_by,updated_on=updated_on)
            stat = str(camp.status)              
            # if rervertstat == TRUE  and stat ==APPROVED :
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,SUB_CAMP_MASTER_APPROVEL_SUCCESS_MSG) 
            if rervertstat == TRUE and stat  == PENDING:
                try:
                    camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
                    camp.refresh_from_db()  
                    messages.success(request,SUB_CAMP_MASTER_APPROVEL_SUCCESS_MSG)                 
                except RiverException as e:
                    if camp.status.label == "PENDING":
                        active_state = State.objects.get(pk=1)  
                        camp.status = active_state 
                        camp.save()
                        messages.success(request,SUB_CAMP_MASTER_APPROVEL_SUCCESS_MSG)             
            # if rervertstat == TRUE and stat  == PENDING:
            #     camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=ACTIVE))
            #     messages.success(request,SUB_CAMP_MASTER_APPROVEL_SUCCESS_MSG) 
            else: 
                camp.river.status.approve(as_user=approved_by, next_state=State.objects.get(label=REVERT))
                messages.success(request,SUB_CAMP_MASTER_REVERT_SUCCESS_MSG) 
            districtdata = District.objects.all()
            district_serializer =DistrictSerializers(districtdata, many = True ) 
            SubCampMasterFilterobj = SubCampMaster.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()
            serializer = SubCampMasterApprovalDataSerializers(SubCampMasterFilterobj,many=True)
            return format_response(True,SUB_CAMP_MASTER_APPROVEL_SUCCESS_MSG,data={"district":district_serializer.data,"campmasterdata":serializer.data},status_code=status.HTTP_201_CREATED,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
        except RiverException as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='camp_management/subcamp-master/subcamp_addition_approval.html')
class SubCampMasterApprovalData(ListAPIView):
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
            # f,g = date_sr               
            queryset = SubCampMaster.objects.filter(~Q(status=State.objects.get(label=DELETE))).all()         
            for n in sr:
                query=n
                if query!=ZERO:
                        queryset=queryset.filter(
                            Q(district__title__icontains=query)|
                            Q(status__label__icontains=query)                             
                        ).distinct()
            # if f and g :
            #     queryset=queryset.filter(
            #              Q(created_on__date__range=(f,g))
            #         ).distinct()
            queryset=self.filter_queryset(queryset) 
            filter_data =SubCampMasterFilterSerializers(queryset,many=True)
            return format_response(True,SUB_CAMP_MASTER_FETCH_SUCCESS_MSG,data={"campmasterdata":filter_data.data,"deignation":designation,"district":district_serializer.data},status_code=status.HTTP_200_OK,template_name="camp_management/subcamp-master/subcamp_addition_approval.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="camp_management/subcamp-master/subcamp_addition_approval.html")
