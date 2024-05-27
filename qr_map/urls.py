from django.urls import path,include
from .import exam_mobile_app

urlpatterns = [
    # -------------Exam Mobile App Template URL's-----------------------------------------------------------------#
    path('answer-sheet-printing', exam_mobile_app.AnswerSheetPrintingPage.as_view(), name="answer-sheet-printing"),
    path('answer-sheet-bundle-allocation', exam_mobile_app.AnswerSheetBundleAllocation.as_view(), name="answer-sheet-bundle-allocation"),
    path('answer-sheet-bundle-verification', exam_mobile_app.AnswerSheetBundleVerificationView.as_view(), name="answer-sheet-bundle-verification"),

    ## ------------------------------ New AnswerSheet QR Validator ------------------------------ ##
    path('answer-sheet/qr-valdtr', exam_mobile_app.AnswerSheetQRCodeValidator.as_view(), name="answer-sheet-qr-valdtr"),
    
]
