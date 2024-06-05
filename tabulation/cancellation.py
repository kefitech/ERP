import datetime
import json
import logging
import traceback
from datetime import datetime
from re import template


import cryptography
from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404, HttpResponse  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from django.shortcuts import redirect, render
from django.utils import timezone
from iteration_utilities import unique_everseen  # for remove dict
from rest_framework import status  # basically sent back status
from rest_framework import generics, permissions
from rest_framework.exceptions import APIException
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import (
    Response,
)  # get a perticular response every thing is okey then give 200 response
from rest_framework.serializers import Serializer
from rest_framework.views import APIView  # normal view can written API data
from river.utils.exceptions import RiverException
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
)

from util.constants import *
from util.models import *
from util.pagination import *
from util.serializers import *

from .serializers import *
class Cancellation(ListAPIView):

    def get(self, request):
        try:

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="cancellation.html",
            )
           
        except Exception as e:
            print(e)
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    def post(self, request):
        try:
            examcode = request.POST.get("examcode")
            comments=request.POST.get("comment")
            candidatecode = request.POST.get("candcode")
            semester= request.POST.get("semester")
            created_by=request.user
            created_on=timezone.now
            if candidatecode is not None and examcode == "" and semester == "":
                createdid=User.objects.filter(username=str(candidatecode)).first().id
                examregid=ExamRegistration.objects.filter(created_by_id=createdid).all()
                for examreg in examregid:
                    examid=examreg.id
                    examreg.status_id=DELETE_STATE
                    examreg.save()
                    examcntrid=ExamRegistrationCentreMapper.objects.filter(exam_registration_id=examreg.id).first()
                    if examcntrid:
                        examcntrid.status_id=DELETE_STATE
                        examcntrid.save()
                    kucashid=kucash_receipt_master.objects.filter(exam_registration_id=examreg.id).first()
                    if kucashid:
                        kucashid.status_id=DELETE_STATE
                        kucashid.save()
                    print("examreg.idexamreg.idexamreg.idexamreg.id",examreg.id)
                    exampaytypeid=ExamRegistrationPaymentType.objects.filter(exam_registration=examreg).first()
                    if exampaytypeid:
                        print("kkkkkkkkkkkkkkkkkkkkk")
                        ExamRegistrationPaymentType.objects.filter(id=exampaytypeid.id).update(status_id=DELETE_STATE)
                    examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examreg.id).all()
                    for examregcors in examregcorsobj:
                        userid=User.objects.filter(username=candidatecode).first()
                        userid.is_active=False
                        userid.save()
                        profid=UserProfiles.objects.filter(user_id=userid.id).first()
                        profid.status_id=DELETE_STATE
                        profid.save()
                        studsemcorsid=examregcors.student_semester_course_id
                        studsemcorsobj=StudentSemesterCourse.objects.filter(id=studsemcorsid).first()
                        studsemcorsobj.status_id=DELETE_STATE
                        studsemcorsobj.save()
                        intmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course_id=studsemcorsobj.id).first()
                        if intmark:
                            intmark.status_id=DELETE_STATE
                            intmark.save()
                        examregid=examregcors.exam_registration_id
                        examid=ExamRegistration.objects.filter(id=examregid).first().exam_id
                        prgsemcorsid=StudentSemesterCourse.objects.filter(id=studsemcorsid).first().prgm_sem_course_id
                        studsemid=StudentSemesterCourse.objects.filter(id=studsemcorsid).first().student_semester_id
                        colbatchprgsemid=StudentSemester.objects.filter(id=studsemid).first().colg_batch_prgm_sem_id
                        studentsemestrid=StudentSemester.objects.filter(id=studsemid).first()
                        if studentsemestrid:
                            studentsemestrid.status_id=DELETE_STATE
                            studentsemestrid.save()
                        semreg=SemesterRegistrationStatus.objects.filter(student_semester_id=studentsemestrid.id).first()
                        if semreg:
                            semreg.status_id=DELETE_STATE
                            semreg.save()
                        colbatchprgid=CollegeBatchProgrammeSemester.objects.filter(id=colbatchprgsemid).first().college_batch_prgm_id
                        colprgid=CollegeBatchProgramme.objects.filter(id=colbatchprgid).first().college_programm_id
                        coldeptid=CollegeProgramme.objects.filter(id=colprgid).first().college_department_id
                        college_id=CollegeDepartment.objects.filter(id=coldeptid).first().college_id
                        courseid=ProgrammeCourseSemester.objects.filter(id=prgsemcorsid).first().course_id
                        prgmsemid=ProgrammeCourseSemester.objects.filter(id=prgsemcorsid).first().programme_semester_id
                        prgid=ProgrammeSemester.objects.filter(id=prgmsemid).first().programme_id

                        examregcors.status_id=DELETE_STATE
                        examregcors.save

                        digid=DigitalFalseNumber.objects.filter(exam_registration_course_id=examregcors.id).first()
                        digid.status_id=DELETE_STATE
                        digid.save()
                        falsenum=digid.false_number
                        dfmdeleobj=DfmDeletionStatus.objects.filter(dfm_id=digid.id,candidate_code=candidatecode).first()
                        if dfmdeleobj is None:
                            dfmdelestatus=DfmDeletionStatus(created_by=created_by,created_on=created_on,dfm_id=digid.id,candidate_code=candidatecode,false_number=falsenum,course_id=courseid,exam_id=examid,programme_id=prgid,status_id=65,college_id=college_id,comments=comments)
                            dfmdelestatus.save()
                        bundcandobj=BundleCandidateMapper.objects.filter(digital_false_no_id=digid.id).first()
                        if bundcandobj:
                            bundcandobj.status_id=DELETE_STATE
                            bundcandobj.save()
                            examinerfalseid=ExaminerFalseNumber.objects.filter(digital_false_no_id=digid.id).first()
                            if examinerfalseid:
                                examinerfalseid.status_id=DELETE_STATE
                                examinerfalseid.save()
                                plvfmark=PLVFMarkEntry.objects.filter(digital_false_no_id=digid.id).first()
                                if plvfmark:
                                    plvfmark.status_id=DELETE_STATE
                                    plvfmark.save()
                                examinermark=ExaminerFalseNumberMark.objects.filter(examiner_false_number_id=examinerfalseid).first()
                                dfmark=FalseNumberMark.objects.filter(digital_false_no_id=digid.id).first()
                                if examinermark and dfmark:
                                    examinermark.status_id=DELETE_STATE
                                    examinermark.save()
                                    dfmark.status_id=DELETE_STATE
                                    dfmark.save()
                                    resultpublishcheckobj=ResultPublish.objects.filter(exam_id=examid).first()
                                    if resultpublishcheckobj:
                                        SGPA.objects.filter(exam_reg_id=examregid).update(status_id=DELETE_STATE)
                                        GradeCard.objects.filter(digital_false_no_id=digid).update(status_id=DELETE_STATE)
                                    modexdef=ModerationDefinition.objects.filter(exam_id=examid).first()
                                    modertinapplycheckobj=ModerationStatus.objects.filter(moderation_definition_id=modexdef.id).first()
                                    if modertinapplycheckobj:
                                        StudentModerationMark.objects.filter(digital_false_no_id=digid).update(status_id=DELETE_STATE)
                                        StudentModerationMarkDeletedDataHistory.objects.filter(digital_false_no_id=digid).update(status_id=DELETE_STATE)
                    return format_response(
                        True,
                        BUNDLE_FETCH_SUCCESS_MSG,
                        data={"name":1},
                        status_code=status.HTTP_200_OK,
                        template_name='cancellation.html',
                    )
                  

                
            elif candidatecode and examcode and semester:
                createdid=User.objects.filter(username=str(candidatecode)).first().id
                examid=Examination.objects.filter(code=str(examcode)).first().id
                examregid=ExamRegistration.objects.filter(exam_id=examid,created_by_id=createdid).first().id
                examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()
                
                studsem=[]
                for examregcors in examregcorsobj:
                    studsemobj=examregcors.student_semester_course_id
                       
                    studsem.append(studsemobj)
                studsemcorsemobj=StudentSemesterCourse.objects.filter(id__in=studsem).all()
                stud_sem_course_id=[]  
                for studsemcors in studsemcorsemobj:
                    prgmsemcorsid=studsemcors.prgm_sem_course_id
                    stud_sem_course_id.append(prgmsemcorsid)

                prgcorsobj=ProgrammeCourseSemester.objects.filter(id__in=stud_sem_course_id).all()
                prog_course_sem_id=[]
                for progcourssem in prgcorsobj:
                    prgmcorssemid=progcourssem.course_id
                    prog_course_sem_id.append(prgmcorssemid)
                corsname=CourseMaster.objects.filter(id__in=prog_course_sem_id).all()
                course_detail = CoursecodeSerializers(corsname,many=True).data
                    # corscode=CourseMaster.objects.filter(id=corsid).first().code
                    # print("CourseMaster??????//////???//",CourseMaster)
                    # cors=f"{corsname} ({corscode})"
                    # cours.append(cors)
                return format_response(
                    True,
                    BUNDLE_FETCH_SUCCESS_MSG,
                    data={"cours":course_detail,"name":2},
                    status_code=status.HTTP_200_OK,
                    template_name='cancellation.html',
                )
                  

            else:
                print("No Credential is Passed")
            
          
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class StudNameFetch(APIView):
    def post(self, request):
        try:
            candidate_code=request.data['candcode']
            studetalobj = StudentDetail.objects.filter(candidate_code=candidate_code).first()
            stud_full_name = f"{studetalobj.student.user.first_name} {studetalobj.student.user.last_name}"
            return format_response(
                    True,
                    BUNDLE_FETCH_SUCCESS_MSG,
                    data={"studname":stud_full_name},
                    status_code=status.HTTP_200_OK,
                    template_name='cancellation.html',
                )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

