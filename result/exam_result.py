#Api for Exam Configuration
from django.shortcuts import render
from rest_framework.serializers import Serializer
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
import random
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

class SectionWiseResultView(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__code')
           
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

            print(programmetypes,'prgggg')
            # programmegroups  = ProgrammeGroupMasterSerializers(prgm_grp,many=True)
            # programmeclasss = ProgrammeClassMasterSerializers(prgm_class,many=True)

            # prgm=[]
            # for subsectprg in subsectionprg:
            #     if subsectprg.programme not in prgm:
            #         prgm.append(subsectprg.programme)

            # prpg_sem = ProgrammeSemester.objects.filter(programme__in=prgm).all()
           
            # prgm_cors = ProgrammeCourseSemester.objects.filter(programme_semester__in=prpg_sem)
            # schedule_status_data = [ACTIVE_STATE, PENDING_STATE]
            # schld = ExaminationSchedule.objects.filter(programme_semester_course__in=prgm_cors,status__in=schedule_status_data).all().distinct().order_by('-start_date')
            # exam_dtls_list = []

            # for x in schld:
            #     exam_dtls_list.append(
            #         {
            #             "exam_code":x.exam.code,
            #             "exam_id":x.exam.id,
            #             "prgm_name":x.programme_semester_course.programme_semester.programme.title,
            #             "sem_name":x.programme_semester_course.programme_semester.semester.title,
            #             "exam_name":x.exam.title,"schedule_status":x.status.label
            #         }
            #     )
            # exam_data = list(unique_everseen(exam_dtls_list))
            return format_response(
                True,
                EXAM_SCHLD_FETCH_SUCCESS_MSG,
                data={
                    'programmetypes': programmetypes.data,
                },
                status_code=status.HTTP_202_ACCEPTED,
                template_name='exam-result/section_result_view.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExamWiseYearAndMonth(ListAPIView):
    def post(self, request):
        try:
            exam_id = request.data["exam_id"]
            exm_date = Examination.objects.filter(id=exam_id).first()
            return format_response(True,EXAM_WISE_PRGM_SEM,data={"year_month": exm_date.year + ' ' + exm_date.month},status_code=status.HTTP_202_ACCEPTED,template_name='exam_schedule.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PrgmwiseColleges(APIView):
    def post(self,request):
        try:
            exam_id = request.data['exam_id']
            colg = ExamRegistrationCentreMapper.objects.filter(exam_registration__exam_id=exam_id).values_list('exam_center__College_id')
            colg_obj = AffiliatedCollege.objects.filter(id__in=colg).all()
            prgm_data = CollegeSerializer(colg_obj, many=True)
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={"colg_list":prgm_data.data},status_code=status.HTTP_201_CREATED,template_name='exam.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExamWiseStudentsResultView(ListAPIView):

    def post(self,request):
        print('sss')
        try:
            exam_reg = ExamRegistration.objects.filter(
                exam_id=request.data['exam_id'],
                student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id=request.data['college_id']
            ).distinct('student_semester__student_details__candidate_code').order_by('student_semester__student_details__candidate_code')

            stud_sem = []

            rslt_pblish = ResultPublish.objects.filter(
                exam_id=request.data['exam_id']
            ).first()

            if rslt_pblish:
                for x in exam_reg:
                    d = StudentExamResultDummySerializer(x.student_semester).data
                    w_h = WithHeldStudents.objects.filter(exam_registration_id=x.id,status_id=ACTIVE_STATE).last()
             
                    if w_h:
                        
                        d['with_held'] = True
                    else:
                        d['with_held'] = False
                    stud_sem.append(d)

                return format_response(
                    True,
                    EXAM_SCHLD_FETCH_SUCCESS_MSG,
                    data={"stud_sem":stud_sem},
                    status_code=status.HTTP_201_CREATED,
                    template_name='exam-result/section_result_view.html'
                )
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='exam-result/section_result_view.html'
                )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExamWiseStudentsResultDetailsView(ListAPIView):

    def post(self,request):
        try:
            if request.data['pgm_class'] not in ['6', '9', '7', '8']:
                exam_reg = ExamRegistration.objects.filter(
                    exam_id=request.data['exam_id'],
                    student_semester_id=request.data['student_semester_id']
                ).first()
                student = StudentExamResultDummySerializer(exam_reg.student_semester).data
                return format_response(
                    True,
                    EXAM_SCHLD_FETCH_SUCCESS_MSG,
                    data={"stud_sem":student},
                    status_code=status.HTTP_201_CREATED,
                    template_name='exam-result/section_result_view.html'
                )
            else:
                examreg = ExamRegistration.objects.filter(student_semester_id=request.data['student_semester_id'], exam_id=request.data['exam_id'])

                stud_sem = StudentSemester.objects.get(id=request.data['student_semester_id'])
                
                stud_data = StudentExamResultDummySerializer(stud_sem).data

                examregcousr= ExamRegistrationCourseMapper.objects.filter(
                    exam_registration__in = examreg,
                    student_semester_course__student_semester_id=request.data['student_semester_id']
                )
                # .order_by('student_semester_course__prgm_sem_course__course_order')
                
                digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr)
                
                #internal mark
                internalmark_list=[]
                internalmark_list2=[]

                internalmark=StudentSemesterCourseInternalMark.objects.filter(
                    student_semester_course__student_semester_id=request.data['student_semester_id'],
                    student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=request.data["semester"]
                ).all().order_by('student_semester_course__prgm_sem_course__course_order')
                
                for intern in internalmark:
                    # if intern.student_semester_course.prgm_sem_course.sub_course:
                    #     cours_name= intern.student_semester_course.prgm_sem_course.course.name + '(' + intern.student_semester_course.prgm_sem_course.sub_course.name +')'
                    #     # cours_name = intern.student_semester_course.prgm_sem_course.sub_course.title
                    #     cours_code = intern.student_semester_course.prgm_sem_course.sub_course.code
                    # else:
                    cours_name = intern.student_semester_course.prgm_sem_course.course.title
                    cours_code = intern.student_semester_course.prgm_sem_course.course.code

                    if intern:
                        
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(intern.internal_mark) - 1
                        myStr=intern.internal_mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(myStr).encode()))
                        internal_mark_dict= {'internal_mark': decrypted_message.decode()}
                        
                        intrr_value =internal_mark_dict['internal_mark'] 
                        inter = float(intrr_value)
                        intrr_vale=list(filter(lambda x:x.get('course_code')==cours_code,internalmark_list))
                        if intrr_vale:
                            inter_value_dict=intrr_vale[0]
                            inter_value_dict['inern']+=inter

                        else:
                            internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                            internalmark_list2.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                        
                        
                    else:
                        intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                        internalmark_list.append(internal_mark_dict)

                externalmark_list=[]
                studmodertatmark =[]
                stdgracemark = []

                #==============PLVF Mark ===========================#
                plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum,student_semester_course__student_semester_id=request.data['student_semester_id'])
                if not plvfmarkentry:
                        plvfmarkentry = 'NA'
                else:
                    for plvf in plvfmarkentry:
                        plvffinalmark_list = 0
                        digi_false = plvf.digital_false_no

                        #=====================PLVF Student Grace Mark Decryptions =========================#
                        studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_false).first()
                    

                        if not studgracemark:
                            studgracemark = 'NA'

                        else:
                            stud_grc_value=0
                            with open ("pvt_key_me.pem", "r") as privatefile:
                                private_key = privatefile.read()
                            
                            f = Fernet(private_key.encode())
                            
                            lenth=len(studgracemark.mark) - 1
                            mystudgrace=studgracemark.mark[2:lenth]
                            
                            decrypted_message = f.decrypt((str(mystudgrace).encode()))
                            studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                            
                            stud_grc_value =studgrace_mark_dict['studgrace_mark']
                            plvffinalmark_list = float(plvffinalmark_list) + float(stud_grc_value)
                    #------------------------------PLVF Mark Decryptions--------------------------#
                        cours_name = plvf.student_semester_course.prgm_sem_course.course.title
                        cours_code = plvf.student_semester_course.prgm_sem_course.course.code
                        plvf_value=0
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(plvf.mark) - 1
                        plvfmark=plvf.mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(plvfmark).encode()))
                        plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                        
                        plvf_value =plvf_mark_dict['plvf_mark']
                        plvffinalmark_list = float(plvffinalmark_list) + float(plvf_value)

                        plvffinalmark_dict={'final':plvffinalmark_list,'course_name':cours_name,'course_code':cours_code}
                        wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=plvf.digital_false_no, status_id=ACTIVE_STATE)
                        if wth_hld:
                            plvffinalmark_dict['externalstatus'] = False
                        else:
                            plvffinalmark_dict['externalstatus'] = True
                            abst = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course = plvf.digital_false_no.exam_registration_course.student_semester_course
                            ).first()
                            if abst.status_id == 25 or abst.status_id == 26:
                                plvffinalmark_dict['externalstatus'] = 'Absent'
                        externalmark_list.append(plvffinalmark_dict)
                
                falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
                
                for mark in falsenumark:
                    # falsemark.append(mark)
                    finalmark_list = 0
                    digi_mark = mark.digital_false_no

                    # if intern.student_semester_course.prgm_sem_course.sub_course:
                    #     cours_name= mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name + '(' + mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.name +')'
                    #     # cours_name = intern.student_semester_course.prgm_sem_course.sub_course.title
                    #     cours_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.code
                    # else:
                    cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                    cors_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code

                    
                    #==================False NumberMark Decryption=====================#
                    if mark:
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(mark.mark) - 1
                        mymark=mark.mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(mymark).encode()))
                        external_mark_dict= {'external_mark': decrypted_message.decode()}
                        exnl_value = external_mark_dict['external_mark']
                        
                        finalmark_list=float(exnl_value)
                    else:
                        external_mark_dict= {'external_mark': 'NA'}
                    

                    #==================Student Moderation Mark Decryptions=========================================#
                    studmodemarks = StudentModerationMark.objects.filter(digital_false_no=digi_mark).all()
                    if not studmodemarks:
                        
                        studmodemarks="NA"

                    else:
                        stud_value=0
                        for studmodemark in studmodemarks :
                            with open ("pvt_key_me.pem", "r") as privatefile:
                                private_key = privatefile.read()
                            
                            f = Fernet(private_key.encode())
                            
                            lenth=len(studmodemark.mark) - 1
                            mystudmark=studmodemark.mark[2:lenth]
                            
                            decrypted_message = f.decrypt((str(mystudmark).encode()))
                            studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}
                            
                            stud_value =studmoder_mark_dict['studexternal_mark'] 
                            # print(stud_value,'val')

                            finalmark_list = float(finalmark_list) + float(stud_value)
                            # print(finalmark_list,'finnnn')
                        #=====================Student Grace Mark Decryptions =========================#
                        studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_mark).first()
                        

                        if not studgracemark:
                            studgracemark = 'NA'

                        else:
                            stud_grc_value=0
                            with open ("pvt_key_me.pem", "r") as privatefile:
                                private_key = privatefile.read()
                            
                            f = Fernet(private_key.encode())
                            
                            lenth=len(studgracemark.mark) - 1
                            mystudgrace=studgracemark.mark[2:lenth]
                            
                            decrypted_message = f.decrypt((str(mystudgrace).encode()))
                            studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                            
                            stud_grc_value =studgrace_mark_dict['studgrace_mark']
                            finalmark_list = float(finalmark_list) + float(stud_grc_value)
                        
                    #==================== plvfmarkentry not in use ====================================#
                    plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no=digi_mark,student_semester_course__student_semester_id=request.data['student_semester_id']).first()
                    
                    if not plvfmarkentry:
                        plvfmarkentry = 'NA'
                    else:
                        plvf_value=0
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(plvfmarkentry.mark) - 1
                        plvfmark=plvfmarkentry.mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(plvfmark).encode()))
                        plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                        
                        plvf_value =plvf_mark_dict['plvf_mark']
                        finalmark_list = float(finalmark_list) + float(plvf_value)
                    extre_vale=list(filter(lambda x:x.get('course_code')==cors_code,externalmark_list))
                    
                    if extre_vale:
                        extr_value_dict=extre_vale[0]
                        extr_value_dict['final']+=finalmark_list 
                    else:
                        finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code}
                    d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                    wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=d_f_no.digital_false_no, status_id=ACTIVE_STATE)
                    if wth_hld:
                        finalmark_dict['externalstatus'] = False
                    else:
                        finalmark_dict['externalstatus'] = True
                        abst = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course = mark.digital_false_no.exam_registration_course.student_semester_course
                        ).first()
                        if abst.status_id == 25 or abst.status_id == 26:
                            finalmark_dict['externalstatus'] = 'Absent'
                    externalmark_list.append(finalmark_dict)
                    # externalmark_list.append(finalmark_dict)
                #-------- Grade card fetching -----------------------------------
                digital_marks_list=[]
                falsenumbermark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
                for false_mark in falsenumbermark:
                    # digi_mark=false_mark.digital_false_no
                    digital_marks_list.append(false_mark.digital_false_no)
                if falsenumbermark:
                    gradecard = GradeCard.objects.filter(digital_false_no__in=digital_marks_list)
                    gradeserializer = GradeCardSerializer(gradecard,many=True)
                
                else:
                    gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)

                    gradeserializer = GradeCardSerializer(gradecard,many=True)

                grade_list=[]
                gragdata=gradeserializer.data
                for grd in gragdata:
                    grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "total": grd['description']})
                
                
                #================================PLVF Grade Card Fetching===========================#
                plvf_marks_list=[]
                plvfmarks = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum)
                for plvfmark in plvfmarks:
                    # digi_mark=false_mark.digital_false_no
                    plvf_marks_list.append(plvfmark.digital_false_no)
                if plvfmarks:
                    gradecard = GradeCard.objects.filter(digital_false_no__in=plvf_marks_list)
                    gradeserializer = GradeCardSerializer(gradecard,many=True)
                
                else:
                    gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
                    gradeserializer = GradeCardSerializer(gradecard,many=True)

                plvf_gragdata=gradeserializer.data
                for grd in plvf_gragdata:
                    grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "total": grd['description']})
               
                #------------------------------------------------------------------------------
                # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

                #examprgmsem mapping to get semester
                
                exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=request.data['exam_id'])
                current_semester=exmprgmsemeter.programme_semester.semester.title
                prgm_id = exmprgmsemeter.programme_semester.programme.id
                prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
                final_sem=prgmsem.semester.title
                #condition checking current semester equal to final semester
                if current_semester==final_sem:
                    cgpa_status=True
                    mark_dict_list ={"status":cgpa_status}
                else:
                    cgpa_status=False

                    sgpa= SGPA.objects.filter(student_semester_id=request.data['student_semester_id'])
                    sgpaserilizer =SGPASerializer(sgpa,many=True)

                    mark_dict_list ={"status":cgpa_status,"sgpa_mark":sgpaserilizer.data}

                external_data=[]
                new_data=[]


                f = Fernet(private_key.encode())

                if len(externalmark_list) > 0:
                    course_codes = []
                    for ext in externalmark_list:
                        for inte in internalmark_list:
                            if ext['course_code'] == inte['course_code']:
                                x=float(ext['final'])+float(inte['inern']) 
                                external_data.append({"externalstatus":ext['externalstatus'], "course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":ext['final'],"coure":inte['course_code']})
                                
                    graderesultstatr=[]
                    for i in grade_list:
                        for j in  external_data:
                            if i['grade_couser'] == j['coure']:
                                graderesultstatr.append(i['grade_status'])
                                if(j['coure'] not in course_codes):
                                    lenth=len(i['total']) - 1
                                    plvfmark=i['total'][2:lenth]
                                    decrypted_message = f.decrypt((str(plvfmark).encode()))
                                    new_data.append({"externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':i['grade_status'],'total':decrypted_message.decode(),'grade':i['grade'],'intern':j['intern']})
                                course_codes.append(j['coure'])
                                # else:
                                #     for x in new_data:
                                #         course = j['coure']
                                #         if x['course_code'] == course:
                                #             lenth=len(x['total']) - 1
                                #             plvfmark=x['total'][2:lenth]
                                #             decrypted_message = f.decrypt((str(plvfmark).encode()))
                                #             x['total'] = x['total'] + decrypted_message.decode()
                else:
                    for inte in internalmark_list:
                        external_data.append({"externalstatus":'ABSENT', "course_name":inte['course_name'],"total":'-',"intern":inte['inern'],"final":'-',"coure":inte['course_code']})
                
                    graderesultstatr=[]
                    for j in  external_data:
                        new_data.append({"user": int(request.user.id), "externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':'ABSENT','total':j['total'],'grade':'ABSENT','intern':j['intern']})
                
                stud_data["user"] = request.user.id, 
                stud_data["intern_mark"] = internalmark_list, 
                stud_data["internal_data"] = new_data,
                stud_data["sgpa_list"] = mark_dict_list, 
                stud_data["internalmark_list2"] = internalmark_list2
                
                return format_response(
                    True,
                    EXAM_SCHLD_FETCH_SUCCESS_MSG,
                    data={"stud_sem":stud_data},
                    status_code=status.HTTP_201_CREATED,
                    template_name='exam-result/section_result_view.html'
                )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExamResultNormalPrint(ListAPIView):

    def get(self,request,pk1,pk2):
        try:
            examreg = ExamRegistration.objects.filter(student_semester_id=pk2, exam_id=pk1)

            stud_sem = StudentSemester.objects.get(id=pk2)
            
            stud_data = StudentExamResultDummySerializer(stud_sem).data

            stud_data['exam'] = ExamSerializer(Examination.objects.get(id=pk1)).data

            examregcousr= ExamRegistrationCourseMapper.objects.filter(
                exam_registration__in = examreg,
                student_semester_course__student_semester_id=pk2
            )
            # .order_by('student_semester_course__prgm_sem_course__course_order')
            
            digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr)
            
            #internal mark
            internalmark_list=[]
            internalmark_list2=[]

            internalmark=StudentSemesterCourseInternalMark.objects.filter(
                student_semester_course__student_semester_id=pk2
            ).all().order_by('student_semester_course__prgm_sem_course__course_order')
            
            for intern in internalmark:
                cours_name = intern.student_semester_course.prgm_sem_course.course.title
                cours_code = intern.student_semester_course.prgm_sem_course.course.code

                if intern:
                    
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(intern.internal_mark) - 1
                    myStr=intern.internal_mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(myStr).encode()))
                    internal_mark_dict= {'internal_mark': decrypted_message.decode()}
                    
                    intrr_value =internal_mark_dict['internal_mark'] 
                    inter = float(intrr_value)
                    intrr_vale=list(filter(lambda x:x.get('course_code')==cours_code,internalmark_list))
                    if intrr_vale:
                        inter_value_dict=intrr_vale[0]
                        inter_value_dict['inern']+=inter

                    else:
                        internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                        internalmark_list2.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                    
                    
                else:
                    intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                    internalmark_list.append(internal_mark_dict)

            externalmark_list=[]
            studmodertatmark =[]
            stdgracemark = []
            
            #==============PLVF Mark ===========================#
            plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum,student_semester_course__student_semester_id=pk2)
            if not plvfmarkentry:
                    plvfmarkentry = 'NA'
            else:
                for plvf in plvfmarkentry:
                    plvffinalmark_list = 0
                    digi_false = plvf.digital_false_no

                    #=====================PLVF Student Grace Mark Decryptions =========================#
                    studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_false).first()
                

                    if not studgracemark:
                        studgracemark = 'NA'

                    else:
                        stud_grc_value=0
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(studgracemark.mark) - 1
                        mystudgrace=studgracemark.mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(mystudgrace).encode()))
                        studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                        
                        stud_grc_value =studgrace_mark_dict['studgrace_mark']
                        plvffinalmark_list = float(plvffinalmark_list) + float(stud_grc_value)
                #------------------------------PLVF Mark Decryptions--------------------------#
                    cours_name = plvf.student_semester_course.prgm_sem_course.course.title
                    cours_code = plvf.student_semester_course.prgm_sem_course.course.code
                    plvf_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(plvf.mark) - 1
                    plvfmark=plvf.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(plvfmark).encode()))
                    plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                    
                    plvf_value =plvf_mark_dict['plvf_mark']
                    plvffinalmark_list = float(plvffinalmark_list) + float(plvf_value)

                    plvffinalmark_dict={'final':plvffinalmark_list,'course_name':cours_name,'course_code':cours_code}
                    wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=plvf.digital_false_no, status_id=ACTIVE_STATE)
                    if wth_hld:
                        plvffinalmark_dict['externalstatus'] = False
                    else:
                        plvffinalmark_dict['externalstatus'] = True
                        abst = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course = plvf.digital_false_no.exam_registration_course.student_semester_course
                        ).first()
                        if abst.status_id == 25 or abst.status_id == 26:
                            plvffinalmark_dict['externalstatus'] = 'Absent'
                    externalmark_list.append(plvffinalmark_dict)

            falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
            
            for mark in falsenumark:
                # falsemark.append(mark)
                finalmark_list = 0
                digi_mark = mark.digital_false_no
                cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                cors_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code

                
                #==================False NumberMark Decryption=====================#
                if mark:
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(mark.mark) - 1
                    mymark=mark.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(mymark).encode()))
                    external_mark_dict= {'external_mark': decrypted_message.decode()}
                    exnl_value = external_mark_dict['external_mark'] 
                    
                    finalmark_list=float(exnl_value)
                else:
                    external_mark_dict= {'external_mark': 'NA'}
                

                #==================Student Moderation Mark Decryptions=========================================#
                studmodemarks = StudentModerationMark.objects.filter(digital_false_no=digi_mark).all()
                
                if not studmodemarks:
                    
                    studmodemarks="NA"

                else:
                    stud_value=0
                    for studmodemark in studmodemarks :
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(studmodemark.mark) - 1
                        mystudmark=studmodemark.mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(mystudmark).encode()))
                        studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}
                        
                        stud_value =studmoder_mark_dict['studexternal_mark'] 

                        finalmark_list = float(finalmark_list) + float(stud_value)
                    
                #=====================Student Grace Mark Decryptions =========================#
                studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_mark).first()
                

                if not studgracemark:
                    studgracemark = 'NA'

                else:
                    stud_grc_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(studgracemark.mark) - 1
                    mystudgrace=studgracemark.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(mystudgrace).encode()))
                    studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                    
                    stud_grc_value =studgrace_mark_dict['studgrace_mark']
                    finalmark_list = float(finalmark_list) + float(stud_grc_value)
                
                #==================== plvfmarkentry not in use====================================#
                plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no=digi_mark,student_semester_course__student_semester_id=pk2).first()
                
                if not plvfmarkentry:
                    plvfmarkentry = 'NA'
                else:
                    plvf_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(plvfmarkentry.mark) - 1
                    plvfmark=plvfmarkentry.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(plvfmark).encode()))
                    plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                    
                    plvf_value =plvf_mark_dict['plvf_mark']
                    finalmark_list = float(finalmark_list) + float(plvf_value)
                extre_vale=list(filter(lambda x:x.get('course_code')==cors_code,externalmark_list))
                
                if extre_vale:
                    extr_value_dict=extre_vale[0]
                    extr_value_dict['final']+=finalmark_list 
                else:
                    finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code}
                d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=d_f_no.digital_false_no, status_id=ACTIVE_STATE)
                if wth_hld:
                    finalmark_dict['externalstatus'] = False
                else:
                    finalmark_dict['externalstatus'] = True
                    abst = ExamRegistrationCourseMapper.objects.filter(
                        student_semester_course = mark.digital_false_no.exam_registration_course.student_semester_course
                    ).first()
                    if abst.status_id == 25 or abst.status_id == 26:
                        finalmark_dict['externalstatus'] = 'Absent'
                externalmark_list.append(finalmark_dict)
                # externalmark_list.append(finalmark_dict)
            #-------- Grade card fetching -----------------------------------
            digital_marks_list=[]
            falsenumbermark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
            for false_mark in falsenumbermark:
                # digi_mark=false_mark.digital_false_no
                digital_marks_list.append(false_mark.digital_false_no)
            if falsenumbermark:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digital_marks_list)
                gradeserializer = GradeCardSerializer(gradecard,many=True)
            
            else:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)

                gradeserializer = GradeCardSerializer(gradecard,many=True)

            grade_list=[]
            gragdata=gradeserializer.data
            for grd in gragdata:
                grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "total": grd['description']})

             #================================PLVF Grade Card Fetching===========================#
            plvf_marks_list=[]
            plvfmarks = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum)
            for plvfmark in plvfmarks:
                # digi_mark=false_mark.digital_false_no
                plvf_marks_list.append(plvfmark.digital_false_no)
            if plvfmarks:
                gradecard = GradeCard.objects.filter(digital_false_no__in=plvf_marks_list)
                gradeserializer = GradeCardSerializer(gradecard,many=True)
            
            else:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
                gradeserializer = GradeCardSerializer(gradecard,many=True)

            plvf_gragdata=gradeserializer.data
            for grd in plvf_gragdata:
                grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "total": grd['description']})

            
            #------------------------------------------------------------------------------
            # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

            #examprgmsem mapping to get semester
            
            exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=pk1)
            current_semester=exmprgmsemeter.programme_semester.semester.title
            prgm_id = exmprgmsemeter.programme_semester.programme.id
            prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
            final_sem=prgmsem.semester.title
            #condition checking current semester equal to final semester
            if current_semester==final_sem:
                cgpa_status=True
                mark_dict_list ={"status":cgpa_status}
            else:
                cgpa_status=False

                sgpa= SGPA.objects.filter(student_semester_id=pk2)
                sgpaserilizer =SGPASerializer(sgpa,many=True)

                mark_dict_list ={"status":cgpa_status,"sgpa_mark":sgpaserilizer.data}

            external_data=[]
            new_data=[]


            f = Fernet(private_key.encode())

            if len(externalmark_list) > 0:
                course_codes = []
                for ext in externalmark_list:
                    for inte in internalmark_list:
                        if ext['course_code'] == inte['course_code']:
                            x=float(ext['final'])+float(inte['inern']) 
                            external_data.append({"externalstatus":ext['externalstatus'], "course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":ext['final'],"coure":inte['course_code']})
                            
                graderesultstatr=[]
                for i in grade_list:
                    for j in  external_data:
                        if i['grade_couser'] == j['coure']:
                            graderesultstatr.append(i['grade_status'])
                            if(j['coure'] not in course_codes):
                                lenth=len(i['total']) - 1
                                plvfmark=i['total'][2:lenth]
                                decrypted_message = f.decrypt((str(plvfmark).encode()))
                                new_data.append({"externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':i['grade_status'],'total':decrypted_message.decode(),'grade':i['grade'],'intern':j['intern']})
                            course_codes.append(j['coure'])
            else:
                for inte in internalmark_list:
                    external_data.append({"externalstatus":'ABSENT', "course_name":inte['course_name'],"total":'-',"intern":inte['inern'],"final":'-',"coure":inte['course_code']})
            
                graderesultstatr=[]
                for j in  external_data:
                    new_data.append({"user": int(request.user.id), "externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':'ABSENT','total':j['total'],'grade':'ABSENT','intern':j['intern']})
            
            new_one = []
            sem_total = 0
            credit_total = 0

            for x in range(len(new_data), len(internalmark_list)):
                sem_total += internalmark_list[x]['inern']
                try:
                    cors = CourseMaster.objects.filter(code=internalmark_list[x]['course_code']).first().id
                    credit = CourseParamsValue.objects.filter(course_id=cors).first().course_parmas_value
                    credit_total += credit
                except:
                    credit = '-'
                internalmark_list[x]['credit'] = credit
                new_one.append(internalmark_list[x])

            for x in new_data:
                sem_total += float(x['total'])
                try:
                    cors = CourseMaster.objects.filter(code=x['course_code']).first().id
                    credit = CourseParamsValue.objects.filter(course_id=cors).first().course_parmas_value
                    x['credit'] = credit
                    credit_total += credit
                except:
                    x['credit'] = '-'

            stud_data["user"] = request.user.id, 
            stud_data["intern_mark"] = new_one, 
            stud_data["internal_data"] = new_data,
            stud_data["sgpa_list"] = mark_dict_list, 
            stud_data["internalmark_list2"] = internalmark_list2
            stud_data["sem_total"] = sem_total
            stud_data["credit_total"] = credit_total

            try:

                # # mark_list_type = MarkListTypeMaster.objects.filter(name=ORIGINAL_MARK_LIST).first()
                ser_no = random.randint(1111111, 9999999)
                std_mark = StudentMarkList()
                std_mark.serial_num = ser_no
                std_mark.ref_num = ser_no
                std_mark.exam_registration = examreg.first()
                std_mark.mark_list_type = MarkListTypeMaster.objects.get(name=ORIGINAL_MARK_LIST)
                std_mark.description = "Result Printed"
                std_mark.created_by_id = request.user.id
                std_mark.created_on = timezone.now()
                std_mark.save()

                std_mark_print = StudentMarkListPrintStatus()
                std_mark_print.stud_mark_list_id = std_mark.id
                std_mark_print.description = "Result Printed"
                std_mark_print.created_by_id = request.user.id
                std_mark_print.created_on = timezone.now()
                std_mark_print.save()

                stud_data["serial_num"] = ser_no
                stud_data["print_id"] = std_mark.id

                with open ("public_sm.pem", "r") as privatefile:
                    private_key = privatefile.read()
                
                fernet_pvt_key = Fernet(private_key.encode())

                pvt_key = "pk=" +  std_mark.id + ", date=" + str(std_mark.created_on)
                pvt_key_str = str(pvt_key)
                pvt_key_bytes = bytes(pvt_key_str, 'utf-8')

                qr_data = fernet_pvt_key.encrypt(pvt_key_bytes)

                stud_data["qr_data"] = qr_data
            except:
                pass
            
            return format_response(
                True,
                EXAM_SCHLD_FETCH_SUCCESS_MSG,
                data=stud_data,
                status_code=status.HTTP_201_CREATED,
                template_name='exam-result/sem_mark_list_of_newgen_ug.html'
            )
        except Exception as e:
            print(e)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExamResultNormalBtechPrint(ListAPIView):

    def get(self,request,pk1,pk2):

        try:
            examreg = ExamRegistration.objects.filter(student_semester_id=pk2, exam_id=pk1)

            stud_sem = StudentSemester.objects.get(id=pk2)
            
            stud_data = StudentExamResultDummySerializer(stud_sem).data

            stud_data['exam'] = ExamSerializer(Examination.objects.get(id=pk1)).data

            examregcousr= ExamRegistrationCourseMapper.objects.filter(
                exam_registration__in = examreg,
                student_semester_course__student_semester_id=pk2
            )
            # .order_by('student_semester_course__prgm_sem_course__course_order')
            
            digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr)
            
            #internal mark
            internalmark_list=[]
            internalmark_list2=[]

            internalmark=StudentSemesterCourseInternalMark.objects.filter(
                student_semester_course__student_semester_id=pk2
            ).all().order_by('student_semester_course__prgm_sem_course__course_order')
            
            for intern in internalmark:
                cours_name = intern.student_semester_course.prgm_sem_course.course.title
                cours_code = intern.student_semester_course.prgm_sem_course.course.code

                if intern:
                    
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(intern.internal_mark) - 1
                    myStr=intern.internal_mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(myStr).encode()))
                    internal_mark_dict= {'internal_mark': decrypted_message.decode()}
                    
                    intrr_value =internal_mark_dict['internal_mark'] 
                    inter = float(intrr_value)
                    intrr_vale=list(filter(lambda x:x.get('course_code')==cours_code,internalmark_list))
                    if intrr_vale:
                        inter_value_dict=intrr_vale[0]
                        inter_value_dict['inern']+=inter

                    else:
                        internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                        internalmark_list2.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                    
                    
                else:
                    intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                    internalmark_list.append(internal_mark_dict)

            externalmark_list=[]
            studmodertatmark =[]
            stdgracemark = []
            
            falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
            
            for mark in falsenumark:
                # falsemark.append(mark)
                finalmark_list = 0
                digi_mark = mark.digital_false_no
                cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
                cors_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code

                
                #==================False NumberMark Decryption=====================#
                if mark:
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(mark.mark) - 1
                    mymark=mark.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(mymark).encode()))
                    external_mark_dict= {'external_mark': decrypted_message.decode()}
                    exnl_value = external_mark_dict['external_mark'] 
                    
                    finalmark_list=float(exnl_value)
                else:
                    external_mark_dict= {'external_mark': 'NA'}
                

                #==================Student Moderation Mark Decryptions=========================================#
                studmodemarks = StudentModerationMark.objects.filter(digital_false_no=digi_mark).all()
                
                if not studmodemarks:
                    
                    studmodemarks="NA"

                else:
                    stud_value=0
                    for studmodemark in studmodemarks :
                        with open ("pvt_key_me.pem", "r") as privatefile:
                            private_key = privatefile.read()
                        
                        f = Fernet(private_key.encode())
                        
                        lenth=len(studmodemark.mark) - 1
                        mystudmark=studmodemark.mark[2:lenth]
                        
                        decrypted_message = f.decrypt((str(mystudmark).encode()))
                        studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}
                        
                        stud_value =studmoder_mark_dict['studexternal_mark'] 

                        finalmark_list = float(finalmark_list) + float(stud_value)
                    
                #=====================Student Grace Mark Decryptions =========================#
                studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_mark).first()
                

                if not studgracemark:
                    studgracemark = 'NA'

                else:
                    stud_grc_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(studgracemark.mark) - 1
                    mystudgrace=studgracemark.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(mystudgrace).encode()))
                    studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                    
                    stud_grc_value =studgrace_mark_dict['studgrace_mark']
                    finalmark_list = float(finalmark_list) + float(stud_grc_value)
                
                #==================== plvfmarkentry ====================================#
                plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no=digi_mark,student_semester_course__student_semester_id=pk2).first()
                
                if not plvfmarkentry:
                    plvfmarkentry = 'NA'
                else:
                    plvf_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(plvfmarkentry.mark) - 1
                    plvfmark=plvfmarkentry.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(plvfmark).encode()))
                    plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                    
                    plvf_value =plvf_mark_dict['plvf_mark']
                    finalmark_list = float(finalmark_list) + float(plvf_value)
                extre_vale=list(filter(lambda x:x.get('course_code')==cors_code,externalmark_list))
                
                if extre_vale:
                    extr_value_dict=extre_vale[0]
                    extr_value_dict['final']+=finalmark_list 
                else:
                    finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code}
                d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=d_f_no.digital_false_no, status_id=ACTIVE_STATE)
                if wth_hld:
                    finalmark_dict['externalstatus'] = False
                else:
                    finalmark_dict['externalstatus'] = True
                    abst = ExamRegistrationCourseMapper.objects.filter(
                        student_semester_course = mark.digital_false_no.exam_registration_course.student_semester_course
                    ).first()
                    if abst.status_id == 25 or abst.status_id == 26:
                        finalmark_dict['externalstatus'] = 'Absent'
                externalmark_list.append(finalmark_dict)
                # externalmark_list.append(finalmark_dict)
            #-------- Grade card fetching -----------------------------------
            digital_marks_list=[]
            falsenumbermark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
            for false_mark in falsenumbermark:
                # digi_mark=false_mark.digital_false_no
                digital_marks_list.append(false_mark.digital_false_no)
            if falsenumbermark:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digital_marks_list)
                gradeserializer = GradeCardSerializer(gradecard,many=True)
            
            else:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)

                gradeserializer = GradeCardSerializer(gradecard,many=True)

            grade_list=[]
            gragdata=gradeserializer.data
            for grd in gragdata:
                grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "total": grd['description']})
            #------------------------------------------------------------------------------
            # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

            #examprgmsem mapping to get semester
            
            exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=pk1)
            current_semester=exmprgmsemeter.programme_semester.semester.title
            prgm_id = exmprgmsemeter.programme_semester.programme.id
            prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
            final_sem=prgmsem.semester.title
            #condition checking current semester equal to final semester
            if current_semester==final_sem:
                cgpa_status=True
                mark_dict_list ={"status":cgpa_status}
            else:
                cgpa_status=False

                sgpa= SGPA.objects.filter(student_semester_id=pk2)
                sgpaserilizer =SGPASerializer(sgpa,many=True)

                mark_dict_list ={"status":cgpa_status,"sgpa_mark":sgpaserilizer.data}

            external_data=[]
            new_data=[]


            f = Fernet(private_key.encode())

            if len(externalmark_list) > 0:
                course_codes = []
                for ext in externalmark_list:
                    for inte in internalmark_list:
                        if ext['course_code'] == inte['course_code']:
                            x=float(ext['final'])+float(inte['inern']) 
                            external_data.append({"externalstatus":ext['externalstatus'], "course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":ext['final'],"coure":inte['course_code']})
                            
                graderesultstatr=[]
                for i in grade_list:
                    for j in  external_data:
                        if i['grade_couser'] == j['coure']:
                            graderesultstatr.append(i['grade_status'])
                            if(j['coure'] not in course_codes):
                                lenth=len(i['total']) - 1
                                plvfmark=i['total'][2:lenth]
                                decrypted_message = f.decrypt((str(plvfmark).encode()))
                                new_data.append({"externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':i['grade_status'],'total':decrypted_message.decode(),'grade':i['grade'],'intern':j['intern']})
                            course_codes.append(j['coure'])
            else:
                for inte in internalmark_list:
                    external_data.append({"externalstatus":'ABSENT', "course_name":inte['course_name'],"total":'-',"intern":inte['inern'],"final":'-',"coure":inte['course_code']})
            
                graderesultstatr=[]
                for j in  external_data:
                    new_data.append({"user": int(request.user.id), "externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':'ABSENT','total':j['total'],'grade':'ABSENT','intern':j['intern']})
            
            new_one = []
            sem_total = 0

            for x in range(len(new_data), len(internalmark_list)):
                sem_total += internalmark_list[x]['inern']
                try:
                    cors = CourseMaster.objects.filter(code=internalmark_list[x]['course_code']).first().id
                    credit = CourseParamsValue.objects.filter(course_parms_programme_type_id=BTECH_CORS_PARM, course_id=cors).first().course_parmas_value
                except:
                    credit = '-'
                internalmark_list[x]['credit'] = credit
                new_one.append(internalmark_list[x])

            for x in new_data:
                sem_total += float(x['total'])
                try:
                    cors = CourseMaster.objects.filter(code=x['course_code']).first().id
                    credit = CourseParamsValue.objects.filter(course_parms_programme_type_id=BTECH_CORS_PARM, course_id=cors).first().course_parmas_value
                    x['credit'] = credit
                except:
                    x['credit'] = '-'

            stud_data["user"] = request.user.id, 
            stud_data["intern_mark"] = new_one, 
            stud_data["internal_data"] = new_data,
            stud_data["sgpa_list"] = mark_dict_list, 
            stud_data["internalmark_list2"] = internalmark_list2
            stud_data["sem_total"] = sem_total


            # mark_list_type = MarkListTypeMaster.objects.filter(name=ORIGINAL_MARK_LIST).first()
            ser_no = random.randint(1111111, 9999999)
            std_mark = StudentMarkList()
            std_mark.serial_num = ser_no
            std_mark.ref_num = ser_no
            std_mark.exam_registration = examreg.first()
            std_mark.description = "Result Printed"
            std_mark.created_by_id = request.user.id
            std_mark.created_on = timezone.now()
            std_mark.save()

            std_mark_print = StudentMarkListPrintStatus()
            std_mark_print.stud_mark_list_id = std_mark.id
            std_mark_print.description = "Result Printed"
            std_mark_print.created_by_id = request.user.id
            std_mark_print.created_on = timezone.now()
            std_mark_print.save()

            stud_data["serial_num"] = ser_no
            stud_data["print_id"] = std_mark.id

            with open ("public_sm.pem", "r") as privatefile:
                private_key = privatefile.read()
            
            fernet_pvt_key = Fernet(private_key.encode())

            pvt_key = "pk=" +  std_mark.id + ", date=" + str(std_mark.created_on)
            pvt_key_str = str(pvt_key)
            pvt_key_bytes = bytes(pvt_key_str, 'utf-8')

            qr_data = fernet_pvt_key.encrypt(pvt_key_bytes)

            stud_data["qr_data"] = qr_data
            
            return format_response(
                True,
                EXAM_SCHLD_FETCH_SUCCESS_MSG,
                data=stud_data,
                status_code=status.HTTP_201_CREATED,
                template_name='exam-result/sem_mark_list_of_btech.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

# --------------------------------------

class SectionResultStudentDetails(ListAPIView):
    def post(self,request):
        try:
            exam_reg = ExamRegistration.objects.filter(
                    exam_id=request.data['exam_id'],
                    student_semester__student_details__student__user=request.data['student_id']
                ).first()
            student = SectionResultSerializer(exam_reg.student_semester).data
            # -----------------------------------------------------------------------------
            # user= request.user
            exam =request.data["exam_id"]
            std_usr_id = request.data["student_id"]
            exam_id = Examination.objects.get(id=exam)
            user=User.objects.filter(id=std_usr_id).first()  #Student User Id
            examreg = ExamRegistration.objects.filter(student_semester__student_details__student__user=std_usr_id,exam=exam_id)
            # prgm_grp_ttl = examreg.first().student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_group.title
            
            request.data['candidate_code']=user.username
            request.data['exam'] = exam_id.id
            request.data['prgm'] =  examreg.first().student_semester.colg_batch_prgm_sem.prgm_semester.programme.id
            request.data['sem'] = request.data['semester'] 
            
            request.data['request_type'] = ERP_API_TYPE_STUDENT_RESULT_VIEW
            

            other_api_url = 'http://10.20.20.105/certificates/single-student-details-marklist/'+str(user)
            # other_api_url = 'http://erp:8000/certificates/single-student-details-marklist/'+str(user)
            # other_api_url = 'http://10.20.20.142/certificates/single-student-details-marklist/'+str(user)


            api_key = 'a205ce2c1554fb6f3d905805c99c8078d41d5a01'
            
            headers = {
                'Authorization': f'Token {api_key}',
                'Accept': 'application/json',
                'Content-Type': 'application/json',
                'data':json.dumps(request.data)
            }

            try:
                response = requests.get(other_api_url, headers=headers,verify=False)
                response.raise_for_status()  # This checks for HTTP error responses
                api_resp=response.json()
                api_resp_data = api_resp['data']
                print("\n DATA :",api_resp_data) 
            except Exception as e:
                logger.error(e,exc_info=True)
            return format_response(True,STUDENT_RESULT_SUCCESS_MSG,data={"user":request.user.id,"mark_data":api_resp_data,"student_info":student},status_code=status.HTTP_200_OK,template_name='exam-result/section_result_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)  
