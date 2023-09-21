from django.urls import path,include

from .import qus_paper_upload
from .import qus_approval
from .import questionblueprint,qp_code_enter,qp_code_list
from .import qp_code_list

urlpatterns = [
     
    
    path('api/v1/qus-paper-upload',qus_paper_upload.QuestionPaperUploads.as_view(),name = 'v1-qus-paper-upload'),
    path('qus-paper-upload',qus_paper_upload.QuestionPaperUploads.as_view(),name = 'qus-paper-upload'),
    path('api/v1/get-scheme-list-qp-upload',qus_paper_upload.GetSchemes.as_view(),name = 'get-scheme-list-qp-upload'),
    path('api/v1/get-syllabus-list-qp-upload',qus_paper_upload.GetSyllabus.as_view(),name = 'qus-paper-upload-syllabus-select'),
    path('api/v1/get-qppatten-list-qp-upload',qus_paper_upload.GetQppatten.as_view(),name = 'qus-paper-upload-qppattern-select'),
    path('api/v1/get-qppatten-download',qus_paper_upload.QpPatternPreview.as_view(),name =  'qppattern-download'),
    path('api/v1/qus-paper-approve',qus_approval.QuestionApprove.as_view(),name ='quspapr-approve'),
    path('api/v1/get-scheme-list-qp-approve',qus_approval.ApproveSchemes.as_view(),name ='get-scheme-list-qp-approve'),
    path('api/v1/get-syllabus-list-qp-approve',qus_approval.ApproveSyllabus.as_view(),name = 'qus-paper-approve-syllabus-select'),
    path('api/v1/get-status-list-qp-approve',qus_approval.StatusFetch.as_view(),name ='qus-paper-approve-status-select'),
    path('api/v1/qus-paper-approve-api',qus_approval.QuestionApproveApi.as_view(),name ='approve-api'),
    path('api/v1/qus-paper-delete-api',qus_approval.QuestionPaperDeleteApi.as_view(),name ='delete-api'),
    path('api/v1/qus-paper-blueprint',questionblueprint.Questionblueprint.as_view(),name ='blueprint-generation'),
     path('api/v1/qus-paper-preview/<pk>',qus_approval.QuestionPaperview.as_view(),name ='quspapr-view'),

   path('api/v1/qus-paper-blueprint-preview',questionblueprint.QpBlueprintPreview.as_view(),name ='blueprint-preview'),
   path('api/v1/qus-paper-Blueprintdrop',questionblueprint.BlueprintPrgmSelect.as_view(),name ='blueprint-prg'),
   path('api/v1/qus-paper-Blueprintschema',questionblueprint.BlueprintSchemeSelect.as_view(),name ='blueprint-scheme'),
   path('api/v1/qus-paper-Blueprintsemester',questionblueprint.BlueprintSemsesterSelect.as_view(),name ='blueprint-semester'),
   path('api/v1/qus-paper-Blueprintsyllabus',questionblueprint.BlueprintSyllabusSelect.as_view(),name ='blueprint-syllabus'),
   path('api/v1/qus-paper-Blueprintcourse',questionblueprint.BlueprintCourseSelect.as_view(),name ='blueprint-course'),


   path('qus-paper-code-enter',qp_code_enter.QpCodeEnter.as_view(),name ='qus-paper-code-enter'),
   path('qus-paper-exam-scheme-sem-prg',qp_code_enter.ExamWisePrgmSchmSem.as_view(),name ='exam-scheme-sem-prg'),
   path('qus-paper-qp-code-enter',qp_code_enter.QpCodeCourseFetch.as_view(),name ='semester-wise-course-fetch-qpcode-enter'),
   path('qus-paper-code-list',qp_code_list.QpList.as_view(),name ='qus-paper-code-list'),
   path('qus-paper-code-table',qp_code_list.QpListtable.as_view(),name ='qus-paper-code-table'),
   path('qus-paper-exam-scheme-qp-prg',qp_code_list.QplistPrgmSem.as_view(),name ='exam-scheme-qplist-prg'),
   
  
   path('programme-type',qp_code_list.ProgrammeTypeList.as_view(),name ='programme-type'),
   path('programme-group',qp_code_list.ProgrammeGroupWithProgrammeType.as_view(),name ='programme-group'),
   path('programme-class',qp_code_list.ProgrammeClassWithProgrammeGroup.as_view(),name ='programme-class'),
   path('programme-qpcode',qp_code_list.ProgrammeList.as_view(),name ='programme-qpcode'),
   path('programme-scheme-qpcode',qp_code_list.SchemeWithProgrammeList.as_view(),name ='programme-scheme-qpcode'),
   path('programme-semester-qpcode',qp_code_list.SemesterWithSchemeList.as_view(),name ='programme-semester-qpcode'),
   path('programme-exam-qpcode',qp_code_list.ExamWithProgrammeSemList.as_view(),name ='programme-exam-qpcode'),
   path('district-exam-qpcode',qp_code_list.DistrictWithExam.as_view(),name ='district-exam-qpcode'),
   path('college-district-qpcode',qp_code_list.CollegeWithDistrict.as_view(),name ='college-district-qpcode'),
   path('programme-qpcode-list',qp_code_list.ExamQpCodeCourseList.as_view(),name ='programme-qpcode-list'),
   path('programme-qpcode-print',qp_code_list.ExamQpPaperPrintView.as_view(),name ='programme-qpcode-print'),
   path('qpcode_update',qp_code_list.QpcodeUpdate.as_view(),name ='qpcode_update'),



   
  
]
