import code
import imp
from operator import truediv
from re import T
import re
from util.models import AffiliatedCollege, District
from util.urls import *
import logging,traceback
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from django.contrib.auth import authenticate,login as lg, logout
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.models import Token
import random
from rest_framework import permissions
from rest_framework.views import APIView
from django.contrib import messages     # message
#email
from iteration_utilities import unique_everseen 
from .serializers import *
from util.constants import *
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMessage 
from django.conf import settings 
from django.core.mail import send_mail 
from django.core import mail 
from django.template.loader import render_to_string 
from django.utils.html import strip_tags 
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from  util.models import *
from util.serializers import *
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from simple_history.utils import bulk_create_with_history,bulk_update_with_history

import logging,traceback
  
#================mfa===============#
from mfa.models import User_Keys
logger = logging.getLogger(__name__)

class StudentReport(APIView):
    def post(self,request):
        
        try:

            jsondata=request.data
            district_id=jsondata['district_id']
            college_id=jsondata['college_id']
            pgm_id=jsondata['pgm_id']
            yoa_id=jsondata['yoa_id']
            studsem=StudentSemester.objects.filter(colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=pgm_id,
            student_details__admission_year_id=yoa_id,
            colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id=college_id,status_id__in=[ACTIVE_STATE,PENDING_STATE])
            
            for i in studsem:
                print("\njjjj",i.id)
            # studdet=StudentDetail.objects.filter(id__in=studsem)
            #studdet=StudentSemester.objects.filter(id__in=studsem)
         
            studlist=StudentListSerializer(studsem,many=True).data
            print("\n mmmmm",studlist)
            stud_list=(list(unique_everseen(studlist)))
            stud_list.sort(key=lambda x: x.get("code"))


            return format_response(True,"success",{'studlist':stud_list},status_code=status.HTTP_200_OK,template_name="student_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')    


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
                    if colg.district.id==15:
                        continue
                    district_list.append(colg.district.id)

            
            final_list = list(dict.fromkeys(district_list))
            
            district = District.objects.filter(id__in=final_list).order_by('id')
            serializer_class = DistrictSerializers(district,many=True)
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='student_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
class CandidateCode(APIView):
    def post(self,request):
        try:
            jsondata=request.data
            c_code=jsondata['c_code']
            studett=StudentSemester.objects.filter(student_details__candidate_code=c_code).first()
            if (studett!=None):
                studlist=StudentListSerializer(studett).data
            else:
                return format_response(False,STUDENT_NOT_FOUND,{},status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')
            student_data=[]
            student_data.append(studlist)
            return format_response(True,"success",{'studlist':student_data},status_code=status.HTTP_200_OK,template_name="student_list.html")

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')            

class CollegeList(APIView):   
    def get(self,request):
        try:            
            jsondata = request.GET.get
            distinct_id = jsondata('district_id')       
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
            
            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district=distinct_id).order_by('code')
     
            # college_list=AffiliatedCollege.objects.filter(district=distinct_id).all()
            college = CollegeSerializer(college_list,many=True)
            
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'college_list':college.data},status_code=status.HTTP_200_OK,template_name="student_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)





class ProgrammeList(APIView):
    def get(self,request):
      try:
        jsondata=request.GET.get
        college_id=jsondata('college_id') 
        collegedept=CollegeDepartment.objects.filter(college_id=college_id)
        collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
        collegebatchprg=CollegeBatchProgramme.objects.filter(college_programm__in=collegeprg)
        ProgrammeList=[]
        for collbatch in collegebatchprg:
            programmeser=SlzrProgramme(collbatch.college_programm.programme)
            ProgrammeList.append(programmeser.data)
        Programmelist=list(unique_everseen(ProgrammeList))

        return format_response(True,FETCH_SUCCESS_MSG,data={"pgmlist":Programmelist},status_code=status.HTTP_201_CREATED,template_name='student_list.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')


