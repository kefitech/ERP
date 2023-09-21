import ast
#from asyncio.windows_events import NULL
import string
#from tkinter import Label
from venv import create
from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from util.constants import *
from util.serializers import *
from django.contrib.auth.models import User
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import json
from util.models import  *
from datetime import datetime
from django.contrib import messages
# import logging
from util.loggings import logging
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.utils import timezone
import json
import pandas
from rest_framework.parsers import MultiPartParser
import csv, io
from django.shortcuts import render
from django import forms
from django.contrib.auth.models import User,Group

from random import randint
from cachetools import TTLCache
from cachetools import cached, LRUCache, TTLCache
from .serializers import *
from datetime import datetime,date
logger=logging.getLogger(__name__)
from django.contrib import messages

cache=TTLCache(1024,86400)

class EmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)
    def run(self):
        self.email.send()

class Util:
    @staticmethod
    def send_email(data):
        email = EmailMessage(
            subject=data['email_subject'], body=data['email_body'], to=[data['to_email']])
        EmailThread(email).start()

#####Enrollment Bulk Upload######
class EnrollmentDistrict(APIView):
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
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='student_enrollment_bulk_upload.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='student_enrollment_bulk_upload.html')

class DistrictCollegeMapping(APIView):
    def get(self,request):
      try:

        distict_id= request.GET['district_id']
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
            college_list=AffiliatedCollege.objects.filter(id__in=district_list,district=distict_id).order_by('code')
            college = CollegeSerializer(college_list,many=True)
        return format_response(True,FETCH_SUCCESS_MSG,data={"clglist":college.data},status_code=status.HTTP_201_CREATED,template_name='student_enrollment_bulk_upload.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_enrollment_bulk_upload.html')

class CollegeProgrammeMapping(APIView):
    def get(self,request):
      try:
        college_id= request.GET['college_id']
        collegedept=CollegeDepartment.objects.filter(college_id=college_id)
        collegeprg=CollegeProgramme.objects.filter(college_department__in=collegedept)
        collegebatchprg=CollegeBatchProgramme.objects.filter(college_programm__in=collegeprg)
        Programmelist=[]
        for collbatch in collegebatchprg:
            programmeser=ProgrammeClassSerializers(collbatch.college_programm.programme)
            Programmelist.append(programmeser.data)
        return format_response(True,FETCH_SUCCESS_MSG,data={"prglist":Programmelist},status_code=status.HTTP_201_CREATED,template_name='student_enrollment_bulk_upload.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_enrollment_bulk_upload.html')


class ProgrammeYearMapping(APIView):
  def get(self,request):
      try:
        jsondata = request.data
        college_id = request.GET['collegeid']
        prgm_id = request.GET['programme_id']
        clgprogramme=CollegeBatchProgramme.objects.filter(college_programm__college_department__college_id=college_id ,college_programm__programme__id=prgm_id)
        admissionyearlist=[]
        for collbatch in clgprogramme:
            admissionser=AdmissionYearSerializer(collbatch.batch.academic_year)
            admissionyearlist.append(admissionser.data)
        return format_response(True,FETCH_SUCCESS_MSG,data={"adm_list":admissionyearlist},status_code=status.HTTP_201_CREATED,template_name='student_enrollment_bulk_upload.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_enrollment_bulk_upload.html')

class EnrollmentBulkUpload(APIView):
  def post(self,request):
      try:

        excel_data_df = pandas.read_excel(request.FILES['sheet'])
        excel_data_df = pandas.read_excel(request.FILES['sheet'], sheet_name='Sheet1', usecols=['ApplicationNumber','StudentId','StudentName','Gender','DOB','RelCastCode','HouseName','Place','PostOffice','Street','District','Pincode','Phone','Email','Mobile','FeeConcessionStatus'])
        alldata=excel_data_df.to_dict(orient='records')
        for da in alldata:
          da['delete_status']=0
        return format_response(True,FETCH_SUCCESS_MSG,data=alldata,status_code=status.HTTP_201_CREATED,template_name='student_enrollment_bulk_upload.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_enrollment_bulk_upload.html')


