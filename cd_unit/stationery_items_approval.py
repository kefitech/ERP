from re import template
from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth       
from django.shortcuts import render,redirect
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
from iteration_utilities import unique_everseen #for remove dict
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth
from datetime import datetime
from river.utils.exceptions import RiverException  
from rest_framework.generics import ListAPIView
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.pagination import *
import ast
from .serializers import *
from iteration_utilities import unique_everseen
import logging,traceback
logger=logging.getLogger(__name__)

class StationeryReqList(ListAPIView): 
    def get(self,request):
        try:
            items=StationeryRequestItem.objects.all()
            # print("items",items)
            item_details_list = []

        # Iterate over each StationeryRequestItem
            for request_item in items:
                temp_dict={}
                temp_dict['id'] = request_item.id
                temp_dict['request_date'] = request_item.stationery_request.request_date
                temp_dict['college'] = request_item.stationery_request.college.name
                temp_dict['collegecode'] = request_item.stationery_request.college.code
                temp_dict['category'] = request_item.stationery_item.name
                temp_dict['unit'] = request_item.stationery_item.unit
                temp_dict['input_quantity'] = request_item.quantity
                temp_dict['status'] = request_item.status

                item_details_list.append(temp_dict)

            print("item_details_list",item_details_list)
            # Create the 'data' dictionary to be passed to the template
            data = {
                    'item_details_list': item_details_list
                }
            
            # print("--------------DATA-----------\n",data)
            item_details_list = data['item_details_list']

            return format_response(True,FETCH_SUCCESS_MSG,data = {
                    'item_details_list': item_details_list
                },status_code=status.HTTP_200_OK,template_name='stationery_approval/stationeryItems_approval.html')
        except Exception as e:
            
            return format_response(False,INTERNAL_SERVER_ERROR,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='stationery_approval/stationeryItems_approval.html')
        
    
    def post(self, request):
        try:    
            
    
            stationeryApprovalObj=StationeryRequestItem.objects.filter(id=request.data.get("id")).first()
            # print('!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n')
            # print("stationeryApprovalObj",stationeryApprovalObj)


            # Check if the item has already been accepted
            if stationeryApprovalObj.status.id == ACCEPTED:
                return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='stationery_approval/stationeryItems_approval.html')

            accepted_state = State.objects.get(id=ACCEPTED)
            # print("accepted_state",accepted_state)
            stationeryApprovalObj.status = accepted_state
           
            stationeryApprovalObj.updated_by = request.user
            stationeryApprovalObj.updated_on = dt.now()
            stationeryApprovalObj.save()
                     
            return format_response(True, FETCH_SUCCESS_MSG, data={},status_code=status.HTTP_201_CREATED, template_name='stationery_approval/stationeryItems_approval.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='stationery_approval/stationeryItems_approval.html')



class DispatchedStationeryReqList(ListAPIView): 
   def post(self, request):
        try:    
            
            stationeryApprovalObj=StationeryRequestItem.objects.filter(id=request.data.get("id")).first()
            # Check if the item has already been dispatched
            if stationeryApprovalObj.status.id == DISPATCHED:
                return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='stationery_approval/stationeryItems_approval.html')
            
            if stationeryApprovalObj.status.id == ACCEPTED:

                dispatched_state = State.objects.get(id=DISPATCHED)
                # print("dispatched_state",dispatched_state)
                stationeryApprovalObj.status = dispatched_state
            
                stationeryApprovalObj.updated_by = request.user
                stationeryApprovalObj.updated_on = dt.now()
            stationeryApprovalObj.save()
            y=False
            if stationeryApprovalObj.status == dispatched_state:
                y=True

            return format_response(True, FETCH_SUCCESS_MSG, data={'state':y},status_code=status.HTTP_201_CREATED, template_name='stationery_approval/stationeryItems_approval.html')
            #  if stationeryApprovalObj.status.id == DISPATCHED and stationeryApprovalObj.status.id == ACCEPTED:
            #     return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='stationery_approval/stationeryItems_approval.html')
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(False,BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_400_BAD_REQUEST, template_name='stationery_approval/stationeryItems_approval.html')


  