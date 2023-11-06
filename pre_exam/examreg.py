from django.shortcuts import render
from util.models import *
from util.serializers import *
from .serializers import *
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
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)
from datetime import datetime, date

logger=logging.getLogger(__name__)




class Registration(ListAPIView):
    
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
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)

            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True)
            programmegroups = ProgrammeGroupMasterSerializers(prgm_grp,many=True)
            programmeclasss = ProgrammeClassMasterSerializers(prgm_class,many=True)
            return format_response(True,PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,data={'programmegroups': programmegroups.data,'programmetypes': programmetypes.data,'programmeclasss': programmeclasss.data},status_code=status.HTTP_200_OK, template_name='exam-registration_view/exam_reg_view.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/exam_reg_view.html')    



class programmeselect(ListAPIView):
    
    def get(self, request):
        try:
            programmegroup_id = int(request.GET.get('programmegroup_id'))
            programmetype_id = int(request.GET.get('programmetype_id'))
            programmeclass_id = int(request.GET.get('programmeclass_id'))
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
            return format_response(True,PROGRAMME_FETCH_SUCCESS_MSG,data={'programmes':prgm },status_code=status.HTTP_200_OK, template_name='exam-registration_view/programmes.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/exam_reg_view.html')   
class Collegeselect(ListAPIView):
    def get(self, request):
        try:


            programme_id = request.GET.get('programme_id')
            cp_obj = CollegeProgramme.objects.all().filter(programme=programme_id).order_by('college_department__college__code')
            dep_id = []
            for i in cp_obj:
                dep_id .append(i.college_department)
            colleges = []   
            for i in dep_id :
                if i.college not in colleges:
                    colleges.append(i.college) 
            return format_response(True,COLLEGE_FETCH_SUCCESS_MSG,data={'colleges':colleges,'programmeid':programme_id},status_code=status.HTTP_200_OK, template_name='exam-registration_view/colleges.html')    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/exam_reg_view.html')    
    
                
class Schemeselect(ListAPIView):
    def get(self, request):
        try:

            programme_id = request.GET.get('programme_id')
            college_id = request.GET.get('college_id')
            scheme = SchemeMaster.objects.all()
            sch_list=[]

            unischeme=UniversityRegulationSchemeProgramme.objects.filter(programme=programme_id)
            for scheme in unischeme:
                sch = SchemeMaster.objects.filter(id=scheme.scheme_id).all()
                for sch in sch:
                    sch_list.append(sch)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'programmeid':programme_id,'scheme':sch_list,'collegeid':college_id},status_code=status.HTTP_200_OK, template_name='exam-registration_view/scheme.html')    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
    
                
class Semesterselect(ListAPIView):
    def get(self, request):
        try:
            programme_id = request.GET.get('programme_id')
            scheme_id = request.GET.get('scheme_id')
            sem_list=[]
            sem=ProgrammeSemester.objects.filter(programme=programme_id)
            for sem in sem:
                semester=SemesterMaster.objects.filter(id=sem.semester_id)
                for semester in semester:
                    sem_list.append(semester)
            return format_response(True,SEMESTER_FETCH_SUCCESS_MSG,data={'schemeid':scheme_id,'programmeid':programme_id,'semesters':sem_list},status_code=status.HTTP_200_OK, template_name='exam-registration_view/semester.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/programmes.html')    
   
