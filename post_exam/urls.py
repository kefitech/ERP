from django.urls import path,include
from .project_upload import*
from . import opencourse
# from django.conf.urls.static import static
# from django.conf import settings

urlpatterns = [
      path('project-report-approval/',ProjectReportDetails.as_view(),name = 'project-report-approval'),
      path('prgram-group-list/',ProgrammeGroupList.as_view(),name = 'prgram-group-list'),
      path('prgram-class-list/',ProgrammeClassList.as_view(),name = 'prgram-class-list'),
      path('prgram-view-list/',ProgrammeList.as_view(),name = 'prgram-view-list'),
      path('prgram-wise-college/',CollegePrgm.as_view(),name = 'prgram-wise-college'),
      path('prgram-wise-semester/',SemesterList.as_view(),name = 'prgram-wise-semester'),
      path('prgram-wise-scheme/',ProgrammeWiseSchemes.as_view(),name = 'prgram-wise-scheme'),
      path('scheme-wise-exam/',SchemeWiseExam.as_view(),name = 'scheme-wise-exam'),
      path('project-upload-std-list/',ProjectUploadStudentList.as_view(),name = 'project-upload-std-list'),
      path('project-studentd-view/',ProjectStudentDetailsView.as_view(),name = 'project-studentd-view'),
      path('project-upload-endorsement-uni/',ProjectReportEndorsementUniversity.as_view(),name = 'project-upload-endorsement-uni'),
      path('project-upload-std-view-uni/',ProjectStudentDetailsViewUni.as_view(),name = 'project-upload-std-view-uni'),
      path('project-enable-onscreen/',ProjectEnableOnscreen.as_view(),name = 'project-enable-onscreen'),
     
      ##################################Open-Course-Mark-List###############################

      path('open-course-mark-list-view/',opencourse.OpenCourseMarkListView.as_view(),name='open-course-mark-list-view'),
      path('open-course-mark-list-programme-view/',opencourse.OpenCourseMarkListProgrammeView.as_view(),name='open-course-mark-list-programme-view'),
      path('open-course-mark-list-admission-year-view/',opencourse.OpenCourseMarkListAdmissionYearView.as_view(),name='open-course-mark-list-admission-year-view'),
      path('open-course-mark-list-semester-view/',opencourse.OpenCourseMarkListSemesterView.as_view(),name='open-course-mark-list-semester-view'),
      path('open-course-mark-list-exam-view/',opencourse.OpenCourseMarkListExamView.as_view(),name='open-course-mark-list-exam-view'),
      path('open-course-mark-list-college-view/',opencourse.OpenCourseMarkListCollegeView.as_view(),name='open-course-mark-list-college-view'),
      path('open-course-mark-list-student-view/',opencourse.OpenCourseMarkListStudentView.as_view(),name='open-course-mark-list-student-view'),



      ]


#