
from django.shortcuts import render
from util.models import *
from django.shortcuts import redirect, render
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
from river.utils.exceptions import RiverException  
from rest_framework import permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)


# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
from django.core.files.storage import FileSystemStorage
import os



def qp_uploads(doc_file,file_name): #FOR FILE UPLOAD
    
    fs = FileSystemStorage(location=f"pre_exam/exam_notification",base_url=f"pre_exam/exam_notification")
    name = fs.save(doc_file.name, doc_file)
    urls = f"/{fs.url(name)}"
    return urls


class ExamNotification(ListAPIView):
    serializer_class = ExamNotificationListSerailizer
    pagination_class = LimitPagination
    
    def get(self,request):
        states=[ACTIVE_STATE,PENDING_STATE]
        queryset = ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=states)[:10]
        staffbase=StaffBase.objects.filter(user=request.user).first()           
        staffsection=StaffSection.objects.filter(staff=staffbase)        
        subsection=[]
        for  subsect in staffsection:
            subsection.append(subsect.sub_section)            
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')        
        prgm_type=[]
        prgm_grp=[]
        prgm_class=[]
        for subsectprg in subsectionprg:
            if subsectprg.programme.programme_type not in prgm_type:
                prgm_type.append(subsectprg.programme.programme_type)
            if subsectprg.programme.programme_group not in prgm_grp:
                prgm_grp.append(subsectprg.programme.programme_group)
            if subsectprg.programme.programme_class not in prgm_class:
                prgm_class.append(subsectprg.programme.programme_class)

        programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
        programmegroups = ProgrammeGroupMasterSerializers(prgm_grp,many=True)
        programmeclasss = ProgrammeClassMasterSerializers(prgm_class,many=True)
        data=self.paginate_queryset(queryset)
        serializer=self.serializer_class(data,many=True)
        return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'notification':serializer.data,'programmegroups': programmegroups.data,'programmetypes': programmetypes.data,'programmeclasss': programmeclasss.data},status_code=status.HTTP_200_OK, template_name='exam-notification/notification.html')

    def post(self,request):
    
        try:
        
            user =request.user
            created_by =user
            stateid=State.objects.filter(label="PENDING").first()
            programmegroups = ProgrammeGroupMaster.objects.all()
            programmetypes = ProgrammeTypeMaster.objects.all()
            programmeclasss = ProgrammeClassMaster.objects.all()                
            file_names = request.data["notification_url"]  
            strt_file =   str(file_names)       
            # file_list = request.FILES["notification_url"]
            file_list = request.FILES["notification_url"]
            
            qnpaper_url = qp_uploads(file_list,file_names)
            programme=request.data.get('programme')
            semester=request.data.get('semester')
            attendence_lastdate=request.data.get('attendence_date')
            notif_date=request.data.get('date')


            notification = ExamNotificationSerializer(data=request.data)
            notification_mapper = ExamNotificationMapperSerializer(data=request.data)
            if notification.is_valid(raise_exception=True):                
                if notification_mapper.is_valid(raise_exception=True):
                    
                    notif = notification.save(created_by=created_by,status=stateid,notification_url=strt_file,comments="Notification added")
                    notification_mapper.save(created_by=created_by,notification=notif,status=stateid,comments="Notification added")
                    messages.success(request,"notification added")    
            states=[ACTIVE_STATE,PENDING_STATE]
            queryset = ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=states).order_by('-id')[:10][::-1]
            data=self.paginate_queryset(queryset)       
            serializer=self.serializer_class(data,many=True)
            prgm_semeter=ProgrammeSemester.objects.filter(programme=programme,semester=semester).first()
            collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter)
            collegebatchprgid=[]
            for prgsem in collegebatchprgsem:
                collegebatchprgid.append(prgsem.college_batch_prgm_id)
            for collprg in collegebatchprgid:
                add_attendence_dates=AttendanceUpload(colg_batch_prgm_id=collprg,prgm_semester=prgm_semeter,start_date=notif_date,end_date=attendence_lastdate,created_by=created_by,status_id=PENDING_STATE)
                add_attendence_dates.save()
            return format_response(True,EAXM_NOT_SUCESS_ADD_MSG,data={'notification':serializer.data,'programmegroups':programmegroups,'programmetypes': programmetypes,'programmeclasss': programmeclasss},status_code=status.HTTP_201_CREATED,template_name="exam-notification/notification.html") 

        except ValidationError as err:
            logger.error(err,exc_info=True)
            er = err.__dict__
            return format_response(False,er,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="exam-notification/notification.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class FileViewApi(ListAPIView):#FOR FILE VIEW
    def get(self,request,pk):
        
        exam_notif = ExaminationNotification.objects.filter(pk=pk).first()
        notification_url = exam_notif.notification_url
        
        fh = open("pre_exam/exam_notification/" + notification_url)
        
        file_path = os.path.join("pre_exam/exam_notification/" + notification_url)
        
        filename = file_path
        with open(filename,'rb') as fhh:
            
            response = HttpResponse(fhh.read(), content_type='application/pdf')
           
            response['Content-Disposition'] = 'inline;filename='+os.path.basename(file_path)
            return response
        

class Programmeselect(ListAPIView):
    def get(self, request):

        programmegroup_id = int(request.GET.get('programmegroup_id'))
        programmetype_id = int(request.GET.get('programmetype_id'))
        programmeclass_id = int(request.GET.get('programmeclass_id'))
        programmes = Programme.objects.all().filter(programme_group=programmegroup_id,programme_type=programmetype_id,programme_class=programmeclass_id)
        staffbase=StaffBase.objects.filter(user=request.user).first()
        staffsection=StaffSection.objects.filter(staff=staffbase)
        subsection=[]
        for  subsect in staffsection:
            subsection.append(subsect.sub_section)
        subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_class=programmeclass_id,programme__programme_type=programmetype_id,programme__programme_group=programmegroup_id).order_by('-programme__title')
        prgm=[]
        for subsectprg in subsectionprg:
            if subsectprg.programme not in prgm:
                prgm.append(subsectprg.programme)

        return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={'programmes':prgm },status_code=status.HTTP_200_OK, template_name='exam-notification/programmes.html')