class Registrationview(ListAPIView):
    
    
    def get(self,request):
        try:
            program = int(request.GET.get('programme_id'))
            semester = int(request.GET.get('semester_id'))  
            scheme = int(request.GET.get('scheme_id'))  
            college = int(request.GET.get('college_id'))
            exam = int(request.GET.get('exam_id'))
            student_details=[]
            states=[PRINCIPAL_APPROVED,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE,ACTIVE_STATE]
            collobk=CollegeDepartment.objects.filter(college=college).all()
            prgm=CollegeProgramme.objects.filter(college_department__in=collobk,programme=program).all()
            collbatchprgm=CollegeBatchProgramme.objects.filter(college_programm__in=prgm).all()
            programmesem=ProgrammeSemester.objects.filter(semester=semester,programme=program).first()
            collbatch_prgmsem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__in=collbatchprgm).all()
            programobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesem,scheme=scheme)
            
            total_student=ExamRegistration.objects.filter(exam=exam).count()
            exreg=ExamRegistration.objects.filter(exam_id=exam,status_id__in=states).order_by('student_semester__student_details__candidate_code')
            for reg in exreg:
                student=StudentSemester.objects.filter(id=reg.student_semester_id,colg_batch_prgm_sem__in=collbatch_prgmsem)
                for stu in student:
                    stddet=StudentDetail.objects.filter(id=stu.student_details_id)       
                    for det in stddet:
                        stdbase=StudentBase.objects.filter(id=det.student_id)
                        for stub in stdbase:
                            detail=UserProfiles.objects.filter(user=stub.user_id)
                            for stud in detail:
                                examcoumap=ExamRegistrationCourseMapper.objects.filter(exam_registration=reg.id)
                                if stub.community:
                                    cmt = stub.community.name
                                else:
                                    cmt="NA"
                                student_dict={'name': stud.full_name,'candidate_code':det.candidate_code,'admission_year':det.admission_year.admission_year,'fee_concession':stub.fee_concession_status,'community':cmt,'scribe':stu.is_scribe_required,'id':stud.id,'status':reg.status,'reg_type':examcoumap.first().exam_type.name,'id':reg.id,'student_semester_id': reg.student_semester_id
                                }
                                student_details.append(student_dict)
                        # for det in stddet:
                        #     stdbase=StudentBase.objects.filter(id=det.student_id)
                        #     for stub in stdbase:
                        #         detail=UserProfiles.objects.filter(user=stub.user_id)
                        #         for stud in detail:
                        #             examcoumap=ExamRegistrationCourseMapper.objects.filter(exam_registration=reg.id)
                                    
                        #             if stub.community:
                        #                 cmt = stub.community.name
                        #             else:
                        #                 cmt="NA"
                        #             student_dict={'name': stud.full_name,'candidate_code':det.candidate_code,'admission_year':det.admission_year.admission_year,'fee_concession':stub.fee_concession_status,'community':cmt,'scribe':student.is_scribe_required,'id':stud.id,'status':reg.status,'reg_type':examcoumap.first().exam_type.name,'id':reg.id,'student_semester_id': reg.student_semester_id
                        #             }
                        #             student_details.append(student_dict)
            return format_response(True,EXAM_REG_SUCESS_FETCH_MSG,{"student_details":student_details,'prmid':program,'semid':semester,'schemeid':scheme,'exam':exam,'clgid':college},status_code=status.HTTP_200_OK,template_name="exam-registration_view/student.html")        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/student.html')    
            

class Examview(ListAPIView):
    def get(self,request):
        try:

            program = int(request.GET.get('programme_id'))
            semester = int(request.GET.get('semester_id')) 
            scheme = int(request.GET.get('scheme_id'))  
            states=[PRINCIPAL_APPROVED,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE,ACTIVE_STATE]
            programmesem=ProgrammeSemester.objects.filter(semester=semester,programme=program).first()
            programobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesem,scheme=scheme)
            exam_final = []
            for prgm in programobj:
                exams = Examination.objects.filter(id = prgm.exam_id, status_id__in=states)
                for exam in exams:
                    exam_final.append(exam)
            return format_response(True,EXAM_REG_SUCESS_FETCH_MSG,{"exams":exam_final},status_code=status.HTTP_200_OK,template_name="exam-registration_view/exam.html")        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/exam.html')    
      

class Courselist(ListAPIView):
    def get(self,request,pk):
        try:
            exreg=ExamRegistration.objects.filter(id=pk).first()
            examcoumap=ExamRegistrationCourseMapper.objects.filter(exam_registration=exreg)
            coulist=ExamRegistrationCourseMappingSerializer(examcoumap,many=True)
            student=StudentSemester.objects.filter(id=exreg.student_semester_id).first()
            profile=UserProfiles.objects.filter(user=student.student_details.student.user).first()
            payment=tbl_payment_details.objects.filter(exam_registration=exreg,payment_status_id=ACTIVE_STATE).first()
            paymentser=Paymentdetailsserializer(payment)
            return format_response(True,EXAM_REG_SUCESS_FETCH_MSG,{'name': profile.full_name,"course_details":coulist.data,'payment':paymentser.data},status_code=status.HTTP_200_OK,template_name="exam-registration_view/student.html")        
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='exam-registration_view/student.html')    



