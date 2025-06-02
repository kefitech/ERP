from django.urls import path,include,re_path
from user_mnt import user_profile,staff_reg,dashboard,user_reg,student_list,user_list,find_student
from django.http import JsonResponse
from .teacherlist import *


urlpatterns = [

    #user profile login
    path('',user_profile.UserLogin.as_view(),name='login'),
    path('login',user_profile.UserLogin.as_view(),name='login'),
    path('dashboard',user_profile.Dashboard.as_view(),name='dashboard'),
    path('reset',user_profile.UpdatePassword.as_view(),name='reset'),
    path('resetpassword',user_profile.UpdatePasswordDashboard.as_view(),name='resetpassword'),
    path('logout',user_profile.UserLogout.as_view(),name='logout'),
    path('recover',user_profile.PasswordRecover.as_view(),name='recover'),
    path('passwordreset',user_profile.PasswordReset.as_view(),name='passwordreset'),
    path('myprofile',user_profile.UserProfile.as_view(),name='myprofile'),
    path('get-monthly-exams/',user_profile.GetMonthlyExams.as_view(),name='get-monthly-exams'),
    path('get-monthly-exam-details/',user_profile.GetExamCalendarDetails.as_view(),name='get-monthly-exam-details'),
    path('mfa/', include('mfa.urls')),

    path('request-reset-email/', user_profile.RequestPasswordResetEmail.as_view(),name='request-reset-email'),
    re_path('password-reset/(?P<uidb64>[^/]+)/(?P<token>[^/]+)/$',user_profile.PasswordTokenCheckAPI.as_view(),name='password-reset-confirm'),
    path('password-reset-complete', user_profile.SetNewPasswordAPIView.as_view(),
         name='password-reset-complete'),

     #User Registration
    # path('user_mnt/userregister',user_reg.UserRegistration.as_view(),name='userregister'),

    # Student List
    path('student_list',student_list.StudentReport.as_view(),name='student_list'),
    path('college_list',student_list.CollegeList.as_view(),name='college_list'),
    path('year_list',student_list.AdmissionyearList.as_view(),name='year_list'),
    path('programme_list',student_list.ProgrammeList.as_view(),name='programme_list'),
    path('candidate_code',student_list.CandidateCode.as_view(),name='candidate_code'),
    path('student_view',student_list.CandidateView.as_view(),name='student_view'),
    path('update_student',student_list.UpdateStudent.as_view(),name='update_student'),
    path('deactivate_student',student_list.StudentDeactivate.as_view(),name='deactivate_student'),


    #staff list
    path('stafflist',user_list.UserList.as_view(),name='userlist'),
    #subuser list
    path('subview',user_list.Subsectionview.as_view(),name='subview'),
    #user view
    path('userview',user_list.UserDisplay.as_view(),name='userview'),
    #update view
    path ('editview',user_list.EditDisplay.as_view(),name='editview'),

    path("des",user_list.Designation.as_view(),name="designation"),


    path('updateview',user_list.UpdateDisplay.as_view(),name='updateview'),
    #delete view
    path ('delview',user_list.DeleteDisplay.as_view(),name='delview'),
    #deactivate view
    path('deactview',user_list.DeactivateDisplay.as_view(),name='deactview'),


    path('activate',user_list.UserActivate.as_view(),name="activate"),
    #student search
    path('findstudent',find_student.ViewStudent.as_view(),name='studsearch'),
    #edit student
    path('supdate_student',find_student.UpdateStudent.as_view(),name='supdate_student'),
    #deactivate student
    path('deactivate_student',find_student.StudentDeactivate.as_view(),name='deactivate_student'),

    #email validate
    path('email_valid',user_list.ValidateEmail.as_view(),name='email_valid'),

     #student search
    path('findstudent',find_student.ViewStudent.as_view(),name='studsearch'),
    #edit student
    path('update_student',find_student.UpdateStudent.as_view(),name='update_student'),
    #deactivate student
    path('deactivate_student',find_student.StudentDeactivate.as_view(),name='deactivate_student'),
    #result of student

     #Validation
    path('emailcheck',user_reg.CheckEmail.as_view(),name='emailcheck'),
    path('mobilecheck',user_reg.CheckMobile.as_view(),name='mobilecheck'),
    path('empcheck',user_reg.CheckEmployee_id.as_view(),name='empcheck'),
    #staff registrations
    path('staffreg/',staff_reg.StaffRegisterAPIView.as_view(),name='staffregister'),

    #Dashboard
    # path('view_menu',dashboard.Dashboard.as_view(),name="view_menu"),

    path('clear_cache',dashboard.Cache_clear.as_view(),name='clear_cache'),

##Teacher List

    path('teacher-list-view/',TeacherList.as_view(),name = 'teacher-list-view'),

    path('get-district-college/',CollegeList.as_view(),name = 'get-district-college'),

    path('get-college-dept/',DepartmentList.as_view(),name = 'get-college-dept'),

    path('get-all-teachers/',GetAllTecahers.as_view(),name = 'get-all-teachers'),

    path('set-teacher-password/',TeacherUpdatePassword.as_view(),name = 'set-teacher-password'),

    path('get-teacherlist-view/',TeacherListView.as_view(),name = 'get-teacherlist-view'),

    path('eligible-teacher-list',EligibleTeacherList.as_view(),name = 'eligible-teacher-list'),
    
    path('schemes-lists/',Schemeslists.as_view(),name = 'schemes-lists'),
    
    path('semester-lists/',SemesterLists.as_view(),name = 'semester-lists'),
    


    path('user_mnt/user_creation/',user_reg.UserCreation.as_view(),name="user-reg"),

    

    path("transfer",user_list.StaffSectionChange.as_view(),name="staff-transfer"),

    path('usertransfer',user_list.TransferView.as_view(),name="user-transfer"),

    path('transferSection',user_list.TransferSection.as_view(),name="remove-section"),

    

    path("addsection",user_list.AddNewSection.as_view(),name="add-section"),

    path('addsubsection',user_list.SubsectionAdd.as_view(),name="add-subsection"),

    path('subsection/programAdd',user_list.SubsectionProgramm.as_view(),name="subprogram"),

    path('progrmme',user_list.GetProgramme.as_view(),name="get-pg"),

    path('subsection/programRemove',user_list.SubsectionProgramRemove.as_view(),name="sub-prg-remove"),

    path('subprgm',user_list.SubsecPrgm.as_view(),name="get-subprgm"),

    path('resetpassw',user_list.ResetPassword.as_view(),name="reset-password"),

    #======================================== Question Bank Teacher Request =====================================#

    path('teacher-programme-courses-details', student_list.CollegeTeacherProgrammeCourses.as_view(), name='teacher-programme-courses-details'), 
    path('teacher-courses-syllabus-details', student_list.CoursesSyllabusUnit.as_view(), name='teacher-courses-syllabus-details'),

    #=========================================== Student Exam Pass Report =========================================#

    path('student-exam-report', student_list.ExamReportProgrammeTypeFetch.as_view(), name='exam-report-programme-type'),
    path('exam-report-programme-group', student_list.ExamReportProgrammeGroupFetch.as_view(), name='exam-report-programme-group'),
    path('exam-report-programme-class', student_list.ExamReportProgrammeClassFetch.as_view(), name='exam-report-programme-class'),
    path('exam-report-programme', student_list.ExamReportProgrammeFetch.as_view(), name='exam-report-programme'),
    path('exam-report-semester', student_list.ExamReportSemesterFetch.as_view(), name='exam-report-semester'),
    path('exam-report-examination', student_list.ExamReportExaminationFetch.as_view(), name='exam-report-examination'),
    path('exam-report-final-fetch', student_list.ExamReportFinalFetch.as_view(), name='exam-report-final-fetch'),
    
]
