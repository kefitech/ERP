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
from tabulation.moderation import config_uat2
import psycopg2
from psycopg2.extras import Json
from django.db.models import Subquery, OuterRef


def mark_decrypt(data):
    try:
        with open("pvt_key_me.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        decrypted_mark = f.decrypt(
            (str(data[2 : len(data) - 1]).encode())
        ).decode()
        return float(decrypted_mark)
    except Exception as e:
        return 0.0



class Regenerate(ListAPIView):
    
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
            return format_response(True,REGENERATE_PRG_GROUP_FECTH,data={"prg_typ":programme_type},status_code=status.HTTP_200_OK,template_name='regenerate.html')
            # return format_response(True,WITHELD_PRG_GROUP_FECTH,data={"prg_typ":programme_type,"prg_cls":programme_class,"prg_grp":programme_group},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

# programme fetch 
        
class RegenerateProgrammeGroupList(ListAPIView):  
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
# programme class
class RegenerateProgrammeClassList(ListAPIView):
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




class programmeregenerate(ListAPIView):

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



class schemeregenerate(ListAPIView):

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






class semesterregenerate(ListAPIView):

    def post(self,request):


        try:

            prg=request.data["prg"]
    
            pgrm=Programme.objects.get(id=int(prg))

            semester=ProgrammeSemester.objects.filter(programme_id=pgrm.id).order_by('semester')
            semesterlist=[]
        
            for i in semester:

                semesterlist.append({'id':i.semester.id,'semester':i.semester.title})

        
            return format_response(True,WITHELD_SEM_FECTH,data={"semester_list":semesterlist},status_code=status.HTTP_200_OK,template_name='with_held.html')


        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExamFetchRegenerate(ListAPIView):

    def post(self,request):

        try:
            prgtype=request.data["prg"]
            scheme = request.data["schemeid"]
            prgme=Programme.objects.get(id=int(prgtype))
            sem=request.data["sem"]
            prgsem=ProgrammeSemester.objects.filter(programme=prgme.id,semester=sem).values_list('id',flat=True)
            exm_list=list(prgsem) 
            # exam=Examination.objects.filter(prgm_sem__in=exm_list)
            exam = ExamProgrammeSemesterMapping.objects.filter(exam__prgm_sem__in =exm_list,scheme_id = scheme)
            examlist=[]
            for exm in exam:
                examlist.append({'examname':exm.exam.title,'examid':exm.exam.id,'examcode' :exm.exam.code})
                
     
    

            return format_response(True,WITHELD_EXAM_FECTH,data={"exam_list":examlist},status_code=status.HTTP_200_OK,template_name='with_held.html')

        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class RegenerateExamyear(ListAPIView):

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

class RegenerateCollege(ListAPIView):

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




class candidateregenerate(ListAPIView):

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

            collegeprg=CollegeBatchProgrammeSemester.objects.filter(prgm_semester__in=exm_list, college_batch_prgm__batch__academic_year__admission_year__in=exam_yr)
            examYear=[]
            candidate_details=[]


            for i in collegeprg:
                exam_reg = ExamRegistration.objects.filter(student_semester__colg_batch_prgm_sem_id=i.id,exam__id =exam_id,status_id = 13 )
                stud = [exm.student_semester for exm in exam_reg]
                



                qusdata=StudRegenerateSerializer(stud,many=True).data
                for qus in qusdata:
                    

                    # exam_reg = WithHeldStudents.objects.filter(exam_registration_id__in = qus["exam_reg_id"],status_id = ACTIVE_STATE).count()
                    candidate_details.append({"student_id":qus["student_id"],"stuent_name":qus["student_full_name"],"candidate_code":qus["candidate_code"],"stud_sem_id":qus["id"],"stud_status":qus["status"]})


            return format_response(True,WITHELD_CAD_DETAILS,data={"candidate_details":candidate_details},status_code=status.HTTP_200_OK,template_name='regenerate.html')
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)






