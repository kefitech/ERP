from django.urls import path,include
from . import student_grievance
urlpatterns = [

    path('stud-grievance-list',student_grievance.StudentGrievanceList.as_view(),name='stud-grievance-list'),
    

]