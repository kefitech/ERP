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




class Withheld(ListAPIView):
    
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
                    # dup_typ.append({'prgm_typ_id':exm['prgm_typ_id']})
                    # dup_cls.append({'prgm_cls':exm['prgm_cls']})


      
            programme_type = list(unique_everseen(dup_typ))
            # programme_group = list(unique_everseen(dup_grp))
            
            # programme_class = list(unique_everseen(dup_cls))            
        
            return format_response(True,WITHELD_PRG_GROUP_FECTH,data={"prg_typ":programme_type},status_code=status.HTTP_200_OK,template_name='with_held.html')
            # return format_response(True,WITHELD_PRG_GROUP_FECTH,data={"prg_typ":programme_type,"prg_cls":programme_class,"prg_grp":programme_group},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ProgrammeGroupList(ListAPIView):  
    def post(self, request):
        try:
            
            jsondata=request.data
            prg_type=jsondata['prg_typ']
            prgm_type_id = []
            prgm_type = ProgrammeTypeMaster.objects.filter(title=prg_type)
            for i in prgm_type:
                 prgm_type_id.append(i.id)

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgm_type_id).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="programme_management.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    

class ProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prg_type=jsondata['prg_typ']
            prgm_type_id = []
            prgm_type = ProgrammeTypeMaster.objects.filter(title=prg_type)
            for i in prgm_type:
                 prgm_type_id.append(i.id)

            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id__in=prgm_type_id).order_by('-programme__title')  
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegeneration.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    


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
        
     
    

            return format_response(True,WITHELD_EXAM_FECTH,data={"exam_list":examlist},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class programmewitheld(ListAPIView):

    def post(self,request):

        try:
            prgtype=request.data["prgtype"]
        
            prgclass=request.data["prgclass"]
            prggroup=request.data["prggroup"]
            # prggr=ProgrammeGroupMaster.objects.get(id=prggroup)
            # prgcls=ProgrammeClassMaster.objects.get(id=prgclass)
            # prgt=ProgrammeTypeMaster.objects.get(title=str(prgtype))
            prgt = []
            prgm_type = ProgrammeTypeMaster.objects.filter(title=prgtype)
            for i in prgm_type:
                 prgt.append(i.id)
            # user = request.user  
            # states=[ACTIVE_STATE,PENDING_STATE]
            # staffbase=StaffBase.objects.filter(user=request.user).first()
            
            # staffsection=StaffSection.objects.filter(staff=staffbase)
            # subsection=[]
            # for  subsect in staffsection:
            #     subsection.append(subsect.sub_section)
            
            # subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            
            # prgm=[]
            # for subsectprg in subsectionprg:
            #     if subsectprg.programme not in prgm:
            #         prgm.append(subsectprg.programme)
            prgrms = Programme.objects.filter(
                programme_class_id = prgclass,
                programme_group_id = prggroup,
                programme_type_id__in = prgt,
                status_id = ACTIVE_STATE
            ).distinct('code').order_by('code')
            programme_class_serializer = ProgrammeMasterSerializers(prgrms, many=True)
            return format_response(True,WITHELD_PRG_FECTH,data={"prgm_list":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name='with_held.html')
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

            return format_response(True,WITHELD_SCHEME_FECTH,data={"scheme_list":schemelist},status_code=status.HTTP_200_OK,template_name='with_held.html')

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

        
            return format_response(True,WITHELD_SEM_FECTH,data={"semester_list":semesterlist},status_code=status.HTTP_200_OK,template_name='with_held.html')


        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)






class candidatewitheld(ListAPIView):

    def post(self,request):

        try:

            prgtype=request.data["prg"]
            exam_id = request.data['exam']
            prgme=Programme.objects.get(id=int(prgtype))
            sem=request.data["sem"]
            prgsem=ProgrammeSemester.objects.filter(programme=prgme.id,semester=sem).values_list('id',flat=True)
       
            exm_list=list(prgsem) 
            examYear = ExaminationAdmissionYear.objects.filter(exam_id = exam_id)
            exam_yr =[]
            for i in examYear:
                exam_yr.append(i.admission_year.admission_year)
            exmreg=ExamRegistration.objects.filter(exam_id=exam_id,status_id=13)
            stusemid=[i.student_semester.id for i in exmreg]

            collegeprg=CollegeBatchProgrammeSemester.objects.filter(prgm_semester__in=exm_list, college_batch_prgm__batch__academic_year__admission_year__in=exam_yr).values_list('id', flat=True)
            examYear=[]
            candidate_details=[]
            stud=StudentSemester.objects.filter(colg_batch_prgm_sem_id__in=collegeprg,id__in=stusemid)
            qusdata=StuedSerializer(stud,many=True,context={'exam_id': exam_id}).data           
            for qus in qusdata:
                exam_reg = WithHeldStudents.objects.filter(exam_registration_id__in = qus["exam_reg_id"],status_id = ACTIVE_STATE).count()
                
                candidate_details.append({"with_held":exam_reg,"student_id":qus["student_id"],"stuent_name":qus["student_full_name"],"candidate_code":qus["candidate_code"],"stud_sem_id":qus["id"]})

     

            return format_response(True,WITHELD_CAD_DETAILS,data={"candidate_details":candidate_details},status_code=status.HTTP_200_OK,template_name='with_held.html')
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
            return format_response(True,WITHELD_EXMYER_FECTH,data={"exam_year":exam_year},status_code=status.HTTP_200_OK,template_name='with_held.html')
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

            return format_response(True,WITHELD_COLLEGE_FECTH,data={"exam_center":exam_year},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)





class Withheldview(ListAPIView):

    def post(self,request):

        try:
      
            studid=request.data["sem"]
            examid=request.data['exam']
            studentsem=int(studid)
            studesem=StudentSemester.objects.get(id=int(studid))    

            examreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid)


            examregcourse=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examreg.id)
        
            courselist=[]
            digifalse=[]
            witheldid=WithHeldStudents.objects.filter(exam_registration_id=examreg.id)

            for wit in witheldid:
                withsutd=WithHeldStudentsCourse.objects.filter(with_held_id=wit.id)
                for wis in withsutd:
                    digifalse.append(wis.digital_false_no.id)
            for exm in examregcourse:
                digi=DigitalFalseNumber.objects.get(exam_registration_course_id=exm.id)
                

                if digi.id in digifalse:
                

                    courselist.append({'code':exm.student_semester_course.prgm_sem_course.course.code,'title':exm.student_semester_course.prgm_sem_course.course.title,'digi':digi.id,'status':True})
                
                else:
         
                    courselist.append({'code':exm.student_semester_course.prgm_sem_course.course.code,'title':exm.student_semester_course.prgm_sem_course.course.title,'digi':digi.id,'status':False})
            return format_response(True,WITHELD_COLLEGE_FECTH,data={"student_sem_id":studentsem,"course_list":courselist},status_code=status.HTTP_200_OK,template_name='with_held.html')
        except Exception as e:

           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class Withheldadd(ListAPIView):

    def post(self,request):

        try:
  
            created_by = request.user.id
            created_on = timezone.now()

        
            studid=request.data["sem"]
            examid=request.data['exam']
            comments=request.data["comments"]
    
            comment=str(comments)
    
       
            statusObj=State.objects.filter(label=ACTIVE).first()
            statusid=statusObj.id
        
            liste=request.POST.getlist('list[]')
    
            studesem=StudentSemester.objects.get(id=int(studid))    

            exmreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid) 

            witheld_exist=WithHeldStudents.objects.filter(exam_registration=exmreg)

