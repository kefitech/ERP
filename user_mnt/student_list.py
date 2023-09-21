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
           # print(pgm_id)
            studsem=StudentSemester.objects.filter(colg_batch_prgm_sem__college_batch_prgm__college_programm__programme_id=pgm_id,
            student_details__admission_year_id=yoa_id,
            colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id=college_id,status_id=ACTIVE_STATE)
            
            # studdet=StudentDetail.objects.filter(id__in=studsem)
            #studdet=StudentSemester.objects.filter(id__in=studsem)
         
            studlist=StudentListSerializer(studsem,many=True).data
            stud_list=(list(unique_everseen(studlist)))
            #print(stud_list)
            stud_list.sort(key=lambda x: x.get("code"))


            return format_response(True,"success",{'studlist':stud_list},status_code=status.HTTP_200_OK,template_name="student_list.html")
        except Exception as e:
            #print(e)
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
                    # print(colg_addr)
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
    
   

class CollegeList(APIView):   
    def get(self,request):
        try:            
            jsondata = request.GET.get
            distinct_id = jsondata('district_id')       
            #print(distinct_id)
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
            
            #print(district_list)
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
                #print(admissionyearlist)s
        # sem=ProgrammeSemester.objects.filter(programme=prgm_id)
        # sem_list=[i.semester for i in sem]
        # sem_ser=SemesterMasterSerializer(sem_list,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={"yearlist":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='student_list.html')
        except Exception as e: 
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')
     
class ViewStudent(APIView):
   
    def post(self,request):
        
        try:
            
            college_id = request.data['college_id']
            yoa_id=request.data['yoa_id']
            pgm_id=request.data['pgm_id']
            ccode=request.data['ccode']
            college=AffiliatedCollege.objects.get(id=college_id).name
            #college=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__)
            admissionyear=AdmissionYearMaster.objects.get(id=yoa_id).admission_year
            student_id=StudentDetail.objects.get(candidate_code=ccode).student_id
            pgm=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__programme__name',flat=True).filter(student_details_id=student_id).first()
            deptid=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__department__id').filter(student_details_id=student_id).first()
            dept=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__department__title').filter(student_details_id=student_id).first()
            sem=StudentSemester.objects.values_list('colg_batch_prgm_sem__prgm_semester__semester__name',flat=True).filter(student_details_id=student_id).last()
            #admissionyear_id=StudentDetail.objects.values_list('admission_year_id',flat=True).get(candidate_code=ccode)
            user_id=StudentBase.objects.values_list('user_id',flat=True).get(id=student_id)
            birthdate=UserProfiles.objects.values_list('date_of_birth',flat=True).get(user_id=user_id)
            dob=birthdate.strftime("%d-%m-%Y")
            desig=[LECTURE_ID]
            teach=CollegeTeacher.objects.filter(teacher__user__groups__in=desig,college_id=college_id,department_id=deptid).all().values_list('teacher_id')
            print('count',teach)
            if teach:
                teacherbase=TeacherBase.objects.filter(id__in=teach).all().values_list('user_id')
                tutors=UserProfiles.objects.filter(user_id__in=teacherbase).all().values_list('full_name')
            else:
                
                tutors='NA'
            try:
                student_pic = UserProfiles.objects.get(user_id=user_id).profile_pic
                img_url= base64.b64encode(base64.b64decode(student_pic)).decode()  
            except:
                img_url = ""
            fee_status=StudentBase.objects.values_list('fee_concession_status',flat=True).get(id=student_id)
            community_id=StudentBase.objects.values_list('community_id',flat=True).get(id=student_id)   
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
            name=UserProfiles.objects.values_list('full_name',flat=True).get(user_id=user_id)
            address=UserAddress.objects.values_list('address_line_1','address_line_2').get(user_profile_id=userprofile_id)
            fname=User.objects.values_list('first_name').get(id=user_id)
            lname=User.objects.values_list('last_name').get(id=user_id)
            nation_id=UserAddress.objects.values_list('country_id').get(user_profile_id=userprofile_id)
            mobile=UserProfiles.objects.values_list('mobile_number').get(user_id=user_id)
            email=User.objects.values_list('email').get(id=user_id)
            return format_response(True,FETCH_SUCCESS_MSG,data={'name':name,'code':ccode,'college':college,'dob':dob,
            'year':admissionyear,'dept':dept,'pgm':pgm,'sem':sem,'caste':caste,'fees':fee_status,
            'fname':fname,'lname':lname,'nation':nation_id,'mob':mobile,'email':email,'tutor':tutors,
            'religion':religion,'address':address,'img':img_url,'community':community},
            status_code=status.HTTP_201_CREATED,template_name='student_list.html')
        except Exception as e:
            
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_list.html')


class UpdateStudent(APIView):

    def post(self,request):
        updated_by = request.user
        updated_on = timezone.now()
        try:            
            # college_id=request.data['college']
            mail=request.data['mail']
            mobile=request.data['mobile']
            ccode=request.data['ccode']
            fname=request.data['firstname']
            lname=request.data['lastname']
            studid=StudentDetail.objects.get(candidate_code=ccode).student_id 
            user_id=StudentBase.objects.get(id=studid).user_id
            student=User.objects.filter(id=user_id).first()
            student.first_name=fname
            student.last_name=lname           
            student.email=mail
            student.save()
            studprofile=UserProfiles.objects.filter(user_id=user_id).first()
            studprofile.full_name=fname.upper()+" "+lname.upper()
            studprofile.mobile_number=mobile
            studprofile.save()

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
