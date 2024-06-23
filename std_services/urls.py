from django.urls import path,include
from . import student_grievance
from . import notional_registration
from . import studenthistory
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
    )  
    
]
