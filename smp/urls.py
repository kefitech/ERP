from django.urls import include, path

from . import smp

urlpatterns = [
    # mobile - smp login section ####
    path(
        "api/v1/user/smp-login", smp.SMPLogin.as_view(), name="smp_login_Api"
    ),
    path(
        "api/v1/user/smp-logout",
        smp.SMPLogout.as_view(),
        name="smp_logout_Api",
    ),
    path(
        "api/v1/user/smp-change-password",
        smp.SMPChangePassword.as_view(),
        name="smp_change_password_Api",
    ),
    path(
        "api/v1/user/smp-profile-view",
        smp.SMPProfileView.as_view(),
        name="smp_profile_view_Api",
    ),
    path(
        "api/v1/smp/route-list",
        smp.SMPRouteList.as_view(),
        name="smp_route-list_Api",
    ),
    path(
        "api/v1/smp/reasons",
        smp.SMPReasonList.as_view(),
        name="smp_reason-list_Api",
    ),
    path(
        "api/v1/smp/submission",
        smp.SMPSubmission.as_view(),
        name="smp_submission_Api",
    ),
    path("api/v1/smp/filters", smp.SMPFilter.as_view(), name="smp_filter_Api"),
    path(
        "api/v1/smp/file-upload",
        smp.SMPFileUpload.as_view(),
        name="smp_file_upload",
    ),
    path(
        "api/v1/user/smp-get-otp", smp.SMPSendOTP.as_view(), name="smp-get-otp"
    ),
    path(
        "api/v1/user/smp-reset-password",
        smp.SMPResetPassword.as_view(),
        name="smp-reset-password",
    ),
    path("api/v1/smp/report", smp.SMPReport.as_view(), name="smp_report"),
    path(
        "files-upload",
        smp.SMPFileUploadWeb.as_view(),
        name="smp_file_upload-web",
    ),
    path(
        "student-details",
        smp.SMPStudentDetalis.as_view(),
        name="smp_student_details",
    ),
    # =========================================smp listing ====================================
    path("smp-listing", smp.SMPListing.as_view(), name="smp-listing-web"),
    path(
        "smp-details-listing",
        smp.SMPDetalis.as_view(),
        name="smp-examination-listing-web",
    ),
    path(
        "smp-candidate-fetching",
        smp.SMPcandidateview.as_view(),
        name="smp-single-candidate-fetch",
    ),
    path("smp-candidate-debar", smp.SMPDebar.as_view(), name="smp-debar"),
    path(
        "smp-malpractice", smp.SMPMalpractice.as_view(), name="smp-malpractice"
    ),
    path("smp-courses", smp.CollegeCourseList.as_view(), name="smp-courses"),
    # =========================================smp listing====================================
    path(
        "smp-details-listing-college",
        smp.SMPDetalisCollegewise.as_view(),
        name="smp-examination-listing-college",
    ),
    path("smp-update", smp.SMPUpdate.as_view(), name="smp-update"),
    path("gen-memo", smp.SMPGenerateDemo.as_view(), name="gen-memo"),
]
