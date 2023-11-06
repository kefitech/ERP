from util.models import (InformationTypeMaster,
                         Information,InformationUpload) 
import string
from datetime import date
from venv import create
from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings 
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import  *
from datetime import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
import json
import pandas
from rest_framework.parsers import MultiPartParser
import csv, io
from django.shortcuts import render
from django import forms
from django.contrib.auth.models import User,Group
# from .serializers import *
from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
from django.contrib import messages
from util.serializers import InformationSerializers
import tempfile
from util.file_storage import FileStorage
from django.conf import settings
import random


def save_info_upload(doc_file,upload_file):

    # fs = FileSystemStorage(location=f"pegado_portal/media/project_upload/{examcode}/{centercode}",base_url=f"media/project_upload/{examcode}/{centercode}")
    # name = fs.save(doc_file.name, doc_file)
    # urls = f"/{fs.url(name)}"
    # return urls
    # f, exam_code, bundle_code
    with tempfile.NamedTemporaryFile(dir="pegado/static") as temp_file:
        temp_file.write(doc_file.read())
        temp_file.seek(0)
        fs = FileStorage()
        file_type = upload_file
        print("file_type",file_type)
        file_path = (file_type + str(doc_file.name))
        logger.error(f"{file_path=}")
        destination = settings.FTP_BASE_FOLDER_SERVER + file_path
        logger.error(f"{destination=}")
        fs.put_file(temp_file.name, destination)

        print(f"{file_path=}")
    return file_path