class Schemeselect(ListAPIView):
    def get(self, request):
        programme_id = request.GET.get('programme_id')
        sch_list=[]
        unischeme=UniversityRegulationSchemeProgramme.objects.filter(programme=programme_id)
        for scheme in unischeme:
            sch = SchemeMaster.objects.filter(id=scheme.scheme_id).all()
            for sch in sch:
                sch_list.append(sch)
        return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'programmeid':programme_id,'scheme':sch_list},status_code=status.HTTP_200_OK, template_name='exam-notification/scheme.html')    

class Semesterselect(ListAPIView):
    def get(self, request):
        programme_id = request.GET.get('programme_id')
        scheme_id = request.GET.get('scheme_id')
        sem_list=[]
        sem=ProgrammeSemester.objects.filter(programme=programme_id)
        for sem in sem:
            semester=SemesterMaster.objects.filter(id=sem.semester_id)
            for semester in semester:
                sem_list.append(semester)
        return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'schemeid':scheme_id,'programmeid':programme_id,'semesters':sem_list},status_code=status.HTTP_200_OK, template_name='exam-notification/semester.html')    

class Existancecheck(ListAPIView):
    def get(self,request):
        programme = request.GET.get('programme_id')
        semester = request.GET.get('semester_id')
        states=[ACTIVE_STATE,PENDING_STATE]
        examnot=ExaminationNotificationProgrammeMapper.objects.filter(programme=programme,semester=semester,status_id__in=states).first()
        if examnot!=None:
            flag=True
        else:
            flag=False
        return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'flag':flag},status_code=status.HTTP_200_OK, template_name='exam-notification/scheme.html')    



