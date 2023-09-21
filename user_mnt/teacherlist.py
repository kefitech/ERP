from re import T
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse, request
# from typing_extensions import Required
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User,Group
import json
from util.constants import *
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
from rest_framework.generics import ListAPIView
from django.contrib import messages # message
#email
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
# from rest_framework.renderers import TemplateHTMLRenderer
from .serializers import *
logger = logging.getLogger(__name__)

##Teacher List

class TeacherList(APIView):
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
            return format_response(True,EXAM_CNTR_FETCH_SUCCESS_MSG,data={'districts':serializer_class.data},status_code=status.HTTP_200_OK,template_name='Teacherslist.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='Teacherslist.html')

class CollegeList(APIView):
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
        return format_response(True,FETCH_SUCCESS_MSG,data={"clglist":college.data},status_code=status.HTTP_201_CREATED,template_name='Teacherslist.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Teacherslist.html')

class DepartmentList(APIView):
    def get(self,request):
      try:
        distict_id= request.GET['district']
        college_id=request.GET['college']
        deptdata=CollegeDepartment.objects.filter(college__id=college_id,college__district__id=distict_id).order_by('department__code').all()
        dept = CollegeDepartmentSerializer(deptdata,many=True).data
        return format_response(True,FETCH_SUCCESS_MSG,data={"dept":dept},status_code=status.HTTP_201_CREATED,template_name='Teacherslist.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Teacherslist.html')


class GetAllTecahers(APIView):
    def post(self,request):
      try:

        distict_id= request.data.get('dist')
        college_id=request.data.get('colg')
        deptmt_id=request.data.get('dept')
        dept=deptmt_id.split(',')
        colgteacher=CollegeTeacher.objects.filter(college__id=college_id,college__district__id=distict_id,department__id__in=dept).all()
        tchrdata=[]
        for ct in colgteacher:
          mob=UserProfiles.objects.filter(id=ct.teacher.user.id).last()
          userid=ct.teacher.user.id
          mobile=mob.mobile_number
          email=ct.teacher.user.email
          name=ct.teacher.user.first_name+" "+ct.teacher.user.last_name
          tchrservhis = TeacherServiceHistory.objects.filter(teacher = ct.teacher).last()
          if tchrservhis:
            last_update=tchrservhis.updated_on
          else:
            last_update = None 
          deprt = ct.department.title
          if last_update==None:
            last_update='NA'
          tchrdata.append({ "user":userid,"mobile":mobile,"email":email,"name":name,"last_update":last_update,"department":deprt})
        return format_response(True,FETCH_SUCCESS_MSG,data={"tchrdata":tchrdata},status_code=status.HTTP_201_CREATED,template_name='Teacherslist.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Teacherslist.html')

class TeacherListView(APIView):
  def get(self,request):
    try:
      tid= int(request.GET['uid'])
      teach_det=TeacherBase.objects.filter(user__id = tid).last()
      teach=CourseByBeneficiarySerializers(teach_det).data
      colg_tchr = CollegeTeacher.objects.filter(teacher_id=teach_det.id).first()
      camppre = TeacherCampPreference.objects.filter(college_teacher_id=colg_tchr.id).first()
      if camppre!= None:
        camp=CampFullListSerializer(camppre.camp).data
      else:
        camp="NA"
      tchr_qus_res = TeacherIndexQuestionsRespone.objects.filter(teacher_id=teach_det.id).distinct()
      teacher_question_answers=TeacherIndexQuestionsResponeSerializer(tchr_qus_res, many=True).data
      teacher_service_history_u=TeacherServiceHistory.objects.filter(teacher_id = teach_det.id,programme_group__title = UG_PGM).first()
      teacher_service_history_ug=TeacherServiceHistorySerializer(teacher_service_history_u).data
      teacher_service_history_p= TeacherServiceHistory.objects.filter(teacher_id = teach_det.id,programme_group__title = PG_PGM).first()
      teacher_service_history_pg=TeacherServiceHistorySerializer(teacher_service_history_p).data
      bankdet= UserBankDetails.objects.filter(user__id=tid).first()
      bank=BankSerializer(bankdet).data
      ql=UserQualifications.objects.filter(user_profile__user__id=tid).first()
      if ql!=None:
        qual=ql.user_qulif_subject.user_qulif_mstr.qual_lvl_mastr.name
      else:
        qual="NA"
      # qual=[]
      # for q in ql:
      #   quali=q.user_qulif_subject.user_qulif_mstr.qual_lvl_mastr.name
      #   sub=q.user_qulif_subject.name
      #   qual.append({"qual":quali,"sub":sub})
      data={
        "qual":qual,
        "bank":bank,
        "teacher_service_history_ug":teacher_service_history_ug,
        "teacher_service_history_pg":teacher_service_history_pg,
        "teacher_question_answers":teacher_question_answers,
        "camp":camp,
        "teach":teach
      }


      return format_response(True,"success",data = data,status_code=status.HTTP_200_OK,
      template_name='Teacherslist.html')
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='Teacherslist.html')

