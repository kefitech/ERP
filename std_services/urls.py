from django.urls import path,include
from . import student_grievance
from . import notional_registration
from . import studenthistory,offlineexam_registartion,semreg_revert
urlpatterns = [

    path('stud-grievance-list',student_grievance.StudentGrievanceList.as_view(),name='stud-grievance-list'),
    path("notionalsemester",
        notional_registration.NotionalSemesterFetch.as_view(),
        name="notionalsem"
    ),
    path('notionalsemregcheck',
        notional_registration.NotionalSemesterRegistrationCheck.as_view(),
        name='notionalsemregcheck'     
    ),
    path('notionalsemcourses',
        notional_registration.NotionalSemesterCoursesFetch.as_view(),
        name='notionalsemcourse'
    ),
    path('notionalsemregistration',
        notional_registration.NotionalSemesterRegistration.as_view(),
        name='notionalsemreg'
    ),
    path('notionalexamcode',
        notional_registration.NotionalExamCodeFetch.as_view(),
        name="notionalexamcode"
    ),
    path('notionalexamcourses',
        notional_registration.NotionalExamCoursesFetch.as_view(),
        name="notionalexamcourse"
    ),
    path('notionalexamregistration',
        notional_registration.NotionalExamRegistration.as_view(),
        name='notionalexamreg'
    ),
    path(
        'studenthistory',
        studenthistory.studenthistory.as_view(),
        name='studenthistory'
    ), 
    path(
        'OfflineExamRegistartion',
        offlineexam_registartion.OfflineExamRegistartion.as_view(),
        name='OfflineExamRegistartion'
    ),
    path(
        'OfflineExamRegistartionStudentDetails',
        offlineexam_registartion.OfflineExamRegistartionStudentDetails.as_view(),
        name='OfflineExamRegistartionStudentDetails'
    ),
    path(
        'OfllineExamRegSemesterCoursesFetch',
        offlineexam_registartion.OfllineExamRegSemesterCoursesFetch.as_view(),
        name='OfllineExamRegSemesterCoursesFetch'
    ),
    path(
        'OfflineExamRegSemesterRegistration',
        offlineexam_registartion.OfflineExamRegSemesterRegistration.as_view(),
        name='OfflineExamRegSemesterRegistration'
    ),
    path(
        'OfllineExamRegCoursesFetch',
        offlineexam_registartion.OfllineExamRegCoursesFetch.as_view(),
        name='OfllineExamRegCoursesFetch'
    ),
    path(
        'OfllineExamRegPaymentDetails',
        offlineexam_registartion.OfllineExamRegPaymentDetails.as_view(),
        name='OfllineExamRegPaymentDetails'
    ),
    path(
        'OfflineStudExamRegistration',
        offlineexam_registartion.OfflineStudExamRegistration.as_view(),
        name='OfflineStudExamRegistration'
    ),
   
]
