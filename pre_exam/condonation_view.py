from pre_exam.serializers import AdmissionYearSerializer, CondonationDocSerializer, CondonationlistviewSerializer, ProgrammeClassSerializer, ProgrammeGroupSerializer
from rest_framework.generics import ListAPIView
from util.models import *
from rest_framework.response import Response
from django.http import HttpResponse
from util.constants import *
import logging,traceback
from django.shortcuts import render
import json
from django.http import HttpResponse
from rest_framework import status
from util import loggings
from iteration_utilities import unique_everseen
from django.utils import timezone
from rest_framework.exceptions import (
 APIException,               
 ValidationError
)
from util.serializers import ProgrammePanelSerializers, ProgrammeTypeMasterSerializers, SchemeMasterSerializer, SemesterMasterSerializer

logger=logging.getLogger(__name__)




#================================================================================#
#                           CONDONATION GET API  START                           #
#================================================================================#

class Condonation(ListAPIView):

    def get(self,request):
        try:        
            programmegroups = ProgrammeGroupMaster.objects.all()
            programmetypes = ProgrammeTypeMaster.objects.all()
            programmeclasss = ProgrammeClassMaster.objects.all()        
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmegroups': programmegroups,'programmetypes': programmetypes,'programmeclasss': programmeclasss},status_code=status.HTTP_200_OK, template_name='condonation/condonation_view_university.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation/condonation_view_university.html')    


    def post(self,request):
        try:
            pgmtr_id = int(request.POST["programme_id"])
            clg_id = int(request.POST["college"])
            sem_id = int(request.POST["semester"]) 
            acd_id = int(request.POST["year"]) 
            clg_prg = CollegeProgramme.objects.get(college_department__college_id =clg_id,programme_id=pgmtr_id)
            clgbatch_prg = CollegeBatchProgramme.objects.get(batch__academic_year__id=acd_id,college_programm=clg_prg).id
            Prg_Sem = ProgrammeSemester.objects.get(programme=pgmtr_id,semester=sem_id)
            att_up = AttendanceUpload.objects.get(colg_batch_prgm_id=clgbatch_prg,prgm_semester=Prg_Sem)
            att_clg_wd = AttendanceCollegeWorkingDays.objects.get(attendance=att_up)
            working_days = AttendanceCollegeWorkingDays.objects.get(attendance=att_up).total_no_of_working_days
            att_stdlst = AttendanceStudents.objects.all().filter(attendance_colg_working_day=att_clg_wd)
            constd_attid =  []
            for atdd_std in att_stdlst:
                if AttendanceCondonationStudents.objects.filter(student_attendance=atdd_std).exists():
                    constd_attid.append(atdd_std)               
            stud_data = []            
            for att_std in constd_attid:                                
                stdet_obj = StudentDetail.objects.get(student=att_std.student)
                usr_obj = UserProfiles.objects.get(user=att_std.student.user)
                name = str(usr_obj.full_name)
                usr_id = str(usr_obj.user.id) 
                candt_code = str(stdet_obj.candidate_code)
                days = str(att_std.no_of_days_present)
                percentage = str(att_std.percentage)                
                st_conobj = AttendanceCondonationStudents.objects.get(student_attendance=att_std)
                status_t=str(st_conobj.status)
                if status_t == 'APPLIED':
                    status1="Applied"                   
                else:
                    status1 = "Not Applied"                    
                std_dict = dict(name=name,user_id=usr_id,candidate_code=candt_code,days_attended=days,percentage=percentage,status1=status1)
                stud_data.append(std_dict)
            clname_obj = AffiliatedCollege.objects.get(id=clg_id)
            clg_name = clname_obj.name
            sem_obj = SemesterMaster.objects.get(id=sem_id)
            sem_name = sem_obj.title
            return format_response(True,STUDENT_FETCH_SUCCESS_MSG,data={'stud_data':stud_data,'days':working_days},status_code=status.HTTP_200_OK,template_name='condonation/condonation_view_university.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation/condonation_view_university.html')    

            

            

#================================================================================#
#                           CONDONATION GET API  END                             #
#================================================================================#
    

#================================================================================#
#                          PROGRAMME SELECT API  START                           #
#================================================================================#

