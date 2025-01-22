from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from util.constants import (
  format_response,
  FETCH_SUCCESS_MSG
  )
from rest_framework import status
from django.utils import timezone
from django.shortcuts import render
from datetime import date
from util.constants import(
  logger,
  format_response,
  ACTIVE_STATE,
  PENDING_STATE,
  SPECIAL_EXAM
)
from util.models import (
  StudentSemester,
  Examination,
  ExamRegistrationCourseMapper,
  ExaminationSchedule,
  ProgrammeCourseSemester,
  QuestionPaperBluePrintMaster,
  QuestionPaper,
  QuestionPaperExamMapper,
  UniversityRegulationSchemeProgramme
)
from django.db import transaction  
from datetime import datetime
import pytz

class SpecialExamSemFetch(APIView):
  def get(self,request):
    exmschdl = ExaminationSchedule.objects.filter(status_id = SPECIAL_EXAM).select_related('exam','programme_semester_course__course')
    splexamdata = []
    
    for i in exmschdl:
      examcode = i.exam.code
      pgmcode=i.exam.code[:3]
      schme=f"20{i.exam.code[3:5]}"

      exmcrs = i.programme_semester_course.course.name
      prgcrssem = i.programme_semester_course
      exmschdlnew = ExaminationSchedule.objects.filter(exam__code=examcode,
                                                     programme_semester_course=prgcrssem,
                                                     status_id = ACTIVE_STATE).last()
      
      uni_reg_sch_pgm = UniversityRegulationSchemeProgramme.objects.filter(
          programme__code=pgmcode,
          scheme__name=schme
        ).first()
      regulation = uni_reg_sch_pgm.regulation

      qp_blu_pri = QuestionPaperBluePrintMaster.objects.filter(
        course__name=exmcrs,
        regulation=regulation
      ).last()

    #     #Updating the old examcode to pending state 
      que_paper_old = QuestionPaper.objects.filter(
          qp_pattern = qp_blu_pri,
          status_id = SPECIAL_EXAM
      ).last() 

      que_pap_exm_map_old = QuestionPaperExamMapper.objects.filter(
           qp=que_paper_old,status_id=SPECIAL_EXAM).first()
      que_pap_exm_map_old_id = que_pap_exm_map_old.id

      que_paper_new = QuestionPaper.objects.filter(qp_pattern=qp_blu_pri,status_id=ACTIVE_STATE).last()
      qpcode = que_paper_new.qp_code
      formatted_examdate = exmschdlnew.start_date.strftime("%Y-%m-%d")
      
      splexamdata.append({'exmschdid':i.id, 'qpoldid':que_paper_old.id, 'qpexmid':que_pap_exm_map_old.id,
      'examcode':examcode, 'exmcrs':exmcrs, 'qpcode':qpcode, 'examdate':formatted_examdate })
    return render(request, 'specialexam.html', {
        'specialexamdetails': splexamdata,
        'current_date': date.today(),
        'status_code': status.HTTP_200_OK,
        'message': "Fetch successful",
    })
  
  def post(self,request):
    try:
        candidcode = request.data.get('candid', [])
        candid=candidcode[0]
        sem=list(StudentSemester.objects.filter(student_details__candidate_code=candid).order_by
        ('colg_batch_prgm_sem__prgm_semester').values_list('colg_batch_prgm_sem__prgm_semester__semester__title',flat=True))
           
    except Exception as e:
        logger.error(e,exc_info=True)
    
    return format_response(
        True,
        FETCH_SUCCESS_MSG,
        data={'sem':sem},
        status_code=status.HTTP_200_OK,
        template_name="specialexam.html"
    )
  