class StudentView(APIView):
  def post(self,request):
      try:
        stdid=request.data['stdid']
        college=request.data['college']
        excel_data_df = pandas.read_excel(request.FILES['sheet'], sheet_name='Sheet1', usecols=['ApplicationNumber','StudentId','StudentName','Gender','DOB','RelCastCode','HouseName','Place','PostOffice','Street','District','Pincode','Phone','Email','Mobile','FeeConcessionStatus'])
        alldata=excel_data_df.to_dict(orient='records')
        college_det=AffiliatedCollege.objects.filter(id=college)
        collegedata=CollegeSerializer(college_det,many=True).data
        for det in collegedata:
          col_code=det['code']
        datarecord=[]
        for al in alldata:
          st=str(al['StudentId'])
          if st==str(stdid):
            datarecord=al
            dist=District.objects.filter(id=al['District'])
            distr=DistrictSerializers(dist,many=True).data
            com_code=str(al['RelCastCode'])
            rel=com_code[:2]
            cas=com_code[-2:]

            cast=UserCasteMaster.objects.filter(code=cas).first()
            rel=cast=UserReligionMaster.objects.filter(code=rel).first()


            for di in distr:
              dist_title=di['title']
        data={
          "datarecord":datarecord,
          "colcode":col_code,
          "district":dist_title,
          "caste":cast.name,
          "religion":rel.name,
        }
        return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='student_enrollment_bulk_upload.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_enrollment_bulk_upload.html')

