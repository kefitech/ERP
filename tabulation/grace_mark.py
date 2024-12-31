#Api for Exam Configuration
from django.shortcuts import render
from rest_framework.serializers import Serializer
from util.models import *
from util.serializers import *
from.serializers import *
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

from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django_filters.rest_framework import DjangoFilterBackend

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
from django.core.files.storage import FileSystemStorage
import os
from base64 import b64decode
from django.core.exceptions import PermissionDenied
from rest_framework import permissions
from django.http import HttpResponseForbidden
import pytz
from django.shortcuts import redirect
from django.urls import reverse
from django.http import HttpRequest
import requests
 



# def round_off(digit):
#     res = digit
#     if "." in digit:
#         digi = digit.split(".")
#         res = digi[0]+"."+digi[1][0]
#     if res.split(".")[1] in ["1", "2", "3", "4"]:
#         res = res.split(".")[0]+"."+"5"
#     if res.split(".")[1] in ["6", "7", "8", "9"]:
#         res = str(round(float(res)))
#     if "." not in res:
#         res = str(float(res))
#     return res


# def mark_encrpt(data):
#     with open("pvt_key_me.pem", "r") as privatefile:
#         private_key = privatefile.read()
#     f = Fernet(private_key.encode())
#     encrypted_mark = f.encrypt(data.encode())
#     return encrypted_mark


# class GraceMarkUpdation(ListAPIView):

