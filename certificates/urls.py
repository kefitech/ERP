from django.urls import path

from certificates import certificates,registerofrecords
from . import bridge_course
from . import certificate_services

urlpatterns = [
    path(
        "generate-consolidated",
        certificates.ConsolidatedMarkListGenerate.as_view(),
        name="generate-consolidated-mark-list",
    ),
    path(
        "publish-consolidated",
        certificates.ConsolidatedMarkListPublish.as_view(),
        name="publish-consolidated-mark-list",
    ),
    path(
        "consolidated-programme-group",
        certificates.ConsolidatedMarkListProgrammeGroup.as_view(),
        name="consolidated-programme-group",
    ),
    path(
        "consolidated-programmes",
        certificates.ConsolidatedProgrammes.as_view(),
        name="consolidated-programmes",
    ),
    path(
        "consolidated-colleges",
        certificates.ConsolidatedColleges.as_view(),
        name="consolidated-colleges",
    ),
    path(
        "consolidated-schemes",
        certificates.FetchScheme.as_view(),
        name="consolidated-schemes",
    ),
    path(
        "consolidated-semesters",
        certificates.FetchSemester.as_view(),
        name="consolidated-semesters",
    ),
    path(
        "consolidated-examinations",
        certificates.FetchExams.as_view(),
        name="consolidated-examinations",
    ),
    path(
        "consolidated-admissionyear",
        certificates.FetchAdmissionYear.as_view(),
        name="consolidated-admissionyear",
    ),
    path(
        "generate-consolidated-marks",
        certificates.ConsolidatedMarkList.as_view(),
        name="generate-consolidated-marks",
    ),
    path(
        "generate-provisional",
        certificates.ProvisionalGenerate.as_view(),
        name="generate-provisional",
    ),
    path(
        "publish-provisional",
        certificates.ProvisionalPublish.as_view(),
        name="publish-provisional",
    ),
    path(
        "publish-provisional-candidates",
        certificates.ProvisionalCandidates.as_view(),
        name="publish-provisional-candidates",
    ),


    ################# UG Marklist Section#####################################
    path(
        "generate-ug-consolidated",
        certificates.UGMarkListGenerate.as_view(),
        name="generate-ug-consolidated",
    ),

    path(
        "publish-ug-consolidated",
        certificates.UGMarkListPublish.as_view(),
        name="publish-ug-consolidated",
    ),

    path(
        "generate-ug-provisional",
        certificates.UGProvisionalGenerate.as_view(),
        name="generate-ug-provisional",
    ),

    path(
        "ug-provisional-candidates",
        certificates.UG_ProvisionalCandidates.as_view(),
        name="ug-provisional-candidates",
    ),
    path(
        "publish-ug-provisional",
        certificates.UGProvisionalPublish.as_view(),
        name="publish-ug-provisional",
    ),


    path(
        "ug-consolidated",
        certificates.GenerateUGConsolidate.as_view(),
        name="ug-consolidated",
    ),
    path(
        "ug-consolidated-candidates",
        certificates.UGConsolidate.as_view(),
        name="ug-consolidated-candidates",

    ),
    path(
        "ug-consolidated-publish",
        certificates.UGConsolidate_Publish.as_view(),
        name="ug-consolidated-publish",

    ),
    #  path(
    #     "single-student-details/<int:id>/",
    #     certificates.SingleStudentDetails.as_view(),
    #     name="single-student-details",

    # ),
     path(
        "single-student-details-marklist/<int:id>/",
        certificates.MarklistPortal.as_view(),
        name="single-student-details",

    ),
    # path(
    #     "student-calling",
    #     certificates.SingleStudentView.as_view(),
    #     name="student-calling",

    # ),
    path(
        "sigle-student-consolidated/<int:id>/",
        certificates.ConsolidatedPortal.as_view(),
        name="sigle-student-consolidated-newgenug",

    ),


   ## Bridge Course Marklist

    path("bridgecourse-consolidated-generate",bridge_course.BridgeCourseMarkListGenerate.as_view(),name='bridgecourse-consolidated-generate'),
    path("bridgecourse-generate-marklist",bridge_course.BridgeCourseMarkList.as_view(),name='bridgecourse-generate-marklist'),

    path(
        "bridgecourse-consolidated-publish",
        bridge_course.BridgeCourseConsolidatedPublish.as_view(),
        name="bridgecourse-consolidated-publish",
    ),
    ##------------------------------STUDENT CERTIFICATE SERVICES------------------------------##
    path(
        "certificate-application-list",
        certificate_services.CertificateApplicationList.as_view(),
        name="certificate-application-list",
    ),
    path(
        "certificate-application-list-print",
        certificate_services.CertificateApplicationPrint.as_view(),
        name="certificate-application-list-print",
    ),
    path(
        "certificate-folio-entry",
        certificate_services.StudentCertificateFolioEntry.as_view(),
        name="certificate-folio-entry",
    ),

    path(
        "percentage-certificate",
        certificates.PercentageCertificate.as_view(),
        name="perc-cert"
    ),


    path(
        "percentage-certificate-generate",
        certificates.PercentageCertGenerate.as_view(),
        name="perc-generate"
    ),

    path(
        "publish-percentage-certificate",
        certificates.PublishPercentageCertificate.as_view(),
        name="perc-publish"
    ),

    path(
        "percentage-portal/<int:id>/",
        certificates.PercentagePortal.as_view(),
        name="percentage-portal-cert"
    ),

    path("student-fetch",
         certificates.FetchStudents.as_view(),
         name="fetch-students"
    ),
    path(
        "btech-ug-detailed",
        certificates.BtechDetailedMarklist.as_view(),
        name="btech-ug-detailed",
    ),
    path(
        "btech-print-detailed",
        certificates.BtechDetailedPrint.as_view(),
        name="btech-print-detailed",
    ),
    path(
        "degree-certificate-types",
        certificates.FetchCertificateCount.as_view(),
        name="degree-certificate-types",
    ),
    path(
        "register-of-records",
        registerofrecords.RegisterOfRecord.as_view(),
        name="register-of-records",
    ),
    path(
        "register-of-records-Exams",
        registerofrecords.FetchExamsRecords.as_view(),
        name="register-of-records-Exams",
    ),
    path(
        "consolidated-programmes-class",
        registerofrecords.FetchProgramClass.as_view(),
        name="consolidated-programmes-class",
    ),
    path(
        "consolidated-programmes-fetch",
        registerofrecords.FetchProgrammes.as_view(),
        name="consolidated-programmes-fetch",
    ),
    path(
        "consolidated-programmes-courses",
        registerofrecords.FetchCourses.as_view(),
        name="consolidated-programmes-courses",
    ),
    path(
        "consolidated-districts-fetch",
        registerofrecords.FetchDistrict.as_view(),
        name="consolidated-districts-fetch",
    ),
    path(
        "consolidated-college-fetch",
        registerofrecords.FetchCollege.as_view(),
        name="consolidated-college-fetch",
    ),
    path(
        "consolidated-gender-fetch",
        registerofrecords.FetchGender.as_view(),
        name="consolidated-gender-fetch",
    ),
    path(
        "consolidated-religion-fetch",
        registerofrecords.FetchReligion.as_view(),
        name="consolidated-religion-fetch",
    ),
    path(
        "consolidated-caste-fetch",
        registerofrecords.FetchCaste.as_view(),
        name="consolidated-caste-fetch",
    ),
    path(
        "consolidated-admission-fetch",
        registerofrecords.FetchAdmissionYear.as_view(),
        name="consolidated-admission-fetch",
    ),
    
        



]