class News(ListAPIView):
    def get(self, request):
        try:
            # categorytypes_obj = InformationTypeMaster.objects.all()
            # category_type = InformationSerializers(categorytypes_obj, many=True).data
            # print("category_type",category_type)
            return format_response(True,"success",data={},status_code=status.HTTP_201_CREATED,template_name='news.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='news.html')

    def post(self,request):
      try:
            pending_state = State.objects.get(id=PENDING_STATE)
            created_by=request.user
            created_on=timezone.now() 
            title = request.POST.get('title')
            content = request.POST.get('content')
            infotype=InformationTypeMaster.objects.get(title='News')
            newfile = request.FILES['files']

            if newfile.name.count(".") > 1:
                return format_response(False,"Avoid dots(.) from file name.",{},status_code=status.HTTP_400_BAD_REQUEST, template_name='news.html')

            fixed_digits = 10
            temp=random.randrange(1111111111, 9999999999, fixed_digits)
            newfile._name = str(temp) +"."+ newfile._name.split('.')[1]
            if newfile:
                file_type = "info_upload/News/" 
                print("file_type",file_type)
                info_url = save_info_upload(newfile,file_type)
            news_item = Information(title=title,content=content,informationtype=infotype,created_by=created_by,created_on=created_on,status=pending_state,start_date=date.today())
            news_item.save()
            print("date",news_item.start_date)
            news_item_id =news_item.id 
            info_uploads = InformationUpload(info_pdf_path=info_url,information_id=news_item,created_by=created_by,created_on=created_on,status=pending_state)
            info_uploads.save()
            return format_response(True,"success",status_code=status.HTTP_201_CREATED,template_name='news.html')

        
      except Exception as e:
        print("e",e)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
      


class Events(ListAPIView):
    def get(self, request):
        try:
            # categorytypes_obj = InformationTypeMaster.objects.all()
            # category_type = InformationSerializers(categorytypes_obj, many=True).data
            # print("category_type",category_type)
            return format_response(True,"success",data={},status_code=status.HTTP_201_CREATED,template_name='events.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='events.html')

    def post(self,request):
      try:
            pending_state = State.objects.get(id=PENDING_STATE)
            created_by=request.user
            created_on=timezone.now() 
            title = request.POST.get('title')
            content = request.POST.get('content')
            infotype=InformationTypeMaster.objects.get(title='Events')
            newfile = request.FILES['files']

            if newfile.name.count(".") > 1:
                return format_response(False,"Avoid dots(.) from file name.",{},status_code=status.HTTP_400_BAD_REQUEST, template_name='events.html')

            fixed_digits = 10
            temp=random.randrange(1111111111, 9999999999, fixed_digits)
            newfile._name = str(temp) +"."+ newfile._name.split('.')[1]
            if newfile:
                file_type = "info_upload/Events/" 
                info_url = save_info_upload(newfile,file_type)
            news_item = Information(title=title,content=content,informationtype=infotype,created_by=created_by,created_on=created_on,status=pending_state)
            news_item.save()
            news_item_id =news_item.id 
            info_uploads = InformationUpload(info_pdf_path=info_url,information_id=news_item,created_by=created_by,created_on=created_on,status=pending_state)
            info_uploads.save()
            return format_response(True,"success",status_code=status.HTTP_201_CREATED,template_name='events.html')

        
      except Exception as e:
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
      
class Notifications(ListAPIView):
    def get(self, request):
        try:
            # categorytypes_obj = InformationTypeMaster.objects.all()
            # category_type = InformationSerializers(categorytypes_obj, many=True).data
            # print("category_type",category_type)
            return format_response(True,"success",data={},status_code=status.HTTP_201_CREATED,template_name='notifications.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='notifications.html')

    def post(self,request):
      try:
            pending_state = State.objects.get(id=PENDING_STATE)
            created_by=request.user
            created_on=timezone.now() 
            title = request.POST.get('title')
            content = request.POST.get('content')
            infotype=InformationTypeMaster.objects.get(title='Notifications')
            newfile = request.FILES['files']

            if newfile.name.count(".") > 1:
                return format_response(False,"Avoid dots(.) from file name.",{},status_code=status.HTTP_400_BAD_REQUEST, template_name='notifications.html')

            fixed_digits = 10
            temp=random.randrange(1111111111, 9999999999, fixed_digits)
            newfile._name = str(temp) +"."+ newfile._name.split('.')[1]
            if newfile:
                file_type = "info_upload/Notifications/" 
                info_url = save_info_upload(newfile,file_type)
            news_item = Information(title=title,content=content,informationtype=infotype,created_by=created_by,created_on=created_on,status=pending_state)
            news_item.save()
            news_item_id =news_item.id 
            info_uploads = InformationUpload(info_pdf_path=info_url,information_id=news_item,created_by=created_by,created_on=created_on,status=pending_state)
            info_uploads.save()
            return format_response(True,"success",status_code=status.HTTP_201_CREATED,template_name='notifications.html')

        
      except Exception as e:
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
      

class Forms(ListAPIView):
    def get(self, request):
        try:
            # categorytypes_obj = InformationTypeMaster.objects.all()
            # category_type = InformationSerializers(categorytypes_obj, many=True).data
            # print("category_type",category_type)
            return format_response(True,"success",data={},status_code=status.HTTP_201_CREATED,template_name='forms.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='forms.html')

    def post(self,request):
      try:
            pending_state = State.objects.get(id=PENDING_STATE)
            created_by=request.user
            created_on=timezone.now() 
            title = request.POST.get('title')
            content = request.POST.get('content')
            infotype=InformationTypeMaster.objects.get(title='Forms')
            newfile = request.FILES['files']

            if newfile.name.count(".") > 1:
                return format_response(False,"Avoid dots(.) from file name.",{},status_code=status.HTTP_400_BAD_REQUEST, template_name='forms.html')

            fixed_digits = 10
            temp=random.randrange(1111111111, 9999999999, fixed_digits)
            newfile._name = str(temp) +"."+ newfile._name.split('.')[1]
            if newfile:
                file_type = "info_upload/Forms/" 
                info_url = save_info_upload(newfile,file_type)
            news_item = Information(title=title,content=content,informationtype=infotype,created_by=created_by,created_on=created_on,status=pending_state)
            news_item.save()
            news_item_id =news_item.id 
            info_uploads = InformationUpload(info_pdf_path=info_url,information_id=news_item,created_by=created_by,created_on=created_on,status=pending_state)
            info_uploads.save()
            return format_response(True,"success",status_code=status.HTTP_201_CREATED,template_name='forms.html')

        
      except Exception as e:
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
      
class Pressreleases(ListAPIView):
    def get(self, request):
        try:
            # categorytypes_obj = InformationTypeMaster.objects.all()
            # category_type = InformationSerializers(categorytypes_obj, many=True).data
            # print("category_type",category_type)
            return format_response(True,"success",data={},status_code=status.HTTP_201_CREATED,template_name='pressreleases.html')
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='pressreleases.html')

    def post(self,request):
      try:
            pending_state = State.objects.get(id=PENDING_STATE)
            created_by=request.user
            created_on=timezone.now() 
            title = request.POST.get('title')
            content = request.POST.get('content')
            infotype=InformationTypeMaster.objects.get(title='Pressreleases')
            newfile = request.FILES['files']

            if newfile.name.count(".") > 1:
                return format_response(False,"Avoid dots(.) from file name.",{},status_code=status.HTTP_400_BAD_REQUEST, template_name='pressreleases.html')

            fixed_digits = 10
            temp=random.randrange(1111111111, 9999999999, fixed_digits)
            newfile._name = str(temp) +"."+ newfile._name.split('.')[1]
            if newfile:
                file_type = "info_upload/Pressreleases/" 
                info_url = save_info_upload(newfile,file_type)
            news_item = Information(title=title,content=content,informationtype=infotype,created_by=created_by,created_on=created_on,status=pending_state)
            news_item.save()
            news_item_id =news_item.id 
            info_uploads = InformationUpload(info_pdf_path=info_url,information_id=news_item,created_by=created_by,created_on=created_on,status=pending_state)
            info_uploads.save()
            return format_response(True,"success",status_code=status.HTTP_201_CREATED,template_name='pressreleases.html')

        
      except Exception as e:
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)