class Isstaff(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user and request.user.groups.filter(name='staff'):
            return True
        return False



            
class NotificationrApproval(ListAPIView):
    
    queryset = ExaminationNotificationProgrammeMapper.objects.all()
    serializer_class = ExamNotificationviewSerailizer
    pagination_class = LimitPagination
    permission_classes=(Isstaff,)


    def post(self,request):

        approved_by=request.user
        
        try:
            id = int(request.POST.get('noti_id'))
            nextstate_id = int(request.POST.get('status'))
            not_obj = ExaminationNotification.objects.get(id=id)
            stat = str(not_obj.status)
            next_status=State.objects.filter(id=nextstate_id).first()
            notif=ExaminationNotification.objects.filter(id=id).first()
            notif.river.status.approve(as_user=approved_by,next_state=next_status)
            notifmap=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            notifmap.river.status.approve(as_user=approved_by,next_state=next_status)
            if nextstate_id==6:
                return format_response(True,NOT_DEL_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='exam-notification/notification.html')
            else:
                return format_response(True,NOT_APP_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='exam-notification/notification.html')

        except RiverException as e:
            logger.error(e,exc_info=True)
            error_msg = e.args[0]
            return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



class ExamNotificationrApproval(ListAPIView):
    
    queryset = ExaminationNotificationProgrammeMapper.objects.all()
    serializer_class = ExamNotificationviewSerailizer
    pagination_class = LimitPagination
    
    def post(self,request):

        notification = ExaminationNotification.objects.all()
        approved_by=request.user
        
        try:

            id = int(request.POST.get('noti_id'))
            text=request.POST.get('text')
            updated_by=request.user
            updated_on=timezone.now()
            not_obj = ExaminationNotification.objects.get(id=id)
            stat = str(not_obj.status)
            next_status=State.objects.filter(label="ACTIVE").first()
            notif=ExaminationNotification.objects.filter(id=id).first()
            notif.river.status.approve(as_user=approved_by,next_state=next_status)
            notifmap=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            notifmap.river.status.approve(as_user=approved_by,next_state=next_status)
            ExaminationNotification.objects.filter(id=id).update(comments=text,updated_by=updated_by,updated_on=updated_on)
            ExaminationNotificationProgrammeMapper.objects.filter(notification=id).update(comments=text,updated_by=updated_by,updated_on=updated_on) 
            examnotification=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            prgm_semeter=ProgrammeSemester.objects.filter(programme=examnotification.programme,semester=examnotification.semester).first()
            collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter)
            for collprg in collegebatchprgsem:
                attendence_upload=AttendanceUpload.objects.filter(colg_batch_prgm=collprg.college_batch_prgm_id,status_id=PENDING_STATE).first()
                attendence_upload.river.status.approve(as_user=approved_by,next_state=next_status)

           
            return format_response(True,NOT_APP_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='exam-notification/notification.html')

        except RiverException as e:
            logger.error(e,exc_info=True)
            error_msg = e.args[0]
            return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')


class ExamNotificationrDelete(ListAPIView):
    
    queryset = ExaminationNotificationProgrammeMapper.objects.all()
    serializer_class = ExamNotificationviewSerailizer
    pagination_class = LimitPagination
    

    def post(self,request):
        notification = ExaminationNotification.objects.all()
        approved_by=request.user
        updated_by = request.user
        updated_on = timezone.now()        
        try:
           
            id = int(request.POST.get('noti_id'))
            text=request.POST.get('text')
            next_status=State.objects.filter(label="DELETE").first()
            not_obj = ExaminationNotification.objects.get(id=id)
            stat = str(not_obj.status)
            notif=ExaminationNotification.objects.filter(id=id).first()
            notif.river.status.approve(as_user=approved_by,next_state=next_status)
            notifmap=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            notifmap.river.status.approve(as_user=approved_by,next_state=next_status)        
            ExaminationNotification.objects.filter(id=id).update(comments=text,updated_by=updated_by,updated_on=updated_on)
            ExaminationNotificationProgrammeMapper.objects.filter(notification=id).update(comments=text,updated_by=updated_by,updated_on=updated_on)  
            examnotification=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            prgm_semeter=ProgrammeSemester.objects.filter(programme=examnotification.programme,semester=examnotification.semester).first()
            collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter)
            for collprg in collegebatchprgsem:
                attendence_upload_date=AttendanceUpload.objects.filter(colg_batch_prgm=collprg.college_batch_prgm_id,status_id=PENDING_STATE).first()
                attendence_upload_date.river.status.approve(as_user=approved_by,next_state=next_status)


            return format_response(True,NOT_DEL_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='exam-notification/notification.html')

        except RiverException as e:
            logger.error(e,exc_info=True)
            error_msg = e.args[0]
            return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')



