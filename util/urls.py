from django.urls import path, include
from academic import univ_dept, univ_faculty, univ_school
from . import views
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi


schema_view = get_schema_view(
    openapi.Info(
        title="Kerala University",
        default_version="v1",
        description="Test description",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="abc@gmail.com"),
        license=openapi.License(name="Test License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    # Default
    path("", include("user_mnt.urls"), name="login"),
    # User
    path("user/", include("user_mnt.urls")),
    # Academic
    path("academic/", include("academic.urls")),
    # Pre-Examination
    path("pre-exam/", include("pre_exam.urls")),
    # Pre-Examination-New
    path("pre-exam-new/", include("pre_exam_new.urls")),
    # camp management
    path("camp-mgmt/", include("camp_mgmt.urls")),
    # Question_Bank
    path("qus-bank/", include("qus_bank.urls")),
    # Question_Paper
    path("qus-paper/", include("qus_paper.urls")),
    # CDUNIT
    path("cd-unit/", include("cd_unit.urls")),
    # Reports
    path("reports/", include("reports.urls")),
    # swagger
    path(
        "swagger/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path(
        "redoc/",
        schema_view.with_ui("redoc", cache_timeout=0),
        name="schema-redoc",
    ),
    #QR_CODE
    path('', include('qr_code.urls', namespace='qr_code')),
    # captcha
    path("captcha/", include("captcha.urls")),
    # Mobile(SMP)
    path("smp/", include("smp.urls")),
    # programme management
    path("prgm-mgmt/", include("prgm_mgmt.urls")),
    # tabulation
    path("tabulation/", include("tabulation.urls")),
    # Scrutiny
    path("scrutiny/", include("scrutiny.urls")),
    # Fee management
    path("fee_mngnt/", include("fee_mngnt.urls")),
    # Result
    path("result/", include("result.urls")),
    # enrollment
    path("enrollment/", include("enrollment.urls")),
    # Sample sheet downlaod
    path(
        "api/v1/download-sample-sheet/<str:path>",
        views.sampleSheetDownload,
        name="download-sample-sheet",
    ),
    # QR-Mapping
    path("qr_map/", include("qr_map.urls")),
    # revaluation
    path("revaluation/", include("revaluation.urls")),
    # post-exam
    path("post-exam/", include("post_exam.urls")),
    # offline
    path("offline/", include("offline.urls")),
    # cetificates
    path("certificates/", include("certificates.urls")),
    # student-services
    path('student-services/',include('std_services.urls')),
    #  information
    path("information/", include("information.urls")),
    # apiservices
    path("apiservices/",include("apiservices.urls")),
    # fyugp
    path("fyugp/",include("fyugp.urls")),

]