class ExamRegistrationStudentDetailsView(APIView):

    def get(self, request,pk):
        
        # student_semester_id = request.data['student_semester_id']
        student_semester_id =request.GET.get('student_semester_id')
        # exam_reg_id = request.data['exam_reg_id']
        exam_reg_id = pk
        
        try:
            student_detail = StudentSemester.objects.get(id=student_semester_id).student_details
            student_base = student_detail.student
            user_profile = UserProfiles.objects.get(user=student_base.user)
            user_address = UserAddress.objects.get(user_profile=user_profile)
            colg_batch_prgm_sem = StudentSemester.objects.get(id=student_semester_id).colg_batch_prgm_sem
            fee_concession = student_base.fee_concession_status

            exam_reg_courses = ExamRegistrationCourseMapper.objects.filter(exam_registration=ExamRegistration.objects.get(id=exam_reg_id)).order_by('student_semester_course__prgm_sem_course__course_order')
            
            courses = []
            for exam_reg_course in exam_reg_courses:
                course_obj = exam_reg_course.student_semester_course.prgm_sem_course.course
                courses.append({'code': course_obj.code, 'name': course_obj.name})
            
            fees = []
            exam_reg_pyment = ExamRegistrationPaymentType.objects.filter(exam_registration_id=exam_reg_id).first()
            
            if exam_reg_pyment:
                reg_pyment_typ = exam_reg_pyment.payment_type
                
                if reg_pyment_typ.id == 1:
                   
                    payment_history = tbl_payment_details.objects.filter(exam_registration_id=exam_reg_id).first()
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
                      
                elif reg_pyment_typ.id == 2:
                   
                    payment_history = kucash_receipt_master.objects.filter(exam_registration_id=exam_reg_id).first()
                    
                    if payment_history:
                        if payment_history.amount:
                            amount = payment_history.amount
                        else:
                            amount= 0
                        if payment_history.rcpt_date_time:
                            txn_date = payment_history.rcpt_date_time
                            dt = datetime.strftime(txn_date, '%d-%m-%Y')
                        else:
                            dt="NA"
                        
                        fees.append({"amount":amount,"txn_date":dt,"payment_method":EXAMREG_EPAYMENT_PORTAL})
                    else:
                        fees.append({"amount":0,"txn_date":"NA","payment_method":EXAMREG_INTEGRATED_GATEWAY})
                else:
                    amount =0
                    txn_date = "NA"
                    fees.append({"amount":amount,"txn_date":txn_date,"payment_method":FEE_COCESSION_NAME})
            
           
            student_name = user_profile.full_name
            try:
                student_pic = user_profile.profile_pic
                student_photo = base64.b64encode(base64.b64decode(student_pic)).decode()  
            except:
                student_photo = ""
            candidate_code = student_detail.candidate_code
            student_address = user_address.address_line_1 + ', ' + user_address.address_line_2 + ', ' + user_address.address_line_3 + ', ' + user_address.district.title + ', ' + user_address.province.title + ' - ' + user_address.zip_code
            college_name = colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name
            programme_name = colg_batch_prgm_sem.prgm_semester.programme.title
            semester_name = colg_batch_prgm_sem.prgm_semester.semester.code

            return format_response(True,FETCH_SUCCESS_MSG,{'studentName': student_name, 'studentPhotoUrl': student_photo, 'candidateCode': candidate_code, 'studentAddress': student_address, 'collegeName': college_name, 'programmeName': programme_name, 'semesterName': semester_name, 'courses': courses, 'fees': fees},status_code=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,FETCH_FAIL_MSG,{},status_code=status.HTTP_400_BAD_REQUEST)





