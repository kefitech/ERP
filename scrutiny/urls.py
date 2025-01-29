from django.urls import path,include
from . import scrutiny_online,scrutiny_revert
from .scrutiny_management import (
    
    MarkEntry,
    Decryptcandidatecode,
    SendOTP,
    ExaminersList,
    ExaminerListView,
    ExaminerListPrint,
    ScrutinyMarkApproval,
    CandidateScrutinyView,
    ApproveScrutiny,
    ApproveMultipleScrutiny,
    RejectScrutiny,
    RejectMultipleScrutiny,
    CampWiseScrutinyApplication,
    CampWiseScrutinyApplicationProgrammes,
    CampWiseScrutinyApplicationSchemes,
    CampWiseScrutinyApplicationExaminations,
    CampWiseScrutinyApplicationCourses,
    CampWiseScrutinyApplicationCamps,
    CampWiseScrutinyApplicationBundles,
    CampWiseScrutinyApplicationBundlesPrint,
    CampWiseScrutinyApplicationBundlesPrintMin,
    ScrutinyMemoDetails,
    ScrutinySendMemo,
    ScrutinyMemoView,
    ScrutinyResultMemoView,
    ScrutinyNoChangeMemoSend,
    CollegeWiseScrutinyApplication,
    CollegeWiseScrutinyApplicationList,
    CollegeWiseScrutinyApplicationListView,
    CampwiseScrutinyprogrammestypes,
    CampwiseScrutinyprogrammesclasses,
    CampwiseProgrammesgrp,
    CollegewisePrgcls,
    CollegeWiseScrutinyApplicationProgrammes,
    CollegeWiseScrutinyApplicationUpdate,
    ScrutinyResultGenerateAndSendMemo,
    
    
    
    
)
from .onscreen_scrutiny import (
    CampWiseScrutinyOnscreenApplication,
    CampWiseOnscreenScrutinyAnswersheet
)
from revaluation.revaluation_management import (
  StudentResultModalView,
)
from revaluation.urls import *