class Regenerateview(ListAPIView):

    def post(self,request):

        try:
      
            studid=request.data["sem"]
            examid=request.data['exam']
            studentsem=int(studid)
            studesem=StudentSemester.objects.get(id=int(studid))
            candidatecode = studesem.student_details.candidate_code
            studentid = studesem.student_details.student.user.id
            full_nameobj = UserProfiles.objects.filter(user__id = studentid).first()
            student_full_name= full_nameobj.full_name
            college_name = studesem.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name
            college_code = studesem.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code
            college = (college_name+" "+"("+college_code+")")
            examreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid,status_id = 13)
            examregcourse=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examreg.id).exclude(status_id__in=[69,26])
            exmregcrs = examregcourse.first()
            programme_class = exmregcrs.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
            
            # checking if the programme class is MPES,to show practical seperately

            programmeflag = False
            if programme_class == MPES:
                programmeflag = True

            prg_name=exmregcrs.student_semester_course.prgm_sem_course.programme_semester.programme.name
            prg_class=exmregcrs.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.title
            prg_code=exmregcrs.student_semester_course.prgm_sem_course.programme_semester.programme.code
            prg = (prg_class +" "+prg_name+" "+"("+prg_code+")")
    
            courselist=[]
            esalist = []
            digifalse=[]

            # checking if student has applied for revaluation or scrutiny to avoid regenerating
            sts_list = [RESULT_GENERATED,COMPLETED_STATE,SCRUTINY_MARK_NO_CHANGE]
            reval_flag = False
            reval_obj = RevaluationApplication.objects.filter(exam_registration__student_semester__id = studesem.id).first()
            reval_course_obj = RevaluationCourse.objects.filter(revaluation_application__exam_registration__student_semester__id = studesem.id,status__id__in = sts_list).first()
            if reval_obj:
                reval_flag = True
                if reval_course_obj:
                    reval_flag = False

            # checking if student is withheld to avoid regenerating
            withheld_flag = False
            withheld_obj = WithHeldStudents.objects.filter(exam_registration__student_semester__id = studesem.id,status__id = ACTIVE_STATE,exam_registration_id = examreg.id).first()
            if withheld_obj:
                withheld_flag = True

            #checking if the student is passed or failed 
            # getting sgpa,grandtotal and grade
            
            sgpa_status = SGPA.objects.filter(student_semester_id=studesem.id).last()
            stud_sgpa_status = sgpa_status.status.id  if sgpa_status else '-'
            stud_sem_status = studesem.status.id
            grand_total = mark_decrypt(sgpa_status.description)
            sgpa = sgpa_status.sgpa if sgpa_status.sgpa else '-'
            sem_grade = sgpa_status.grade if sgpa_status.grade else '-'

            
            
            if stud_sgpa_status == PASSED and stud_sem_status == PASSED:
                final_status = "PASS"
                
            else:
                final_status = "FAIL"
            
            #apply moderation only if it is not withheld,not applied for scrutiny or revaluation
            #moderationdefinitioncheck

            #apply moderation only if it is not withheld,not applied for scrutiny or revaluation

            if reval_flag==False and withheld_flag==False:
                moderation_definition_obj=ModerationDefinition.objects.filter(exam__id=examid).exists()
                if moderation_definition_obj:
                    if programme_class != MCA and programme_class != MBA:
                        #-------------To call procedure for deleting moderation if modderation already exist - start-------------------#

                        comment_text = '& deleted for result regeneration +'
                        input_data={"exam_reg_id":examreg.id}
                        params = config_uat2()
                        conn = psycopg2.connect(**params)
                        cur=conn.cursor()
                        cur.execute("CALL uok.moderation_delete_proc(%s, %s)", (Json(input_data), comment_text))
                        conn.commit()
                        conn.close()
                        #-------------To call procedure for deleting moderation if modderation already exist - end-------------------#


                    #-------------To call procedure for apply moderation - start-------------------#
                    #digitalfalseno
                    DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course__exam_registration__exam__id=examid).last()
                    programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                    programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                    programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                    programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
                    # student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
                    student_semester_id =studesem.id
                    # ------exam_obj=rev_crs_obj.revaluation_application.exam_registration.exam
                    moderation_definition_obj=ModerationDefinition.objects.filter(exam__id=examid).first()
                    moderation_definition_id=moderation_definition_obj.id
                    moderation_status_id=ModerationStatus.objects.filter(moderation_definition=moderation_definition_obj).first().id
                    user_id = request.user.id
                    moderation_id_array=[]
                    moderation_id_array.append(moderation_definition_id)
                    mod_status_id_list=[]
                    mod_status_id_list.append(moderation_status_id)
                    programme_type_list =[]
                    programme_type_list.append(programme_type_id)
                    programme_group_list = []
                    programme_group_list.append(programme_group_id)
                    programme_class_list = []
                    programme_class_list.append(programme_class_id)
                    programme_id_list = []
                    programme_id_list.append(programme_id)
                    student_semester_id_list = []
                    student_semester_id_list.append(student_semester_id)
                    effected_by_list = []
                    effected_by_list.append(user_id)
                    input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"moderation_definition":moderation_id_array,"moderation_status":mod_status_id_list,"student_semester":student_semester_id_list,"effected_by":effected_by_list}
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("call uok.moderation_effect_proc(%s,%s)",(Json(input_data),'res'))
                    conn.commit()
                    result = cur.fetchone()
                    conn.close()
                    #-------------To call procedure for apply moderation - end-------------------#
                
                    if result is None:
                        error_message = "Moderation was not successfully applied."
                        # Return or handle the error message as needed
                        return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)
                    else:
                        print("\n AFTER MODERATION : ", result[0])
            


            # for wit in witheldid:
            #     withsutd=WithHeldStudentsCourse.objects.filter(with_held_id=wit.id)
            #     for wis in withsutd:
            #         digifalse.append(wis.digital_false_no.id)
         
            for exm in examregcourse:
                digi=DigitalFalseNumber.objects.get(exam_registration_course_id=exm.id)
                reval_course = RevaluationCourse.objects.filter(revaluation_application__exam_registration__student_semester__id = studesem.id,
                                                                status__id__in = sts_list,
                                                                digital_false_no__exam_registration_course = exm)
                reval_scrtny_mrk = max(mark_decrypt(i.new_mark) for i in reval_course) if reval_course else 0                
                course = exm.student_semester_course.prgm_sem_course.course.id
                ca_mark = StudentSemesterCourseInternalMark.objects.filter(student_semester_course__student_semester__id = studesem.id,student_semester_course__prgm_sem_course__course__id = course).first()
                internal_mark = mark_decrypt(ca_mark.internal_mark) if ca_mark else '-'
                esa_mark = FalseNumberMark.objects.filter(digital_false_no = digi).first()
                
                esa_mark1 = FalseNumberMark.objects.filter(digital_false_no = digi)  #375222,356475
                practical =  PLVFMarkEntry.objects.filter(digital_false_no = digi,student_semester_course__student_semester__id = studesem.id).first()
                practical_mark = mark_decrypt(practical.mark) if practical else '-'
                total = GradeCard.objects.filter(digital_false_no = digi).first()
                #display practical mark in practical column if MPES otherwise show it in ESA COLUMN
                #(inner if else - checking if student in absent,then show absent)
                if programme_class == 18:
                    if esa_mark:
                        esamark = mark_decrypt(esa_mark.mark)
                        totalmark = mark_decrypt(total.description) if total else '-'
                        esamark = reval_scrtny_mrk if reval_scrtny_mrk>esamark else esamark
                    else:
                        if exm.status.id == ABSENT_STATE:
                           esamark  = 'AB'
                           totalmark = 'AB'
                        else:
                            esamark = '-' 
                            totalmark = mark_decrypt(total.description) if total else '-'
                    # esamark = mark_decrypt(esa_mark.mark) if esa_mark else '-'
                else:
                    #checking in Falsenomark
                    if esa_mark:
                        esamark = mark_decrypt(esa_mark.mark)
                        totalmark = mark_decrypt(total.description) if total else '-'
                        esamark = reval_scrtny_mrk if reval_scrtny_mrk>esamark else esamark

                    #checking in PLVF
                    elif practical:
                        esamark = mark_decrypt(practical.mark)
                        totalmark = mark_decrypt(total.description) if total else '-'
                    elif (exm.status.id == ABSENT_STATE):
                        esamark  = 'AB'
                        totalmark = 'AB'
                    else:
                        esamark = '-'
                        totalmark = mark_decrypt(total.description) if total else '-'
                    

                grace_mark = StudentGraceMark.objects.filter(digital_false_no = digi).first()
                gracemark = mark_decrypt(grace_mark.mark) if grace_mark else '-'
                # studmodemark = StudentModerationMark.objects.filter(digital_false_no=digi_mark).first()
                # gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
                # totalmark = mark_decrypt(total.description) if total else '-'
                creditpoint = mark_decrypt(total.credit_point) if total else '-'
                gradepoint = mark_decrypt(total.grade_point) if total else '-'
                grade = total.grade if total.grade else '-'
                moderation_obj = StudentModerationMark.objects.filter(digital_false_no=digi).first()
                moderation = mark_decrypt(moderation_obj.mark) if moderation_obj else '-'

 
                courselist.append({'code':exm.student_semester_course.prgm_sem_course.course.code,'title':exm.student_semester_course.prgm_sem_course.course.title,'digi':digi.id,'internalmark': internal_mark,'esamark':esamark,'practicalmark':practical_mark,'grace':gracemark,'totalmark':totalmark,"moderation":moderation,"creditpoint":creditpoint,"gradepoint":gradepoint,"grade":grade,'status':False})
            return format_response(True,WITHELD_COLLEGE_FECTH,data={"student_sem_id":studentsem,"course_list":courselist,"programmeflag":programmeflag,"finalstatus":final_status,"student_full_name":student_full_name,"prgm":prg,"college":college,"candidatecode":candidatecode,"grandtotal":grand_total,"sgpa":sgpa,"sem_grade":sem_grade,"revalflag":reval_flag,"withheldflag":withheld_flag},status_code=status.HTTP_200_OK,template_name='regenerate.html')
        except Exception as e:

           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


