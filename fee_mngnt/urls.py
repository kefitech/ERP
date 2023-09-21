from django.urls import path,include

from util.models import AdmissionYearMaster, FeeDefinition
from .fees import (
    FeeDetailsView,
    ProgrammeClassList,
    ProgrammeGroupList,
    ProgrammeTypeGroup,
    ExamList,
    FeeDetailsViewMain,
    FeeDetailsViewPrint,
    FeeDetailsViewMainUniversity,
    ProgrammeScheme,
    ProgrammeSemesterList,
    ExaminationList,
    CollegeList,
    FeeDetailsUniversityMain,
    FeeDefinitionView,
    AdmissionYear,
    FeeDefinitionadd,
    FetchPreviousSem,
    FeeCreateUpdate,
    FeePreviewExam,
    TypeGroupWiseProgramme,
    FeeDefinitionList,
    SemFeeParam,
    FeeDefinitionUpdate,
    FeeDefinitionUpdateSubmit,
)

urlpatterns = [ 
                
                path('fee-detail-view/',FeeDetailsView.as_view(),name = 'fee-detail-view'),

                path('prggroup_list_fee',ProgrammeClassList.as_view(),name='prggroup_list_fee'),

                path('prgclass_list_fee',ProgrammeGroupList.as_view(),name='prgclass_list_fee'),

                path('prgmtype_group_fee',ProgrammeTypeGroup.as_view(),name='prgmtype_group_fee'),
                
                path('prgm_type_group_fee',TypeGroupWiseProgramme.as_view(),name='prgm_type_group_fee'),

                path('prg_wise_exam/',ExamList.as_view(),name='prg_wise_exam'),

                path('fee_details_view_main/',FeeDetailsViewMain.as_view(),name='fee_details_view_main'),

                path('fee_details_view_print/',FeeDetailsViewPrint.as_view(),name='fee_details_view_print'),

                path('fee_details_view_university/',FeeDetailsViewMainUniversity.as_view(),name='fee_details_view_university'),

                path('prgm_scheme_view',ProgrammeScheme.as_view(),name='prgm_scheme_view'),

                path('prgm_semester_view',ProgrammeSemesterList.as_view(),name='prgm_semester_view'),

                path('prgm_semester_exam_view',ExaminationList.as_view(),name='prgm_semester_exam_view'),

                path('prgm_semester_exam_college',CollegeList.as_view(),name='prgm_semester_exam_college'),

                path('fee_details_university_main/',FeeDetailsUniversityMain.as_view(),name='fee_details_university_main'),
                #path('fee_details_view_main/',FeeDetailsViewMain.as_view(),name='fee_details_view_main'),
                
                path('fee-definition/',FeeDefinitionView.as_view(),name='fee-definition'),
                
                path('admission-year',AdmissionYear.as_view(),name='admission-year'),
                
                path('fee-definition-add',FeeDefinitionadd.as_view(),name='fee-definition-add'),
                
                path('fetch-prev-sem',FetchPreviousSem.as_view(),name='fetch-prev-sem'),
                
                path('fee-create-update',FeeCreateUpdate.as_view(),name='fee-create-update'),
                
                path('fee-preview-exam',FeePreviewExam.as_view(),name='fee-preview-exam'),
                
                path('fee-definition-list',FeeDefinitionList.as_view(),name='fee-definition-list'),

                path('sem-fee-param',SemFeeParam.as_view(),name='sem-fee-param'),

                path('fee-def-update',FeeDefinitionUpdate.as_view(),name='fee-def-update'), 

                path('fee-def-update-submit',FeeDefinitionUpdateSubmit.as_view(),name='fee-def-update-submit'),

              ]