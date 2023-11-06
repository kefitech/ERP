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
# import logging,traceback
# from logging import *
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
from util.loggings import logging
logger=logging.getLogger(__name__)
from datetime import datetime
from django.core.exceptions import PermissionDenied
from rest_framework import permissions
from django.http import HttpResponseForbidden
from django.core.paginator import Paginator

class NominalRole(ListAPIView):  
    def get(self,request):
        try:
            # examcenters=ExaminationCenter.objects.all().distinct('College__district')
            # district_list=[]
            # for examcenter in examcenters:
            #     # if examcenter.College.district not in district_list:
            #     distser=DistrictSerializers(examcenter.College.district)  
            #     district_list.append(distser.data)
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college
                    # colg_addr = CollegeAddress.objects.filter(college=colg).first()
                    # print(colg_addr)
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='nominal_role.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DisExamCenter(ListAPIView):   
    def get(self,request):
        try:            
            jsondata = request.GET.get
            distinct_id = jsondata('district')       
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college.id
                    
                    district_list.append(colg)       

            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district=distinct_id).all()
     
            # college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
            college = CollegeSerializer(college_list,many=True)
            exam_center=ExaminationCenter.objects.filter(College_id__in=college_list).order_by('College__code')
            examcenterser=ExaminationCenterSerializer(exam_center,many=True)           
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'examcenter':examcenterser.data,'college_list':college.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ExamDetails(ListAPIView):   
    def get(self,request):
        try:           
            jsondata = request.GET.get
            exam_center_id = jsondata('exam_center')   
            exam_id_list = []
            exam_map = ExaminationCenterExamMapping.objects.filter(exam_center=exam_center_id).all()
            for exam in exam_map:
                exam_id = exam.exam.id
                exam_id_list.append(exam_id)
            exam_data = Examination.objects.filter(id__in=exam_id_list,status=ACTIVE_STATE).all()
            exam_code = ExaminationSerializer(exam_data,many=True)            
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'exam_code':exam_code.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
class ExamSchedule(ListAPIView):   
    def get(self,request):
        try:
            
            jsondata = request.GET.get
            exam_id = jsondata('examid')
            course_type_id = [8,7,13]
            exam_schedule=ExaminationSchedule.objects.filter(exam_id=exam_id,status_id=ACTIVE_STATE).exclude(programme_semester_course__course__course_type_id__in=course_type_id)
            exam_schser = ExaminationScheduleNewSerializer(exam_schedule,many=True)            
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'exam_code':exam_schser.data},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class Nominalview(ListAPIView):   
    def post(self,request):        
        try:
            jsondata = request.POST.get
            examsch_id = jsondata('examschid')
            print("////////",examsch_id)
            exam_center =jsondata('exam_center')

            hallid=jsondata('hallid')

            print("////////",exam_center)

            exam_schdl = ExaminationSchedule.objects.filter(id=examsch_id).first()
            print("////////",exam_schdl)
            if exam_schdl:
                course_id = exam_schdl.programme_semester_course.course.id
                print("////////",course_id)
                # print(course_id)
                qust_paper_blue_print = QuestionPaperBluePrintMaster.objects.filter(course_id=course_id).first()
                print("////////",qust_paper_blue_print)
                examqp=QuestionPaperExamMapper.objects.filter(exam=exam_schdl.exam).values_list('qp_id')
                print("////////",examqp)
                qp=QuestionPaper.objects.filter(qp_pattern__course=exam_schdl.programme_semester_course.course,qp_pattern__sub_course=exam_schdl.programme_semester_course.sub_course,id__in=examqp,status=ACTIVE_STATE).first()

                
                if qp == None:
                    return format_response(True,QUEST_BLUE_NOT_GENERATE,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
                else:
                    qp_code = qp.qp_code
                    # print(qp_code)
                    exam_hall_cours=ExamHallAllotmentCourse.objects.filter(exam_schedule_id=examsch_id,status=ACTIVE_STATE,exam_hal_alotmnt__exam_hall__exam_center_id=exam_center)
                    print("////////",exam_hall_cours)
                    if exam_hall_cours:
                        count=0
                        
                        student_list=[]
                        print("////////",student_list)
                        halllist=[]
                        print("////////",halllist)
                        for exam_hall_cour in exam_hall_cours:
                            print("////////",exam_hall_cour)
                            halllist.append(exam_hall_cour.exam_hal_alotmnt)
                        for hall in halllist:
                            exam_hall_allotment=ExamHallAllotment.objects.filter(id=hall.id,status=ACTIVE_STATE).first()
                            print("////////",exam_hall_allotment)
                            ser=ExamHallAllotmentserializer(exam_hall_allotment,context={'qp_code':qp_code})
                            print("////////",ser)
                            student_list.append(ser.data)
                            print(student_list,'stude')
                        
                        return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'students':student_list,"data_status":"True"},status_code=status.HTTP_200_OK)
                    else:
                        return format_response(True,HALL_NOT_ALLOTES,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
            else:
                
                return format_response(True,EXAM_SCHLD_NOT_FOUND,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

            
class Nominalviewprint(ListAPIView):   
    def get(self,request,pk_1,pk_2):        
        try:
            jsondata = request.GET
            exam_hall_cours=ExamHallAllotmentCourse.objects.filter(exam_schedule_id=pk_1,status=ACTIVE_STATE,exam_hal_alotmnt__exam_hall__exam_center_id=pk_2)
            student_list=[]
            halllist=[]
            for hall in exam_hall_cours:      
                exam_hall_allotment=ExamHallAllotment.objects.filter(id=hall.exam_hal_alotmnt_id,status=ACTIVE_STATE).first()
                exam_hall_allotment_teach=ExamHallAllotmentCourseTeacher.objects.filter(exam_hal_alotmnt_cors=hall,status=ACTIVE_STATE)
                exam_hall_allotment_std=ExamHallAllotmentStudent.objects.filter(exam_hal_alotmnt_cors_tchr__in=exam_hall_allotment_teach,status=ACTIVE_STATE).order_by('id')
                schedule=ExaminationScheduleNewSerializer(hall.exam_schedule)  
                teacher=ExamHallAllotmentTeachser(exam_hall_allotment_teach,many=True)
                hallname=hall.exam_hal_alotmnt.exam_hall.name
                hallid=hall.exam_hal_alotmnt.exam_hall.id
                collegename=hall.exam_hal_alotmnt.exam_hall.exam_center.College.name
                if(len(collegename)>75):
                    collegename=collegename[0:65]+"..."
                collegecode=hall.exam_hal_alotmnt.exam_hall.exam_center.College.code
                page_length=7
                p = Paginator(exam_hall_allotment_std, page_length)
                count=0
                exam_schdl = ExaminationSchedule.objects.filter(id=hall.exam_schedule.id).first()
                
                if exam_schdl:
                    course_id = exam_schdl.programme_semester_course.course.id
                    examqp=QuestionPaperExamMapper.objects.filter(exam=exam_schdl.exam).values_list('qp_id')
                    qp=QuestionPaper.objects.filter(qp_pattern__course=exam_schdl.programme_semester_course.course,qp_pattern__sub_course=exam_schdl.programme_semester_course.sub_course,id__in=examqp,status=ACTIVE_STATE).first()
                   
                    if qp == None:
                        return format_response(True,QUEST_NOT_GENERATE,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
                    else:
                        qp_code = qp.qp_code
                        # print(qp_code)
                        for i in range(1,p.num_pages+1):
                            students=[]
                            for j in p.page(i):
                                count=count+1
                                ser=ExamHallAllotmentStudentSerializerNew(j,context={'count':count,'qp_code':qp_code})
                                students.append(ser.data)
                            student_dic={'students':students,'schedule':schedule.data,'teacher':teacher.data,'hallname':hallname,'hallid':hallid,'collegename':collegename,'collegecode':collegecode,'count':count}
                            student_list.append(student_dic)
                        count=count+8
                        nominal_print=NominalRolePrintStatus.objects.filter(exam_center_id=pk_2,exam_schedule_id=pk_1).first()

                        if nominal_print:

                            nominal_print.updated_by=request.user

                            nominal_print.updated_on=timezone.now()

                            nominal_print.save()

                        else:

                            nominal_print_status=NominalRolePrintStatus(exam_center_id=pk_2,exam_schedule_id=pk_1,created_by=request.user,created_on=timezone.now())

                            nominal_print_status.save()
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'halllist':student_list},status_code=status.HTTP_200_OK,template_name='nominal_print.html')
                # else:
                #     return format_response(False,EXAM_SCHLD_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_204_NO_CONTENT)        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class Siginingsheet(ListAPIView):  
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college
                    # colg_addr = CollegeAddress.objects.filter(college=colg).first()
                    # print(colg_addr)
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='signing_sheet.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class Signingsheetprint(ListAPIView):   
    def get(self,request,pk_1,pk_2):        
        try:
            jsondata = request.GET
            exam_hall_cours=ExamHallAllotmentCourse.objects.filter(exam_schedule_id=pk_1,status=ACTIVE_STATE,exam_hal_alotmnt__exam_hall__exam_center_id=pk_2)
            student_list=[]
            halllist=[]
            for hall in exam_hall_cours:      
                exam_hall_allotment=ExamHallAllotment.objects.filter(id=hall.exam_hal_alotmnt_id,status=ACTIVE_STATE).first()
                exam_hall_allotment_teach=ExamHallAllotmentCourseTeacher.objects.filter(exam_hal_alotmnt_cors=hall,status=ACTIVE_STATE)
                exam_hall_allotment_std=ExamHallAllotmentStudent.objects.filter(exam_hal_alotmnt_cors_tchr__in=exam_hall_allotment_teach,status=ACTIVE_STATE).order_by('id')
                schedule=ExaminationScheduleNewSerializer(hall.exam_schedule)  
                teacher=ExamHallAllotmentTeachser(exam_hall_allotment_teach,many=True)
                hallname=hall.exam_hal_alotmnt.exam_hall.name
                hallid=hall.exam_hal_alotmnt.exam_hall.id
                collegename=hall.exam_hal_alotmnt.exam_hall.exam_center.College.name
                collegecode=hall.exam_hal_alotmnt.exam_hall.exam_center.College.code
                page_length=7
                p = Paginator(exam_hall_allotment_std, page_length)
                count=0
                exam_schdl = ExaminationSchedule.objects.filter(id=hall.exam_schedule.id).first()
                if exam_schdl:
                    course_id = exam_schdl.programme_semester_course.course.id
                    examqp=QuestionPaperExamMapper.objects.filter(exam=exam_schdl.exam).values_list('qp_id')
                    qp=QuestionPaper.objects.filter(qp_pattern__course=exam_schdl.programme_semester_course.course,qp_pattern__sub_course=exam_schdl.programme_semester_course.sub_course,id__in=examqp,status=ACTIVE_STATE).first()
                   
                    if qp == None:
                        return format_response(True,QUEST_NOT_GENERATE,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
                    else:
                        qp_code = qp.qp_code
                        # print(qp_code)
                        for i in range(1,p.num_pages+1):
                            students=[]
                            for j in p.page(i):
                                count=count+1
                                ser=ExamHallAllotmentStudentSerializerNew(j,context={'count':count,'qp_code':qp_code})
                                students.append(ser.data)
                            student_dic={'students':students,'schedule':schedule.data,'teacher':teacher.data,'hallname':hallname,'hallid':hallid,'collegename':collegename,'collegecode':collegecode,'count':count}
                            student_list.append(student_dic)
                        count=count+8
                        nominal_print=NominalRolePrintStatus.objects.filter(exam_center_id=pk_2,exam_schedule_id=pk_1).first()

                        if nominal_print:

                            nominal_print.updated_by=request.user

                            nominal_print.updated_on=timezone.now()

                            nominal_print.save()

                        else:

                            nominal_print_status=NominalRolePrintStatus(exam_center_id=pk_2,exam_schedule_id=pk_1,created_by=request.user,created_on=timezone.now())

                            nominal_print_status.save()
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'halllist':student_list},status_code=status.HTTP_200_OK,template_name='signing_sheetprint.html')
                # else:
                #     return format_response(False,EXAM_SCHLD_NOT_FOUND,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_204_NO_CONTENT)        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class NominalRolestudentswise(ListAPIView):  
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                    colg = colg_dept.college_department.college
                    district_list.append(colg.district.id)
            final_list = list(dict.fromkeys(district_list))            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='nominal_role_stdwise.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ExamCenterHalls(ListAPIView):
    def get(self,request):
        jsondata = request.GET.get
        examsch_id = jsondata('examschid')
        exam_center =jsondata('exam_center')
        exam_hall_cours=ExamHallAllotmentCourse.objects.filter(exam_schedule_id=examsch_id,status=ACTIVE_STATE,exam_hal_alotmnt__exam_hall__exam_center_id=exam_center)
        halllist=[]
        for i in exam_hall_cours:
           
            halllist.append(i.exam_hal_alotmnt)
        serializer_class = ExamHallAllotmentCourseserializer(halllist,many=True)
        return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'halllist':serializer_class.data},status_code=status.HTTP_200_OK,template_name='nominal_role_stdwise.html')