class ExamNotificationUpdate(ListAPIView):
    
    def get(self,request,pk): #getting the data from the table
        noti=ExaminationNotification.objects.filter(id=pk)
        notimap=ExaminationNotificationProgrammeMapper.objects.filter(notification=pk)
        notimaper=ExaminationNotificationProgrammeMapper.objects.filter(notification=pk).first()
        program=Programme.objects.filter(programme_group=notimaper.programme.programme_group_id,programme_type=notimaper.programme.programme_type_id,programme_class=notimaper.programme.programme_class_id)
        sem_list=[]
        sem=ProgrammeSemester.objects.filter(programme=notimaper.programme_id)
        for sem in sem:
            semester=SemesterMaster.objects.filter(id=sem.semester_id)
            for semester in semester:
                sem_list.append(semester)

        sch_list=[]
        unischeme=UniversityRegulationSchemeProgramme.objects.filter(programme=notimaper.programme_id)
        for scheme in unischeme:

            sch = SchemeMaster.objects.filter(id=scheme.scheme_id).all()
            for sch in sch:
                sch_list.append(sch)
        programmegroups = ProgrammeGroupMasterSerializers(notimaper.programme.programme_group)
        programmetypes = ProgrammeTypeMasterSerializers(notimaper.programme.programme_type)
        programmeclasss = ProgrammeClassMasterSerializers(notimaper.programme.programme_class) 
        examnotification=ExaminationNotificationProgrammeMapper.objects.filter(notification=pk).first()
        prgm_semeter=ProgrammeSemester.objects.filter(programme=examnotification.programme,semester=examnotification.semester).first()
        collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter).first()
        attendence_upload_date=AttendanceUpload.objects.filter(colg_batch_prgm=collegebatchprgsem.college_batch_prgm_id).first()
        return format_response(True,EXAM_CAL_FETCH_SUCCESS_SUCCESS_MSG,data={'not_list':noti,'notmap_list':notimap,'programme':program,'semesters':sem_list,'programmegroups':programmegroups.data,'programmetypes':programmetypes.data,'programmeclass':programmeclasss.data,'scheme':sch_list,'attendence_date':attendence_upload_date.end_date},status_code=status.HTTP_200_OK,template_name='exam-notification/notificationedit.html')
    def post(self,request,pk):
        try:
            user =request.user
            updated_by = user
            updated_on = timezone.now()
            file_names = request.data["notification_url"]  
            strt_file =   str(file_names)
            attendence_date=request.data.get('attendence_date')

            noti=ExaminationNotification.objects.filter(id=pk).first()
            notif_map=ExaminationNotificationProgrammeMapper.objects.filter(notification=pk).first()
            notification = ExamNotificationSerializer(noti,data=request.data)
            notification_mapper=ExamNotificationMapperSerializer(notif_map,data=request.data)
            if request.data.get('notification_url')=='':
                notdata=request.data
                notdata['notification_url']=noti.notification_url
                notification = ExamNotificationSerializer(noti,data=notdata)
                notification_mapper=ExamNotificationMapperSerializer(notif_map,data=request.data)            
                if notification.is_valid(raise_exception=True):                
                    if notification_mapper.is_valid(raise_exception=True):
                        notification.save(updated_by=updated_by,updated_on=updated_on,notification_url=noti.notification_url)
                        notification_mapper.save(updated_by=updated_by,updated_on=updated_on,comments="Notification edited")
                examnotification=ExaminationNotificationProgrammeMapper.objects.filter(notification=pk).first()
                prgm_semeter=ProgrammeSemester.objects.filter(programme=examnotification.programme,semester=examnotification.semester).first()
                collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter)
                for collprg in collegebatchprgsem:
                    attendence_upload_date=AttendanceUpload.objects.filter(colg_batch_prgm=collprg.college_batch_prgm_id).first()
                    attendence_upload_date.end_date=attendence_date
                    attendence_upload_date.save()


                return redirect('exam-notification-list')
    
            else:
                notification = ExamNotificationSerializer(noti,data=request.data)
                notification_mapper=ExamNotificationMapperSerializer(notif_map,data=request.data)
                file_list = request.FILES["notification_url"]
            
                qnpaper_url = qp_uploads(file_list,file_names)
                if notification.is_valid(raise_exception=True):                
                    if notification_mapper.is_valid(raise_exception=True):
                        notification.save(updated_by=updated_by,updated_on=updated_on,notification_url=strt_file)
                        notification_mapper.save(updated_by=updated_by,updated_on=updated_on,comments="Notification edited")
                examnotification=ExaminationNotificationProgrammeMapper.objects.filter(notification=pk).first()
                prgm_semeter=ProgrammeSemester.objects.filter(programme=examnotification.programme,semester=examnotification.semester).first()
                collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter)
                for collprg in collegebatchprgsem:
                    attendence_upload_date=AttendanceUpload.objects.filter(colg_batch_prgm=collprg.college_batch_prgm_id).first()
                    attendence_upload_date.end_date=attendence_date
                    attendence_upload_date.save()

                return redirect('exam-notification-list')    
    
        except ExaminationNotification.DoesNotExist:
            return format_response(False,EXAM_NOTI_NOT_FOUND_MSG,{},EXAM_CAL_NOT_FOUND_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        
        except ValidationError as err:
            logger.error(err,exc_info=True)
            er = err.__dict__
            return format_response(False,er,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="exam-notification/notification.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)

class ExamnotificationRevert(ListAPIView):
    def post(self,request):
    
        approved_by=request.user
        updated_by = request.user
        updated_on = timezone.now()          
        try:
            text=request.POST.get('text')
            id = int(request.POST.get('noti_id'))
            not_obj = ExaminationNotification.objects.get(id=id)
            stat = str(not_obj.status)
            next_status=State.objects.filter(label="REVERT").first()
            notif=ExaminationNotification.objects.filter(id=id).first()
            notif.river.status.approve(as_user=approved_by,next_state=next_status)
            notifmap=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            notifmap.river.status.approve(as_user=approved_by,next_state=next_status)
            states=[]
            stateid=State.objects.filter(label="PENDING").first()
            active=State.objects.filter(label="ACTIVE").first()
            states.append(stateid.id)
            states.append(active.id)
            queryset = ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=states).order_by('-id')[:10][::-1]
            data=self.paginate_queryset(queryset)
            ExaminationNotification.objects.filter(id=id).update(comments=text,updated_by=updated_by,updated_on=updated_on)
            ExaminationNotificationProgrammeMapper.objects.filter(notification=id).update(comments=text,updated_by=updated_by,updated_on=updated_on)  
            examnotification=ExaminationNotificationProgrammeMapper.objects.filter(notification=id).first()
            prgm_semeter=ProgrammeSemester.objects.filter(programme=examnotification.programme,semester=examnotification.semester).first()
            collegebatchprgsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester=prgm_semeter)
            for collprg in collegebatchprgsem:
                attendence_upload_date=AttendanceUpload.objects.filter(colg_batch_prgm=collprg.college_batch_prgm_id,status_id=PENDING_STATE).first()
                attendence_upload_date.river.status.approve(as_user=approved_by,next_state=next_status)


            return format_response(True,NOT_APP_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK, template_name='exam-notification/notification.html')

        except RiverException as e:
            logger.error(e,exc_info=True)
            error_msg = e.args[0]
            return format_response(False,error_msg,{},VALIDATION_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-notification/notification.html')


class ExamNotificationview(ListAPIView):
    
    serializer_class=ExamNotificationviewSerailizer
    queryset = ExaminationNotificationProgrammeMapper.objects.all()
    filter_backends =(DjangoFilterBackend,OrderingFilter)
    filter_fields = ( 'created_on','status__label','programme','notification','notification__title','notification__date','notification__order_number','notification__notification_url','semester')

    def get(self,request):
        states=[ACTIVE_STATE,PENDING_STATE]
        queryset = ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=[1,2]).order_by('-id')
        data=self.paginate_queryset(queryset)
        serializer=self.serializer_class(data,many=True)

        data=self.get_paginated_response(serializer.data)
        notification=ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=states).all()
        notifobj=ExaminationNotification.objects.all()

        programme_list=[]
        semester_list=[]
        prgclass_list=[]
        prgtype_list=[]
        prggrp_list=[]
        scheme_list=[]
        status_list=[]

        for notif in notification:
            stateid=State.objects.filter(id=notif.status_id)
            for sta in stateid:

                if sta not in status_list:
                    status_list.append(sta)

            if notif.semester not in semester_list:
                semester_list.append(notif.semester)
            if notif.programme not in programme_list:

                programme_list.append(notif.programme)
            prgobj=Programme.objects.filter(id=notif.programme_id)

            for pro in prgobj:
                if pro.programme_class not in prgclass_list:
                    prgclass_list.append(pro.programme_class) 
                if pro.programme_group not in prggrp_list:
                    prggrp_list.append(pro.programme_group) 
                if pro.programme_type not in prgtype_list:
                    prgtype_list.append(pro.programme_type) 
            univobj=UniversityRegulationSchemeProgramme.objects.filter(programme=notif.programme_id)     
            for uni in univobj:
                if(uni.scheme not in scheme_list):
                    scheme_list.append(uni.scheme)
        notification_date_list=[]

        for obj in notifobj:

            if obj.date not in notification_date_list:
                notification_date_list.append(obj.date)
                
        states=[ACTIVE_STATE,PENDING_STATE]        
        querysetdata = ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=states).order_by('-id')[:10]
        data=self.paginate_queryset(querysetdata)       
        serializer_data=self.serializer_class(data,many=True)


        return format_response(True,NOT_APP_SUCCESS_MSG,data={'notification':serializer_data.data,'programme_list':programme_list,'semester_list':semester_list,'notification_date_list':notification_date_list,'prgclass_list':prgclass_list,'prggrp_list':prggrp_list,'prgtype_list':prgtype_list,'scheme_list':scheme_list,'status_list':status_list},status_code=status.HTTP_200_OK, template_name='exam-notification/notificationlist.html')

    def post(self,request):
        try:
            states=[ACTIVE_STATE,PENDING_STATE]
            jsondata=request.data
            date_sr = jsondata.getlist('date_search')
            semester = jsondata.get('semester')
            startdate,enddate = date_sr
            programme_list=[]
            semester_list=[]
            prgclass_list=[]
            prgtype_list=[]
            prggrp_list=[]
            scheme_list=[]
            status_list=[]        
            notification=ExaminationNotificationProgrammeMapper.objects.filter(status_id__in=states)
            notifobj=ExaminationNotification.objects.all()
            for notif in notification:
                stateid=State.objects.filter(id=notif.status_id)
                for sta in stateid:
                    if sta not in status_list:
                        status_list.append(sta)
                if notif.semester not in semester_list:
                    semester_list.append(notif.semester)
                if notif.programme not in programme_list:
                    programme_list.append(notif.programme)
                prgobj=Programme.objects.filter(id=notif.programme_id)
                for pro in prgobj:
                    if pro.programme_class not in prgclass_list:
                        prgclass_list.append(pro.programme_class) 
                    if pro.programme_group not in prggrp_list:
                        prggrp_list.append(pro.programme_group) 
                    if pro.programme_type not in prgtype_list:
                        prgtype_list.append(pro.programme_type) 
                univobj=UniversityRegulationSchemeProgramme.objects.filter(programme=notif.programme_id)     
                for uni in univobj:
                    if(uni.scheme not in scheme_list):
                        scheme_list.append(uni.scheme)
            notification_date_list=[]
            for obj in notifobj:
                if obj.date not in notification_date_list:
                    notification_date_list.append(obj.date)        
            queryset=ExaminationNotificationProgrammeMapper.objects.select_related('programme','semester').filter(status_id__in=states).all()
            sea=jsondata.getlist('search')
            for s in sea:

                query = s
                if query!=None:

                    queryset=queryset.filter(
                        Q(notification__title__icontains=query)|
                        Q(notification__date__icontains=query)|
                        Q(created_on__date__icontains=query)|
                        Q(programme__programme_group__title__icontains=query)|
                        Q(programme__title__icontains=query)|
                        Q(programme__programme_type__title__icontains=query)|
                        Q(programme__programme_class__title__icontains=query)|                       
                        Q(notification__status__label__icontains=query)

                    ).distinct()
            if startdate and enddate :
                queryset=queryset.filter(
                            Q(created_on__date__range=(startdate,enddate))
                    ).distinct()    
            if semester:            
                    queryset=queryset.filter(Q(semester__title__icontains=semester)).distinct()            
            queryset=self.filter_queryset(queryset)  
            serializer_class = ExamNotificationviewSerailizer(queryset,many=True)            
            return format_response(True,EXAM_NOTI_FETCH_SUCESS_ADD_MSG,data={'notification':serializer_class.data,'programme_list':programme_list,'semester_list':semester_list,'notification_date_list':notification_date_list,'prgclass_list':prgclass_list,'prggrp_list':prggrp_list,'prgtype_list':prgtype_list,'scheme_list':scheme_list,'status_list':status_list},status_code=status.HTTP_200_OK, template_name='exam-notification/notificationlist.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class Examnotificationsingle(ListAPIView):
    queryset = ExaminationNotificationProgrammeMapper.objects.all()
    serializer_class = ExamNotificationviewSerailizer
    pagination_class = LimitPagination
    def get(self,request,pk):
        queryset = ExaminationNotificationProgrammeMapper.objects.filter(notification=pk).order_by('-id')
        data=self.paginate_queryset(queryset)
        serializer=self.serializer_class(data,many=True)
        data=self.get_paginated_response(serializer.data)
        hist = ExaminationNotificationProgrammeMapper.history.filter(id=pk).all()
        hist_serializer= ExamNotificationHistorySerializer(hist,many=True)
        return format_response(True,NOT_APP_SUCCESS_MSG,data={'notificationsing':serializer.data,'history':hist_serializer.data},status_code=status.HTTP_200_OK, template_name='exam-notification/notification_approval.html')