class AdmissionyearList(APIView):
    def get(self, request):
        try:
            jsondata = request.GET.get
            college_id = jsondata('college_id')
            prgm_id = jsondata('pgm_id')
            # years=AdmissionYearMaster.objects.filter().all()
            # admissionyearlist=AdmissionYearSerializer(years,many=True)
          
            clgprogramme=CollegeBatchProgramme.objects.filter(college_programm__college_department__college_id=college_id ,college_programm__programme__id=prgm_id)
            admissionyearlist=[]
            
            for collbatch in clgprogramme:
                admissionser=AdmissionYearSerializer(collbatch.batch.academic_year)
                admissionyearlist.append(admissionser.data)
        # sem=ProgrammeSemester.objects.filter(programme=prgm_id)
        # sem_list=[i.semester for i in sem]
        # sem_ser=SemesterMasterSerializer(sem_list,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={"yearlist":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='student_list.html')
        except Exception as e: 
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')
     

        
class CandidateView(APIView):
    def post(self,request):
        try:
            
            c_code=request.data.get('c_code')
            coll_id = request.data.get('college_id')
            yoa_id=request.data.get('yoa_id')
            pgm_id=request.data.get('pgm_id')
            ccode=request.data.get('ccode')
            
            #for collegewise search c_code will be null
            if (c_code==""):
                c_code=ccode
                
            
            student_id=StudentDetail.objects.get(candidate_code=c_code).id
            sttd_id=StudentDetail.objects.get(candidate_code=c_code).student_id
            
            #for candidatewise search coll_id will be null
            if (coll_id==""):
                college_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id',flat=True).filter(student_details_id=student_id).first()
                # college= StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name',flat=True).filter(student_details_id=student_id).first()

            else:
                college_id=coll_id
                
            college=AffiliatedCollege.objects.get(id=college_id).name
            col_code=AffiliatedCollege.objects.get(id=college_id).code

            
            pgm=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__programme__name',flat=True).filter(student_details_id=student_id).first()
            prgm_code=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__programme__code',flat=True).filter(student_details_id=student_id).first()
            deptid=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__department__id').filter(student_details_id=student_id).first() 
            dept=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__department__title').filter(student_details_id=student_id).first()
            sem=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__semester__name',flat=True).filter(student_details_id=student_id).last() 
            user_id=StudentBase.objects.values_list('user_id',flat=True).get(id=sttd_id)
            birthdate=UserProfiles.objects.values_list('date_of_birth',flat=True).get(user_id=user_id)
            dob=birthdate.strftime("%d-%m-%Y")
            
            #for candidatewise search yoa_id will be null
            admisyr = int(c_code[3:5])
            adyr = AdmissionYearMaster.objects.values('admission_year')
        
            admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
        
            if admissionYear:
                admissionyear = admissionYear[0]

            if (yoa_id==""):
                admityear=StudentDetail.objects.values_list('admission_year__admission_year',flat=True).filter(id=student_id).first()
            else:
                admityear=AdmissionYearMaster.objects.get(id=yoa_id).admission_year

            desig=[LECTURE_ID]
            teach=CollegeTeacher.objects.filter(teacher__user__groups__in=desig,college_id=college_id,department_id=deptid).all().values_list('teacher_id')
            
            if teach:
                teacherbase=TeacherBase.objects.filter(id__in=teach).all().values_list('user_id')
                tutors=UserProfiles.objects.filter(user_id__in=teacherbase).all().values_list('full_name')
            else:
                tutors='NA'
            
            try:
                img_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
                 
            except:
                img_url = ""
            
            fee_status=StudentBase.objects.values_list('fee_concession_status',flat=True).get(id=sttd_id)
            community_id=StudentBase.objects.values_list('community_id',flat=True).get(id=sttd_id)   
            if community_id:
                community=CommunityMaster.objects.values_list('name').get(id=community_id)
            else:
                community='NA'

            userprofile_id=UserProfiles.objects.values_list('id',flat=True).get(user_id=user_id)
            caste_id=UserProfiles.objects.values_list('caste_id',flat=True).get(user_id=user_id)

            if caste_id:
                caste=UserCasteMaster.objects.values_list('name',flat=True).get(id=caste_id)
                rel_id=UserCasteMaster.objects.values_list('religion_id',flat=True).get(id=caste_id)    
                religion=UserReligionMaster.objects.values_list('name',flat=True).get(id=rel_id)
            else:
                caste='NA'
                religion='NA'
            
            
            fullname=UserProfiles.objects.values_list('full_name',flat=True).get(user_id=user_id)
            address=UserAddress.objects.values_list('address_line_1','address_line_2','address_line_3','city_name','zip_code').get(user_profile_id=userprofile_id)
            fname=User.objects.values_list('first_name').get(id=user_id)
            lname=User.objects.values_list('last_name').get(id=user_id)
            nation_id=UserAddress.objects.values_list('country_id').get(user_profile_id=userprofile_id)
            mobile=UserProfiles.objects.values_list('mobile_number').get(user_id=user_id)
            gendr=UserProfiles.objects.values_list('gender_id').get(user_id=user_id)
            email=User.objects.values_list('email').get(id=user_id)
            user=request.user
            grouppermission=user.groups.filter(name__in=[SECTION_OFFICER_PRINTING]).exists()
            
            
            return format_response(True,FETCH_SUCCESS_MSG,data={'fullname':fullname,'c_code':c_code, 'ccode':ccode, 'college':college,'dob':dob,
            'year':admityear,'dept':dept,'pgm':pgm,'sem':sem,'caste':caste,'fees':fee_status,'gender':gendr,
            'fname':fname,'lname':lname,'nation':nation_id,'mob':mobile,'email':email,'tutor':tutors,
            'religion':religion,'address':address,'img':img_url,'community':community,'grpper':grouppermission},
            status_code=status.HTTP_201_CREATED,template_name='student_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')


