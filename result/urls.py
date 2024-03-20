from django.urls import path,include
from .import exam_result

urlpatterns = [
    #-------------exam-result-table-view-----------------------------------------------------------

    path('exam-result-by-section',exam_result.SectionWiseResultView.as_view(),name='exam-result-by-section'),
    path('exam-result-by-exam',exam_result.ExamWiseStudentsResultView.as_view(),name='exam-result-by-exam'),
    path('exam-wise-year-month',exam_result.ExamWiseYearAndMonth.as_view(),name='exam-wise-year-month'),
    path('pgm-wise-college',exam_result.PrgmwiseColleges.as_view(),name='pgm-wise-college'),
    path('student-exam-details',exam_result.ExamWiseStudentsResultDetailsView.as_view(),name='student-exam-details'),
    path('student-exam-details-section',exam_result.SectionResultStudentDetails.as_view(),name = 'student-exam-details-section'),
    path('exam-result-normal-btech/<pk1>/<pk2>',exam_result.ExamResultNormalBtechPrint.as_view(),name = 'exam-result-normal-print'),
    path('exam-result-normal-normal/<pk1>/<pk2>',exam_result.ExamResultNormalPrint.as_view(),name = 'exam-result-normal-print'),
]