class ProgrammeSelect(ListAPIView):
    def get(self, request):
        try:
            programmegroup_id = int(request.GET.get('programmegroup_id'))
            programmetype_id = int(request.GET.get('programmetype_id'))
            programmeclass_id = int(request.GET.get('programmeclass_id'))
            programmes = Programme.objects.all().filter(programme_group=programmegroup_id,programme_type=programmetype_id,programme_class=programmeclass_id) 
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={'programmes':programmes },status_code=status.HTTP_200_OK, template_name='condonation/programmes.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation/programmes.html')    
    
                




#================================================================================#
#                          PROGRAMME SELECT API END                              #
#================================================================================#


#================================================================================#
#                            COLLEGE SELECT API START                            #
#================================================================================#

class CollegeSelect(ListAPIView):
    def get(self, request):


        try:
            programme_id = request.GET.get('programme_id')        
            clg_prg = CollegeProgramme.objects.all().filter(programme=programme_id)
            clg_list = []
            for clg in clg_prg:
                clg_list.append({"name":clg.college_department.college.name,"id":clg.college_department.college.id})
            colleges = list(unique_everseen(clg_list)) 
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={'colleges':colleges,'programmeid':programme_id},status_code=status.HTTP_200_OK, template_name='condonation/colleges.html') 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation/colleges.html')    
      

#================================================================================#
#                          COLLEGE SELECT API END                                #
#================================================================================#



#================================================================================#
#                            YEAR SELECT API START                               #
#================================================================================#

class YearSelect(ListAPIView):
    def get(self, request):
        try:
            programme_id = int(request.GET.get('programme_id'))
            college_id = int(request.GET.get('college_id'))
            clg_prg = CollegeProgramme.objects.all().filter(programme=programme_id)
            clg_dep_id =[]
            for cg_prgm in clg_prg:
                if cg_prgm.college_department not in clg_dep_id:
                    clg_dep_id.append(cg_prgm.college_department)       
            clg_dep =[]
            for cg_dep in clg_dep_id:
                if cg_dep.college.id ==  college_id:
                    clg_dep.append(cg_dep) 
            for col_dp in clg_dep:
                clg_dep =col_dp                       
            clg_prg = CollegeProgramme.objects.get (college_department=clg_dep,programme=programme_id) 
            clg_batch_prog = CollegeBatchProgramme.objects.all().filter(college_programm=clg_prg)
            batches = []
            for cg_bprg in clg_batch_prog:
                if cg_bprg.batch  not in batches:
                    batches.append(cg_bprg.batch)
            year = []        
            for bathch in batches:
                if bathch.academic_year not in year:
                    year.append(bathch.academic_year)     
            return format_response(True,YEAR_FETCH_SUCCESS_MSG,data={'collegeid':college_id,'programmeid':programme_id,'years':year},status_code=status.HTTP_200_OK, template_name='condonation/year.html') 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation/year.html')    
    
               




#================================================================================#
#                            YEAR SELECT API END                                 #
#================================================================================#

#================================================================================#
#                         SEMESTER SELECT API START                              #
#================================================================================# 

class SemesterSelect(ListAPIView):
    def get(self, request):
        try:
            programme_id = int(request.GET.get('programme_id'))
            college_id = int(request.GET.get('college_id'))
            year_id = int(request.GET.get('year_id'))        
            clg_prg = CollegeProgramme.objects.get(college_department__college_id =college_id,programme_id=programme_id)
            clgbatch_prg = CollegeBatchProgramme.objects.get(batch__academic_year__id=year_id,college_programm=clg_prg).id
            att_up= AttendanceUpload.objects.filter(colg_batch_prgm_id = clgbatch_prg,prgm_semester__programme_id=programme_id).all()
            sem_list =[]
            for att in att_up:
                sem_list.append({"name":att.prgm_semester.semester.name,"id":att.prgm_semester.semester.id})
            semesters = list(unique_everseen(sem_list))               
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'collegeid':college_id,'programmeid':programme_id,'semesters':semesters},status_code=status.HTTP_200_OK, template_name='condonation/semester.html') 
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation/semester.html')    
    
               


#================================================================================#
#                            SEMESTER SELECT API END                             #
#================================================================================#

#================================================================================#

class ProgrammeTypeList(ListAPIView):
    def get(self,request):
        try:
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
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmetypes': programmetypes.data},status_code=status.HTTP_200_OK, template_name='condonation_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')    

class ProgrammeGroupWithProgrammeType(ListAPIView):  
    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)         
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="condonation_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')    