class UpdateStudent(APIView):

    def post(self,request):
        updated_by = request.user
        updated_on = timezone.now()
        try:
            #college_id=request.data['college_id']
            mail=request.data['mail']
            mobile=request.data['mobile']
            ccode=request.data['ccode']
            fname=request.data['firstname']
            lname=request.data['lastname']
            fullname=request.data['fullname']
            addr1=request.data['addr1']
            addr2=request.data['addr2']
            addr3=request.data['addr3']
            city=request.data['city']
            pin=request.data['pin']
            feeconc=request.data['feeconc']
            gender=request.data['gender']
            DoB=str(request.data['dob'])
            password=request.data['password']
            c_code=request.data['c_code']
            
            if (c_code==""):
                c_code=ccode

                print('ccode',ccode)


            studid=StudentDetail.objects.get(candidate_code=c_code).student_id 
            user_id=StudentBase.objects.get(id=studid).user_id
            
            student=User.objects.filter(id=user_id).first()
            student.first_name=fname
            student.last_name=lname           
            student.email=mail
            ccode=student.username
            
            

            if(password=='true'):
                student.set_password(ccode)
            student.save()

            #personal details edit
            studprofile=UserProfiles.objects.filter(user_id=user_id).first()
            studprofile.full_name=fullname
            studprofile.mobile_number=mobile
            studprofile.gender_id=gender
            studprofile.date_of_birth=DoB
            studprofile.updated_on=updated_on
            studprofile.updated_by=updated_by
            studprofile.save()

            #concession edit
            conc=StudentBase.objects.filter(id=studid).first()
            if(feeconc=='true'):
                conc.fee_concession_status=True
            else:
                conc.fee_concession_status=False
            conc.updated_on=updated_on
            conc.updated_by=updated_by
            conc.save()
            
            #address edit
            studaddress=UserAddress.objects.filter(user_profile_id=studprofile.id).first()
            studaddress.address_line_1=addr1
            studaddress.address_line_2=addr2
            studaddress.address_line_3=addr3
            studaddress.city_name=city
            studaddress.zip_code=pin
            studaddress.updated_by=updated_by
            studaddress.updated_on=updated_on
            studaddress.save()
            

            return format_response(True,STUD_EDIT_MSG,status_code=status.HTTP_201_CREATED,template_name='student_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')

