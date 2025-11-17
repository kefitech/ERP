from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from . import views
##############################################################

urlpatterns = [ 
   
    path("DateExtnClgBasket/",views.DateExtnClgBasket,name="DateExtnClgBasket"),  
    path("DateExtnClgBasketSubmit/",views.DateExtnClgBasketSubmit,name="DateExtnClgBasketSubmit"),    
    path('ExamConfiguration/',views.ExamConfiguration,name='ExamConfiguration'),
    path('ExamConfigurationSubmit/',views.ExamConfigurationSubmit,name='ExamConfigurationSubmit'),
    path('ExamList/',views.ExamList,name='ExamList'),
    path('ExamListSubmit/',views.ExamListSubmit,name='ExamListSubmit'),
    path("ExamTimeTable/",views.ExamTimeTable,name="ExamTimeTable"),  
    path("ExamTimeTableSubmit/",views.ExamTimeTableSubmit,name="ExamTimeTableSubmit"), 
    path("HTGeneration/",views.HTGeneration,name="HTGeneration"),  
    path("HTGenerationSubmit/",views.HTGenerationSubmit,name="HTGenerationSubmit"), 
    path("HTView/",views.HTView,name="HTView"),  
    path("HTViewSubmit/",views.HTViewSubmit,name="HTViewSubmit"), 
    path("IPPrint/",views.IPPrint,name="IPPrint"),       
    path("IPPrintSubmit/",views.IPPrintSubmit,name="IPPrintSubmit"), 
    path("OddSemMarkPushDown/",views.OddSemMarkPushDown,name="OddSemMarkPushDown"),       
    path("OddSemMarkPushDownSubmit/",views.OddSemMarkPushDownSubmit,name="OddSemMarkPushDownSubmit"), 
    path("OddSemTS/",views.OddSemTS,name="OddSemTS"),       
    path("OddSemTSSubmit/",views.OddSemTSSubmit,name="OddSemTSSubmit"), 
    path("ResultRepublish/",views.ResultRepublish,name="ResultRepublish"),       
    path("ResultRepublishSubmit/",views.ResultRepublishSubmit,name="ResultRepublishSubmit"),

    path("getTimeTableExam/",views.getTimeTableExam,name="getTimeTableExam"), 
    path("ExamTimeTableSup/",views.ExamTimeTableSup,name="ExamTimeTableSup"),  
    path("ExamTimeTableSupSubmit/",views.ExamTimeTableSupSubmit,name="ExamTimeTableSupSubmit"), 
    path("getExamScheduleDetailsSup/",views.getExamScheduleDetailsSup,name="getExamScheduleDetailsSup"), 
    #------------------------------------------------------------------------------------------------------ 
    path("getCourseDistributionExam/",views.getCourseDistributionExam,name="getCourseDistributionExam"), 
    path("getExamScheduleDetails/",views.getExamScheduleDetails,name="getExamScheduleDetails"), 
    path("getExamRegisteredCands/",views.getExamRegisteredCands,name="getExamRegisteredCands"), 
    path("getStudentSemRegCors/",views.getStudentSemRegCors,name="getStudentSemRegCors"), 
    path("getStudentSemRegCorsExam/",views.getStudentSemRegCorsExam,name="getStudentSemRegCorsExam"),
    path("getHallticketInstructions/",views.getHallticketInstructions,name="getHallticketInstructions"), 
    path("chkHallticketPublished/",views.chkHallticketPublished,name="chkHallticketPublished"), 
    path("getBasket/",views.getBasket,name="getBasket"),
    path("getExamScheduledCourses/",views.getExamScheduledCourses,name="getExamScheduledCourses"), 
    path("getColYrAdSemDisCourse/",views.getColYrAdSemDisCourse,name="getColYrAdSemDisCourse"),  
    path("getCourseRegdCandidates/",views.getCourseRegdCandidates,name="getCourseRegdCandidates"),  
    path("getCAentrdCandidates/",views.getCAentrdCandidates,name="getCAentrdCandidates"),  
    path("getResultWithheldCands/",views.getResultWithheldCands,name="getResultWithheldCands"), 
    path("getExamRegisteredCandsCA/",views.getExamRegisteredCandsCA,name="getExamRegisteredCandsCA"), 
    
    #-------------------------------------------------------------------------------------
    path("resultStatistics/",views.result_statistics,name="resultStatistics"), 
    path("ResultStatisticsPrint/",views.ResultStatisticsPrint,name="ResultStatisticsPrint"),    
    path('result_date_view/',views.result_date_view, name='result_date_view'),
    path('save-result-date/', views.save_result_date, name='save_result_date'),
    path("CaEsaDateExtn/",views.CaEsaDateExtn,name="CaEsaDateExtn"),
    path("getexistingDetailsApi/",views.getexistingDetailsApi,name="getexistingDetailsApi"),
    path("addDateExtensionceese/",views.addDateExtensionceese,name="addDateExtensionceese"),
    path('handle_form_submission/', views.handle_form_submission, name='handle_form_submission'),
    path("RevaluationReports/",views.RevaluationReports,name="RevaluationReports"),
    path("getRevlauationRegCandDet/",views.getRevlauationRegCandDet,name="getRevlauationRegCandDet"),
   
   # Scheme -------------------------------------------------------------------------------------------------
    path("UploadScheme/",views.UploadScheme,name="UploadScheme"),       
    path("getExamScheduledCoursesOnly/",views.getExamScheduledCoursesOnly,name="getExamScheduledCoursesOnly"), 
    path('upload_scheme_file/', views.upload_scheme_file, name='upload_scheme_file'),
    path('download_scheme_file/', views.download_scheme_file, name='download_scheme_file'),

          
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