#Fetching all the examcode of the specific semester of the candidate
class SpecialExamCodeFetch(ListAPIView):  
  def post(self,request):
    try:
        candidcode = request.data.get('candid', [])
        candid=candidcode[0]
        sem=request.data.get('sem')
        stu_sem=StudentSemester.objects.filter(
           student_details__candidate_code=candid,
           colg_batch_prgm_sem__prgm_semester__semester__title=sem
        )
        pgmsem=[i.colg_batch_prgm_sem.prgm_semester for i in stu_sem] 
        examcode=list(Examination.objects.filter(prgm_sem__in=pgmsem).order_by('code').values_list('code',flat=True))     
    except Exception as e:
        logger.error(e,exc_info=True)
    
    return format_response(
        True,
        FETCH_SUCCESS_MSG,
        data={'examcode':examcode},
        status_code=status.HTTP_200_OK,
        template_name="specialexam.html"
    )
  
  
#Fetching course of the student for special exam  
class SpecialExamCourseFetch(ListAPIView):
    def post(self,request):
      try:
        candidcode = request.data.get('candid', [])
        candid=candidcode[0]
        examcode=request.data.get('examcode')
        exmcrs=list(ExamRegistrationCourseMapper.objects.filter(exam_registration__exam__code=examcode,
              student_semester_course__student_semester__student_details__candidate_code=candid).values_list(
              'student_semester_course__prgm_sem_course__course__name',flat=True))
        
      except Exception as e:
        logger.error(e,exc_info=True)
      return format_response(
          True,
          FETCH_SUCCESS_MSG,
          data={'exmcrs':exmcrs},
          status_code=status.HTTP_200_OK,
          template_name="specialexam.html"
      )


#Changing existing entry in examinationschedule status id to 6(cancel state) and creating new entry status id to 1(active state)    
class SpecialExamRegistration(ListAPIView):
    def post(self,request):
      try:
        with transaction.atomic():
          user=request.user
          candid = request.data.get('candid', [])
          sem=request.data.get('sem')
          examcode=request.data.get('examcode')
          exmcrs=request.data.get('exmcrs')
          qp_code=request.data.get('qpcode')
          date=request.data.get('date')
          starttime=request.data.get('starttime')
          endtime=request.data.get('endtime')
          time_display=f"{starttime}-{endtime}"  #for entry in examschedule
          pgmcode=examcode[:3]
          exmcode=Examination.objects.get(code=examcode)
          exmtype=exmcode.exam_type
          schme=f"20{examcode[3:5]}"
          flag=0
                  
          #---->Creating entry in examination schedule to schedule the new exam details and updating exisiting entry state to cancelled<----

          #Updating exisiting entry state to cancelled.Condition give to avoid multiple creation of questionpaper entries.
          prgcrssem=ProgrammeCourseSemester.objects.filter(programme_semester__programme__code=pgmcode,
                                                    programme_semester__semester__title=sem,
                                                      course__name=exmcrs).first()
          exm_schdl=ExaminationSchedule.objects.filter(exam__code=examcode,
                                                      programme_semester_course=prgcrssem).first()
          exm_schdl.status_id = SPECIAL_EXAM
          exm_schdl.comments = "Status id changed from 1 to 6 for special exam"
          exm_schdl.save()

          #Creating entry in examination schedule to schedule the new exam details.
          exmschdl=ExaminationSchedule.objects.filter(exam__code=examcode,
                                                      programme_semester_course=prgcrssem,
                                                      start_date=date)
          if not exmschdl:
            exmschdl=ExaminationSchedule.objects.create(
              exam=exmcode,
              programme_semester_course=prgcrssem,
              created_on=timezone.now(),
              updated_on=timezone.now(),
              comments="special exam",
              start_date=date,
              end_date=date,
              time_display_name=time_display,
              start_time=starttime,
              end_time=endtime,
              status_id=ACTIVE_STATE,
              created_by=user,
              updated_by=user,
              exam_type=exmtype
            )
          #Updating status id of the exam subject of the student in examregistrationcoursemapper from absent to present
          for i in candid:
            exm_reg=ExamRegistrationCourseMapper.objects.filter(
              exam_registration__exam__code=examcode,
              student_semester_course__student_semester__student_details__candidate_code=i,
              student_semester_course__prgm_sem_course__course__name=exmcrs).first()
            if exm_reg.status_id==25:
              exm_reg.status_id=24
              exm_reg.save()
          
          #-----> Creating new entry in questionpaper with new qpcode and changing existing qp code to pending and changing <------
          uni_reg_sch_pgm=UniversityRegulationSchemeProgramme.objects.filter(
            programme__code=pgmcode,
            scheme__name=schme
          ).first()
          regulation=uni_reg_sch_pgm.regulation

          qp_blu_pri=QuestionPaperBluePrintMaster.objects.filter(
            course__name=exmcrs,
            regulation=regulation
          ).last()
          

          #Updating the old examcode to pending state 
          que_paper_old= QuestionPaper.objects.filter(
            qp_pattern=qp_blu_pri
          ).exclude(qp_code=qp_code).last()        
          exm_type=que_paper_old.exam_type
          que_paper_old.status_id=SPECIAL_EXAM
          que_paper_old.comments="Status changed from 1 to 2 for activating special exam"
          que_paper_old.save()

          #Creating new entry in questionpaper for new qp code.Condition give to avoid multiple creation of questionpaper entries.
          que_paper_new=QuestionPaper.objects.filter(qp_code=qp_code,
            qp_pattern=qp_blu_pri).last()
          if not que_paper_new:
            que_paper_new=QuestionPaper.objects.create(
              created_on=timezone.now(),
              updated_on=timezone.now(),
              comments="special exam",
              qp_code=qp_code,
              qp_pattern=qp_blu_pri,
              created_by=user,
              exam_type=exm_type,
              status_id=ACTIVE_STATE
            )

          #-----> Creating new active entry in questionpaperexammapper with new qpcode and changing existing qp to cancelled <------

          #Updating the old examcode to cancel state 
          que_pap_exm_map_old=QuestionPaperExamMapper.objects.filter(
            exam=exmcode,
            qp=que_paper_old).first()
          
          que_pap_exm_map_old.status_id = SPECIAL_EXAM
          que_pap_exm_map_old.comments = "Status id changed from 1 to 6 for special exam"
          que_pap_exm_map_old.save()

          #Creating new entry in QuestionPaperExamMapper for new qp code.Condition give to avoid multiple creation of QuestionPaperExamMapper entries.

          que_pap_exm_map_new=QuestionPaperExamMapper.objects.filter(
            qp=que_paper_new,
            exam=exmcode
          ).last()
          if not que_pap_exm_map_new:
            que_pap_exm_map_new=QuestionPaperExamMapper.objects.create(
              qp=que_paper_new,
              exam=exmcode,
              comments="Special Exam",
              status_id=ACTIVE_STATE,
              created_by=user
            )
          flag=1
        
      except Exception as e:
            logger.error(e,exc_info=True)
      return format_response(
          True,
          FETCH_SUCCESS_MSG,
          data={'flag':flag},
          status_code=status.HTTP_200_OK,
          template_name="specialexam.html"
      )
  
