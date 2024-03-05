from django.urls import path,include
# from . import scrutiny_online
# from .revaluation_management import (
# CampWiseRevaluationApplication,
# CampWiseRevaluationApplicationBundles,
# CampWiseRevaluationApplicationBundlesPrint,
# RevaluationSecondLevelEligibleList,
# RevaluationSecondLevelEligibleListPrint,
# RevaluationThirdLevelEligibleList,
# RevaluationThirdLevelEligibleListPrint,
# RevaluationScrutinyList,
# RevaluationScrutinyListPrint,
# RevaluationStatusReport,
# RevaluationStatusReportPrint,
# RevalMemoDetails,
# RevaluationSendMemo,
# RevaluationMemoView,
# RevaluationSendMultipleMemo,
# StudentResultModalView,
# RevaluationResultRegenerate, # REVALUATION RESULT REGENERATE(1/2)
# StatusChng, # STATUS CHANGE - 1/2
# )
from .revaluation_management import *
from .qr_check import (
Qrexam,
Decryptqrcode,
)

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
    path('reval-rslt-regenerate',RevaluationResultRegenerateWithoutMemoGeneration.as_view(),name ='reval-rslt-regenerate'), # REVALUATION RESULT REGENERATE(2/2)
    path('stus-chng',StatusChng.as_view(),name ='stus-chng'), # STATUS CHANGE - 2/2
]