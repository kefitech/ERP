from django.urls import path,include
# from . import scrutiny_online

from .revaluation_management import *
from .qr_check import (
Qrexam,
Decryptqrcode,
)
from revaluation import revaluation_revert, offline_revaluation
urlpatterns = [

    path('camp-wise-revaluation',CampWiseRevaluationApplication.as_view(),name ='camp-wise-revalauation'),
    path('camp-wise-revalauation/bundles',CampWiseRevaluationApplicationBundles.as_view(),name ='camp-wise-revaluation-list'),
    path('camp-wise-revaluation/print',CampWiseRevaluationApplicationBundlesPrint.as_view(),name ='camp-wise-revaluation-print'),

    path('camp-wise-rev-scrt',RevaluationScrutinyList.as_view(),name ='camp-wise-rev-scrt'),
    path('camp-wise-rev-scrt/print',RevaluationScrutinyListPrint.as_view(),name ='camp-wise-rev-scrt-print'),

    path('camp-wise-revaluation/lvl-two-eligible',RevaluationSecondLevelEligibleList.as_view(),name ='camp-wise-revaluation-lvl-two'),
    path('camp-wise-revaluation/lvl-two-eligible/print',RevaluationSecondLevelEligibleListPrint.as_view(),name ='camp-wise-revaluation-lvl-two-print'),

    path('camp-wise-revaluation/lvl-three-eligible',RevaluationThirdLevelEligibleList.as_view(),name ='camp-wise-revaluation-lvl-three'),
    path('camp-wise-revaluation/lvl-three-eligible/print',RevaluationThirdLevelEligibleListPrint.as_view(),name ='camp-wise-revaluation-lvl-three-print'),

    path('status-report',RevaluationStatusReport.as_view(),name ='reval-status-report'),
    path('status-report/print',RevaluationStatusReportPrint.as_view(),name ='reval-status-report-print'),

    path('status-report/memo-disp',RevalMemoDetails.as_view(),name ='reval-display-memo'),
    path('status-report/memo-send',RevaluationSendMemo.as_view(),name ='reval-send-memo'),
    path('status-report/memo-view',RevaluationMemoView.as_view(),name ='reval-view-memo'),

    path('status-report/memo-mult-send',RevaluationSendMultipleMemo.as_view(),name ='reval-send-mult-memo'),

    path('qr-exam',Qrexam.as_view(),name ='qr-exam'),
    path('qr-decrypt',Decryptqrcode.as_view(),name ='qr-decrypt'),

    path('student-result-view',StudentResultModalView.as_view(), name='student-result-view'),
    path('reval-rslt-regenerate',RevaluationResultRegenerateWithoutMemoGeneration.as_view(),name ='reval-rslt-regenerate'), # REVALUATION RESULT REGENERATE
# ------------------------------------Revaluation Rever------------------------------------------------------
    path('revaluation-stud-revert',revaluation_revert.RevaluationStudRevert.as_view(),name ='RevaluationStudRever'),
    path('revaluation-revertsemFetch',revaluation_revert.RevaluationRevertSemFetch.as_view(),name ='RevaluationRevertSemFetch'),
    path('revaluation-revert-exam-detailsfetch',revaluation_revert.RevaluationRevertExamDetailsFetch.as_view(),name ='RevaluationRevertExamDetailsFetch'),
    path('revaluation-application-revert',revaluation_revert.RevaluationApplicationRevert.as_view(),name ='RevaluationApplicationRevert'),

    path('offline-revaluation',offline_revaluation.OfflineRevaluationCandidate.as_view(),name = 'offline-revaluation'),
    path('offline-revaluation-semester',offline_revaluation.OfflineRevaluationSemester.as_view(),name = 'offline-revaluation-semester'),     
    path('offline-revaluation-application-details',offline_revaluation.OfflineRevaluationApplicationDetails.as_view(),name = 'offline-revaluation-application-details'), 
    path('get-op-amount',offline_revaluation.GetOPAmount.as_view(),name = 'get-op-amount'),
    path('late-revaluation_application',offline_revaluation.LateRevaluationApplication.as_view(),name = 'late-revaluation_application'),
    path('late-revaluation_application-view',offline_revaluation.RevaluationApplicationView.as_view(),name = 'late-revaluation_application-view'),
]