class StudentDeactivate(APIView):

    def put(self,request):
        updated_by = request.user
        updated_on = timezone.now()
        try:
            jsondata=request.data
            
            code=jsondata['code']
            
            
            studid=StudentDetail.objects.get(candidate_code=code).student_id      
            
            user_id=StudentBase.objects.get(id=studid).user_id
            deact=User.objects.filter(user_id=user_id).first()
            deact.is_active=False
            # deletestatus = State.objects.get(label=DELETE)
            # del1=UserProfiles.objects.get(user_id=user_id)
            # del1.status=deletestatus
            # del1.save()
            # del2=StudentBase.objects.get(user_id=user_id)
            # del2.status=deletestatus
            # del2.save()
            # del3=StudentDetail.objects.get(student_id=studid)
            # del3.status=deletestatus
            # del3.save()
            # del4=StudentSemester.objects.filter(student_details_id=studdetid)
            # for i in del4:
            #     i.status=deletestatus
            #     i.save()
            return format_response(True,STUD_DELETE_MSG,status_code=status.HTTP_201_CREATED,template_name='student_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')
        
class CollegeTeacherProgrammeCourses(APIView):
    def post(self,request):
        try:
            details = json.loads(request.body)
            email = details.get('email')
            
            user = User.objects.filter(email = email).first()

            teacher = TeacherBase.objects.filter(user = user).last()
            colg_tcr = CollegeTeacher.objects.filter(teacher = teacher).first()
            colg_tcr_prgm = CollegeTeacherProgramme.objects.filter(college_teacher = colg_tcr).all()
            tcr_courses = CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm__in = colg_tcr_prgm).all().order_by('academic_year','teacher_prgm__college_programm__programme__code')

            courses = [crs.colg_batch_cors.prgm_cors_sem.course for crs in tcr_courses]
            crs_details = []
            
            for i in courses:
                crs_details.append({"course_id":i.id,"course_code":i.code, "course_name":i.title})

            course_details = list(unique_everseen(crs_details))

            return JsonResponse(course_details, safe=False)
        
        except Exception as e:
            logger.error(e)
            return "NA"

class CoursesSyllabusUnit(APIView):
    def post(self,request):
        try:
            details = json.loads(request.body)
            course_id = details.get('course_id')

            prg_course = ProgrammeCourseSemester.objects.filter(course_id = course_id).first()
            syllabus = SyllabusDetails.objects.filter(programme_course_semester = prg_course).order_by("id").first()

            syllabus_units = SyllabusUnit.objects.filter(syllabus_details = syllabus).all().order_by("unit")

            units = []
            for i in syllabus_units:
                units.append({"unit_id":i.id, "unit_name":i.unit_name, "unit":i.unit})

            unit_details = list(unique_everseen(units))

            return JsonResponse(unit_details, safe=False)
        
        except Exception as e:
            logger.error(e)
            return "NA"
        
class ExamReportProgrammeTypeFetch(APIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
         
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
                
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection, programme__programme_type_id__in = CREDIT_TYPE).order_by('-programme__programme_type__title')

            prog_type = [{"type_id":prg.programme.programme_type.id , "type_title":prg.programme.programme_type.title} for prg in subsectionprg]
            programme_types = list(unique_everseen(prog_type))

            return format_response(True,"success",data = {'programme_types':programme_types},status_code=status.HTTP_201_CREATED,template_name='student_exam_report.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_exam_report.html')
        