class StudentUpload(APIView):
  def post(self,request):
      try:
        currentuser=request.user.id
        college=request.data['college']
        adm_year=request.data['adm_year']
        prgm=request.data['prgm']
        year_ad=request.data['year_ad']
        deletedid=request.data['deletedid']
        deleteids = deletedid.split("+")
        college_det=AffiliatedCollege.objects.filter(id=college)
        collegedata=CollegeSerializer(college_det,many=True).data
        for det in collegedata:
          col_code=det['code']
        prgm_det=Programme.objects.filter(id=prgm)
        prgmdata=ProgrammeMasterSerializers(prgm_det,many=True).data
        for deta in prgmdata:
          prgm_code=deta['code']
        #excel_data_df = pandas.read_excel(request.FILES['sheet'])
        excel_data_df = pandas.read_excel(request.FILES['sheet'], sheet_name='Sheet1', usecols=['ApplicationNumber','StudentId','StudentName','Gender','DOB','RelCastCode','HouseName','Place','PostOffice','Street','District','Pincode','Phone','Email','Mobile','FeeConcessionStatus'])
        alldata=excel_data_df.to_dict(orient='records')

        for data in alldata:
          data['deletestatus']=0
        if deleteids:
          for data in alldata:
            for dele in deleteids:
              if dele!="" and dele==str(data['StudentId']):
                data['deletestatus']=1
        sta=0
        state=State.objects.filter(label=ACTIVE).first()
        usr=User.objects.filter(id=currentuser).first()
        for data in alldata:
          if data['deletestatus']!=1:
            ex_user=User.objects.filter(username=data['StudentId'])
            if ex_user.exists():
              {}
            else:
              state=State.objects.filter(label=ACTIVE).first()
              stateob=state.id
              state1=State.objects.filter(label=PENDING).first()
              stateob1=state1.id
              com_code=str(data['RelCastCode'])
              rel=com_code[:2]
              cas=com_code[-2:]
              cast=UserCasteMaster.objects.filter(code=cas).first()

              if data['Gender']=='F':
                gen=2
              else:
                if data['Gender']=='M':
                  gen=1
                else:
                  gen=3
              gen=UserGenderMaster.objects.filter(id=gen).first()
              adtype=AddressTypeMaster.objects.filter(id=1).first()
              # addr.address_type=adtype
              dist=District.objects.filter(id=data['District']).first()
              country=Country.objects.filter(id=1).first()
              if dist.id==15:
                province=Province.objects.filter(id=2).first()
              else:
                province=Province.objects.filter(id=1).first()
              admm_year=AdmissionYearMaster.objects.filter(id=adm_year).first()
              colgprgmsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester__programme=prgm,prgm_semester__semester__code=1,college_batch_prgm__batch__academic_year__id=adm_year,college_batch_prgm__college_programm__college_department__college__id=college,college_batch_prgm__college_programm__programme__id=prgm).first()
              stdid=data['StudentId']
              mail=data['Email']
              getdate=data['DOB'].date()
              fullname=data['StudentName']
              nametemp=0
              for a in fullname:
                if (a.isspace()) == True:
                    nametemp=1






              #User
              user_data=User()
              user_data.email=data['Email']

              getdatestring=getdate.strftime('%d-%m-%Y')
              user_data.set_password(getdatestring)
              user_data.is_superuser=False
              user_data.username=str(data['StudentId'])
              if nametemp==1:
                names=fullname.split(' ', 1)
                user_data.first_name=names[0]
                user_data.last_name=names[1]
              else:
                user_data.first_name=fullname
              user_data.is_staff=False
              user_data.is_active=True
              user_data.save()
              lastuser = User.objects.latest('id')

             # grp = Group.objects.get(id=35)
              grp=Group.objects.get(name='Enrolled(Student)')
              grp.user_set.add(lastuser)
              #Profile
              photo='https://slcm.keralauniversity.ac.in/'+str(year_ad)+'/'+str(col_code)+'/'+str(prgm_code)+'/photo/'+str(data['StudentId'])+'.jpg'
              sign='https://slcm.keralauniversity.ac.in/'+str(year_ad)+'/'+str(col_code)+'/'+str(prgm_code)+'/sign/'+str(data['StudentId'])+'.jpg'
              #sign='https://slcm.keralauniversity.ac.in/'


              prfl = UserProfiles.objects.create(full_name=data['StudentName'],mobile_number=data['Mobile'],land_number=data['Phone'],photo_url=photo,signature_url=sign,caste=cast,gender=gen,created_by_id=currentuser,user=lastuser,status_id=stateob,date_of_birth=getdate)
              #status=state,

              #Addressmaster
              addr = UserAddress.objects.create(address_line_1=data['HouseName'],address_line_2=data['Place'],address_line_3=data['PostOffice'],zip_code=data['Pincode'],address_type=adtype,district=dist,city_name=data['Street'],province=province,country=country,created_by_id=currentuser,user_profile=prfl,status_id=1)
              #status_id=state,
              stdbase = StudentBase.objects.create(created_by=usr,user=lastuser,application_number=data['ApplicationNumber'],student_num=data['StudentId'],fee_concession_status=data['FeeConcessionStatus'],status_id=stateob)
              #status_id=state,

              stddet=StudentDetail.objects.create(created_by_id=currentuser,admission_year=admm_year,date_of_join=getdate,student=stdbase,status_id=stateob)
              #status_id=state,
              colgprgmsem=CollegeBatchProgrammeSemester.objects.filter(prgm_semester__programme=prgm,prgm_semester__semester__code=1,college_batch_prgm__batch__academic_year__id=adm_year,college_batch_prgm__college_programm__college_department__college__id=college,college_batch_prgm__college_programm__programme__id=prgm).first()

              stdsem=StudentSemester.objects.create(created_by_id=currentuser,student_details=stddet,colg_batch_prgm_sem=colgprgmsem,is_scribe_required=False,status_id=stateob1)
              stdsemstatus=SemesterRegistrationStatus.objects.create(student_semester=stdsem,comments="Registration Pending!",description="Registration Pending!",created_by_id=currentuser,status_id=stateob1)

              email_body = "Hi,\n\n Your Username and Password are "
              data1 = {'email_body': email_body, 'to_email':mail,
                    'email_subject': 'Login Credentials'}
              Util.send_email(data1)


        return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='student_enrollment_bulk_upload.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='student_enrollment_bulk_upload.html')


