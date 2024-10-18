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

    # -------------------------------------------------------------------------------------

    path("getCourseDistributionExam/",views.getCourseDistributionExam,name="getCourseDistributionExam"), 
    path("getExamScheduleDetails/",views.getExamScheduleDetails,name="getExamScheduleDetails"), 
    path("getExamRegisteredCands/",views.getExamRegisteredCands,name="getExamRegisteredCands"), 
    path("getStudentSemRegCors/",views.getStudentSemRegCors,name="getStudentSemRegCors"), 
    path("getHallticketInstructions/",views.getHallticketInstructions,name="getHallticketInstructions"), 
    path("chkHallticketPublished/",views.chkHallticketPublished,name="chkHallticketPublished"), 


    
    
 
    
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
