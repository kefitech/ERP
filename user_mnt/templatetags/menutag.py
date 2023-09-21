from django import template
from django.urls import reverse
from user_mnt.dashboard import Dashboard as dashboard_view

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

@cached(cache=cache)
def get_menu(username):
    user = User.objects.get(username=username)
    # permission=MenuPermissionMapper.objects.select_related("menu","auth_permission","auth_permission__group__user","auth_permission__user","auth_permission__user__username","auth_permission__group__user__username",).filter(Q(auth_permission__user__username=username)| Q(auth_permission__group__user__username=username),status_id__in=[1]).all().values('menu_id','menu__title','menu__redirect_url','menu__icon','menu__menu_order','menu__parent','auth_permission')
    permission=MenuPermissionMapper.objects.select_related("menu","auth_permission").prefetch_related("menu__parent").filter(Q(auth_permission__user=user)| Q(auth_permission__group__user=user),status_id__in=[1],menu__menu_type__code__in=[101,102]).all()
    permission_data=MenuPermissionMapperSerializer(permission,many=True)
    data=permission_data.data
    # second_time=datetime.now()
    # final_time=second_time-first_time
    # print("finaltime",final_time)
    menus=[x.get('main_menu') for x in data if x.get('main_menu')!=None]
    menus+=list(filter(lambda x:x.pop('main_menu')==None,data))
    menus=[dict(tupleized) for tupleized in set(tuple(item.items()) for item in menus)]
    return menus,data




register = template.Library()
@cached(cache=cache)
@register.inclusion_tag('side-menu.html')
def menu_bar(username, path):
    try:
        # st_time=datetime.now()
        menus,data=get_menu(username)
        # en_time=datetime.now()
        # print(en_time-st_time)
     
        
        for menu in menus:
            if 'parent' in menu:
                menu.pop('parent')
            id=menu.get("id")
            sub_menu=list(filter(lambda x:x.get('parent')==id,data))
            sub_menu=[dict(tupleized) for tupleized in set(tuple(item.items()) for item in sub_menu)]
            sub_menu.sort(key=lambda x:int(x.get('menu_order')))
            menu['is_active']="False"
            menu['sub_menu']=sub_menu
            menu['active_menu'] = False
            if menu['redirect_url'] == '-1':
                for smenu in menu['sub_menu']:
                    smenu['active_menu'] = False
                    if path == reverse(smenu['redirect_url']):
                        menu['active_menu'] = True
                        smenu['active_menu'] = True

            else:
                if path == reverse(menu['redirect_url']):
                    menu['active_menu'] = True
  
        menus.sort(key=lambda x:int(x.get('menu_order')))

        return {"menu_details":menus}

    except Exception as e:
        logger.error(e,exc_info=True)
        return None