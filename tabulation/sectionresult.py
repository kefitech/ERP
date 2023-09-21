#Api for University Management
from xml.etree.ElementTree import Comment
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
from datetime import datetime as dt
from rest_framework import generics
from util.loggings import logging
logger=logging.getLogger(__name__)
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
from iteration_utilities import unique_everseen
from django.http import HttpResponseRedirect
from tabulation.serializers import *




class Sectionresult(ListAPIView):
    
    def get(self,request):

        try:

            user = request.user  
            states=[ACTIVE_STATE,PENDING_STATE]
            staffbase=StaffBase.objects.filter(user=request.user).first()
           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
        
            prgmee=[]

            dup_typ = []
            dup_grp = []
            dup_cls = []
             
            for prg in prgm:
                serialize_data=ProgrammeFetchSerializer(prg)
                prg_data = serialize_data.data
            
                prgmee.append(prg_data)
           
                for exm in  prgmee: 
                    
                    dup_typ.append({'prgm_type':exm['prgm_typ']})
                    dup_grp.append({'prgm_grp':exm['prgm_grp']})
                    dup_cls.append({'prgm_cls':exm['prgm_cls']})


      
            programme_type = list(unique_everseen(dup_typ))
            programme_group = list(unique_everseen(dup_grp)) 
            programme_class = list(unique_everseen(dup_cls))          
        
            return format_response(True,WITHELD_PRG_GROUP_FECTH,data={"prg_typ":programme_type,"prg_cls":programme_class,"prg_grp":programme_group},status_code=status.HTTP_200_OK,template_name='section_result_view.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)




class WitheldCollege(ListAPIView):

    def post(self,request):

        try:     
            exam=request.data["exm"]
            exame=Examination.objects.get(id=int(exam))
            examinationcen=ExaminationCenterExamMapping.objects.filter(exam_id=exame.id)
            exam_year=[]
            for i in examinationcen:
                data=ExamCenterFetchSerializer(i)
            
                examYear=[]
    
                qusdata=data.data
                examYear.append(qusdata)
                for exm in examYear:
                    exam_year.append({'ide':exm['ide'],'examcenter':exm['examcenter']})       

            return format_response(True,WITHELD_COLLEGE_FECTH,data={"exam_center":exam_year},status_code=status.HTTP_200_OK,template_name='section_result_view.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class programewitheld(ListAPIView):

    def post(self,request):

        try:

            prgtype=request.data["prgtype"]
        
            prgclass=request.data["prgclass"]
            prggroup=request.data["prggroup"]

            prggr=ProgrammeGroupMaster.objects.get(title=str(prggroup))
            prgcls=ProgrammeClassMaster.objects.get(title=str(prgclass))
            prgt=ProgrammeTypeMaster.objects.get(title=str(prgtype))
        

            user = request.user  
            states=[ACTIVE_STATE,PENDING_STATE]
            staffbase=StaffBase.objects.filter(user=request.user).first()
            
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
 
            progra=[]

            prgm_list=[]
            programme=[]
            for i in prgm:
                if str(i.programme_group.title) == str(prggroup) and str(i.programme_class.title) == str(prgclass):
                
                    new=Programme.objects.get(id=i.id,programme_type_id=prgt.id)
                    progra.append(new)

            for prg in progra:
                data=ProgrammeFetchSerializer(prg)
                qusdata=data.data
                prgm_list.append(qusdata)

            for exm in  prgm_list:
                programme.append({'ide':exm['ide'],'name':exm['name']})

            return format_response(True,WITHELD_PRG_FECTH,data={"prgm_list":programme},status_code=status.HTTP_200_OK,template_name='section_result_view.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class schemewitheld(ListAPIView):

    def post(self,request):

        try:

            prg=request.data["prg"]
    
            pgrm=Programme.objects.get(id=int(prg))

            scheme=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgrm.id)
            schemelist=[]
        
            for i in scheme:

                schemelist.append({'id':i.scheme.id,'scheme':i.scheme.title})

            return format_response(True,WITHELD_SCHEME_FECTH,data={"scheme_list":schemelist},status_code=status.HTTP_200_OK,template_name='section_result_view.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)






class semesterwitheld(ListAPIView):

    def post(self,request):


        try:

            prg=request.data["prg"]
    
            pgrm=Programme.objects.get(id=int(prg))

            semester=ProgrammeSemester.objects.filter(programme_id=pgrm.id)
            semesterlist=[]
        
            for i in semester:

                semesterlist.append({'id':i.semester.id,'semester':i.semester.title})

        
            return format_response(True,WITHELD_SEM_FECTH,data={"semester_list":semesterlist},status_code=status.HTTP_200_OK,template_name='section_result_view.html')


        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)






class candidatewitheld(ListAPIView):

    def post(self,request):

        try:

            prgtype=request.data["prg"]

            prgme=Programme.objects.get(id=int(prgtype))
            sem=request.data["sem"]
            prgsem=ProgrammeSemester.objects.filter(programme=prgme.id,semester=sem).values_list('id',flat=True)
       
            exm_list=list(prgsem) 
            collegeprg=CollegeBatchProgrammeSemester.objects.filter(prgm_semester__in=exm_list)

            examYear=[]
            candidate_details=[]
            for i in collegeprg:
                stud=StudentSemester.objects.filter(colg_batch_prgm_sem_id=i.id)
                data=StuedSerializer(stud,many=True)
                qusdata=data.data
                for qus in qusdata:
                    candidate_details.append({"student_id":qus["student_id"],"stuent_name":qus["student_full_name"],"candidate_code":qus["candidate_code"],"stud_sem_id":qus["id"],"mark":qus["mark"],"status":qus["status"]}) 

            
     

            return format_response(True,WITHELD_CAD_DETAILS,data={"candidate_details":candidate_details},status_code=status.HTTP_200_OK,template_name='section_result_view.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class Examyear(ListAPIView):

    def post(self,request):

        try:
            exam=request.data["exm"]
            exame=Examination.objects.get(id=int(exam))
            examYear=[]
            exam_year=[]
            data=ExamWitheldFetchSerializer(exame)
            qusdata=data.data
            examYear.append(qusdata)
            for exm in examYear:
                exam_year.append({'ide':exm['ide'],'monthandyear':exm['monthandyear']})
            return format_response(True,WITHELD_EXMYER_FECTH,data={"exam_year":exam_year},status_code=status.HTTP_200_OK,template_name='section_result_view.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



class ExamFetch(ListAPIView):

    def post(self,request):

        try:
            prgtype=request.data["prg"]
            prgme=Programme.objects.get(id=int(prgtype))
            sem=request.data["sem"]
            prgsem=ProgrammeSemester.objects.filter(programme=prgme.id,semester=sem).values_list('id',flat=True)
            exm_list=list(prgsem) 
            exam=Examination.objects.filter(prgm_sem__in=exm_list)
            examlist=[]
            for exm in exam:
                examlist.append({'examname':exm.title,'examid':exm.id})
        
     
    

            return format_response(True,WITHELD_EXAM_FECTH,data={"exam_list":examlist},status_code=status.HTTP_200_OK,template_name='section_result_view.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)






class SectionModalViewListing(APIView):
    
    def post(self,request):
        try:
            user= request.user
            exam_data =request.data["examvalue"]
            studentid =request.data["studid"]
            candidate_details=[]
            qusdata=[]
            studdetails=StudentSemester.objects.get(id=int(studentid))
            detailid=studdetails.student_details.id

          
            data=StuedSectionSerializer(studdetails)
            qusdata.append(data.data)
            for qus in qusdata:
                candidate_details.append({"student_id":qus["student_id"],"stuent_name":qus["student_full_name"],"candidate_code":qus["candidate_code"],"stud_sem_id":qus["id"],"programme":qus["programme"],"gender":qus["gender"],"caste":qus["caste"],"dateofbirth":qus["dateofbirth"],"photo_url":qus["photo_url"],"address":qus["address"],"subcaste":qus["subcaste"],"community":qus["community"],"college":qus["college"],"fee":qus["fee"]})

            exam_id = Examination.objects.get(id=int(exam_data))
            examreg = ExamRegistration.objects.filter(student_semester__student_details=detailid,exam=exam_id)
            examregcousr= ExamRegistrationCourseMapper.objects.filter(exam_registration__in = examreg,student_semester_course__student_semester__student_details=detailid).order_by('student_semester_course__prgm_sem_course__course_order')
            digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr)

            internalmark_list=[]
            internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course__student_semester__student_details=detailid).all().order_by('student_semester_course__prgm_sem_course__course_order')
           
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
                    internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                    
                    
                else:
                    intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                    internalmark_list.append(internal_mark_dict)

#External mark
            externalmark_list=[]
            studmodertatmark =[]
            stdgracemark = []
            
            falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
           
        
            for mark in falsenumark:
                # falsemark.append(mark)
                finalmark_list = 0
                digi_mark = mark.digital_false_no
                # print(digi_mark)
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
                    # print(finalmark_list,"finalmark_list")
                else:
                    external_mark_dict= {'external_mark': 'NA'}
                

                #==================Student Moderation Mark Decryptions=========================================#
                studmodemark = StudentModerationMark.objects.filter(digital_false_no=digi_mark).first()
                
                if not studmodemark:
                    
                    studmodemark="NA"

                else:
                    stud_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(studmodemark.mark) - 1
                    mystudmark=studmodemark.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(mystudmark).encode()))
                    studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}
                    
                    stud_value =studmoder_mark_dict['studexternal_mark'] 
                    # print(stud_value,"stud_value")

                    finalmark_list = float(finalmark_list) + float(stud_value)
                    # print(finalmark_list,"finalmark_list_data")
                    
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
                    # print(stud_grc_value,"stud_grc_value")

                    # print(finalmark_list,"finalmark_list")
                    finalmark_list = float(finalmark_list) + float(stud_grc_value)
                    # print(finalmark_list,"apppend grace mark")

                finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code,'externalstatus':'True'}
                externalmark_list.append(finalmark_dict)

            plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum,student_semester_course__student_semester__student_details=detailid)
            
            gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
            
            sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)

            #examprgmsem mapping to get semester

            exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=exam_id)
            current_semester=exmprgmsemeter.programme_semester.semester.title
            prgm_id = exmprgmsemeter.programme_semester.programme.id
            prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
            final_sem=prgmsem.semester.title

            #condition checking current semester equal to final semester
            if current_semester==final_sem:
                cgpa_status=True
            
            else:
                cgpa_status=False

            return format_response(True,WITHELD_CAD_DETAILS,data={"internal_data":internalmark_list,"external_data":externalmark_list,"candidate_details":candidate_details},status_code=status.HTTP_200_OK,template_name='section_result_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)   