#     def get(self,request):
#         try:
#             pgm_type = ProgrammeTypeMasterSerializers(
#                 ProgrammeTypeMaster.objects.filter(status_id=ACTIVE_STATE).all(), 
#                 many = True
#             ).data
#             return format_response(
#                 True,
#                 EXAM_SCHLD_FETCH_SUCCESS_MSG,
#                 data={'pgm': pgm_type},
#                 status_code=status.HTTP_200_OK,
#                 template_name='grace_mark.html'
#             )
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(
#                 False,
#                 BAD_GATEWAY,
#                 {},
#                 BAD_GATEWAY_ERROR_CODE,
#                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                 template_name='grace_mark.html'
#             )

#     def post(self,request):
#         try:
#             for x in request.data:
#                 if not x['grace'] == '' or x['grace'] == '0':
#                     if len(StudentGraceMark.objects.filter(digital_false_no=int(x['dfm']), status_id=PENDING_STATE)) == 0:
#                         std_grace_mark = StudentGraceMark()
#                         std_grace_mark.digital_false_no_id = int(x['dfm'])
#                         std_grace_mark.mark = mark_encrpt(x['grace'])
#                         std_grace_mark.description = 'Grace Mark Added'
#                         std_grace_mark.created_by = request.user
#                         std_grace_mark.created_on = timezone.now()
#                         std_grace_mark.status_id = PENDING_STATE
#                         std_grace_mark.save()
#             return format_response(
#                 True,
#                 EXAM_SCHLD_FETCH_SUCCESS_MSG,
#                 data={},
#                 status_code=status.HTTP_200_OK,
#                 template_name='grace_mark.html'
#             )
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(
#                 False,
#                 BAD_GATEWAY,
#                 {},
#                 BAD_GATEWAY_ERROR_CODE,
#                 status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#                 template_name='grace_mark.html'
#             )



#================================================================================#
#                     Grace Mark API START                                       #
#================================================================================#


class GraceMarkSemAndExamList(ListAPIView):
    def get(self,request):
        try:
            return format_response(
                True,
                EXAM_SCHLD_FETCH_SUCCESS_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name='grace_mark_entry.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='grace_mark_entry.html'
            )
    

    def post(self,request):
        try:
            candidateCode = request.data.get("candidate_code")
            # user_auth = request.data.get("username")
            user_auth = request.user
            
            StudentDetailObj=StudentDetail.objects.filter(candidate_code=candidateCode).first()
            if(StudentDetailObj):
                
                StudentSemesterObj=StudentSemester.objects.filter(student_details=StudentDetailObj).first()
                CollegeBatchProgrammeSemesterObj=CollegeBatchProgrammeSemester.objects.filter(id=StudentSemesterObj.colg_batch_prgm_sem.id).first()
                ProgrammeSemesterObj=ProgrammeSemester.objects.filter(id=CollegeBatchProgrammeSemesterObj.prgm_semester.id).first()
                studProgramme=ProgrammeSemesterObj.programme.id
                
                userObj=User.objects.filter(username=user_auth).first()
                StaffBaseObj=StaffBase.objects.filter(user=userObj).first()
                StaffSectionObj=StaffSection.objects.filter(staff=StaffBaseObj).first()
                SubsectionProgrammeObj=SubsectionProgramme.objects.filter(sub_section=StaffSectionObj.sub_section.id,programme__id__contains=studProgramme).all()
                
                if(SubsectionProgrammeObj):
                    StudentSemesterObj=StudentSemester.objects.filter(student_details=StudentDetailObj).all().order_by("colg_batch_prgm_sem__prgm_semester__semester__id")
                    studSemExamMappingSerializerData = studSemExamMappingSerializer(StudentSemesterObj,many=True).data
                    

                else:
                    return format_response(False,PRGM_NOT_FOUND_CAND_MSG,data={},status_code=status.HTTP_200_OK,template_name=None)

            else:
                return format_response(False,CANDIDATE_CODE_ERROR,data={},status_code=status.HTTP_200_OK,template_name=None)
            
            return format_response(True,FETCH_SUCCESS_MSG,data=studSemExamMappingSerializerData,status_code=status.HTTP_200_OK,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='grace_mark.html'
            )

def mark_decrypt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
    f = Fernet(private_key.encode())
    decrypted_mark = f.decrypt(
        (str(data[2 : len(data) - 1]).encode())
    ).decode()
    return decrypted_mark


def grace_mark_encrpt(data):
  with open("pvt_key_me.pem", "r") as privatefile:
    private_key = privatefile.read()
  f = Fernet(private_key.encode())
  encrypted_mark = f.encrypt(data.encode())
  return encrypted_mark





class StudentMarkViewListing(APIView):
    
    def post(self,request):
        try:
            candidateCode=request.data.get("candidate_code")
            semester=request.data.get("semester")
            ExamId=request.data.get("exam_id")
            StudentDetails={}
            studentMarkViewListingData=[]
            StudentDetailObj=StudentDetail.objects.filter(candidate_code=candidateCode).first()
            
            StudentSemesterObj=StudentSemester.objects.filter(student_details=StudentDetailObj).all()

            
            GraceTypeMasterObj=GraceTypeMaster.objects.all()
            GraceTypeSerializerData = GraceTypeSerializer(GraceTypeMasterObj,many=True).data
            
            StudentDetails["name"] = StudentDetailObj.student.user.first_name + " " + StudentDetailObj.student.user.last_name
            StudentDetails["candidateCode"] = StudentDetailObj.candidate_code
            
    
            #-----------------------------------------------------To add Profile Pic - Start ---------------------------------------------------------
            user = User.objects.filter(username=candidateCode).first()
            imgFile = UserProfiles.objects.filter(user=user).first().profile_pic
            if(imgFile != None):
                
                bytess = base64.b64decode(UserProfiles.objects.filter(user=user).first().profile_pic)
                image_url = base64.b64encode(bytess).decode()

                
                StudentDetails["photo_url"] = image_url   
            else:
                with open("pegado/static/assets/img/default-avatar-profile.jpg", "rb") as imagefile:
                    img = base64.b64encode(imagefile.read()).decode()
                    StudentDetails["photo_url"] = img
            #-----------------------------------------------------To add Profile Pic - End ---------------------------------------------------------
            
            

            for data in StudentSemesterObj:
                
                if(data.colg_batch_prgm_sem.prgm_semester.semester.code==semester):

                    ExamRegistrationObj=ExamRegistration.objects.filter(exam=request.data.get("exam_id"),student_semester=data).first()
                    ExamRegistrationCentreMapperObj=ExamRegistrationCentreMapper.objects.filter(exam_registration=ExamRegistrationObj).first()
                    StudentDetails["college"] = ExamRegistrationCentreMapperObj.exam_center.name
                    StudentDetails["examination"] = ExamRegistrationObj.exam.title
                    StudentDetails["monthAndYear"] = ExamRegistrationObj.exam.month + " " + ExamRegistrationObj.exam.year
                    StudentDetails["programme"] = ExamRegistrationObj.student_semester.colg_batch_prgm_sem.prgm_semester.programme.name
                    SemesterMasterObj=SemesterMaster.objects.filter(code=semester).first()
                    StudentDetails["semester"] = SemesterMasterObj.code
                    StudentDetails["examid"] = ExamRegistrationObj.exam.id
                    ExamRegistrationCourseMapperObj=ExamRegistrationCourseMapper.objects.filter(exam_registration=ExamRegistrationObj).all()
                    dfm_crs_mpr={}
                    for ExmRegstrCrsMprObj in ExamRegistrationCourseMapperObj:
                        DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course_id=ExmRegstrCrsMprObj).first()
                        dfm_crs_mpr[ExmRegstrCrsMprObj.student_semester_course.prgm_sem_course.course.id]=DigitalFalseNumberObj.id
                        # courseDetail={}
                        # courseDetail["id"] = ExmRegstrCrsMprObj.student_semester_course.prgm_sem_course.course.id
                        # courseDetail["course_name"] = ExmRegstrCrsMprObj.student_semester_course.prgm_sem_course.course.name
                        # courseDetail["code"] = ExmRegstrCrsMprObj.student_semester_course.prgm_sem_course.course.code
                        # studentMarkViewListingData.append(courseDetail)
                        # courseDetail["DfmId"] = DigitalFalseNumberObj.id
                        # FalseNumberMarkObj=FalseNumberMark.objects.filter(digital_false_no_id=DigitalFalseNumberObj.id).first()
                        
                        # if(FalseNumberMarkObj):
                        #     ESAMark=mark_decrypt(FalseNumberMarkObj.mark)
                            
                        #     courseDetail["ESAMark"] = ESAMark
                        # else:
                        #     PLVFMarkEntryObj=PLVFMarkEntry.objects.filter(digital_false_no_id=DigitalFalseNumberObj.id).first()
                        #     if(PLVFMarkEntryObj):
                        #         PLVFMark=mark_decrypt(PLVFMarkEntryObj.mark)
                        #         courseDetail["ESAMark"] = PLVFMark
                        #     else:
                        #         courseDetail["ESAMark"] = "--"

                        # # --------------------------------------------------To find CA Mark - Start--------------------------------------------------------------
                        # CollegeBatchProgrammeSemesterObj=CollegeBatchProgrammeSemester.objects.filter(id=data.colg_batch_prgm_sem.id).first()
                        # CourseMasterObj=CourseMaster.objects.filter(id=ExmRegstrCrsMprObj.student_semester_course.prgm_sem_course.course.id).first()                        
                        # ProgrammeCourseSemesterObj=ProgrammeCourseSemester.objects.filter(course=CourseMasterObj,programme_semester=CollegeBatchProgrammeSemesterObj.prgm_semester).first()
                        # StudentSemesterCourseObj=StudentSemesterCourse.objects.filter(prgm_sem_course=ProgrammeCourseSemesterObj,student_semester=data).first()
                        # StudentSemesterCourseInternalMarkObj=StudentSemesterCourseInternalMark.objects.filter(student_semester_course=StudentSemesterCourseObj).first()
                        # if StudentSemesterCourseInternalMarkObj:
                        #     courseDetail["CAMark"] = mark_decrypt(StudentSemesterCourseInternalMarkObj.internal_mark)
                        # else:
                        #     courseDetail["CAMark"] = "NA"
                        # # --------------------------------------------------To find CA Mark - End--------------------------------------------------------------
                    
                    usr_id=User.objects.filter(username=candidateCode).first()
                    params = {"exam_value": ExamId, "semester": semester, "usr_id": usr_id.id}
                    reversed_url = reverse('student-result-view')
                    # reversed_url = reverse('student-result-view') + '?' + '&'.join([f'{k}={v}' for k, v in params.items()])
                    http_host = request.META.get('HTTP_HOST')
                    http_protocol = 'http://' if not request.is_secure() else 'https://'
                    full_url = http_protocol + http_host + reversed_url
                    api_key = 'a205ce2c1554fb6f3d905805c99c8078d41d5a01'
                    headers = {
                        'Authorization': f'Token {api_key}',
                        'Accept': 'application/json',
                        'Content-Type': 'application/json'
                    }
                    
                    try:
                        response = requests.post(full_url, headers=headers,json=params,verify=False)
                        response.raise_for_status()  # This checks for HTTP error responses
                        api_resp=response.json()
                        api_resp_data = api_resp['data']
                        
                    except Exception as e:                    
                        logger.error(e,exc_info=True)
                    # print("api_resp_data.get('internalData')api_resp_data.get('internalData')",api_resp_data.get('internalData'))

                    for i in api_resp_data.get('internalData'):
                        courseDetail={}
                        # course_id=CourseMaster.objects.filter(code=i.get('courseCode')).all()
                        # Fetch all matching CourseMaster objects and get their IDs
                        course_ids = list(CourseMaster.objects.filter(code=i.get('courseCode')).values_list('id', flat=True))
                        # courseDetail["id"] = course_id
                        courseDetail["code"] = i.get('courseCode')
                        courseDetail["course_name"] = i.get('courseName')
                        courseDetail["ESAMark"] = i.get('final')
                        courseDetail["CAMark"] = i.get('intern')
                        for key, value in dfm_crs_mpr.items():
                            for course_id in course_ids:
                                if key==course_id:
                                    courseDetail["id"] = course_id
                                    courseDetail["DfmId"] = value
                                    StudentGraceMarkObj=StudentGraceMark.objects.filter(digital_false_no_id=value).first()
                                    if StudentGraceMarkObj:
                                        courseDetail["grace_mark"] = mark_decrypt(StudentGraceMarkObj.mark)
                                        courseDetail["grace_type"] = StudentGraceMarkObj.grace_type.name
                                        courseDetail["grace_type_id"] = StudentGraceMarkObj.grace_type.id
                                    else:
                                        courseDetail["grace_mark"] = "NA"
                                        courseDetail["grace_type"] = "NA"
                                        courseDetail["grace_type_id"] = "NA"
                            
                        studentMarkViewListingData.append(courseDetail)
   
            return format_response(True,FETCH_SUCCESS_MSG,data={"StudentDetails":StudentDetails,"studentMarkViewListingData":studentMarkViewListingData,"GraceType":GraceTypeSerializerData},status_code=status.HTTP_200_OK,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class GraceEligibilityCheck(APIView):
    
    def post(self,request):
        try:
            graceMarkList=request.data.get("grace_mark_list")
            user=request.user
            for data in graceMarkList:
                StudentGraceMarkObj=StudentGraceMark.objects.filter(digital_false_no=data.get("dfm_id"),grace_type=data.get("grace_type")).exists()
                if(StudentGraceMarkObj==True):
                    return format_response(False,GRACE_ALREADY_UPLD,data={},status_code=status.HTTP_200_OK,template_name=None)
                else:
                    return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name=None)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


# class GraceEligibilityCheck2(APIView):
    
#     def post(self,request):
#         try:
#             graceMarkList=request.data.get("grace_mark_list")
#             user=request.user
#             GraceEligibilityDetailData=[]
#             for data in graceMarkList:
#                 GraceEligibilityDetail={}
#                 StudentGraceMarkObj=StudentGraceMark.objects.filter(digital_false_no=data.get("dfm_id"),grace_type=data.get("grace_type")).exists()
#                 GraceEligibilityDetail["DfmId"] = data.get("dfm_id")
#                 if(StudentGraceMarkObj==True):
#                     GraceEligibilityDetail["message"] = GRACE_ALREADY_UPLD
#                 else:
#                     GraceEligibilityDetail["message"] = "Mark Not Uploaded"
                
#                 GraceEligibilityDetailData.append(GraceEligibilityDetail)
                    

#             return format_response(True,FETCH_SUCCESS_MSG,data={"GraceEligibilityDetailData":GraceEligibilityDetailData},status_code=status.HTTP_200_OK,template_name=None)
#         except Exception as e:
#             logger.error(e,exc_info=True)
#             return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)



class GraceMarkUpload(APIView):
    
    def post(self,request):
        try:
            active_state = State.objects.get(id=ACTIVE_STATE)

            graceMarkList=request.data.get("grace_mark_list")
            user=request.user
            
            if not graceMarkList:
                return format_response(False,EMPTY_IP_DATA,data={},status_code=status.HTTP_200_OK,template_name=None)
            # pending_state = State.objects.get(id=PENDING_STATE)
            active = State.objects.get(id=ACTIVE_STATE)
            pending_state = State.objects.get(id=PENDING_STATE)
            
            for data in graceMarkList:
                
                GraceTypeMasterObj=GraceTypeMaster.objects.filter(id=data.get("grace_type")).first()
                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=data.get("dfm_id")).first()
                StudentGraceMarkLastObj=StudentGraceMark.objects.last()

                exam_reg_id = DigitalFalseNumber.objects.filter(id =DigitalFalseNumberObj.id).first()
                exam_registration_id = exam_reg_id.exam_registration_course.exam_registration
                student_id = exam_reg_id.exam_registration_course.student_semester_course.student_semester.student_details.student
                studmapper = StudentExamMapper.objects.filter(exam_registration=exam_registration_id,student = student_id).first()
                # checking if there is entry in StudentExamMapper,else adding an entry
                if studmapper:
                    stud_mapper_id = studmapper
                else:
                    studexammapperobj=StudentExamMapper.objects.last()
                    StudExamMapper=StudentExamMapper(id=int(studexammapperobj.id)+1,exam_registration=exam_registration_id,student=student_id,created_by=request.user,created_on=timezone.now(),status=active_state,comments=" ")
                    StudExamMapper.save()
                    stud_mapper_id = StudExamMapper
                
                
                StudentGraceMark(
                    id=int(StudentGraceMarkLastObj.id)+1,
                    created_on=timezone.now(),
                    mark=grace_mark_encrpt(data.get("grace_mark")),
                    created_by=user,
                    digital_false_no=DigitalFalseNumberObj,
                    grace_type=GraceTypeMasterObj,
                    status=pending_state,
                    student_exam=stud_mapper_id).save()
                

            return format_response(True,GRACE_SUCESSFULLY_UPLD_MSG,data={},status_code=status.HTTP_200_OK,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_200_OK)



            # course_id=obj.camp_rol_allo.camp_course.exam_schedule.programme_semester_course.course.id    
            # maxMark=(
            #     CourseParamsValue.objects.filter(course=course_id,course_parms_programme_type__course_parms=8).first()
            #     )
            # return maxMark.course_parmas_value


