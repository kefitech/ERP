from django.urls import path,include

from .import course_registration_report, remuneration,registration_count,techrrenum_list

urlpatterns = [
    
     #--------------coursewise students list--------------------------------------------#
    path('api/v1/report/collegewiseadmissionyear',course_registration_report.CollegewiseAdmissionyear.as_view(),name='collegewiseadmissionyear'),    
    path('api/v1/report/collegewiseProgrammeList',course_registration_report.CollegewiseProgrammeList.as_view(),name='collegewiseprogrammeList'),    
    path('api/v1/report/semesterselect',course_registration_report.Semesterselect.as_view(),name='coursewise-student-semesterselect'),    
    path('api/v1/report/programmesemwisecourselist',course_registration_report.Programmesemwisecourselist.as_view(),name='programmesemwisecourselist'),    
    path('api/v1/report/coursewisestudentlist',course_registration_report.CoursewiseStudentlist.as_view(),name='coursewisestudentlist'),

    path('remuneration',remuneration.RemunerationView.as_view(),name='remuneration-view'),

##----Registration count------------
    path('registration-count',registration_count.ExamRegCountPrgmType.as_view(),name='registration-count'),
    path('registration-count-prgmgrp',registration_count.ExamRegCountPrgmGroup.as_view(),name='registration-count-prgmgrp'),
    path('registration-count-prgmscheme',registration_count.ExamRegCountPrgmSchemes.as_view(),name='registration-count-prgmscheme'),
    path('registration-count-exam',registration_count.ExamRegCountExaminations.as_view(),name='registration-count-exam'),
    path('registration-count-view',registration_count.ExamRegCountView.as_view(),name='registration-count-view'),
    path('registration-count-print',registration_count.ExamRegCountPrint.as_view(),name='registration-count-print'),
    path('tchr-camp-fetch',techrrenum_list.TchrCampfetch.as_view(),name='tchr-camp-fetch'),
    path('tchr-camp-submit',techrrenum_list.TchrCampSubmit.as_view(),name='tchr-camp-submit'),
    path('tchr-renum-approve',techrrenum_list.Tchrapprove.as_view(),name='tchr-renum-approve'),


]