# -------->The condition is put to add new entry for witheld for new withheld and to avoid creating new entries for already existing withheld students<-----
            
            #checking if student withheld entry already exists.If already exists updating the table
            if witheld_exist:
                for witheld_exist in witheld_exist:
                    witheld_exist.status_id=statusid
                    witheld_exist.description=comment
                    witheld_exist.updated_on=timezone.now()
                    witheld_exist.updated_by_id=request.user.id
                    witheld_exist.save()

                    crs_exist=WithHeldStudentsCourse.objects.filter(with_held=witheld_exist)
                    digi=DigitalFalseNumber.objects.filter(id__in=liste)
                
#If course already exist then update the existing entry in WithHeldStudentsCourse
#else creating new entry for subject in the WithHeldStudentsCourse table
                    
                    for i in digi:
                        if crs_exist.filter(digital_false_no=i).exists():
                            withstud=crs_exist.get(digital_false_no=i)
                            withstud.status_id=statusid
                            withstud.description=comment
                            withstud.updated_on=timezone.now()
                            withstud.updated_by_id=request.user.id
                            withstud.save()
                        else:
                            withstud=WithHeldStudentsCourse(created_by_id=created_by,created_on=created_on,with_held=witheld_exist,digital_false_no=i,description=comment,status_id=statusid)
                            withstud.save()

            #If Withheld entry does not exists creating new entry
            else:
    
                witheld=WithHeldStudents(created_by_id=created_by,created_on=created_on,exam_registration=exmreg,description=comment,status_id=statusid)

                witheld.save()

                digi=DigitalFalseNumber.objects.filter(id__in=liste)
            
                for dig in digi:
                    withstud=WithHeldStudentsCourse(created_by_id=created_by,created_on=created_on,with_held=witheld,digital_false_no=dig,description=comment,status_id=statusid)
                    withstud.save()

      
            return format_response(True,COURSE_WITHELD_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class Withheldpublish(ListAPIView):
    
    def post(self,request):

        try:
  
            created_by = request.user.id
            created_on = timezone.now()
            examid=request.data['exam']
            studid=request.data['sem']            
            if 'comments' in request.data:
                comments=request.data["comments"]
            else:
                comments = ''
            comment=str(comments)
    
       
            statusObj=State.objects.filter(label=PENDING).first()
            statusid=statusObj.id
        
            liste=request.POST.getlist('list[]')
    
            studesem=StudentSemester.objects.get(id=int(studid))    

            exmreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid) 

            pub_wtheld = WithHeldStudents.objects.filter(exam_registration=exmreg)
            for i in pub_wtheld:
                i.status_id = PENDING_STATE
                i.updated_on = timezone.now()
                i.updated_by_id = request.user.id
                i.save(update_fields=['status_id', 'updated_on', 'updated_by_id'])
                # i.save()
                course = WithHeldStudentsCourse.objects.filter(with_held_id=i, status_id=ACTIVE_STATE).all()
                for y in course:
                    y.status_id = PENDING_STATE
                    y.updated_on = timezone.now()
                    y.updated_by_id = request.user.id
                    y.save()
      
            return format_response(True,COURSE_WITHELD_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#To list the subjects selected as withheld to display in publish section 
class Withheldlist(ListAPIView):

    def post(self,request):

        try:
                            
            studid=request.data["sem"]
            examid=request.data['exam']
            studentsem=int(studid)
            studesem=StudentSemester.objects.get(id=int(studid))    
            examreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid)

            #To select reason for withheld to be displayed on publish section
            witheld_exist=WithHeldStudents.objects.get(exam_registration=examreg)

            comment=witheld_exist.description

            examregcourse=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examreg.id)
        
            courselist=[]
            digifalse=[]
            witheldid=WithHeldStudents.objects.filter(exam_registration_id=examreg.id)

            for wit in witheldid:
                withsutd=WithHeldStudentsCourse.objects.filter(with_held_id=wit.id)
                for wis in withsutd:
                    digifalse.append(wis.digital_false_no.id)
            for exm in examregcourse:
                digi=DigitalFalseNumber.objects.get(exam_registration_course_id=exm.id)
                

                if digi.id in digifalse:
                

                    courselist.append({'code':exm.student_semester_course.prgm_sem_course.course.code,'title':exm.student_semester_course.prgm_sem_course.course.title,'digi':digi.id,'status':True})
                
                else:
         
                    courselist.append({'code':exm.student_semester_course.prgm_sem_course.course.code,'title':exm.student_semester_course.prgm_sem_course.course.title,'digi':digi.id,'status':False})
            return format_response(True,WITHELD_COLLEGE_FECTH,data={"student_sem_id":studentsem,"course_list":courselist,'comment':comment},status_code=status.HTTP_200_OK,template_name='with_held.html')
        
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