class PaperCancellation(APIView):
   def post(self, request):
    try:
        candidatecode = request.data.get("candcode")
        cancellatonstudreqstsmp=request.data.get("studereqstsmp")
        comments=request.POST.get("comment")
        exam_cancel = request.data.get('actionname')
        examcode = request.data.get("examcode")
        created_by = request.user
        created_on = timezone.now
        course_codes_string = request.data.get('course_codes')
        
        if course_codes_string:
            # Split the comma-separated string into a list of course codes
            course_codes_list = [code.strip() for code in course_codes_string.split(',') if code.strip()]
            for coursecodes in course_codes_list:
                prg_code = examcode[0:3]
                sem_id = examcode[5]
                college_code = candidatecode[5:8]
                courseid = CourseMaster.objects.filter(id=coursecodes).first().id
                prg_id = Programme.objects.filter(code=str(prg_code)).first()
                prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id, semester_id=sem_id).first()
                candid = User.objects.filter(username=str(candidatecode)).first()
                prgcors_semid = ProgrammeCourseSemester.objects.filter(programme_semester_id=prg_semid.id, course_id=courseid).first()
                collid = AffiliatedCollege.objects.filter(code=str(college_code)).first()
                colprgobj = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()
                deptid = []
                for colprg in colprgobj:
                    colldeptid = colprg.college_department_id
                    dept_id = CollegeDepartment.objects.filter(id=colldeptid, college_id=collid.id).first()
                    if dept_id:
                        deptid.append(dept_id.id)
                        
                colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
                studid = StudentDetail.objects.filter(candidate_code=str(candidatecode)).first()
                batchid = studid.admission_year_id
                colbatchid = CollegeBatchProgramme.objects.filter(college_programm_id=colprgid.id, batch_id=batchid).first()
                colbatchsemid = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm_id=colbatchid.id, prgm_semester_id=prg_semid.id).first()
                stdcolprgsemid = StudentSemester.objects.filter(colg_batch_prgm_sem_id=colbatchsemid.id, student_details_id=studid.id).first()
                stdcolprgsemid.status_id=DELETE_STATE
                stdcolprgsemid.save()

                examid = Examination.objects.filter(code=str(examcode)).first()
                examregid = ExamRegistration.objects.filter(exam_id=examid.id, created_by_id=candid.id).first()
                stdcolprgsemcorsid = StudentSemesterCourse.objects.filter(student_semester_id=stdcolprgsemid.id, prgm_sem_course_id=prgcors_semid.id).first()
                stdcolprgsemcorsid.status_id=DELETE_STATE
                stdcolprgsemcorsid.save()
                intmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course_id=stdcolprgsemcorsid.id).first()
                if intmark:
                    intmark.status_id=DELETE_STATE
                    intmark.save()
                examregcorsid = ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid.id, student_semester_course_id=stdcolprgsemcorsid.id).first()
                if cancellatonstudreqstsmp == "cancellationstudreqst":
                    examregcorsid.status_id = CANCELLATION_BY_STUDENT
                    examregcorsid.save()
                    print("cancellationstudreqst")
                elif cancellatonstudreqstsmp == "cancellationsmp":
                    examregcorsid.status_id = SMP_STATE
                    examregcorsid.save()
                    print("cancellationsmp")
                digino = DigitalFalseNumber.objects.filter(exam_registration_course_id=examregcorsid.id).first()
                falsenum = digino.false_number
                digino.status_id = DELETE_STATE
                digino.save()
                dfmdeleobj = DfmDeletionStatus.objects.filter(dfm_id=digino.id, candidate_code=candidatecode).first()
                if dfmdeleobj is None:
                    dfmdelestatus = DfmDeletionStatus(
                        created_by=created_by,
                        created_on=created_on,
                        comments=comments,
                        dfm_id=digino.id,
                        candidate_code=candidatecode,
                        false_number=falsenum,
                        course_id=courseid,
                        exam_id=examid.id,
                        programme_id=prg_id.id,
                        status_id=66,
                        college_id=collid.id,
                    )
                    dfmdelestatus.save()
                bundid = BundleCandidateMapper.objects.filter(digital_false_no_id=digino, status_id=ACTIVE_STATE).last()
                if bundid:
                    bundid.status_id = DELETE_STATE
                    bundid.save()
                    bunexaminer = ExaminerFalseNumber.objects.filter(digital_false_no=digino.id).all()
                    for bunexam in bunexaminer:
                        bunexam.status_id = DELETE_STATE
                        exnmark = ExaminerFalseNumberMark.objects.filter(examiner_false_number_id=bunexam.id).first()
                        if exnmark:
                            exnmark.status_id = DELETE_STATE
                            exnmark.save()
                            dfmark = FalseNumberMark.objects.filter(digital_false_no_id=digino.id).first()
                            dfmark.status_id = DELETE_STATE
                            dfmark.save()
                            plvfmark=PLVFMarkEntry.objects.filter(digital_false_no_id=digino.id).first()
                            if plvfmark:
                                plvfmark.status_id=DELETE_STATE
                                plvfmark.save()
                            resultpublishcheckobj=ResultPublish.objects.filter(exam_id=examid.id).first()
                            if resultpublishcheckobj:
                                SGPA.objects.filter(exam_reg_id=examregid).update(status_id=DELETE_STATE)
                                GradeCard.objects.filter(digital_false_no_id=digino.id).update(status_id=DELETE_STATE)
                            modexdef=ModerationDefinition.objects.filter(exam_id=examid.id).first()
                            if modexdef:
                                modertinapplycheckobj=ModerationStatus.objects.filter(moderation_definition_id=modexdef.id).first()
                                if modertinapplycheckobj:
                                    StudentModerationMark.objects.filter(digital_false_no_id=digino.id).update(status_id=DELETE_STATE)
                                    StudentModerationMarkDeletedDataHistory.objects.filter(digital_false_no_id=digino.id).update(status_id=DELETE_STATE)
            if  exam_cancel:
                examcancellation=ExamRegistration.objects.filter(exam=examid.id,created_by=candid.id).first()
                examcancellation.status_id=DELETE_STATE
                examcancellation.save()
            return Response({'success': True, 'message': 'Paper(s) cancelled successfully'}, status=status.HTTP_200_OK)
        else:
            # If any required data is missing
            return Response({'success': False, 'message': 'Incomplete request data'}, status=status.HTTP_400_BAD_REQUEST)   

    except Exception as e:
        print(e)
        logger.error(e, exc_info=True)

    