urlpatterns = [
     
    
  path('mark-entry',MarkEntry.as_view(),name = 'mark-entry'),
  path('decrypt-candidate-code',Decryptcandidatecode.as_view(),name = 'decrypt-candidate-code'),
  path('send-otp',SendOTP.as_view(),name = 'send-otp'),
  
  path('examiner-list',ExaminersList.as_view(),name = 'examiner-list'),
  path('examiner-list-view/view',ExaminerListView.as_view(),name ='examiner-list-view'),
  path('examiner-list-print/print',ExaminerListPrint.as_view(),name ='examiner-list-print'),
  
  path('candidate-scrutiny-view',CandidateScrutinyView.as_view(),name = 'candidate-scrutiny-view'),

  path('scrutiny-mark-approval',ScrutinyMarkApproval.as_view(),name = 'scrutiny-mark-approval'),
  path('approve-scrutiny',ApproveScrutiny.as_view(),name = 'approve-scrutiny'),
  path('approve-multiple-scrutiny',ApproveMultipleScrutiny.as_view(),name = 'approve-multiple-scrutiny'),
  path('reject-scrutiny',RejectScrutiny.as_view(),name = 'reject-scrutiny'),
  path('reject-multiple-scrutiny',RejectMultipleScrutiny.as_view(),name = 'reject-multiple-scrutiny'),
  path('scrutiny-res-gen',ScrutinyResultGenerateAndSendMemo.as_view(),name = 'scrutiny-res-gen'),

 
  path('camp-wise-scrutiny',CampWiseScrutinyApplication.as_view(),name ='camp-wise-scrutiny'),
  path('camp-wise-scrutiny/programmes',CampWiseScrutinyApplicationProgrammes.as_view(),name = 'camp-wise-scrutiny-programmes'),
  path('camp-wise-scrutiny-programmestypes',CampwiseScrutinyprogrammestypes.as_view(),name = 'camp-wise-scrutiny-programmestypes'),
  path('camp-wise-scrutiny-programmesclasses',CampwiseScrutinyprogrammesclasses.as_view(),name = 'camp-wise-scrutiny-programmesclasses'),
  path('camp-wise-scrutiny-programmesgrp',CampwiseProgrammesgrp.as_view(),name = 'camp-wise-scrutiny-programmesgrp'),
  path('camp-wise-scrutiny/schemes',CampWiseScrutinyApplicationSchemes.as_view(),name ='camp-wise-scrutiny-schemes'),
  path('camp-wise-scrutiny/examinations',CampWiseScrutinyApplicationExaminations.as_view(),name ='camp-wise-scrutiny-examinations'),
  path('camp-wise-scrutiny/courses',CampWiseScrutinyApplicationCourses.as_view(),name ='camp-wise-scrutiny-courses'),
  path('camp-wise-scrutiny/camps',CampWiseScrutinyApplicationCamps.as_view(),name ='camp-wise-scrutiny-camps'),
  
  path('camp-wise-scrutiny/bundles',CampWiseScrutinyApplicationBundles.as_view(),name ='camp-wise-scrutiny-list'),
  path('camp-wise-scrutiny/print',CampWiseScrutinyApplicationBundlesPrint.as_view(),name = 'camp-wise-scrutiny-print'),
  path('camp-wise-scrutiny/print-min',CampWiseScrutinyApplicationBundlesPrintMin.as_view(),name = 'camp-wise-scrutiny-print-min'),

  path('camp-wise-scrutiny/display-memo',ScrutinyMemoDetails.as_view(),name = 'camp-wise-scrutiny-display-memo'),
  path('camp-wise-scrutiny/send-memo',ScrutinySendMemo.as_view(),name = 'camp-wise-scrutiny-send-memo'),
  path('camp-wise-scrutiny/view-memo',ScrutinyMemoView.as_view(),name = 'camp-wise-scrutiny-view-memo'),
  
  path('camp-wise-onscreen-scrutiny',CampWiseScrutinyOnscreenApplication.as_view(),name = 'camp-wise-onscreen-scrutiny'),
  path('camp-wise-onscreen-scrutiny-answersheet',CampWiseOnscreenScrutinyAnswersheet.as_view(),name = 'camp-wise-onscreen-scrutiny-answersheet'),
   
  path('camp-wise-scrutiny/send-nochange-memo',ScrutinyNoChangeMemoSend.as_view(),name = 'camp-wise-scrutiny-send-nochange-memo'),
  path('camp-wise-scrutiny/view-result-memo',ScrutinyResultMemoView.as_view(),name = 'camp-wise-scrutiny-view-result-memo'),


  path('college-wise-scrutiny',CollegeWiseScrutinyApplication.as_view(),name = 'college-wise-scrutiny'),
  path('college-wise-scrutiny-application-update',CollegeWiseScrutinyApplicationUpdate.as_view(),name = 'college-wise-scrutiny-application-update'),
  path('college-wise-scrutiny/list',CollegeWiseScrutinyApplicationList.as_view(),name = 'college-wise-scrutiny-list'),
  path('college-wise-scrutiny/list/view',CollegeWiseScrutinyApplicationListView.as_view(),name = 'college-wise-scrutiny-list-view'),
  path('college-wise-scrutiny-prgcls',CollegewisePrgcls.as_view(),name = 'college-wise-scrutiny-prgcls'),
  path('college-scrutiny-programmes',CollegeWiseScrutinyApplicationProgrammes.as_view(),name = 'college-scrutiny-programmes'),
 
  path('scrutiny-online-eval',scrutiny_online.CollegeWiseScrutiny.as_view(),name = 'scrutiny-online-eval'),
  path('scrutiny-programgrp',scrutiny_online.Programmesgrp.as_view(),name = 'scrutiny-programgrp'),
  path('scrutiny-programcls',scrutiny_online.Programmescls.as_view(),name = 'scrutiny-programcls'),
  path('scrutiny-program',scrutiny_online.Programmes.as_view(),name = 'scrutiny-program'),
  path('scrutiny-scheme',scrutiny_online.Schemes.as_view(),name = 'scrutiny-scheme'),
  path('scrutiny-exams',scrutiny_online.Examinations.as_view(),name = 'scrutiny-exams'),
  path('scrutiny-course',scrutiny_online.Courseonline.as_view(),name= 'scrutiny-course'),
  path('college-wise-scrutiny-app-list',scrutiny_online.CollegeWiseScrutinyApplicationList.as_view(),name = 'college-wise-scrutiny-app-list'),
  path('scrutinyansview',scrutiny_online.ScrutinyAnswersheetview.as_view(),name = 'scrutinyansview'),
  
  path('camp-wise-onscreen-scrutiny',CampWiseScrutinyOnscreenApplication.as_view(),name = 'camp-wise-onscreen-scrutiny'), 
  path('camp-wise-onscreen-scrutiny-answersheet',CampWiseOnscreenScrutinyAnswersheet.as_view(),name = 'camp-wise-onscreen-scrutiny-answersheet'),

  path('stud-result-view',StudentResultModalView.as_view(),name = 'stud-result-view'), 
  path('ScrutinyStudRevert',scrutiny_revert.ScrutinyStudRevert.as_view(),name = 'ScrutinyStudRevert'), 
  path('ScrutinyApplicationRevert',scrutiny_revert.ScrutinyApplicationRevert.as_view(),name = 'ScrutinyApplicationRevert'), 
  path('ScrutinyRevertSemFetch',scrutiny_revert.ScrutinyRevertSemFetch.as_view(),name = 'ScrutinyRevertSemFetch'), 
  path('ScrutinyRevertExamDetailsFetch',scrutiny_revert.ScrutinyRevertExamDetailsFetch.as_view(),name = 'ScrutinyRevertExamDetailsFetch'), 




]
