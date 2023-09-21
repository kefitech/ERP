from django.urls import path,include
from .offl import *
urlpatterns = [
        path('offline-exam-reg/',OfflineLoad.as_view(),name = 'offline-exam-reg'),

        path('prgmtype-wise-programmesgrp',Programmesgrp.as_view(),name = 'prgmtype-wise-programmesgrp'),

        path('programmesgrp-prgcls',ProgrammeGroupPrgcls.as_view(),name = 'programmesgrp-prgcls'),

        path('all-programmes',AllProgramme.as_view(),name = 'all-programmes'),

        path('get-all-schemes',AllSchemes.as_view(),name ='get-all-schemes'),

        path('scheme-wise-examinations',SchemeWiseExaminations.as_view(),name ='scheme-wise-examinations'),

        path('exam-wise-district',ExaminationWiseDistrict.as_view(),name ='exam-wise-district'),

        path('district-wise-college',DistrictWiseCollege.as_view(),name ='district-wise-college'),

        path('college-wise-student',CollegeWiseStudent.as_view(),name ='college-wise-student'),

        path('get-allstudent-data',StudentData.as_view(),name ='get-allstudent-data'),

        path('submit-student-data',RegisterStudent.as_view(),name ='submit-student-data'),

]
