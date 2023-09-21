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

from cachetools import cached, TTLCache
cache = TTLCache(maxsize = 128, ttl = 86400)
from django.core.management.base import BaseCommand

#===========================================================================#
#                          DASHBOARD API STARTS                             #
#===========================================================================#

@cached(cache=cache)
def get_user_menus(user):
    # permission_data=user.get_all_permissions()
    
    # permission=MenuPermissionMapper.objects.select_related("menu","auth_permission","auth_permission__group__user","auth_permission__user").filter(Q(auth_permission__user=user)| Q(auth_permission__group__user=user)).all().values('menu_id','menu__title','menu__redirect_url','menu__icon','menu__menu_order','menu__parent','auth_permission')
    permission=MenuPermissionMapper.objects.select_related("menu","auth_permission").prefetch_related("menu__parent").filter(Q(auth_permission__user=user)| Q(auth_permission__group__user=user)).all()
    permission_data=MenuPermissionMapperSerializer(permission,many=True)
    data=permission_data.data
    menus=[x.get('main_menu') for x in data if x.get('main_menu')!=None]
    menus+=list(filter(lambda x:x.pop('main_menu')==None,data))
    menus=[dict(tupleized) for tupleized in set(tuple(item.items()) for item in menus)]
    
    for menu in menus:
        if 'parent' in menu:
            menu.pop('parent')
        id=menu.get("id")
        sub_menu=list(filter(lambda x:x.get('parent')==id,data))
        sub_menu=[dict(tupleized) for tupleized in set(tuple(item.items()) for item in sub_menu)]
        sub_menu.sort(key=lambda x:int(x.get('menu_order')))
        menu['is_active']="False"
        menu['sub_menu']=sub_menu
        
    menus.sort(key=lambda x:int(x.get('menu_order')))

    return format_response(True,"Menus successfully fetched",data={"menu_details":menus},status_code=status.HTTP_200_OK,template_name='exam.html')
class Dashboard(ListAPIView):
    
    def get(self,request):
        try:
            user =request.user
            return get_user_menus(user)
         
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#===========================================================================#
#                          DASHBOARD API ENDS                              #
#===========================================================================#
class Cache_clear(ListAPIView):
    def get(self,request):
        cache.clear()
        return HttpResponse("success")