from django.urls import include, path

from academic import college_programme, course_mapping, student_mapping

from . import (
    certificate,
    course,
    course_mark_conig,
    univ_dept,
    univ_faculty,
    univ_programmes,
    univ_school,
)

urlpatterns = [
    # University Programme Related Master post method
    path(
        "api/v1/program-class",
        univ_programmes.ProgrammeClassMasterAPI.as_view(),
        name="ProgrammeClassMasterAPI",
    ),
    path(
        "api/v1/program-type",
        univ_programmes.ProgrammeTypeMasterAPI.as_view(),
        name="ProgrammeTypeMasterAPI",
    ),
    path(
        "api/v1/program-group",
        univ_programmes.ProgrammeGroupMasterAPI.as_view(),
        name="ProgrammeGroupMaster",
    ),
    path(
        "api/v1/program-duration",
        univ_programmes.ProgrammeDurationMasterAPI.as_view(),
        name="ProgrammeDuration",
    ),
    path(
        "api/v1/program-catogery",
        univ_programmes.ProgrammeCategoryMasterrAPI.as_view(),
        name="Programmecatogery",
    ),
    path(
        "api/v1/program-master",
        univ_programmes.ProgrammeMasterrAPI.as_view(),
        name="Programme",
    ),
    # University Courses
    path(
        "api/v1/course-type",
        course.CourseTypeMasterDefinition.as_view(),
        name="CourseTypeMaster",
    ),
    path("course", course.CourseMasterAPI.as_view(), name="course"),
    path(
        "api/v1/course/<int:pk>",
        course.CourseMasterUpdateAPI.as_view(),
        name="CourseMasterUpdate",
    ),
    path(
        "api/v1/course/<pk>/<state>",
        course.CourseMasterStatusAPI.as_view(),
        name="CourseMasterStatus",
    ),
    path(
        "api/v1/course-edit/<int:pk>",
        course.CourseEditAPI.as_view(),
        name="course-edit",
    ),
    path("course-add", course.CourseAddAPI.as_view(), name="course-add"),
    path(
        "api/v1/prgm_class_list",
        course.ProgrammeClassList.as_view(),
        name="prgm_class_list",
    ),
    path(
        "api/v1/prgm_grp_list",
        course.ProgrammeGroupList.as_view(),
        name="prgm_grp_list",
    ),
    path(
        "api/v1/prgm_type_list",
        course.ProgrammeTypeList.as_view(),
        name="prgm_type_list",
    ),
    # path("api/v1/course-add-save", course.CourseAddSaveAPI.as_view(), name="course-add-save"),
    # universityDepartmentMaster
    path(
        "api/v1/university-department",
        univ_dept.UniversityDepartment.as_view(),
        name="UniversityDepartment",
    ),
    path(
        "api/v1/university-department/<slug:slug>",
        univ_dept.UniversityDepartmentUpdate.as_view(),
        name="UniversityDepartmentUpdate",
    ),
    # universityFacultyMaster
    path(
        "api/v1/university-faculty",
        univ_faculty.FacultyMaster.as_view(),
        name="FacultyMaster",
    ),
    path(
        "api/v1/university-faculty/<pk>",
        univ_faculty.FacultyMasterUpdate.as_view(),
        name="FacultyMasterUpdate",
    ),
    # universityFacultyDepartment
    path(
        "api/v1/university-faculty-department",
        univ_faculty.FacultyDepartment.as_view(),
        name="FacultyDepartment",
    ),
    path(
        "api/v1/university-faculty-department/<pk>",
        univ_faculty.FacultyDepartmentUpdate.as_view(),
        name="FacultyDepartmentUpdate",
    ),
    # universitySchoolMaster
    path(
        "api/v1/university-school",
        univ_school.SchoolMaster.as_view(),
        name="SchoolMaster",
    ),
    path(
        "api/v1/university-school/<pk>",
        univ_school.SchoolMasterUpdate.as_view(),
        name="SchoolMasterUpdate",
    ),
    # universitySchoolDepartment
    path(
        "api/v1/university-school-department",
        univ_school.SchoolDepartment.as_view(),
        name="SchoolDepartment",
    ),
    path(
        "api/v1/university-school-department/<pk>",
        univ_school.SchoolDepartmentUpdate.as_view(),
        name="SchoolDepartmentUpdate",
    ),
    # general purpose certificate View
    path(
        "general-purpose-certificate",
        certificate.GeneralPurposeCertificate.as_view(),
        name="general-purpose-certificate",
    ),
    path(
        "recognition-submission-details",
        certificate.RecognitionSubmissionDetails.as_view(),
        name="recognition-submission-details",
    ),
    path(
        "student-service-details",
        certificate.StudentServiceDetails.as_view(),
        name="student-service-details",
    ),
    # student service general purpose certficate approve and revert
    path(
        "general-purpose-certificate-approve",
        certificate.SSRApproveCertificateView.as_view(),
        name="general-purpose-certificate-approve",
    ),
    path(
        "general-purpose-certificate-revert",
        certificate.SSRRevertCertificateView.as_view(),
        name="general-purpose-certificate-revert",
    ),
    # course mark mapper urls start #
    path(
        "course_mark_config_list",
        course_mark_conig.CourseMarkConfigListAPI.as_view(),
        name="course_mark_config_list",
    ),
    path(
        "prgm_grp",
        course_mark_conig.PrgmGroupListAPI.as_view(),
        name="prgm_grp",
    ),
    path(
        "prgm_list", course_mark_conig.PrgmListAPI.as_view(), name="prgm_list"
    ),
    path(
        "semester_list", course_mark_conig.SemesterListAPI.as_view(), name="semester_list"
    ),
    path(
        "course_mark_config_enter",
        course_mark_conig.CourseMarkConfigEnterAPI.as_view(),
        name="course_mark_config_enter",
    ),
    path(
        "course_mark_parameter_entry",
        course_mark_conig.CourseMarkParameterEntryAPI.as_view(),
        name="course_mark_parameter_entry",
    ),
    path(
        "course_param_update",
        course_mark_conig.CourseParameterUpdate.as_view(),
        name="course_param_update",
    ),
    path(
        "course_parameter_approve",
        course_mark_conig.CourseParameterApprove.as_view(),
        name="course_parameter_approve",
    ),
    path(
        "programme-course-mapping",
        course_mapping.CourseMapping.as_view(),
        name="programme-course-mapping",
    ),
    path(
        "programmes-fetch",
        course_mapping.FetchProgramme.as_view(),
        name="programmes-fetch",
    ),
    path(
        "schemes-fetch",
        course_mapping.FetchScheme.as_view(),
        name="schemes-fetch",
    ),
    path(
        "semester-fetch",
        course_mapping.FetchSemester.as_view(),
        name="semester-fetch",
    ),
    path(
        "courses-fetch",
        course_mapping.CourseFetch.as_view(),
        name="courses-fetch",
    ),
    path(
        "programme-mapp",
        college_programme.CollProgramMapping.as_view(),
        name="programme-mapp",
    ),
    path(
        "college-programme-groups",
        college_programme.CollegeProgrammeGroup.as_view(),
        name="college-programme-groups",
    ),
    path(
        "subsection-programmes",
        college_programme.SubsectionProgrammes.as_view(),
        name="subsection-programmes",
    ),
    path(
        "programme-wise-colleges",
        college_programme.ProgrammeWiseCollegesFetch.as_view(),
        name="programme-wise-colleges",
    ),
     path(

        "college-programme-upload",
        college_programme.CollgmapUpload.as_view(),
        name="college-programme-upload",
    ),
    path(
        "college-programme-delete",
        college_programme.CollgDelete.as_view(),
        name="college-programme-delete",
    ),

    
    # path(
    #     "collegebatch-programme-mapping",
    #     collegebatch_programm.CollegebatchProgrammeMapping.as_view(),
    #     name="collegebatch-programme-mapping",
    # ),
    # path(
    #     "collegebatch-programme-group",
    #     collegebatch_programm.CollegebatchProgrammeGroup.as_view(),
    #     name="collegebatch-programme-group",
    # ),
    # path(
    #     "collegebatch-programme-prgm",
    #     collegebatch_programm.SubsectionProgram.as_view(),
    #     name="collegebatch-programme-prgm",
    # ),
    # path(
    #     "collegebatch-programme-colgs",
    #     collegebatch_programm.ProgrammeWiseCollegeFetch.as_view(),
    #     name="collegebatch-programme-colgs",
    # ),
    # path(
    #     "collegebatch-programme-upload",
    #     collegebatch_programm.CollgbatchUpload.as_view(),
    #     name="collegebatch-programme-upload",
    # ),

    # path(
    #     "cors-programme-mapping",
    #     course_addition.CorsProgramMapping.as_view(),
    #     name="cors-programme-mapping",
    # ),
    # path(
    #     "cors-programme-group",
    #     course_addition.CorsProgrammeGroup.as_view(),
    #     name="cors-programme-group",
    # ),
    # path(
    #     "cors-programme",
    #     course_addition.SubsectProgrammes.as_view(),
    #     name="cors-programme",
    # ),
    # path(
    #     "cors-scheme",
    #     course_addition.CorsSchemeList.as_view(),
    #     name="cors-scheme",
    # ),
    # path(
    #     "cors-semester",
    #     course_addition.CorsSemesterList.as_view(),
    #     name="cors-semester",
    # ),
]
