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

class ArticleRequest(ListAPIView):    
    def get(self,request):
        article=ArticleRequestCollege.objects.all()
        print(article)
        articlerequestcollegeObj = ArticleRequestCollegeSerializer(article,many=True)
        articletype=ArticleMaster.objects.all()
        articletypeserializer=ArticleMasterSerializers(articletype,many=True)
        prioritytype=PriorityMaster.objects.all() 
        prioritytypeserializer=PriorityMasterSerializer(prioritytype,many=True)       
        return format_response(True,ARTICLE_REQUEST_FETCH_SUCCESS_MSG,data={"articlenames":articletypeserializer.data,"prioritytype":prioritytypeserializer.data},status_code=status.HTTP_200_OK,template_name='article_management/articlerequest.html')      
    def post(self,request):
        try:
            articlerequestcollegeObj = ArticleRequestCollegeSerializer(data=request.data,context={'request':request})
            if articlerequestcollegeObj.is_valid(raise_exception=True):
                articlerequestcollegeObj.save()
                return format_response(True,ARTICLE_REQUEST_MSG,{},status_code=status.HTTP_200_OK,template_name='article_management/article_manage.html')
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='article_management/article_manage.html')