class NominalviewStudentwise(ListAPIView):   
    def post(self,request):        
        try:
            jsondata = request.POST.get
            examsch_id = jsondata('examschid')
            exam_center =jsondata('exam_center')
            hallid=jsondata('hallid')  
            exam_schdl = ExaminationSchedule.objects.filter(id=examsch_id).first()
            if exam_schdl:
                course_id = exam_schdl.programme_semester_course.course.id
                qust_paper_blue_print = QuestionPaperBluePrintMaster.objects.filter(course_id=course_id).first()
                examqp=QuestionPaperExamMapper.objects.filter(exam=exam_schdl.exam).values_list('qp_id')
                qp=QuestionPaper.objects.filter(qp_pattern__course=exam_schdl.programme_semester_course.course,qp_pattern__sub_course=exam_schdl.programme_semester_course.sub_course,id__in=examqp,status=ACTIVE_STATE).first()

                if qp == None:
                    return format_response(True,QUEST_BLUE_NOT_GENERATE,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
                else:
                    qp_code = qp.qp_code
                    exam_hall_cours=ExamHallAllotmentCourse.objects.filter(exam_schedule_id=examsch_id,status=ACTIVE_STATE,exam_hal_alotmnt__exam_hall__exam_center_id=exam_center,exam_hal_alotmnt__id=hallid)
                    if exam_hall_cours:
                        count=0                            
                        student_list=[]
                        halllist=[]
                        for exam_hall_cour in exam_hall_cours:
                            halllist.append(exam_hall_cour.exam_hal_alotmnt)
                        for hall in halllist:
                            exam_hall_allotment=ExamHallAllotment.objects.filter(id=hall.id,status=ACTIVE_STATE).first()
                            ser=ExamHallAllotmentserializer(exam_hall_allotment,context={'qp_code':qp_code})
                            student_list.append(ser.data)
                            
                            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'students':student_list,"data_status":"True"},status_code=status.HTTP_200_OK)
                        else:
                            return format_response(True,HALL_NOT_ALLOTES,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
            else:
                
                return format_response(True,EXAM_SCHLD_NOT_FOUND,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class Nominalviewprintstudwise(ListAPIView):   
    def post(self,request):        
        try:
            jsondata = request.data
            exam_schedule_id=jsondata['exam_schedule_id']
            exam_center_id=jsondata['exam_center_id']
            hall_id=jsondata['hall_id']
            checked_data=jsondata['studlist']
            listd=json.loads(checked_data)
            stdlist=listd.get('id')
            exam_hall_cours=ExamHallAllotmentCourse.objects.filter(exam_schedule_id=exam_schedule_id,status=ACTIVE_STATE,exam_hal_alotmnt__exam_hall__exam_center_id=exam_center_id,exam_hal_alotmnt__exam_hall_id=hall_id)
            student_list=[]
            for hall in exam_hall_cours:      
                exam_hall_allotment_teach=ExamHallAllotmentCourseTeacher.objects.filter(exam_hal_alotmnt_cors=hall,status=ACTIVE_STATE)
                exam_hall_allotment_std=ExamHallAllotmentStudent.objects.filter(exam_hal_alotmnt_cors_tchr__in=exam_hall_allotment_teach,status=ACTIVE_STATE,id__in=stdlist).order_by('id')
                if exam_hall_allotment_std:
                    schedule=ExaminationScheduleNewSerializer(hall.exam_schedule)  
                    teacher=ExamHallAllotmentTeachser(exam_hall_allotment_teach,many=True)
                    hallname=hall.exam_hal_alotmnt.exam_hall.name
                    hallid=hall.exam_hal_alotmnt.exam_hall.id
                    collegename=hall.exam_hal_alotmnt.exam_hall.exam_center.College.name
                    if(len(collegename)>75):
                        collegename=collegename[0:65]+"..."
                    collegecode=hall.exam_hal_alotmnt.exam_hall.exam_center.College.code
                    page_length=7
                    p = Paginator(exam_hall_allotment_std, page_length)
                    count=0
                    exam_schdl = ExaminationSchedule.objects.filter(id=hall.exam_schedule.id).first()
                    if exam_schdl:
                        course_id = exam_schdl.programme_semester_course.course.id
                        qust_paper_blue_print = QuestionPaperBluePrintMaster.objects.filter(course_id=course_id).first()
                        examqp=QuestionPaperExamMapper.objects.filter(exam=exam_schdl.exam).values_list('qp_id')
                        qp=QuestionPaper.objects.filter(qp_pattern__course=exam_schdl.programme_semester_course.course,qp_pattern__sub_course=exam_schdl.programme_semester_course.sub_course,id__in=examqp,status=ACTIVE_STATE).first()

                        if qp== None:
                            return format_response(True,QUEST_NOT_GENERATE,data={"data_status":"Flase"},status_code=status.HTTP_200_OK)
                        else:
                            qp_code = qp.qp_code
                            for i in range(1,p.num_pages+1):
                                students=[]
                                for j in p.page(i):
                                    count=count+1
                                    ser=ExamHallAllotmentStudentSerializerNew(j,context={'count':count,'qp_code':qp_code})
                                    students.append(ser.data)
                                student_dic={'students':students,'schedule':schedule.data,'teacher':teacher.data,'hallname':hallname,'hallid':hallid,'collegename':collegename,'collegecode':collegecode,'count':count}
                                student_list.append(student_dic)
                            count=count+8
                            nominal_print=NominalRolePrintStatus.objects.filter(exam_center_id=exam_center_id,exam_schedule_id=exam_schedule_id).first()

                            if nominal_print:

                                nominal_print.updated_by=request.user

                                nominal_print.updated_on=timezone.now()

                                nominal_print.save()

                            else:

                                nominal_print_status=NominalRolePrintStatus(exam_center_id=exam_center_id,exam_schedule_id=exam_schedule_id,created_by=request.user,created_on=timezone.now())

                                nominal_print_status.save()
            return format_response(True,EXAM_CODE_FETCH_SUCCESS_MSG,data={'halllist':student_list},status_code=status.HTTP_200_OK,template_name='nominal_print.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)