#Revert the pending ids to Active state after special exam is over
class SpecialExamRevert(ListAPIView):  
  def post(self,request):
    try:
        exmschdid = request.data.get('exmschdid')
        qpoldid = request.data.get('qpoldid')
        qpexmid = request.data.get('qpexmid')
        examdate = request.data.get('examdate')

        server_date = datetime.now(pytz.UTC)
        exam_date = datetime.fromisoformat(examdate.replace("Z", "+00:00"))
    
        if server_date <= exam_date:
          msg = "Revert can be done only after the exam date"
          flag = 0
        else:
          exm_schdl = ExaminationSchedule.objects.filter(id = exmschdid).update(status_id = ACTIVE_STATE, comments="")
          que_paper_old = QuestionPaper.objects.filter(id = qpoldid).update(status_id = ACTIVE_STATE, comments="")    
          que_pap_exm_map_new = QuestionPaperExamMapper.objects.filter(id = qpexmid).update(status_id = ACTIVE_STATE, comments="")
          msg = "Successful"
          flag=1  
    except Exception as e:
        logger.error(e,exc_info=True)
    
    return format_response(
        True,
        FETCH_SUCCESS_MSG,
        data={'flag':flag , 'msg':msg},
        status_code=status.HTTP_200_OK,
        template_name="specialexam.html"
    )
  
    