class ExamReportProgrammeGroupFetch(APIView):
    def post(self,request):
        try:
            type_id = request.data['prog_type']

            prog = Programme.objects.filter(programme_type_id = type_id).all()
            prog_groups = [{"group_id": prg.programme_group.id, "group_title":prg.programme_group.title} for prg in prog]

            programme_groups = list(unique_everseen(prog_groups))

            return format_response(True,"success",data = {'programme_groups':programme_groups},status_code=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamReportProgrammeClassFetch(APIView):
    def post(self,request):
        try:
            type_id = request.data['prog_type']
            group_id = request.data['prog_group']

            prog = Programme.objects.filter(programme_type_id = type_id, programme_group_id = group_id).all()
            prog_classes = [{"class_id":prg.programme_class.id, "class_title":prg.programme_class.title} for prg in prog]

            programme_classes = list(unique_everseen(prog_classes)) 

            return format_response(True,"success",data = {'programme_classes':programme_classes},status_code=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamReportProgrammeFetch(APIView):
    def post(self,request):
        try:
            type_id = request.data['prog_type']
            group_id = request.data['prog_group']
            class_id = request.data['prog_class']

            prog = Programme.objects.filter(programme_type_id = type_id, programme_group_id = group_id, programme_class_id = class_id).all().order_by("code")
            progs = [{"prg_id":prg.id, "prg_title":prg.title, "prg_code":prg.code} for prg in prog]

            programmes = list(unique_everseen(progs))

            return format_response(True,"success",data = {'programmes':programmes},status_code=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamReportSemesterFetch(APIView):
    def post(self,request):
        try:
            programme_id = request.data['prog']

            programme = Programme.objects.filter(id = programme_id).first()
            prg_sem = ProgrammeSemester.objects.filter(programme = programme).all()

            sems = [{"sem_id":sem.semester.id, "sem_title":sem.semester.title} for sem in prg_sem]

            semester = list(unique_everseen(sems))

            return format_response(True,"success",data = {'semester':semester},status_code=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamReportExaminationFetch(APIView):
    def post(self,request):
        try:
            programme_id = request.data['prog']
            semester = request.data['sem']

            programme = Programme.objects.filter(id = programme_id).first()
            prg_sem = ProgrammeSemester.objects.filter(programme = programme, semester_id = semester).first()

            exam_res = ResultPublish.objects.filter(status_id = RESULT_PUBLISHED).values_list("exam").distinct()

            exm_sem = ExamProgrammeSemesterMapping.objects.filter(programme_semester = prg_sem, exam__in = exam_res).all().order_by("-exam__code")
            exam = [{"exam_id":exm.exam.id, "exam_title":exm.exam.title, "exam_code":exm.exam.code} for exm in exm_sem]

            exams = list(unique_everseen(exam))

            return format_response(True,"success",data = {'exams':exams},status_code=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        
class ExamReportFinalFetch(APIView):
    def post(self,request):
        try:
            exm_id = request.data['exam_id']
            type_id = request.data['prog_type']

            exam = Examination.objects.filter(id = exm_id).first()
            stud_sems = ExamRegistration.objects.filter(exam = exam).values_list("student_semester").distinct()

            pass_stud_sems = StudentSemester.objects.filter(id__in = stud_sems, status_id = PASSED).all()

            exam_regs = ExamRegistrationCourseMapper.objects.filter(exam_registration__exam = exam, exam_type = 1).values_list("exam_registration").distinct()

            exm_regs = SGPA.objects.filter(exam_reg__in = exam_regs, status_id = PASSED).values_list("exam_reg").distinct()
            
            stud_exams = ExamRegistration.objects.filter(id__in = exm_regs).all().order_by("student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__code", "student_semester__student_details__candidate_code").exclude(student_semester__student_details__abc_portal_id = None)

            stud_exam_details = StudentExamRegistrationSerializer(stud_exams,many = True, context={'programme_type_id':type_id}).data

            return format_response(True,"success",data = {'student_exam_details':stud_exam_details},status_code=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
        


