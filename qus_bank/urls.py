from django.urls import path,include

from .import qus_contributor
from .import qus_panel_conf

urlpatterns = [
     
    path('api/v1/qus-bank-contribute-invite',qus_contributor.QusContributorInvite.as_view(),name = 'v1-qus-bank-contribute-invite'),#mobile
    path('qus-bank-contribute-invite',qus_contributor.QusContributorInvite.as_view(),name = 'qus-bank-contribute-invite'),

    path('api/v1/qus-bank-contribute-programme-select',qus_contributor.QusContributorInviteProgrammeSelect.as_view(),name = 'v1-quscontributor-invite-programme-select'),
    path('qus-bank-contribute-programme-select',qus_contributor.QusContributorInviteProgrammeSelect.as_view(),name = 'quscontributor-invite-programme-select'),


    
    path('api/v1/qus-bank-invited-contrib-course-select',qus_contributor.QusContributorProgrammeListing.as_view(),name = 'v1-qus-bank-invited-contrib-course-select'),
    path('qus-bank-invited-contrib-course-select',qus_contributor.QusContributorProgrammeListing.as_view(),name = 'qus-bank-invited-contrib-course-select'),
    
    path('api/v1/qus-bank-contributor-scheme-syllabus-list',qus_contributor.QusContributorSchemeSyllabusList.as_view(),name = 'v1-qus-bank-contributor-scheme-syllabus-list'),
    path('qus-bank-contributor-scheme-syllabus-list',qus_contributor.QusContributorSchemeSyllabusList.as_view(),name = 'qus-bank-contributor-scheme-syllabus-list'),
    
    
    path('api/v1/qus-bank-contributor-syllabus-course-selection',qus_contributor.QusContribSyllabusCourseSelection.as_view(),name = 'v1-qus-bank-contributor-syllabus-course-selection'),
    path('qus-bank-contributor-syllabus-course-selection',qus_contributor.QusContribSyllabusCourseSelection.as_view(),name = 'qus-bank-contributor-syllabus-course-selection'),
    
    path('api/v1/qus-bank-contributor-course-selection',qus_contributor.QusContribSubmitCourseSelect.as_view(),name = 'v1-qus-bank-contributor-course-selection'),
    path('qus-bank-contributor-course-selection',qus_contributor.QusContribSubmitCourseSelect.as_view(),name = 'qus-bank-contributor-course-selection'),
   
    path('api/v1/qus-bank-panel-list',qus_panel_conf.PanelList.as_view(),name ='v1-qus-bank-panel-list'),
    path('qus-bank-panel-list',qus_panel_conf.PanelList.as_view(),name ='qus-bank-panel-list'),

    
    path('api/v1/qus-bank-panel-preview/<pk>',qus_panel_conf.PanelMasterPreviewData.as_view(),name="v1-panel_preview_data"),
    path('qus-bank-panel-preview/<pk>',qus_panel_conf.PanelMasterPreviewData.as_view(),name="panel_preview_data"),

    
    path('api/v1/qus-bank-panellist-approve',qus_panel_conf.PanelListApproval.as_view(),name='v1-panellist-approve'),
    path('qus-bank-panellist-approve',qus_panel_conf.PanelListApproval.as_view(),name='panellist-approve'),

   
   
    path('api/v1/qus-bank-panel-desig-view',qus_panel_conf.PanelDesigView.as_view(),name = 'panel-user-alloc'),

    path('api/v1/qus-bank-panel-desig-view-select',qus_panel_conf.PanelData.as_view(),name = 'panel_select'),

    path('api/v1/qus-bank-assign-panel-member',qus_panel_conf.AssignPanelMember.as_view(),name = 'QuestionPanelMemberAssign'),  

    path('api/v1/qus-bank-assigned-panel-member-list',qus_panel_conf.AssignPanelMemberList.as_view(),name = 'center_allocation'), 
    

    path('api/v1/qus-paper-panel-center-alloc',qus_panel_conf.PanelConfigExamCenterList.as_view(),name = 'panel_center_alloc'), 

    path('api/v1/qus-paper-panel-center-alloc-update/<pk>',qus_panel_conf.PanelConfigExamCenterUpdate.as_view(),name = 'panel_center_update'), 

    path('api/v1/qus-paper-panel-config',qus_panel_conf.QuestionPanelConfig.as_view(),name = 'panel-config'),

    path('api/v1/panel-data/<pk>',qus_panel_conf.PanelPreviewData.as_view(),name="panel-data"),

    path('api/v1/panel-update/<pk>',qus_panel_conf.PanelCongigurationUpdate.as_view(),name="panel-update"),

    path('api/v1/qus-paper-panel-config-prgselect',qus_panel_conf.ProgrammeSelect.as_view(),name = 'programme_select_qp'),

    path('api/v1/qus-paper-panel-config-schemeselect',qus_panel_conf.SchemeSelect.as_view(),name = 'scheme_select_qp'),

    path('api/v1/qus-paper-panel-config-courseselect',qus_panel_conf.CourseSelect.as_view(),name = 'course_select_qp'),



    
    
   
  
]