class TeacherUpdatePassword(APIView):
    """
    An endpoint for changing password.
    """
    permission_classes = (permissions.AllowAny, )
    def send_mailer(self,usr,password):

        user = User.objects.get(username=usr)
        user_email = user.email
        name=user.first_name+' '+user.last_name
        mess="Your university has been successfully reset your password. Please login with the updated password."
        html_content = render_to_string('reset.html', {'username':user.username,'pass':password,"message":mess,"name":name})
        html_message = strip_tags(html_content)
        from_email =settings.DEFAULT_FROM_EMAIL
        subject='reset link'
        send_mail(subject, html_message, from_email,[user_email], html_message=html_content)

    def get_object(self,usr, queryset=None):
        user_id=User.objects.get(id=usr)
        return user_id

    def post(self,request,*args, **kwargs):
        user_id=request.data["teacher_id"]
        password = User.objects.make_random_password(length=8)
        usr = User.objects.get(id=user_id)
        usr.set_password(password)
        usr.last_login=None
        usr.save()
        self.send_mailer(usr,password)
        usr.save()
        return format_response(True,USR_PASSWORD_UPDATE_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name='Teacherslist.html')

class EligibleTeacherList(APIView):
    def get(self,request):
      try:
        pgm_type = ProgrammeTypeMasterSerializers(
                ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
        
        return format_response(True,"success",data = {'pgm_type': pgm_type},status_code=status.HTTP_200_OK,template_name='elligible_teachers_list.html')
      except:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='elligible_teachers_list.html')
    
    def post(self,request):
      try:
        sem_id=request.data['sem_id']
        # scheme_id=request.data['scheme']
        programme_type_id=request.data['pgm_type_id']
        programme_group_id=request.data['pgm_group_id']
        semester_id = request.data['semester_id']
        
        # colg_batch_cors__prgm_cors_sem
        # programcrssem = ProgrammeCourseSemester.objects.filter(programme_semester__in = programme_sem,course = )
        colg_prgm_course = CollegeProgrammeCourseTeacher.objects.filter(
                
                colg_batch_cors__colg_batch_prgm_sem__prgm_semester__programme__programme_type_id__in=programme_type_id,
                colg_batch_cors__colg_batch_prgm_sem__prgm_semester__programme__programme_group_id__in=programme_group_id,
                colg_batch_cors__colg_batch_prgm_sem__prgm_semester__semester_id__in = semester_id,
                status_id = 1
            ).values_list('id')
        
        colgprgsem =   CollegeProgrammeCourseTeacher.objects.filter(id__in = colg_prgm_course)
        
        teacher = []
        for cpct in colgprgsem:
              
              servce_ug = TeacherServiceHistory.objects.filter(
                            teacher_id = cpct.teacher_prgm.college_teacher.teacher_id, 
                            status_id = ACTIVE_STATE,
                            programme_group_id = UG_PGM
                        ).first()
              if servce_ug:
                  teacherug = TeacherServiceHistorySerializer(servce_ug).data
                  teacherserviceyearug = teacherug["service_years"]
                  teacherservichistoryug = teacherug["service_history"]
                  if teacherserviceyearug == '':
                    teacherserviceyearug = 0
                        
              else:
                    teacherserviceyearug = 0
                    teacherservichistoryug = 0
                  
              servce_pg = TeacherServiceHistory.objects.filter(
                  teacher_id = cpct.teacher_prgm.college_teacher.teacher_id, 
                  status_id = ACTIVE_STATE,
                  programme_group_id = PG_PGM
              ).first()
              if servce_pg:
                  teacherpg = TeacherServiceHistorySerializer(servce_pg).data
                  teacherserviceyearpg = teacherpg["service_years"]
                  teacherservichistorypg = teacherpg["service_history"]
                  if teacherserviceyearpg == '':
                        teacherserviceyearpg = 0
              else:
                    teacherserviceyearpg = 0
                    teacherservichistorypg = 0
                  
              teacher_camp = TeacherCampPreference.objects.filter(college_teacher = cpct.teacher_prgm.college_teacher).last()
              if teacher_camp:
                    campname = teacher_camp.camp.camp_disp_name
              else:
                    campname = "NA"
              first_name = cpct.teacher_prgm.college_teacher.teacher.user.first_name
              last_name = cpct.teacher_prgm.college_teacher.teacher.user.last_name
              fullname = first_name + ' ' + last_name
              mob = UserProfiles.objects.filter(user_id = cpct.teacher_prgm.college_teacher.teacher.user_id).last()
              coursedet = cpct.colg_batch_cors.prgm_cors_sem.course.name + ' (' + cpct.colg_batch_cors.prgm_cors_sem.course.code + ')'
              collegedet = cpct.colg_batch_cors.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name + ' (' + cpct.colg_batch_cors.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code + ')'
              
              if int(teacherserviceyearug) > 1 and int(teacherserviceyearpg) > 1:
                teacherdata = {
                  "programme":cpct.teacher_prgm.college_programm.programme.name,
                  "course":coursedet,
                  "college":collegedet,
                  "collegename":cpct.colg_batch_cors.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name,
                  "collegecode":cpct.colg_batch_cors.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code,
                  "coursename":cpct.colg_batch_cors.prgm_cors_sem.course.name,
                  "coursecode":cpct.colg_batch_cors.prgm_cors_sem.course.code,
                  "programmename":cpct.teacher_prgm.college_programm.programme.name,
                  "programmecode":cpct.teacher_prgm.college_programm.programme.code,
                  "teacher":fullname,
                  "mobile":mob.mobile_number,
                  "email":cpct.teacher_prgm.college_teacher.teacher.user.email,
                  "prefercamp":campname,
                  "teacherserviceyearug":teacherserviceyearug,
                  "teacherservichistoryug":teacherservichistoryug,
                  "teacherserviceyearpg":teacherserviceyearpg,
                  "teacherservichistorypg":teacherservichistorypg
                }
                
                teacher.append(teacherdata)
        return format_response(True,"success",data = {'teacherdata': teacher},status_code=status.HTTP_200_OK,template_name='elligible_teachers_list.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='elligible_teachers_list.html')
      
class Schemeslists(APIView):
    def post(self,request):
      try:
        schmlist = []
        schmas = SchemeMaster.objects.all()
        for i in schmas:
              schmdict = {
                "id":i.id,
                "name":i.name,
              }
              schmlist.append(schmdict)
        obj_data = UniversityRegulationSchemeProgramme.objects.all()      
        
        return format_response(True,"success",data={"scheme_list":schmlist},status_code=status.HTTP_201_CREATED,template_name='exam_scheme_ajax.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='elligible_teachers_list.html')
      
class SemesterLists(APIView):
    def post(self,request):
      try:
        semlist = []
        semmas = SemesterMaster.objects.all()
        for i in semmas:
              semdict = {
                "id":i.id,
                "name":i.title,
              }
              semlist.append(semdict)
       
        return format_response(True,"success",data={"semester":semlist},status_code=status.HTTP_201_CREATED,template_name='exam_scheme_ajax.html')
      except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='elligible_teachers_list.html')