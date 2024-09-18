from django.urls import path,include
 
from .import article
from .import cdunit_mobile
from .import bundle_mgmt
from .import bundle_recive 
from .import stationery_items_approval
from . import qp_list_detailes
urlpatterns = [
    
    
    path('api/v1/article-request',article.ArticleRequest.as_view(),name='article-request'),
    
    
    
    #Mobile API
    
    path('api/v1/user/cd-login',cdunit_mobile.CDLogin.as_view(),name="cd-login"),
    path('api/v1/user/cd-logout',cdunit_mobile.CDLogout.as_view(),name="cd-login"),
    path('api/v1/user/cd-send-otp',cdunit_mobile.CDSendOTP.as_view(),name="cd-send-otp"),
    path('api/v1/user/cd-reset-password',cdunit_mobile.CDResetPassword.as_view(),name="cd-reset-password"),
    path('api/v1/user/cd-change-password',cdunit_mobile.CDChangePassword.as_view(),name="cd-change-password"),
    path('api/v1/user/cd-profile-view',cdunit_mobile.CDProfileView.as_view(),name='cd-profile-view'),
    path('api/v1/user/cd-route-list',cdunit_mobile.RouteList.as_view(),name='route-list'),
   
    #bundle
    
    path('datewise-exam-view',bundle_mgmt.DateWiseExamList.as_view(),name='datewise-exam-view'),
    path('examwise-bundle-list',bundle_mgmt.ExamwiseBundleList.as_view(),name='examwise-bundle-list'),
    path('all-bundle-list',bundle_mgmt.AllBundleView.as_view(),name='all-bundle-list'),
    path('bundleslip-print',bundle_mgmt.BundleSlipPrint.as_view(),name='bundleslip-print'),
    path('qpcode-wise-bundle-list',bundle_mgmt.QPwiseBundleList.as_view(),name='qpcode-wise-bundle-list'),
    path('bundle-camp-allocation',bundle_mgmt.CampwiseBundleListWithCount.as_view(),name='bundle-camp-allocation'),
    path('bundle-list-view',bundle_mgmt.BundleListView.as_view(),name='bundle-list-view'),
    path('bundle-alocate-to-camp',bundle_mgmt.BundleAlocateToCamp.as_view(),name='bundle-alocate-to-camp'),
    path('camp-list',bundle_mgmt.CampList.as_view(),name='camp-list'),
    path('sub-camp-list-allocation',bundle_mgmt.SuCampList.as_view(),name='sub-camp-list-allocation'),
    path('campwise-qpcode',bundle_mgmt.CampWiswQpcode.as_view(),name='campwise-qpcode'),
    path('campwise-bundle-list',bundle_mgmt.CampwiseBundleList.as_view(),name='campwise-bundle-list'),
    path('camp-bundle-view',bundle_mgmt.CampBundleView.as_view(),name='camp-bundle-view'),
    path('ao-qpcode-list',bundle_mgmt.AOQpcodeList.as_view(),name='ao-qpcode-list'),
    path('ao-bundle-list',bundle_mgmt.AOBundleList.as_view(),name='ao-bundle-list'),
    path('ao-bundle-view',bundle_mgmt.AOBundleView.as_view(),name='ao-bundle-view'),

    path('bundle-list-reports',bundle_mgmt.BundleListReports.as_view(),name='bundle-list-reports'),
    path('bundle-list-reports/examination-centers',bundle_mgmt.BundleListReportsExaminationCenters.as_view(),name='examination-centers'),
    path('bundle-list-reports-examwise',bundle_mgmt.BundleListReportsList.as_view(),name='exam-wise-reports'),
    path('bundle-list-reports-examwise/examination',bundle_mgmt.BundleReportsExamination.as_view(),name='exam-wise-reports-examinations'),
    
    path('revaluation-qpcode-wise-bundle-list',bundle_mgmt.RevaluationQPwiseBundleList.as_view(),name='revaluation-qpcode-wise-bundle-list'),
    path('revaluation-bundle-list-view',bundle_mgmt.RevaluationBundleListView.as_view(),name='revaluation-bundle-list-view'),
    path('revaluation-bundle-camp-allocation',bundle_mgmt.RevaluationBundleAlocateToCamp.as_view(),name='revaluation-bundle-camp-allocation'),

    path('bundle-list-shedule-by-camp-id', bundle_mgmt.CampSheduleByCampID.as_view(), name='bundle_list_shedule_by_camp_id'),
    path('districts-by-qp-code', bundle_mgmt.DistrictsByQPCode.as_view(), name='districts_by_qp_code'),
    path('bundle-list-by-sheet-count', bundle_mgmt.BundleListBySheetCount.as_view(), name='bundle_list_by_sheet_count'),
    path('bundle-list-assign-to-camp', bundle_mgmt.BundleListAssignToCamp.as_view(), name='bundle_list_assign_to_camp'),
    path('bundle-cancel', bundle_mgmt.BundleReallocation.as_view(), name='bundle-cancel'),
    

    #bundlerecive
    path('bundle-recive', bundle_recive.BundleRecive.as_view(), name='bundle-recive'),
    path('decrypt-bundle-recive', bundle_recive.DecryptedBundleRecive.as_view(), name='decrypt-bundle-recive'),
    path('bundle-fetch', bundle_recive.BundleFetch.as_view(), name='bundle-fetch'),

    # -------------------Stationery Items Request's Approval----------------------------------------------
    path('stationery-approval', stationery_items_approval.StationeryReqList.as_view(), name='stationery-approval'),
    path('stationery-dispatched', stationery_items_approval.DispatchedStationeryReqList.as_view(), name='stationery-dispatched'),
    # ---------------------------------QP_BundleList------------------------------------------------------
    path('qplistview',qp_list_detailes.qplistview.as_view(), name='qplistview'),
    path('qpListDetailes',qp_list_detailes.QpListDetailes.as_view(), name='qpListDetailes'),
    
    
  ]