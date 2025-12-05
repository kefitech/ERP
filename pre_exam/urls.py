from django.urls import path,include

from .import exam_cal
from .import exam_conf
from .import exam_noti,examreg,chief_supt_allo
from .import condonation_view
from .import hallticket
from .import absentee_stmt
from .import semreg
from .import notice_board
from .import nominal_role
from .import internal_mark_view
from .import attendance
from .import internalmark_date_extend
from .import exam_reg_report
from .import college_exam_reg_approval_count
from .import semester_reg_report
from .import project_lab_mark
from .import question_paper
from .import ca_datextension
from .import examregpayment
from .import exam_registration_cancellation
from .import absent_mng
from .import online_course



from fyugp import views

urlpatterns = [
    
     #--------------exam_calendar_start--------------------------------------------#
    path('api/v1/exam-calendar',exam_cal.ExamCal.as_view(),name='exam-calendar'),
    path('api/v1/exam-calendar-list',exam_cal.CalendarList.as_view(),name='CalendarList'),
    path('exam-calendar-view',exam_cal.CalendarViewApi.as_view(),name='CalendarViewApi'),
    path('exam-calendar-approval',exam_cal.CalendarApprovalApi.as_view(),name='CalendarApproval2'),
    path('exam-calendar-delete',exam_cal.CalendarDeletionApi.as_view(),name='CalendarDelete'),
    path('exam-calendar-update/<pk>',exam_cal.ExamCalendarUpdate.as_view(),name='calendar-update'),


    #+++++++ajax calls++++
    
    path('api/v1/get-data',exam_cal.PrgTypGrp.as_view(),name='PrgTypGrp'),
    path('api/v1/get-data2',exam_cal.PrgTypGrp2.as_view(),name='PrgTypGrp2'),
    path('api/v1/get-sem',exam_cal.PrgSem.as_view(),name="PrgSem"),
    path('api/v1/get-sem2',exam_cal.PrgSem2.as_view(),name='PrgSem2'),
    #++++++++++++++++++++++
    #--------------exam_calendar_end----------------------------------------------#
    
    
    #--------------exam_configuration_start--------------------------------------------#
    path('api/v1/exam-add',exam_conf.ExamConfiguration.as_view(),name='v1-exam-add'),
    path('exam-add',exam_conf.ExamConfiguration.as_view(),name='exam-add'),
    path('api/v1/exam-add/<pk>',exam_conf.ExamSingleGet.as_view(),name='exam-update'),
    path('api/v1/exam-fetch/<pk>',exam_conf.ExamSingleGet.as_view(),name='exam-fetch'),
    path('api/v1/fee-table-view/<pk>',exam_conf.PrgmSemWiseFeeList.as_view(),name='fee-table-view'),
    path('api/v1/time-table-view/<pk>',exam_conf.ExamWiseSchedule.as_view(),name='time-table-view'),
    path('api/v1/programme-course-list',exam_conf.ProgrammewiseCourseList.as_view(),name='programme-course-list'),
    path('api/v1/exam-approve',exam_conf.ExamApproval.as_view(),name='exam-approve'),
   #  path('api/v1/list-exam',exam_conf.ExamList.as_view(),name='list-exam'),
    path('api/v1/exam-delete',exam_conf.ExamDelete.as_view(),name='exam-delete'),
    path('api/v1/exam-edit/<pk>',exam_conf.ExamEditlist.as_view(),name='v1-exam-edit'),
    path('exam-edit/<pk>',exam_conf.ExamEditlist.as_view(),name='exam-edit'),
    path('api/v1/exam-update',exam_conf.Examedit.as_view(),name='v1-edit-exam'),
    path('exam-update',exam_conf.Examedit.as_view(),name='edit-exam'),

   #  path('api/v1/exam-list',exam_conf.AllExamGet.as_view(),name='exam-list'),
    path('api/v1/exam-list',exam_conf.ExamList.as_view(),name='v1-exam-list'),
    path('exam-list',exam_conf.ExamList.as_view(),name='exam-list'),
    path('api/v1/exam-reshedule',exam_conf.ExamResheduleApi.as_view(),name='exam-reshedule'),
    path('api/v1/exam-reschedule-list',exam_conf.ExamResheduleList.as_view(),name='v1-exam-reschedule-list'),
    path('exam-reschedule-list',exam_conf.ExamResheduleList.as_view(),name='exam-reschedule-list'),
    path('api/v1/exam-reshedule-approval',exam_conf.ExamSheduleApproval.as_view(),name='exam-reshedule-approval'),
    path('api/v1/exam-schedule/<pk>',exam_conf.ExamScheduleSingle.as_view(),name='exam-shedule'),
    path('api/v1/exam-schedule-data',exam_conf.ExamScheduleSingleTwo.as_view(),name='exam-shedule_data'),
    path('api/v1/exam-schedule-hist',exam_conf.ScheduleHistoryApi.as_view(),name='exam-shedule-history'),

    path('api/v1/Examsingleview',exam_conf.Examsingleview.as_view(),name="exam-singleview"),
    path('api/v1/multiple-view',exam_conf.ExamMultipleview.as_view(),name="exam-multiple-view"),
    path('api/v1/exam-extend-list',exam_conf.ExamExtendList.as_view(),name="v1-exam-extend-list"),
    path('exam-extend-list',exam_conf.ExamExtendList.as_view(),name="exam-extend-list"),
    path('api/v1/extendupdate-',exam_conf.Examdateexdentupdate.as_view(),name='extend-update'),
    path('api/v1/examextendapprove',exam_conf.ExamExtendApproval.as_view(),name="examextentappr"),
    path('api/v1/examextendrevert',exam_conf.ExamExtendRevert.as_view(),name="examextentrev"),


    path('stickersheetprintlog',hallticket.StickerPrintLog.as_view(),name='stickersheetprintlog'),
    path('stickersheetlist',hallticket.StickerList.as_view(),name='stickersheetlist'),
    #+++++++ajax calls++++
    path('examcodelist',hallticket.PgmWiseExamcodeList.as_view(),name ='examcodelist'),    
    path('courselist',hallticket.ExamwiseCourse.as_view(),name ='courselist'),

    path('api/v1/get-data3',exam_conf.ProgrammeTypeGroup.as_view(),name='prgm_type_group'),
    path('api/v1/prgmwise-scheme-syllabus-list',exam_conf.PrgmwiseSchemeSyllabusList.as_view(),name = 'prgmwise-scheme-syllabus-list'),
    path('api/v1/prgmwise-scheme-admissionyear-list',exam_conf.PrgmwiseSchemeAdmissionYearList.as_view(),name = 'prgmwise-scheme-admissionyear-list'), 
    path('api/v1/prgm-schemewise-semester-list',exam_conf.PrgmSchemeWiseSemesterList.as_view(),name = 'prgm-schemewise-semester-list'),
    path('api/v1/semesterwise-course-list',exam_conf.SemesterwiseCourseList.as_view(),name = 'v1-semesterwise-course-list'),
    path('semesterwise-course-list',exam_conf.SemesterwiseCourseList.as_view(),name = 'semesterwise-course-list'),
    path('api/v1/get-all-admission-year',exam_conf.GetAllAdmissionYear.as_view(),name = 'get-all-admission-year'),
    path('api/v1/get-all-exam-season',exam_conf.GetAllExamSeason.as_view(),name = 'get-all-exam-season'),
    path('api/v1/get-scheme-list',exam_conf.PrgmwiseSchemeList.as_view(),name = 'get-scheme-list'),
    path('api/v1/get-sem-list',exam_conf.SchemeSemList.as_view(),name = 'get-sem-list'),
    path('api/v1/get-fee-list',exam_conf.Prgmwisefeelist.as_view(),name = 'get-fee-list'),
    path('reschedule-scheme-list',exam_conf.ExamRescheduleSchemeList.as_view(),name = 'reschedule-scheme-list'),
    path('reschedule-semester-list',exam_conf.ExamRescheduleSemesterList.as_view(),name = 'reschedule-semester-list'),
    path('reschedule-exam-list',exam_conf.ExamRescheduleExaminationList.as_view(),name = 'reschedule-exam-list'),
    path('reschedule-examcourse-list',exam_conf.ExamRescheduleExamCourseList.as_view(),name = 'reschedule-examcourse-list'),

    #-----------------Halltickets---------------------------------------------------#
    path('api/v1/hallticket-generation',hallticket.StudHallticket.as_view(),name='v1-hallticket-generation'),
    path('hallticket-generation',hallticket.StudHallticket.as_view(),name='hallticket-generation'),
    path('api/v1/college-list',hallticket.GetAllColleges.as_view(),name='college-list'),
    path('api/v1/clg-dept-list',hallticket.GetCollegeDepartments.as_view(),name='clg-dept-list'),
    path('api/v1/clg-dept-prgms-list',hallticket.GetDeptPrgms.as_view(),name='clg-dept-prgms-list'),
    path('api/v1/prgmwise-colleges',hallticket.PrgmwiseColleges.as_view(),name='prgmwise-colleges'),
    path('api/v1/hallticket-publish',hallticket.HallticketView.as_view(),name='v1-hallticket-publish'),
    path('hallticket-publish',hallticket.HallticketView.as_view(),name='hallticket-publish'),
    path('hallticket',hallticket.HallticketPrint.as_view(),name='hallticket-print'),
    path('api/v1/hallticket-add',hallticket.HallticketPublish.as_view(),name='hallticket-add'),
    path('api/v1/colg-prgm-sem',hallticket.CollegeBtchPrgmSem.as_view(),name='colg-prgm-sem'),
    path('hallticket-list',hallticket.HallticketList.as_view(),name='hallticket-list'),
    path('hallticket-stud-list',hallticket.HallticketStudListApi.as_view(),name='hallticket-stud-list'),
    path('hallticket-single-get',hallticket.SingleHalticketApi.as_view(),name='hallticket-single-get'),
    path('print-hallticket',hallticket.HalticketSinglePrint.as_view(),name='print-hallticket'),
    
    #+++++++ajax calls++++
   
    path('api/v1/get-hlt-colg',hallticket.PrgSemColleges.as_view(),name = 'get-hlt-colg'),
  
    path('api/v1/get-hlt-exam-center-colg',hallticket.DisExamCenter.as_view(),name = 'get-hlt-exam-center-colg'),
    path('api/v1/get-hlt-exam',hallticket.ExamCenterMapping.as_view(),name = 'get-hlt-exam'),
    path('api/v1/get-hlt-exam-details',hallticket.ExamSingleGet.as_view(),name = 'get-hlt-exam-det'),

   path('api/v1/get-studs',hallticket.GetStudents.as_view(),name = 'get-studs'),
   path('api/v1/get-prgm',hallticket.ExamProgrammeSelect.as_view(),name = 'get-prgm'),
   path('api/v1/get-colg',hallticket.PrgmWiseCollegeselect.as_view(),name = 'get-prgm-colg'),
   path('api/v1/prgmwise-scheme-list',hallticket.PrgmwiseSchemeList.as_view(),name = 'prgmwise-scheme-list'),
   path('api/v1/prgmwise-scheme-sem-list',hallticket.SchemeWiseSemesterList.as_view(),name = 'prgmwise-scheme-sem-list'),
   path('api/v1/prgmwise-scheme-sem-exam-list',hallticket.SchemeSemesterWiseExamList.as_view(),name = 'prgmwise-scheme-sem-exam-list'),

   path('api/v1/get-district',hallticket.GetDictrict.as_view(),name = 'get-district'),
   path('api/v1/allocate-students',hallticket.AllocateStudents.as_view(),name = 'allocate-students'),
   path('api/v1/generate-hallticket',hallticket.GenerateHallticket.as_view(),name = 'generate-hallticket'),
   path('api/v1/hallticket-withheld',hallticket.HallticketWithheld.as_view(),name='hallticket-withheld'),
   #--------------Qus_contributor_scheme_syllabus_listing_start--------------------------------------------#
    
    
    
    #--------------Qus_contributor_scheme_syllabus_listing_end--------------------------------------------#
    # path('api/v1/exam-add',exam_conf.ExamConfiguration.as_view(),name='exam-add'),
    # path('api/v1/exam-notification',exam_noti.ExamNotification.as_view(),name='exam-notification'),



    #-------------------------------------------condonation_start----------------------------------------------------------#
    path('api/v1/condonation', condonation_view.Condonation.as_view(), name='condonation'),
    path('api/v1/condonation/prog-select', condonation_view.ProgrammeSelect.as_view(),name='programme_select_condonation'),
    path('api/v1/condonation/clg-select',condonation_view.CollegeSelect.as_view(), name='college_select_condonation'),
    path('api/v1/condonation/sem-select', condonation_view.SemesterSelect.as_view(),name='semester_select_condonation'),
    path('api/v1/condonation/year-select',condonation_view.YearSelect.as_view(), name='year_select_condonation'),
    #--------------------------------------------condonation_end-----------------------------------------------------------#
    
    #------------------------------------erp_attendence_upload_end--------------------------------------------------------------------#
   path('prg-wise-view',attendance.ProgramwiseView.as_view(),name='prg-wise-view'),
   path('attend-allprg-views',attendance.AttendanceAllProgrammeViews.as_view(),name='attend-allprg-views'),
   path('attend-prgwise-view',attendance.AttendanceProgramwiseView.as_view(),name='attend-prgwise-view'),
   path('attendance-entry-dateextension',attendance.AttendanceEntryDateextension.as_view(),name='attendance-entry-dateextension'),
   path('attend-allclg-view',attendance.AttendanceCollegewiseView.as_view(),name='attend-allclg-view'),
   path('attendancereport-getprg',attendance.AttProgrammeTypeGroup.as_view(),name='attendancereport-getprg'),
   path('attendancereport-getprggrp',attendance.AttProgrammeGroupList.as_view(),name='attendancereport-getprggrp'),
   path('attendancereport-getadmyr',attendance.AttPrgmwiseSchemeSyllabusList.as_view(),name='attendancereport-getadmyr'),
   path('attendancereport-getsem',attendance.AttPrgmSchemeWiseSemesterList.as_view(),name='attendancereport-getsem'),
   path('attendancereport-clglst',attendance.AttCollegeList.as_view(),name='attendancereport-clglst'),
   path('attendancereportclgwise',attendance.AttStudentList.as_view(),name='attendancereportclgwise'),


   
   #------------------------------------erp_attendence_upload_end-----------------------------------------------------------------#
   #---------------------------------ca_dateExtention----------------------------------------------#
    path('programmetypewisegroupwiseclass',internalmark_date_extend.ProgrammetypewiseGroupwiseClass.as_view(),name='programmetypewisegroupwiseclass'),
    path('ca-programmelist',internalmark_date_extend.programmelist.as_view(),name='ca-programmelist'),
    path('ca-CaProgramwiseView',internalmark_date_extend.CaProgramwiseView.as_view(),name='ca-CaProgramwiseView'),
    path('Cadateextension',internalmark_date_extend.CaDateextension.as_view(),name='Cadateextension'),
    
    #-------------------------------------------------------------------------------------
   
    



 #----------------------------------------------------exam-notification------------------------------------------#
    path('api/v1/exam-notif/prog-select', exam_noti.Programmeselect.as_view(),name='programme_select_exam-notif'),
    path('api/v1/exam-notif/semester_select', exam_noti.Semesterselect.as_view(),name='semester_select_exam-notif'),
    path('api/v1/exam-notif/scheme_select', exam_noti.Schemeselect.as_view(),name='scheme_select_exam-notif'),
    path('api/v1/exam-notification',exam_noti.ExamNotification.as_view(),name='v1-exam-notification'),
    path('exam-notification',exam_noti.ExamNotification.as_view(),name='exam-notification'),
    path('api/v1/exam-notification/approval',exam_noti.ExamNotificationrApproval.as_view(),name='notificationapproval'),
    path('api/v1/exam-notification/delete',exam_noti.ExamNotificationrDelete.as_view(),name='notificationdelete'),
    path('api/v1/exam-notif/edit/<pk>', exam_noti.ExamNotificationUpdate.as_view(),name='notif-edit'),
    path('api/v1/chief_supt_allo/teacher_list',chief_supt_allo.Teacherlist.as_view(),name='teacherlist'),
    path('api/v1/revert',exam_noti.ExamnotificationRevert.as_view(),name='revert'),
    path('api/v1/notificationlist',exam_noti.ExamNotificationview.as_view(),name='v1-exam-notification-list'),
    path('notificationlist',exam_noti.ExamNotificationview.as_view(),name='exam-notification-list'),
    path('api/v1/single/<pk>',exam_noti.Examnotificationsingle.as_view(),name='singleviewnot'),
    path('api/v1/notification/existance-check',exam_noti.Existancecheck.as_view(),name='notification existance-check'),
    path('api/v1/notif-file/<pk>',exam_noti.FileViewApi.as_view(),name='notif-file'),

    path('api/v1/chief_supt_allo/teacher_list',chief_supt_allo.Teacherlist.as_view(),name='teacherlist'),
    path('api/v1/chief_supt_allo/exam_centers',chief_supt_allo.Districtwiseexamcenter.as_view(),name='exam_centers'),
    path('api/v1/chief_supt_allocation',chief_supt_allo.Districtlist.as_view(),name='v1-chief_supt_allocation'),
    path('chief_supt_allocation',chief_supt_allo.Districtlist.as_view(),name='chief_supt_allocation'),
    path('api/v1/chief_supt_allo',chief_supt_allo.Cheifsuptallocation.as_view(),name='chief_supt_allocation'),
    path('api/v1/chief_supt_allo/approve',chief_supt_allo.Cheifsuptallocationapproval.as_view(),name='chief_supt_allocation-approve'),
    path('chief_supt_allocation_list',chief_supt_allo.CheifsuptallocationList.as_view(),name='chief_supt_allocation-list'),
    path('chief_supt_allocation_print/<pk>',chief_supt_allo.CheifsuptallocationListPrint.as_view(),name='chief_supt_allocation-print'),



    #-----------------------------------------------------------------------------------------------------------------#
    
    path('api/v1/exam-registration-list', examreg.Registration.as_view(),name='v1-exam-registration-list'),
    path('exam-registration-list', examreg.Registration.as_view(),name='exam-registration-list'),
    path('api/v1/exam-reg/progselect', examreg.programmeselect.as_view(),name='programme_select_exam-reg'),
    path('api/v1/exam-reg/collegeselect', examreg.Collegeselect.as_view(),name='college_select_exam-reg'),
    path('api/v1/exam-reg/schemeselect', examreg.Schemeselect.as_view(),name='scheme2_select_exam-reg'),
    path('api/v1/exam-reg/Semesterselect', examreg.Semesterselect.as_view(),name='semester_select_exam-reg'),
    path('api/v1/exam-reg/registrationview', examreg.Registrationview.as_view(),name='reg-view'),
    path('api/v1/exam-reg/examview', examreg.Examview.as_view(),name='exam-view'),
    path('api/v1/exam-reg-courselist/<pk>',examreg.Courselist.as_view(),name='exam-reg-courselist'),
    path('exam-registration/std_detail/<pk>', examreg.ExamRegistrationStudentDetailsView.as_view(), name='exam_registration_std_detail'),
    path('exam-registration-list-print', examreg.ExamRegistrationStudentListPrint.as_view(), name='exam-reg-list-print'),  


    #------------------------------------Absentee statements-----------------------------------------------------------------------------#
    path('api/v1/absentee_stmt_view',absentee_stmt.AbsenteeStatementView.as_view(),name="v1-absentee_stmt_view"),    
    path('absentee_stmt_view',absentee_stmt.AbsenteeStatementView.as_view(),name="absentee_stmt_view"),
    path('api/v1/examcenter',absentee_stmt.ExamcenterList.as_view(),name="examcenterabs"),
    path('api/v1/examination',absentee_stmt.Examinationlist.as_view(),name="examinationabs"),
    path('api/v1/courselist',absentee_stmt.CourseList.as_view(),name="courselistabs"),
    path('absentee-list',absentee_stmt.AbsenteeList.as_view(),name='absentee-list'),
    #====================================Semester registration ====================================================================
    path('api/v1/semregistration',semreg.SemesterrRegistration.as_view(),name='v1-semreg'),   
    path('semregistration',semreg.SemesterrRegistration.as_view(),name='semreg'),    
    path('api/v1/semreg-add',semreg.SemesterrRegistrationAdd.as_view(),name='semreg-add'),
    path('api/v1/semregedit',semreg.SemesterrRegistrationEdit.as_view(),name='semregedit'),
    path('api/v1/semreg-approve',semreg.SemesterrRegistrationApproval.as_view(),name='semregapprove'),
    path('api/v1/semreg-delete',semreg.SemesterrRegistrationDelete.as_view(),name='semregdelete'),
    path('api/v1/semregistration-list',semreg.SemesterrRegistrationList.as_view(),name='v1-semreg-list'),
    path('semregistration-list',semreg.SemesterrRegistrationList.as_view(),name='semreg-list'),
    path('api/v1/semreg-adm',semreg.Schemewiseadmissionyear.as_view(),name='schewise-admissionyear-list'),    
    path('api/v1/semreg-multiple-view',semreg.Programmultipleview.as_view(),name='program-multiple-view'),    
    path('api/v1/semreg-revert',semreg.SemesterrRegistrationRevert.as_view(),name='semregrevert'),
    path('api/v1/semreg-single-view',semreg.Semregsingleview.as_view(),name='semreg-single-view'),    
    path('api/v1/semreg-multiple-view2',semreg.Semregmultipleview.as_view(),name='semreg-multiple-view'),    
    path('api/v1/semreg-existancecheck',semreg.SemregExistanceCheck.as_view(),name='semreg-existancecheck'),    
    path('api/v1/semregextend',semreg.SemesterrRegistrationExtend.as_view(),name='semregextend'),
    path('prggroup-semreglist',semreg.ProgrammeGroupList.as_view(),name='prggroup-semreglist'),    
    path('prgclass-semreglist',semreg.ProgrammeClassList.as_view(),name='prgclass-semreglist'), 

    #============================================Teacher Course Allocation============================================================#
    path('teacher-course-registration',semreg.TeacherCourseRegistrationAcademicYear.as_view(),name='teacher-course-registration'),
    path('teacher-course-registration-term',semreg.TeacherCourseRegistrationTerm.as_view(),name='teacher-course-registration-term'),
    path('teacher-course-registration-programme-type',semreg.TeacherCourseRegistrationProgrammeType.as_view(),name='teacher-course-registration-programme-type'),
    path('teacher-course-registration-programme-group',semreg.TeacherCourseRegistrationProgrammeGroup.as_view(),name='teacher-course-registration-programme-group'),
    path('teacher-course-registration-programme-class',semreg.TeacherCourseRegistrationProgrammeClass.as_view(),name='teacher-course-registration-programme-class'),
    path('teacher-course-registration-programme-list',semreg.TeacherCourseRegistrationProgrammes.as_view(),name='teacher-course-registration-programme-list'),
    path('teacher-course-registration-existence-check',semreg.TeacherCourseRegistrationExistenceCheck.as_view(),name='teacher-course-registration-existence-check'),
    path('teacher-course-registration-add',semreg.TeacherCourseRegistrationAdd.as_view(),name='teacher-course-registration-add'),
    path('teacher-course-registration-list',semreg.TeacherCourseRegistrationListAcademicYear.as_view(),name='teacher-course-registration-list'),
    path('teacher-course-registration-list-term',semreg.TeacherCourseRegistrationListTerm.as_view(),name='teacher-course-registration-list-term'),
    path('teacher-course-registration-list-programme-type',semreg.TeacherCourseRegistrationListProgrammeType.as_view(),name='teacher-course-registration-list-programme-type'),
    path('teacher-course-registration-list-programme',semreg.TeacherCourseRegistrationListProgramme.as_view(),name='teacher-course-registration-list-programme'),
    path('teacher-course-registration-date-approval-list',semreg.TeacherCourseRegistrationApprovalList.as_view(),name='teacher-course-registration-date-approval-list'),
    path('teacher-course-registration-date-list-approval',semreg.TeacherCourseRegistrationListApprove.as_view(),name='teacher-course-registration-date-list-approval'),
    path('teacher-course-registration-date-extend',semreg.TeacherCourseRegistrationDateExtend.as_view(),name='teacher-course-registration-date-extend'),
    path('teacher-course-registration-date-delete',semreg.TeacherCourseRegistrationDateDelete.as_view(),name='teacher-course-registration-date-delete'),
    path('teacher-course-registration-date-view',semreg.TeacherCourseRegistrationDateView.as_view(),name='teacher-course-registration-date-view'),
    path('teacher-course-registration-date-edit',semreg.TeacherCourseRegistrationDateEdit.as_view(),name='teacher-course-registration-date-edit'),

   #===================================================================================================================================
   #=============================================Notice Board==========================================================================#
    path('api/v1/notice-board/', notice_board.NoticeBoardView.as_view(), name='notice_board'),


   #=============================================Nominal Role==========================================================================#
    path('nominal_role',nominal_role.NominalRole.as_view(),name='nominal_role'),
    path('api/v1/get-nominal-exam-center',nominal_role.DisExamCenter.as_view(),name = 'get-nominal-exam-center'),
    path('api/v1/get-exam-details',nominal_role.ExamDetails.as_view(),name = 'get-exam-details'),
    path('api/v1/get-exam-schedule',nominal_role.ExamSchedule.as_view(),name = 'get-exam-schedule'),    
    path('api/v1/nominalview',nominal_role.Nominalview.as_view(),name = 'nominalview'),
    path('nominalviewprint/<pk_1>/<pk_2>',nominal_role.Nominalviewprint.as_view(),name = 'nominalviewprint'),

    path('siginingsheet',nominal_role.Siginingsheet.as_view(),name='siginingsheet'),
    path('siginingsheetprint/<pk_1>/<pk_2>',nominal_role.Signingsheetprint.as_view(),name='siginingsheetprint'),

    path('api/v1/get-nominal-exam-center-halls',nominal_role.ExamCenterHalls.as_view(),name = 'get-nominal-exam-center-halls'),
    path('nominalrole-students-wise',nominal_role.NominalRolestudentswise.as_view(),name = 'nominalrole-students-wise'),
    path('nominal-view-Student-wise',nominal_role.NominalviewStudentwise.as_view(),name = 'nominal-view-Student-wise'),
    path('nominalviewprintstudwise',nominal_role.Nominalviewprintstudwise.as_view(),name = 'nominalviewprintstudwise'),
   #=============================================Internal mark list==========================================================================#

    path('Internalmarkdetail/<pk>',internal_mark_view.InternalMarkDetails.as_view(),name = 'Internalmarkdetail'),
    path('Internalmarkview',internal_mark_view.InternalMarkView.as_view(),name = 'Internalmarkview'),
    path('Internalmarkview-collegelist',internal_mark_view.CollegeList.as_view(),name = 'Internalmarkview-collegelist'),
    path('Internalmarklist',internal_mark_view.InternalMarkList.as_view(),name = 'internalmarklist'),
    path('api/v1/Internalmarklist-getprg',internal_mark_view.ProgrammeTypeGroup.as_view(),name = 'internalmarklist-getprg'),
    path('api/v1/Internalmarklist-getadm',internal_mark_view.PrgmwiseSchemeSyllabusList.as_view(),name = 'internalmarklist-getadm'),
    path('api/v1/prgm-wise-semester-list',internal_mark_view.PrgmSchemeWiseSemesterList.as_view(),name = 'prgm-wise-semester-list'),
    path('internal-view-mark-print',internal_mark_view.InternalViewMarkPrint.as_view(),name='internal-view-mark-print'),

    path('absentee-report-list',absentee_stmt.AbsenteeStatementListNew.as_view(),name = 'absentee-report-list'),
    path('absentee-examinationlistnew',absentee_stmt.ExaminationlistNew.as_view(),name = 'absentee-examinationlistnew'),
    path('exam-registration-report',exam_reg_report.ExamRegistrationReport.as_view(),name = 'exam-registration-report'),
    path('exam-registration-report-collegelist',exam_reg_report.DisExamCenter.as_view(),name = 'exam-registration-report-collegelist'),
    
    
    
    #=============================================Project mark list==========================================================================#
    path('project-mark-entry-list',project_lab_mark.ExaminationView.as_view(),name='project-mark-entry-list'),
    path('exam-center-dist-list',project_lab_mark.DistrictExamCenter.as_view(),name = 'exam-center-dist-list'),
    path('examcenter-colg-list',project_lab_mark.ExamCenterCollegeList.as_view(),name = 'examcenter-colg-list'),
   #  path('teacher-exam-list',project_lab_mark.TeacherExamList.as_view(),name = 'teacher-exam-list'),
    path('teacher-prgm-list',project_lab_mark.TeacherprogramList.as_view(),name = 'teacher-prgm-list'),
    path('teacher-sem-list',project_lab_mark.TeacherSemesterList.as_view(),name = 'teacher-sem-list'),
    path('teacher-admissionyear-list',project_lab_mark.PrgmwiseAdmissionYearView.as_view(),name = 'teacher-admissionyear-list'),
    path('teacher-courses-list',project_lab_mark.TeacherCoursesList.as_view(),name = 'teacher-courses-list'),
    path('teacher-students-list',project_lab_mark.StudentsList.as_view(),name = 'teacher-students-list'),
    path('plvf-mark-entry',project_lab_mark.PLVFMarkEntryUpload.as_view(),name = 'plvf-mark-entry'),
    
    
    path('project-mark-view-list',project_lab_mark.ProjectViewExamView.as_view(),name = 'project-mark-view-list'),
    path('project-view-district-examcenter-list',project_lab_mark.ProjectViewDistrictExamCenter.as_view(),name = 'project-view-district-examcenter-list'),
    path('project-view-examcenter-college-list',project_lab_mark.ProjectViewExamCenterCollegeList.as_view(),name = 'project-view-examcenter-college-list'),
    
   #  path('plvf_view_teacher-exam-list',project_lab_mark.PVLFTeacherViewExamList.as_view(),name = 'plvf_view_teacher-exam-list'),
    path('plvf-view-teacher-prgm-list',project_lab_mark.PLVFTeacherViewprogramList.as_view(),name = 'plvf-view-teacher-prgm-list'),
    path('plvf-view-teacher-sem-list',project_lab_mark.PLVFTeacherViewSemesterList.as_view(),name = 'plvf-view-teacher-sem-list'),
    path('plvf-view-teacher-admissionyear-list',project_lab_mark.PLVFViewPrgmwiseAdmissionYearView.as_view(),name = 'plvf-view-teacher-admissionyear-list'),
    path('plvf-mark-view',project_lab_mark.PLVFMarkView.as_view(),name = 'plvf-mark-view'),
    path('plvf-mark-publish',project_lab_mark.PLVFMarkPublish.as_view(),name = 'plvf-mark-publish'),

    path('plvf-mark-regen',project_lab_mark.PLVFMarkRegeneration.as_view(),name = 'plvf-mark-regen'),

   #========================College wise Exam Registration Approval Count ===========================================================================#

    path('collegewise-examreg-approvallist/',college_exam_reg_approval_count.ClgwiseExamRegApprovalCount.as_view(),name='collegewise-examreg-approvallist'),   
    path('college-list/',college_exam_reg_approval_count.CollegeList.as_view(),name='college-list'),
   

  #============================College wise Semester Registration Count ===============================================================#

    path('district-list',semester_reg_report.DistrictsListView.as_view(),name = 'district-list'),
    path('district_college_mapping',semester_reg_report.DistrictCollegeMapping.as_view(),name = 'district-college'),
    path('college_programme-mapping',semester_reg_report.CollegeProgrammeMapping.as_view(),name = 'college-programme'),
    path('programme-year-sem-mapping',semester_reg_report.ProgrammeYearSemesterMapping.as_view(),name = 'year-semester'),
    path('college-programme-semester-reg-count',semester_reg_report.CollegeWiseSemesterRegistrationCount.as_view(),name = 'college_wise_semester_registration_count'),

    path('condonation-programmetype',condonation_view.ProgrammeTypeList.as_view(), name='condonation-programmetype'),
    path('condonation-programme-group',condonation_view.ProgrammeGroupWithProgrammeType.as_view(), name='condonation-programme-group'),
    path('condonation-programme-class',condonation_view.ProgrammeClassWithProgrammeGroup.as_view(), name='condonation-programme-class'),
    path('condonation-programme',condonation_view.ProgrammeList.as_view(), name='condonation-programme'),
    path('condonation-programme-scheme',condonation_view.SchemeWithProgrammeList.as_view(), name='condonation-programme-scheme'),
    path('academicyear-semester',condonation_view.SchemeYearSemesterMapping.as_view(), name='academicyear-semester'),
    path('condonation-list-view',condonation_view.CondonationListView.as_view(), name='condonation-list-view'),
    path('condonation-details-single-view',condonation_view.CondonationSingleView.as_view(), name='condonation-details-single-view'),
    path('condonation-doccuments-view',condonation_view.CondonationDocsUploads.as_view(), name='condonation-doccuments-view'),
    path('condonation-approve',condonation_view.CondonationApproval.as_view(), name='condonation-approve'),

  #============================Question Paper Upload===============================================================#
  
    path('questpaper-upload-page',question_paper.QuestionPaperUploadPage.as_view(), name='questpaper-upload-page'),
    path('questpaper-prgm-group',question_paper.QuestionPaperPrgmGroup.as_view(), name='questpaper-prgm-group'),
    path('questpaper-prgm-scheme',question_paper.QuestionPaperPrgmSchemes.as_view(), name='questpaper-prgm-scheme'),
    path('questpaper-prgm-examination',question_paper.QuestionPaperExaminations.as_view(), name='questpaper-prgm-examination'),
    path('questpaper-course',question_paper.QPcodeCourse.as_view(), name='questpaper-course'),
    path('quest-paper-colleges',question_paper.QuestionPaperColleges.as_view(), name='quest-paper-colleges'),
    path('quest-paper-uploading',question_paper.QuestionPaperUploading.as_view(), name='quest-paper-uploading'),

  #============================Question Paper Upload===============================================================#
    path('ca-date-dist',ca_datextension.CadateDistrictList.as_view(), name='ca-date-dist'),
    path('ca-date-prgm',ca_datextension.CadateTeacherProgramList.as_view(), name='ca-date-prgm'),
    path('ca-date-adm',ca_datextension.cadatePrgmwiseSchemeSyllabusList.as_view(), name='ca-date-adm'),
    path('ca-date-sem',ca_datextension.CadateTeacherprogramSemesterList.as_view(), name='ca-date-sem'),
    path('ca-date-fetch',ca_datextension.CamarkEndate.as_view(), name='ca-date-fetch'),
    path('ca-date-submit',ca_datextension.CadatemarkDateExtension.as_view(), name='ca-date-submit'),
    path('ca-push-down',ca_datextension.PushDown.as_view(), name='ca-push-down'),

  #===========================================Teacher Profile Update Date ==============================================#
    path('teacher_profile_update_date',semreg.TeacherProfileUpdateDate.as_view(),name='teacher_profile_update_date'),
    path('teacher_profile_update_date_list',semreg.TeacherProfileUpdateDateList.as_view(),name='teacher_profile_update_date_list'),
    path('teacher_profile_update_date_term',semreg.TeacherProfileUpdateDateTerm.as_view(),name='teacher_profile_update_date_term'),
    path('teacher_profile_update_date_exist',semreg.TeacherProfileUpdateDateExistenceCheck.as_view(),name='teacher_profile_update_date_exist'),
    path('teacher_profile_update_date_add',semreg.TeacherProfileUpdateDateAdd.as_view(),name='teacher_profile_update_date_add'),
    path('teacher_profile_update_date_view',semreg.TeacherProfileUpdateDateView.as_view(),name='teacher_profile_update_date_view'),
    path('teacher_profile_update_date_edit',semreg.TeacherProfileUpdateDateEdit.as_view(),name='teacher_profile_update_date_edit'),
    path('teacher_profile_update_date_extend',semreg.TeacherProfileUpdateDateExtend.as_view(),name='teacher_profile_update_date_extend'),
    path('teacher_profile_update_date_delete',semreg.TeacherProfileUpdateDateDelete.as_view(),name='teacher_profile_update_date_delete'),
  #============================Semester Registration ===============================================================#
    path('Semester-Registration-Program-ClassFetch',semreg.SemesterRegistrationProgramClassFetch.as_view(), name='SemesterRegistrationProgramClassFetch'),
    path('Semester-Registration-ProgramFetch',semreg.SemesterRegistrationProgramFetch.as_view(), name='SemesterRegistrationProgramFetch'),
    path('Semester-Registration-ProgramBatch-Fetch',semreg.SemesterRegistrationProgramBatchFetch.as_view(), name='SemesterRegistrationProgramBatchFetch'),
    path('Exam-Registration-Payment-Solution',examregpayment.ExamRegistrationPaymentSolution.as_view(), name='ExamRegistrationPaymentSolution'),
    path('Exam-Reg-PaymentExam-DetailsFetch',examregpayment.ExamRegPaymentExamDetailsFetch.as_view(), name='ExamRegPaymentExamDetailsFetch'),
    path('Exam-Registartion-Payment-Solution-SemFetch',examregpayment.ExamRegistartionPaymentSolutionSemFetch.as_view(), name='ExamRegistartionPaymentSolutionSemFetch'),
    path('Exam-Reg-Payment-Fail',examregpayment.ExamRegPaymentFail.as_view(), name='ExamRegPaymentFail'),
    path('Exam-Registration-Cancellation-Solution',exam_registration_cancellation.ExamRegistrationCancellationSolution.as_view(), name='ExamRegistrationCancellationSolution'),
    path('Exam-Registartion-Cancellation-Solution-SemFetch',exam_registration_cancellation.ExamRegistartionCancellationSolutionSemFetch.as_view(), name='ExamRegistartionCancellationSolutionSemFetch'),
    path('Exam-Reg-Cancellation-Exam-Details-Fetch',exam_registration_cancellation.ExamRegCancellationExamDetailsFetch.as_view(), name='ExamRegCancellationExamDetailsFetch'),
    path('Exam-Regcncll',exam_registration_cancellation.ExamRegcncll.as_view(), name='ExamRegcncll'),

    #============================ FYUGP Nominal roll Course details ===============================================================#
    path("getCourseDesc/",views.getCourseDesc,name="getCourseDesc"), 
    
    path("ProjectVivaReEntryMark/",project_lab_mark.ProjectVivaReEntryMark.as_view(),name = 'ProjectVivaReEntryMark'),
    path("ProjectCourseList/",project_lab_mark.ProjectCourseList.as_view(),name = 'ProjectCourseList'),
    path("fetch-project-mark-viva",project_lab_mark.FetchProjectMarks.as_view(),name = 'fetch-project-mark-viva'),
    path("project-mark-save",project_lab_mark.ProjectMarkSave.as_view(),name = 'project-mark-save'),
    path("project-exam-fetch",project_lab_mark.StudentExamCodeFetch.as_view(),name = 'project-exam-fetch'),
    
    path('absent_management',absent_mng.absent_management.as_view(), name='absent_management'),
    path('Absent_College_Detail',absent_mng.Absent_College_Detail.as_view(), name='absent_college_detail'),

    #=================================================ONLINE COURSE================================================================#
    path("online-course-list",online_course.OnlineCourseProgrammeType.as_view(),name = 'online-course-list'),
    path("online-course-group",online_course.OnlineCourseProgrammeGroup.as_view(),name = 'online-course-group'),
    path("oc-consolidated-programme-class",online_course.OnlineCourseConsolidatedProgramme_Classes.as_view(),name = 'oc-consolidated-programme-class'),
    path("oc-consolidated-programmes",online_course.OnlineCourseConsolidatedProgrammes.as_view(),name = 'oc-consolidated-programmes'),
    path("oc-consolidated-schemes",online_course.OnlineCourseFetchScheme.as_view(),name = 'oc-consolidated-schemes'),
    path("oc-admission-years",online_course.OnlineAdmisiionName.as_view(),name = 'oc-admission-years'),
    path("oc-fetch-semesters",online_course.OnlineCourseFetchSemester.as_view(),name = 'oc-fetch-semesters'),
    path("oc-fetch-course-list",online_course.OnlineCourseFetchCourseList.as_view(),name = 'oc-fetch-course-list'),
    path("oc-store",online_course.OnlineCourseStore.as_view(),name = 'oc-store'),

]