#================================================================================#
#                     Grace Mark API END                                         #
#================================================================================#


#================================================================================#
#                     Grace Mark - Aproove API START                             #
#================================================================================#

class GraceMarkList(APIView):
    def get(self,request):
        try:
            StudentExamMapperObj=StudentExamMapper.objects.all().order_by('-created_on')
            GraceMarkListSerializerData = GraceMarkListSerializer(StudentExamMapperObj,many=True).data
            grc_lst_data=GraceMarkListSerializerData

            return format_response(
                True,
                EXAM_SCHLD_FETCH_SUCCESS_MSG,
                data=grc_lst_data,
                status_code=status.HTTP_200_OK,
                template_name='grace_mark_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='grace_mark_list.html'
            )
    
    def post(self,request):
        try:
            active_state = State.objects.get(id=ACTIVE_STATE)    
            # pending_state = State.objects.get(id=PENDING_STATE)            
            StudentExamMapperObj=StudentExamMapper.objects.all().order_by('-created_on')
            GraceMarkListSerializerData = GraceMarkListSerializer(StudentExamMapperObj,many=True).data
            return format_response(True,GRACE_SUCESSFULLY_UPLD_MSG,data={"grc_lst_data":GraceMarkListSerializerData},status_code=status.HTTP_200_OK,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_200_OK)