# class Withheldadd(ListAPIView):
#     def post(self,request):
#         try:
#             created_by = request.user.id
#             created_on = timezone.now()    
#             studid=request.data["sem"]
#             examid=request.data['exam']
#             comments=request.data["comments"] 
#             comment=str(comments)         
#             statusObj=State.objects.filter(label=ACTIVE).first()
#             statusid=statusObj.id       
#             liste=request.POST.getlist('list[]')   
#             studesem=StudentSemester.objects.get(id=int(studid))    
#             exmreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid)             
#             witheld=WithHeldStudents(created_by_id=created_by,created_on=created_on,exam_registration=exmreg,description=comment,status_id=statusid)
#             witheld.save()
#             digi=DigitalFalseNumber.objects.filter(id__in=liste)       
#             for dig in digi:
#                 withstud=WithHeldStudentsCourse(created_by_id=created_by,created_on=created_on,with_held=witheld,digital_false_no=dig,description=comment,status_id=statusid)
#                 withstud.save()     
#             return format_response(True,COURSE_WITHELD_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='with_held.html')
#         except Exception as e:
#            logger.error(e,exc_info=True)
#            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

# class Withheldpublish(ListAPIView):   
#     def post(self,request):
#         try: 
#             created_by = request.user.id
#             created_on = timezone.now()
#             examid=request.data['exam']
#             studid=request.data["sem"]
#             if 'comments' in request.data:
#                 comments=request.data["comments"]
#             else:
#                 comments = ''
#             comment=str(comments)      
#             statusObj=State.objects.filter(label=PENDING).first()
#             statusid=statusObj.id       
#             liste=request.POST.getlist('list[]')   
#             studesem=StudentSemester.objects.get(id=int(studid))    
#             exmreg=ExamRegistration.objects.get(student_semester_id=studesem.id,exam__id=examid) 
#             pub_wtheld = WithHeldStudents.objects.filter(exam_registration=exmreg)
#             for i in pub_wtheld:
#                 i.status_id = PENDING_STATE
#                 i.updated_on = timezone.now()
#                 i.updated_by_id = request.user.id
#                 i.save()
#                 course = WithHeldStudentsCourse.objects.filter(with_held_id=i, status_id=ACTIVE_STATE).all()
#                 for y in course:
#                     y.status_id = PENDING_STATE
#                     y.updated_on = timezone.now()
#                     y.updated_by_id = request.user.id
#                     y.save()    
#             return format_response(True,COURSE_WITHELD_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='with_held.html')