class ProgrammeClassWithProgrammeGroup(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prg_type=jsondata['prg_typ_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prg_type).order_by('-programme__title')  
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassSerializer(prgm_class,many=True)
            return format_response(True,"success",{"prgclass":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="condonation_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')    


class ProgrammeList(ListAPIView):
    
    def get(self, request):
        try:
            
            programmegroup_id = request.GET['programmegroup_id']
            programmetype_id = request.GET['programmetype_id']
            programmeclass_id = request.GET['programmeclass_id']
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_class=programmeclass_id,programme__programme_type=programmetype_id,programme__programme_group=programmegroup_id).order_by('programme__code')
            prgm=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme not in prgm:
                    prgm.append(subsectprg.programme)
            programme_serializer=ProgrammePanelSerializers(prgm,many=True)
            return format_response(True,"success",data={'programmes':programme_serializer.data},status_code=status.HTTP_200_OK, template_name='condonation_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')   


class SchemeWithProgrammeList(ListAPIView):
    def get(self, request):
        try:

            programme_id = request.GET.get('programmeid')
            scheme = SchemeMaster.objects.all()
            sch_list=[]
            unischeme=UniversityRegulationSchemeProgramme.objects.filter(programme=programme_id)
            for scheme in unischeme:
                sch = SchemeMaster.objects.filter(id=scheme.scheme_id).all()
                for sch in sch:
                    sch_list.append(sch)
            scheme_serializer=SchemeMasterSerializer(sch_list,many=True)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'scheme':scheme_serializer.data},status_code=status.HTTP_200_OK, template_name='condonation_list.html')    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')    



class SchemeYearSemesterMapping(ListAPIView):
  def get(self,request):
      try:
        
        scheme_id=request.GET.get('scheme')
        prgm_id = request.GET.get('prgm')
        scheme_obj = SchemeSyllabusYear.objects.filter(scheme=scheme_id).distinct('admission_year')
        admissionyearlist=[]

        for collbatch in scheme_obj:
            admissionser=AdmissionYearSerializer(collbatch.admission_year)
            admissionyearlist.append(admissionser.data)

        sem=ProgrammeSemester.objects.filter(programme=prgm_id)
        sem_list=[i.semester for i in sem]
        sem_ser=SemesterMasterSerializer(sem_list,many=True)
        return format_response(True,FETCH_SUCCESS_MSG,data={"adm_list":admissionyearlist,'semesters':sem_ser.data},status_code=status.HTTP_201_CREATED,template_name='condonation_list.html')
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')
             


class CondonationListView(ListAPIView):
    def get(self,request):
      try:
        
        scheme_id=request.GET.get('scheme_id')
        prgm_id = request.GET.get('prg_id')
        semester_id=request.GET.get('sem_id')
        academicyr = request.GET.get('academic_year_id')
        stud_details = []
        condonation_objs = CondonationApplication.objects.filter(student_attendance__attendance_colg_working_day__attendance__prgm_semester__programme_id=prgm_id,student_attendance__attendance_colg_working_day__attendance__prgm_semester__semester_id=semester_id,student_attendance__attendance_colg_working_day__attendance__colg_batch_prgm__batch__academic_year_id=academicyr,status_id__in=[PRINCIPAL_APPROVED,ACTIVE_STATE]).all()
        serializer_data=CondonationlistviewSerializer(condonation_objs,many=True)
        return format_response(True,FETCH_SUCCESS_MSG,data={"condonationlist":serializer_data.data},status_code=status.HTTP_201_CREATED,template_name='condonation_list.html')
      except Exception as e: 
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')
             
class CondonationSingleView(ListAPIView):
    def get(self,request):
      try:
        
        student_id=request.GET.get('studentid')
        candidate_code = request.GET.get('candidate_code')
        college_code = request.GET.get('college_code')
        clg_obj = AffiliatedCollege.objects.get(code=college_code)
        college_name = clg_obj.name
        condonation_objs = CondonationApplication.objects.get(student_attendance=student_id,status_id__in=[PRINCIPAL_APPROVED,ACTIVE_STATE])
        cond_id=condonation_objs.id
        attendance_shortage = condonation_objs.att_shortage
        con_reason = condonation_objs.rec_reason
        recomended_by = condonation_objs.recommented_by_id
        user_objects = UserProfiles.objects.get(user=recomended_by)
        recomended_by_id =str(user_objects.full_name)
        stud_attendence_obj = AttendanceStudents.objects.get(id=condonation_objs.student_attendance_id)
        no_of_days = stud_attendence_obj.no_of_days_present
        percentage_att = stud_attendence_obj.percentage
        att_clg_obj = AttendanceCollegeWorkingDays.objects.get(id=stud_attendence_obj.attendance_colg_working_day_id)
        total_working_day = att_clg_obj.total_no_of_working_days
        usr_obj = UserProfiles.objects.get(user=stud_attendence_obj.student.user)
        
        full_name = str(usr_obj.full_name)
        gender_obj = usr_obj.gender
        stud_gendermaster=UserGenderMaster.objects.get(id=usr_obj.gender_id)
        try:
            student_pic = usr_obj.profile_pic
            student_photo = base64.b64encode(base64.b64decode(student_pic)).decode()  
        except:
            student_photo = ""
        gender = stud_gendermaster.name
        dob = usr_obj.date_of_birth.strftime("%d-%m-%Y")
        mobile = usr_obj.mobile_number
        emailid = User.objects.get(id=usr_obj.user_id)
        email = emailid.email
        conid = condonation_objs.id
        # pay_obj = CondonationApplicationPaymentStatus.objects.get(condonation_application=conid)
        # amount_paid = pay_obj.amount_to_paid
        fees = []
        cond_reg_pyment = CondonationApplicationPaymentStatus.objects.get(condonation_application=conid)
        
        if cond_reg_pyment:
            reg_pyment_typ = cond_reg_pyment.payment_type
            system_unique_id = cond_reg_pyment.system_unique_id
            
            if reg_pyment_typ.id == 1:
                
                payment_history = tbl_payment_details.objects.filter(system_unique_id=system_unique_id).first()
                if payment_history:
                    if payment_history.amount:
                        amount = payment_history.amount
                    else:
                        amount= 0
                    if payment_history.txn_date:
                        txn_date = payment_history.txn_date
                        dt = datetime.strftime(txn_date, '%d-%m-%Y')
                    else:
                        dt="NA"
                        
                    fees.append({"amount":amount,"txn_date":dt,"payment_method":EXAMREG_INTEGRATED_GATEWAY})
                else:
                    fees.append({"amount":0,"txn_date":"NA","payment_method":EXAMREG_INTEGRATED_GATEWAY})

            else:
                amount =0
                txn_date = "NA"
                fees.append({"amount":amount,"txn_date":txn_date,"payment_method":FEE_COCESSION_NAME})
    
        return format_response(True,FETCH_SUCCESS_MSG,data={'id':cond_id,'name':full_name,'candidatecode':candidate_code,'collegecode':college_code,'collegename':college_name,'attendanceshortage':attendance_shortage,'conreason':con_reason,'recomendedby':recomended_by_id,'noofdays':no_of_days,'percentageatt':percentage_att,'totalworkingday':total_working_day,'gender':gender,'dob':dob,'mobile':mobile,'email':email,'amount':fees,"image":student_photo},status_code=status.HTTP_201_CREATED,template_name='condonation_list.html')
      except Exception as e: 
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')


class CondonationDocsUploads(ListAPIView):
    def get(self,request):
      try:
        student_id=request.GET.get('studentid')
        candidate_code = request.GET.get('candidate_code')
        college_code = request.GET.get('college_code')
        
        doc_list = []
        docs = CondonationApplicationRequestDocument.objects.filter(student_attendance=student_id).all()
        for doccuments in docs:
            doc_list.append(doccuments)

        doc_serializer=CondonationDocSerializer(doc_list,many=True)
        return format_response(True,FETCH_SUCCESS_MSG,data={"doclist":doc_serializer.data},status_code=status.HTTP_201_CREATED,template_name='condonation_list.html')
      except Exception as e: 
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='condonation_list.html')

class CondonationApproval(ListAPIView):
    def post(self,request):
        approved_by = request.user
        updated_on = timezone.now() 
        try:
            jsondata = request.data
            cond_appli_id=jsondata.get('con_appl_id')
            text=jsondata.get('comments')
            cond_status=jsondata.get('next_status')
            MSG = "Application hasbeen approved successfully"
            status_fetch=State.objects.filter(label=cond_status).first()           
            cond_application=CondonationApplication.objects.filter(id=cond_appli_id,status_id=PRINCIPAL_APPROVED).first()
        
            cond_application.comments=text
            cond_application.updated_by=approved_by
            cond_application.updated_on=updated_on
            cond_application.status=status_fetch
            cond_application.save()
            if cond_status == "REJECTED":
               MSG = "Application hasbeen rejected successfully"

            return format_response(True,MSG,{},status_code=status.HTTP_201_CREATED,template_name="exam_list.html")
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='500.html')



    


        






        