class GraceMarkUpdate(APIView):
    
    def post(self,request):
        try:
            active_state = State.objects.get(id=ACTIVE_STATE)

            graceMarkList=request.data.get("grace_mark_list")
            user=request.user
            
            if not graceMarkList:
                return format_response(False,EMPTY_IP_DATA,data={},status_code=status.HTTP_200_OK,template_name=None)
            # pending_state = State.objects.get(id=PENDING_STATE)
            active = State.objects.get(id=ACTIVE_STATE)
            
            for data in graceMarkList:
                
                GraceTypeMasterObj=GraceTypeMaster.objects.filter(id=data.get("grace_type")).first()
                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=data.get("dfm_id")).first()
                StudentGraceMarkLastObj=StudentGraceMark.objects.last()

                exam_reg_id = DigitalFalseNumber.objects.filter(id =DigitalFalseNumberObj.id).first()
                exam_registration_id = exam_reg_id.exam_registration_course.exam_registration
                student_id = exam_reg_id.exam_registration_course.student_semester_course.student_semester.student_details.student
                studmapper = StudentExamMapper.objects.filter(exam_registration=exam_registration_id,student = student_id).first()
                # checking if there is entry in StudentExamMapper,else adding an entry
                if studmapper:
                    stud_mapper_id = studmapper
                else:
                    studexammapperobj=StudentExamMapper.objects.last()
                    StudExamMapper=StudentExamMapper(id=int(studexammapperobj.id)+1,exam_registration=exam_registration_id,student=student_id,created_by=request.user,created_on=timezone.now(),status=active_state,comments=" ")
                    StudExamMapper.save()
                    stud_mapper_id = StudExamMapper
                
                StudentGraceMarkObj=StudentGraceMark.objects.filter(digital_false_no=DigitalFalseNumberObj).first()
                if StudentGraceMarkObj:
                    StudentGraceMarkObj.updated_on=timezone.now()
                    StudentGraceMarkObj.mark=grace_mark_encrpt(data.get("grace_mark"))
                    StudentGraceMarkObj.grace_type=GraceTypeMasterObj
                    StudentGraceMarkObj.student_exam=stud_mapper_id
                    StudentGraceMarkObj.comments="Grc mrk updated"
                    StudentGraceMarkObj.updated_by=user
                    StudentGraceMarkObj.status=active
                    StudentGraceMarkObj.save()
                else:
                    StudentGraceMark(
                        id=int(StudentGraceMarkLastObj.id)+1,
                        created_on=timezone.now(),
                        mark=grace_mark_encrpt(data.get("grace_mark")),
                        created_by=user,
                        digital_false_no=DigitalFalseNumberObj,
                        grace_type=GraceTypeMasterObj,
                        status=active,
                        student_exam=stud_mapper_id).save()
                
            return format_response(True,GRACE_SUCESSFULLY_UPDT_MSG,data={},status_code=status.HTTP_200_OK,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_200_OK)