#         except Exception as e:
#            logger.error(e,exc_info=True)
#            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ResultRegeneration(ListAPIView):
    def post(self,request):
        try:
                
                studid=request.data["sem"]
                examid=request.data['exam']
                studentsem=int(studid)
                studesem=StudentSemester.objects.get(id=int(studid))
            #-------------To call procedure for generate result - start-------------------#

                result_generation_status_id=ResultGenerationStatus.objects.filter(exam=examid).first().id
                eval_type=4
                result_generation_status_id_list = []
                result_generation_status_id_list.append(result_generation_status_id)
                eval_type_id_list = []
                eval_type_id_list.append(eval_type)
                
                student_semester_id =studesem.id
                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course__exam_registration__exam__id=examid).last()
                programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id                
                programme_type_list =[]
                programme_type_list.append(programme_type_id)
                programme_group_list = []
                programme_group_list.append(programme_group_id)
                programme_class_list = []
                programme_class_list.append(programme_class_id)
                programme_id_list = []
                programme_id_list.append(programme_id)
                student_semester_id_list = []
                student_semester_id_list.append(student_semester_id)


                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"res_gen_status":result_generation_status_id_list,"student_semester":student_semester_id_list,"eval_type":eval_type_id_list}

                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("call uok.result_generate_proc(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()


                return format_response(True,COURSE_REGENERATE_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name='regenerate.html')


                
        except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

        