class ExamRegistrationStudentListPrint(ListAPIView):
    def get(self,request):
        try:
            program = int(request.GET.get('pgrm_id'))
            semester =int(request.GET.get('sem_id'))
            scheme = int(request.GET.get('scheme_id'))
            college = int(request.GET.get('colg_id'))
            exam=int(request.GET.get('exam_id'))
            # student_details=[]
            states=[PRINCIPAL_APPROVED,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE,ACTIVE_STATE]
            collobk=CollegeDepartment.objects.filter(college=college).all()
            prgm=CollegeProgramme.objects.filter(college_department__in=collobk,programme=program).all()
            collbatchprgm=CollegeBatchProgramme.objects.filter(college_programm__in=prgm).all()
            programmesem=ProgrammeSemester.objects.filter(semester=semester,programme=program).first()
            collbatch_prgmsem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__in=collbatchprgm).all()
            programobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester=programmesem,scheme=scheme)
            se=ProgrammeSemester.objects.get(programme=program,semester=semester)
            sname=se.semester.title
            sn=se.semester.name
            sc=se.semester.code
            cl=AffiliatedCollege.objects. get(id= college)
            pg=Programme.objects.get(id=program)
            college_name =cl.name
            college_code =cl.code
            programme_name=pg.name
            programme_code=pg.code
            programme_class=pg.programme_class.title
            for prg in programobj:

                sem_obj=ExamProgrammeSemesterMapping.objects.filter(exam_id=exam).first()
                sem_name=sem_obj.programme_semester.semester.title
                course_obj=ProgrammeCourseSemester.objects.filter(programme_semester__programme_id=program).first()
                allcs=ProgrammeCourseSemester.objects.filter(programme_semester__programme_id=program,programme_semester__semester=sem_obj.programme_semester.semester).all().distinct('course_num','course__code').order_by('course_num')
                cscode=[]
                cstitle=[]
                crcname=[]
                for cs in allcs:
                    if cs.course.code not in cscode:
                        cscode.append(cs.course_num)
                    if cs.course.title not in cstitle:
                        cstitle.append(cs.course.title)
                    if cs.course.code not in crcname:
                        crcname.append(cs.course.code)
                course_data = zip(cscode, cstitle,crcname)

                edata=Examination.objects.get(id=exam)
                emonth=edata.month
                eyear=edata.year
                total_student=ExamRegistration.objects.filter(exam=exam).count()
                exreg=ExamRegistration.objects.filter(exam_id=exam,status_id__in=states).order_by('student_semester__student_details__candidate_code')
                # for reg in exreg:
                #     student=StudentSemester.objects.filter(id=reg.student_semester_id,colg_batch_prgm_sem__in=collbatch_prgmsem)
                #     for stu in student:
                #         stddet=StudentDetail.objects.filter(id=stu.student_details_id)       
                #         for det in stddet:
                #             stdbase=StudentBase.objects.filter(id=det.student_id)
                #             for stub in stdbase:
                #                 detail=UserProfiles.objects.filter(user=stub.user_id)
                #                 for stud in detail:
                #                     examcoumap=ExamRegistrationCourseMapper.objects.filter(exam_registration=reg.id).order_by('student_semester_course__prgm_sem_course__course_order')
                #                     coulist=ExamRegistrationProgrammeCourseMappingSerializer(examcoumap,many=True)
                #                     academic=[]
                #                     acadict={'exam_name':prg.exam.title,'scheme':prg.scheme.title,'course':coulist.data} #,'program_name':prg.programme.title
                #                     academic.append(acadict)
                #                     if stub.community:
                #                         cmt = stub.community.name
                #                     else:
                #                         cmt="NA"
                #                     if stud.gender:
                #                         gender = stud.gender.name
                #                     else:
                #                         gender = "NA"
                #                     student_dict={'name': stud.full_name,'candidate_code':det.candidate_code,'gender':gender,'academic':academic}
                #                     student_details.append(student_dict)
            exmcentr = ExaminationCenter.objects.filter(College__id=college).first()
            examcenter_id = exmcentr.id
            # exmregcntr = ExamRegistrationCentreMapper.objects.filter(Q(exam_center=examcenter_id) & Q(exam_registration__exam=exam) & Q(exam_registration__status_id__in=(LECTURE_APPROVED,HOD_APPROVED,PRINCIPAL_APPROVED,ACTIVE_STATE,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE))).all()
            exmregcntr = ExamRegistrationCentreMapper.objects.filter(Q(exam_center=examcenter_id) & Q(exam_registration__exam=exam) & Q(exam_registration__status_id__in=states)).all()
            examregserializer = ExamRegistrationCentreMapperSerializer_examreglist(exmregcntr,many=True,context={"exam_id":exam})
            serializer_data = sorted(examregserializer.data, key=lambda k: k['student_code'])
            print(serializer_data)
            return format_response(True,EXAM_REG_SUCESS_FETCH_MSG,{'examregprint':serializer_data,'clcode':college_code,'programmecode':programme_code,'programmeclass':programme_class,'exammonth':emonth,'examyear':eyear,'collegename':college_name,'pgrmname':programme_name,'semestercode':sname,'csdata':course_data},status_code=status.HTTP_200_OK,template_name="nominal_roll.html")        
        except Exception as e:
                logger.error(e,exc_info=True)
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='nominal_roll.html')    
            


           