class GraceUpdateEligibilityCheck(APIView):
    
    def post(self,request):
        try:
            # graceMarkList=request.data.get("grace_mark_list")
            user=request.user

            return format_response(True,FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name=None)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class GraceMarkApprove(APIView):
    
    def post(self,request):
        try:
            active_state = State.objects.get(id=ACTIVE_STATE)
            user=request.user
            graceMarkDtls=request.data.get("grace_mark_dtls")

            if not graceMarkDtls:
                return format_response(False,EMPTY_IP_DATA,data={},status_code=status.HTTP_200_OK,template_name=None)
            # pending_state = State.objects.get(id=PENDING_STATE)

            for data in graceMarkDtls:    
                if data.get("grace_type_id") != "NA":
                    GraceTypeMasterObj=GraceTypeMaster.objects.filter(id=data.get("grace_type_id")).first()
                    DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=data.get("dfm_id")).first()
                    StudentGraceMarkObj=StudentGraceMark.objects.filter(digital_false_no=DigitalFalseNumberObj,grace_type=GraceTypeMasterObj).first()
                    
                    if StudentGraceMarkObj:
                        StudentGraceMarkObj.updated_on=timezone.now()
                        StudentGraceMarkObj.comments="Grc mrk Approved"
                        StudentGraceMarkObj.updated_by=user
                        StudentGraceMarkObj.status=active_state
                        StudentGraceMarkObj.save()

            return format_response(True,GRACE_SUCESSFULLY_APPROVED_MSG,data={},status_code=status.HTTP_200_OK,template_name=None)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_200_OK)



#================================================================================#
#                     Grace Mark - Aproove API END                               #
#================================================================================#

















































































































