from django.urls import path,include
from .c_code_gen import *
from .enroll import *

urlpatterns = [
        path('enrollment-district-view/',EnrollmentDistrict.as_view(),name = 'enrollment-district-view'),

        path('district-college-view/',DistrictCollegeMapping.as_view(),name = 'district-college-view'),

        path('college-programme-mapping/',CollegeProgrammeMapping.as_view(),name = 'college-programme-mapping'),

        path('programme-year-mapping/',ProgrammeYearMapping.as_view(),name = 'programme-year-mapping'),

        path('enrollment-bulk-upload/',EnrollmentBulkUpload.as_view(),name = 'enrollment-bulk-upload'),

        path('studentwise-view/',StudentView.as_view(),name = 'studentwise-view'),

        path('studentwise-upload/',StudentUpload.as_view(),name = 'studentwise-upload'),



        path('enrollment-enable-view/',EnrollmentEnable.as_view(),name = 'enrollment-enable-view'),

        path('enrollment-scheme-type/',EnrollmentProgrammeType.as_view(),name = 'enrollment-scheme-type'),

        path('enrollment-prgm-grp/',EnrollmentProgrammeGroupList.as_view(),name = 'enrollment-prgm-grp'),

        path('enrollment-prgm-cls/',EnrollmentProgrammeClassList.as_view(),name = 'enrollment-prgm-cls'),

        path('enrollment-acd-year/',EnrollmentAcademicYear.as_view(),name = 'enrollment-acd-year'),

        path('enrollment-enable-list/',EnrollmentListEnable.as_view(),name = 'enrollment-enable-list'),

        path('enrollment-enable-with-date/',EnrollmentDateEnable.as_view(),name = 'enrollment-enable-with-date'),

        path('enrollment-current-date/',CurrentDate.as_view(),name = 'enrollment-current-date'),


##Enrollment Extend
        path('enrollment-extend-view/',EnrollmentExtend.as_view(),name = 'enrollment-extend-view'),

        path('prgm-type-grp-view/',PrgmTypeGrpView.as_view(),name = 'prgm-type-grp-view'),

        path('prgm-grp-cls-view/',PrgmGrpClsView.as_view(),name = 'prgm-grp-cls-view'),

        path('prgm-class-college-view/',PrgmGrpClsCollegeView.as_view(),name = 'prgm-class-college-view'),

        path('prgm-class-college-prgm-view/',CollegeProgrammeView.as_view(),name = 'prgm-class-college-prgm-view'),

        path('enrollment-prgm-view/',EnrollmentPrgmView.as_view(),name = 'enrollment-prgm-view'),

        path('enrollment-modal-view/',EnrollmentModalView.as_view(),name = 'enrollment-modal-view'),

        path('enrollment-modal-extend/',EnrollmentModalExtend.as_view(),name = 'enrollment-modal-extend'),

        path('enrollment-modal-date-checking/',EnrollmentModalDateChecking.as_view(),name = 'enrollment-modal-date-checking'),


        ##Enrollment List
        path('enrollment-list-view/',EnrollmentList.as_view(),name = 'enrollment-list-view'),

        path('enrollment-schdl-view/',EnrollmentSchdlView.as_view(),name = 'enrollment-schdl-view'),


        # Candidate Code Generation Schedule

        path('c_code_generation_schedule/',CCodeGenScheduleProgrammeTypeList.as_view(),name = 'c_code_gen_sch'),

        path('c_code_gen_sch_gp/',CCodeGenScheduleProgrammeGroupList.as_view(),name = 'c_code_gen_sch_gp'),
        path('c_code_gen_sch_cls/',CCodeGenScheduleProgrammeClassList.as_view(),name = 'c_code_gen_sch_cls'),
        path('c_code_gen_sch_admyr/',CCodeGenScheduleAdmissionYear.as_view(),name = 'c_code_gen_sch_admyear'),
        path('c_code_gen_sch_clglist/',CCodeGenScheduleCollegeList.as_view(),name = 'c_code_gen_sch_clg_list'),


              ]