#####Enrollment Enable######
class EnrollmentEnable(APIView):
    def get(self,request):
        try:
            jsondata=request.data
            schemedet=SchemeMaster.objects.all().order_by('title')
            scheme=SchemeMasterSerializer(schemedet,many=True).data
            data={
              "scheme":scheme,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_enable.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html')

class EnrollmentProgrammeType(APIView):
    def post(self,request):
        try:
            jsondata=request.data
            sche=jsondata['scheme']
            scheme=sche.split(',')
            prgmtypedata=UniversityRegulationSchemeProgramme.objects.filter(scheme__id__in=scheme).all()
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_typ=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_typ:
                    prgm_typ.append(subsectprg.programme.programme_type.id)
            p=[]
            for pr in prgmtypedata:
              p.append(pr.programme.programme_type.id)
            l3=list(set(p) & set(prgm_typ))
            ptype=ProgrammeTypeMaster.objects.filter(id__in=l3).all()
            prgmdata=ProgrammeTypeMasterPanelSerializers(ptype,many=True).data
            data={
              "prgmdata":prgmdata,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_enable.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html')


class EnrollmentProgrammeGroupList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_t=jsondata['prgm_type']
            prgm_type=prgm_t.split(',')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id__in=prgm_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            return format_response(True,"success",{"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="enrollment_enable.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html"')



class EnrollmentProgrammeClassList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_t=jsondata['prgm_type']
            prgm_type=prgm_t.split(',')
            prgm_g=jsondata['prgm_group']
            prgm_group=prgm_g.split(',')
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id__in=prgm_group,programme__programme_type_id__in=prgm_type).order_by('-programme__title')
            prgm_cls=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_cls:
                    prgm_cls.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassMasterPanelSerializers(prgm_cls,many=True)
            return format_response(True,"success",{"prgcls":programme_class_serializer.data},status_code=status.HTTP_200_OK,template_name="enrollment_enable.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html"')

class EnrollmentAcademicYear(ListAPIView):
    def post(self, request):
        try:

            admn_year=AdmissionYearMaster.objects.all()
            adm_year=CCGenAdmissionYear(admn_year,many=True)
            return format_response(True,"success",{"admyear":adm_year.data},status_code=status.HTTP_200_OK,template_name="enrollment_enable.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html"')

class EnrollmentListEnable(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_type=jsondata['prgmtype']
            pgtype=prgm_type.split(',')
            prgm_grp=jsondata['prgmgrp']
            pggrp=prgm_grp.split(',')
            prgm_cls=jsondata['prgmcls']
            pgcls=prgm_cls.split(',')
            admyear=jsondata['admyear']
            res=SemesterRegistration.objects.filter(programme_semester__programme__programme_type__in=pgtype).filter(programme_semester__programme__programme_group__in=pggrp).filter(programme_semester__programme__programme_class__in=pgcls).filter(admission_year=admyear).distinct("programme_semester__programme__id")
            pr=SemesterRegistrationProgrammeSerializer(res,many=True).data
            for er in pr:
              pex=EnrollmentScheduleDate.objects.select_related('enrolmnt_sch').filter(clg_batch_prgm__batch__academic_year=admyear,clg_batch_prgm__college_programm__programme=er['prg_id'])
              if pex:
                er['display_status']=1
              else:
                er['display_status']=0
              prgscheme=UniversityRegulationSchemeProgramme.objects.filter(programme__id=er['prg_id']).last()
              er['scheme']=prgscheme.scheme.title
            return format_response(True,"success",data=pr,status_code=status.HTTP_200_OK,template_name="enrollment_enable.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html"')

class EnrollmentDateEnable(APIView):
  def post(self,request):
      try:
        currentuser=request.user.id
        start_date=request.data['start_date']
        end_date=request.data['end_date']
        admyear=request.data['admyear']
        prg=request.data['prgsem']
        prg_cls = prg.split(",")
        prgm_cls=[]
        prgm=[]
        for prsecl in prg_cls:
          pr=prsecl.split("-")
          prgm.append(pr[0])
          prgm_cls.append(pr[1])
        newset=set(prgm_cls)
        newset1=(list(newset))
        newtime=timezone.now()


        for x in newset1:
          cl=ProgrammeClassMaster.objects.filter(id=x).first()
          adm=AdmissionYearMaster.objects.filter(id=admyear).first()
          sch = EnrollmentSchedule.objects.create(schedule_name='Test',prgm_class=cl,academic_year=adm,created_on=newtime,created_by_id=currentuser,status_id=1)
          for p in prg_cls:
            pr=p[:p.index("-")]
            prcl=p[p.find("-")+1:]
            if x==prcl:
             colg=CollegeBatchProgramme.objects.filter(batch__academic_year=admyear,college_programm__programme=pr)

             for cl in colg:
              schdate=EnrollmentScheduleDate.objects.create(enrolmnt_sch=sch,clg_batch_prgm=cl,start_date=start_date,end_date=end_date,created_on=newtime,created_by_id=currentuser,status_id=1)
        return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='enrollment_enable.html')
      except Exception as e:
          logger.error(e,exc_info=True)
          return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html')

class CurrentDate(APIView):
    def get(self,request):
        try:
            today=date.today()
            data={
              "today":today,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_enable.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html')


# class EnrollmentProgrammeTypeList(ListAPIView):
#     def post(self, request):
#         try:
#             jsondata=request.data
#             #scheme=request.data.get('scheme[]')
#             staffbase=StaffBase.objects.filter(user=request.user).first()
#             staffsection=StaffSection.objects.filter(staff=staffbase)
#             subsection=[subsect.sub_section  for  subsect in staffsection]
#             subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
#             print(subsectionprg)
#             prgm_typ=[]
#             for subsectprg in subsectionprg:
#                 if subsectprg.programme.programme_type not in prgm_typ:
#                     prgm_typ.append(subsectprg.programme.programme_type)
#             programme_type=ProgrammeTypeMasterPanelSerializers(prgm_typ,many=True).data
#             print(programme_type)
#             data={
#               "programme_type":programme_type
#             }
#             return format_response(True,"success",data=data,status_code=status.HTTP_200_OK,template_name="enrollment_enable.html")
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html"')



####Enrollment Extend######
class EnrollmentExtend(APIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            programmetypes = ProgrammeTypeMasterSerializers(prgm_type,many=True).data
            data={
                 "pgm_types":programmetypes,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')

class PrgmTypeGrpView(APIView):
    def get(self, request):
        try:
            #jsondata=request.data

            prg_type=request.GET['prgmtype']
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_type_id=prg_type).order_by('-programme__title')
            prgm_grp=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_group not in prgm_grp:
                    prgm_grp.append(subsectprg.programme.programme_group)
            programme_group_serializer=ProgrammeGroupSerializer(prgm_grp,many=True)
            data={
                "prggrp":programme_group_serializer.data,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')

class PrgmGrpClsView(ListAPIView):
    def get(self, request):
        try:
            prggrp=request.GET['prgmgrp']
            prg_type=request.GET['prgmtype']

            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prg_type).order_by('-programme__title')
            prgm_class=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_class not in prgm_class:
                    prgm_class.append(subsectprg.programme.programme_class)
            programme_class_serializer=ProgrammeClassMasterSerializer(prgm_class,many=True).data

            data={
                "prgclass":programme_class_serializer,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')

class PrgmGrpClsCollegeView(ListAPIView):
    def get(self, request):
        try:
            prggrp=request.GET['prgmgrp']
            prg_type=request.GET['prgmtype']
            prgmcls= request.GET['prgmcls']
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
              subsection.append(subsect.sub_section)
              colg_list = []
              subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prg_type,programme__programme_class_id=prgmcls).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for colg_dept in colg_prgm:
                  colg = colg_dept.college_department.college.id
                  colg_list.append(colg)
            college_list=AffiliatedCollege.objects.filter(id__in=colg_list).order_by('code')
            college = CollegeSerializer(college_list,many=True)
            data={
              "college":college.data
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
          logger.error(e,exc_info=True)
          return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')

class CollegeProgrammeView(ListAPIView):
    def get(self, request):
        try:
            prggrp=request.GET['prgmgrp']
            prg_type=request.GET['prgmtype']
            prgmcls= request.GET['prgmcls']
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
              subsection.append(subsect.sub_section)
              prgm_list = []
              subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection,programme__programme_group_id=prggrp,programme__programme_type_id=prg_type,programme__programme_class_id=prgmcls).order_by('-programme__title')
            for subsectprg in subsectionprg:
                prgm_obj = subsectprg.programme
                colg_prgm = CollegeProgramme.objects.filter(programme=prgm_obj)
                for prgm in colg_prgm:
                  prg = prgm.programme.id
                  prgm_list.append(prg)
            allprgm=Programme.objects.filter(id__in=prgm_list).order_by('code')
            pgm = ProgrammeMasterSerializers(allprgm,many=True).data
            data={
                "prgm":pgm
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')


class EnrollmentPrgmView(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prgm_type=request.data['prgmtype']
            prgm_grp=request.data['prgmgrp']
            prgm_cls=request.data['prgmcls']
            college=request.data['college']
            colg=college.split(',')
            programme=request.data['programme']
            prgm=programme.split(',')

            enr=[]
            for cl in colg:
              if cl:
                #enrprg=EnrollmentScheduleDate.objects.filter(clg_batch_prgm__college_programm__programme__in=prgm,clg_batch_prgm__college_programm__college_department__college=cl).all()
                enrprg=EnrollmentScheduleDate.objects.prefetch_related('enrolmnt_sch').filter(clg_batch_prgm__college_programm__programme__in=prgm,clg_batch_prgm__college_programm__college_department__college=cl).all()
                for e in enrprg:
                  enr.append(e.id)

            en=EnrollmentScheduleDate.objects.filter(id__in=enr).all()
            enser=EnrollmentSerializer(en,many=True).data
            data={
             "prg":enser
            }
            return format_response(True,"success",data=data,status_code=status.HTTP_200_OK,template_name="enrollment_extend.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html"')

class EnrollmentModalView(ListAPIView):
    def post(self, request):
        try:
            prgrm_sch=request.data['programme_sch']
            college=request.data['college']
            prgrm=prgrm_sch.split(',')
            getprg=EnrollmentScheduleDate.objects.filter(id__in=prgrm).all()
            pgm = EnrollmentSerializer(getprg,many=True).data
            data={
                "prgm":pgm,
                "college":college
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')
class EnrollmentModalExtend(ListAPIView):
     def post(self, request):
        try:
            prgrm_sch=request.data['enrid']
            newdate=request.data['extendend_date']
            enrid=prgrm_sch.split('-')
            for i in enrid:
              if i:
                enrobj=EnrollmentScheduleDate.objects.filter(id=i).first()
                enrobj.end_date=newdate
                enrobj.save()
            return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_201_CREATED,template_name='enrollment_enable.html')
        except Exception as e:
               logger.error(e,exc_info=True)
               return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_enable.html')

class EnrollmentModalDateChecking(ListAPIView):
    def post(self, request):
        try:
            prgrm_sch=request.data['programme_sch']
            college=request.data['college']
            cdate=request.data['cdate']
            prgrm=prgrm_sch.split(',')
            getprg=EnrollmentScheduleDate.objects.filter(id__in=prgrm).all()
            pgm = EnrollmentSerializer(getprg,many=True).data
            temp=0
            for p in pgm:
              if p['end_date']>cdate:
                temp=1
              elif p['end_date']==cdate:
                temp=2
            data={
                "temp":temp,
            }
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_201_CREATED,template_name='enrollment_extend.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='enrollment_extend.html')

#####Enrollment Schedule List######
class EnrollmentList(APIView):
     def get(self,request):
        try:
            sch=EnrollmentSchedule.objects.order_by('-id').all()
            schedule=[]
            for s in sch:
              sid=s.id
              name=s.schedule_name
              edates=EnrollmentScheduleDate.objects.filter(enrolmnt_sch=s.id).first()
              startdate=edates.start_date.strftime("%d-%m-%Y")
              enddate=edates.end_date.strftime("%d-%m-%Y")
              schedule.append({"sid":sid, "name":name, "startdate":startdate,"enddate":enddate})
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={"schedule":schedule},status_code=status.HTTP_200_OK,template_name='enrollment_schedule_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='enrollment_schedule_list.html')

class EnrollmentSchdlView(APIView):
     def post(self,request):
        try:

            schid=request.data['sid']
            sch=EnrollmentSchedule.objects.filter(id=schid).first()
            edates=EnrollmentScheduleDate.objects.filter(enrolmnt_sch=schid).first()
            schedule=[]
            name=sch.schedule_name
            startdate=edates.start_date.strftime("%d-%m-%Y")
            enddate=edates.end_date.strftime("%d-%m-%Y")
            admnyr=sch.academic_year.admission_year
            edatesall=EnrollmentScheduleDate.objects.filter(enrolmnt_sch=schid).all()
            colprg=[]
            col=[]
            for e in edatesall:
              prgmname=e.clg_batch_prgm.college_programm.programme.title
              prgmcode=e.clg_batch_prgm.college_programm.programme.code
              pid=e.clg_batch_prgm.college_programm.programme.id
              call=EnrollmentScheduleDate.objects.filter(enrolmnt_sch=schid,clg_batch_prgm__college_programm__programme__id=pid,enrolmnt_sch__academic_year__admission_year=admnyr).all()
              for c in call:
                colgname=e.clg_batch_prgm.college_programm.college_department.college.name
                colgcode=e.clg_batch_prgm.college_programm.college_department.college.code
                col.append({"colgname":colgname,"colgcode":colgcode})
              colprg.append({"prgmname":prgmname,"prgmcode":prgmcode,"col":col})
            schedule.append({"sid":schid, "name":name, "startdate":startdate,"enddate":enddate,"admnyr":admnyr})
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={"schedule":schedule,"colprg":colprg},status_code=status.HTTP_200_OK,template_name='enrollment_schedule_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='enrollment_schedule_list.html')
