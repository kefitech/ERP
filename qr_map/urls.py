from django.urls import path,include
from .import exam_mobile_app
from . import answer_sheet_approval
urlpatterns = [
    # -------------Exam Mobile App Template URL's-----------------------------------------------------------------#
    path('answer-sheet-printing', exam_mobile_app.AnswerSheetPrintingPage.as_view(), name="answer-sheet-printing"),
    path('answer-sheet-bundle-allocation', exam_mobile_app.AnswerSheetBundleAllocation.as_view(), name="answer-sheet-bundle-allocation"),
    path('answer-sheet-bundle-verification', exam_mobile_app.AnswerSheetBundleVerificationView.as_view(), name="answer-sheet-bundle-verification"),

    ## ------------------------------ New AnswerSheet QR Validator ------------------------------ ##
    path('answer-sheet/qr-valdtr', exam_mobile_app.AnswerSheetQRCodeValidator.as_view(), name="answer-sheet-qr-valdtr"),
    path('answer-sheet-add',answer_sheet_approval.AnswerSheetAdd.as_view(),name="answer-sheet-add"),
    path('answer-sheet-status_change',answer_sheet_approval.AnswerSheetActivate.as_view(),name="answer-sheet-activate"),
    path('answer-sheet-rqst-view',answer_sheet_approval.AnswerSheetRequestView.as_view(),name="answersheetrqstview"),
    path('answer-sheet-rqst-forward',answer_sheet_approval.AnswerSheetRequestForward.as_view(),name="answer_sheet_rqst_forward"),
    path('answer-sheet-approval',answer_sheet_approval.AnswerSheetApproval.as_view(),name="answer_sheet_approval"),
    path('answer-sheet-allocate',answer_sheet_approval.AnswerSheetAllocated.as_view(),name="answersheetallocate"),
    # path('answer-sheet-allocated-view',answer_sheet_approval.ViewAnswerSheetAllocated.as_view(),name="answersheetallocatedview"),
    path('answer-sheet-damage-approval',answer_sheet_approval.AnswerSheetDamageApproval.as_view(),name="answersheetdamageapproval"),
    path('answer-sheet-inv-view',answer_sheet_approval.AnswerSheetInventoryView.as_view(),name="answersheetinvview"),



]

