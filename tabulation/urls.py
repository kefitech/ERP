from django.urls import URLPattern, path,include
from .import witheld,sectionresult,grace_mark,regenerate

from .import evaluation_report,moderation,moderation_list,moderation_status,result_abstract,result_book,result_generation,tabulation_sheet,mark_regeneration,rank_register,smp_report,cancellation,casupplementary,camarkedit
urlpatterns=[

    path('evaluation-report', evaluation_report.ProgrammeClassList.as_view(), name='evaluation-report'),
    path('scheme-list', evaluation_report.SchemeList.as_view(), name='scheme-list'),
    path('semester-list', evaluation_report.SemesterList.as_view(), name='semester-list'),
    path('exam-list-evaluation', evaluation_report.Examlist.as_view(), name='exam-list-evaluation'),
    path('subcamp-list', evaluation_report.Subcamplist.as_view(), name='subcamp-list'),
    path('course-evaluation-list', evaluation_report.Campcourselist.as_view(), name='course-evaluation-list'),
    path('levels-evaluation-list', evaluation_report.Evaluationtypelist.as_view(), name='levels-evaluation-list'),
    path('exam-year-list-evaluation', evaluation_report.ExamyearList.as_view(), name='exam-list-month-evaluation'),
    path('result-analysis', evaluation_report.PassPercentageAnalysis.as_view(), name='result-analysis'),
    path('result-analysis-print', evaluation_report.PassPercentageAnalysisPrint.as_view(), name='result-analysis-print'),

    path('coursetype-list-evaluation', evaluation_report.CourseTypeList.as_view(), name='coursetype-list-evaluation'),
    path('course-list-evaluation', evaluation_report.Courselist.as_view(), name='course-list-evaluation'),
    path('evaluation-report-fetch', evaluation_report.EvaluationReportFetch.as_view(), name='evaluation-report-fetch'),
    path('evaluation-report-list', evaluation_report.EvaluationreportList.as_view(), name='evaluation-report-list'),
    path('tabulation-sheet-collegelist', evaluation_report.DisExamCenter.as_view(), name='tabulation-sheet-collegelist'),


    path('moderation-definition', moderation.ModerationGetExams.as_view(), name='moderation-definition'),
    path('moderation-get-exam-details', moderation.ModerationGetExamDetails.as_view(), name='moderation-get-exam-details'),
    path('moderation-semwise-course-list', moderation.ModerationSemesterwiseCourseFetch.as_view(), name='moderation-semwise-course-list'),
    path('add-moderation-definition', moderation.AddModerationDefinition.as_view(), name='add-moderation-definition'),

    path('moderation-effect-exam-list', moderation.ModerationEffectExamList.as_view(), name='moderation-effect-exam-list'),
    path('moderation-approval',moderation.ModerationApproval.as_view(),name ='moderation-approval'),
    path('moderation-delete',moderation.ModerationDelete.as_view(),name ='moderation-delete'),


    
    path('moderation-definition-list',moderation_list.ModerationDefinitionList.as_view(),name ='moderation-definition-list'),
    path('moderation-definition-list-view',moderation_list.ModerationDefinitionView.as_view(),name ='moderation-definition-list-view'),
    path('moderation-definition-model-view',moderation_list.ModerationDefinitionModelView.as_view(),name ='moderation-definition-model-view'),
    path('moderation-definition-model-delete',moderation_list.ModerationDefinitionModelDelete.as_view(),name='moderation-definition-model-delete'),
    path('moderation-effect', moderation.ModerationEffect.as_view(), name='moderation-effect'),
    # path('moderation-status', moderation.ModerationStatuses.as_view(), name='moderation-status'),
    path('moderation-effect-view', moderation.ModerationDefinitionModelView.as_view(), name='moderation-effect-view'),


    path('programmetype-list', moderation_status.ProgmTypeList.as_view(), name='programmetype-list'),
    path('programmegroup-list', moderation_status.ProgmGroupList.as_view(), name='programmegroup-list'),
    path('programmetypeprogramme-list', moderation_status.ProgrammTypeGroupProgmList.as_view(), name='programmetypeprogramme-list'),
    path('moderation-status', moderation_status.ModerationStatuses.as_view(), name='moderation-status'),
    path('moderation-status-modal-view', moderation_status.ModerationDefModelViewList.as_view(), name='moderation-status-modal-view'),
    
    path('result-publish', moderation.Resultpublishview.as_view(), name='result-publish'),
    path('result-publish-add', moderation.ResultPublishAdd.as_view(), name='result-publish-add'),
    path('result-publish-examlist', moderation.ResultPublishExamList.as_view(), name='result-publish-examlist'),
    path('result-abstract', result_abstract.ResultAbstractview.as_view(), name='result-abstract'),
    path('result-book', result_book.ResultBookview.as_view(), name='result-book'),
    path('result-book-examlist', result_book.ExamList.as_view(), name='result-book-examlist'),
    path('result-book-examdeatls', result_book.ExamDetails.as_view(), name='result-book-examdeatls'),
    path('result-book-print', result_book.ResultBookprint.as_view(), name='result-book-print'),

    path('result-generation', result_generation.ResultGeneration.as_view(), name='result-generation'),
    path('result-generation-examlist', result_generation.ExamList.as_view(), name='result-generation-examlist'),
    path('result-generation-view', result_generation.ResultGenerationView.as_view(), name='result-generation-view'),
    path('result-generation-add', result_generation.ResultGenerationAdd.as_view(), name='result-generation-add'),


    path('result-witheld',witheld.Withheld.as_view(),name='result-witheld'),
    path('result-prg-grp',witheld.ProgrammeGroupList.as_view(),name='result-prg-grp'),
    path('result-prg-class',witheld.ProgrammeClassList.as_view(),name='result-prg-class'),

    path('result-witheld-exam',witheld.ExamFetch.as_view(),name='result-witheld-exam'),
    path('result-witheld-examyear',witheld.Examyear.as_view(),name='result-witheld-examyear'),
    path('result-witheld-collegewitheld',witheld.WitheldCollege.as_view(),name='result-witheld-college'),
    path('result-witheld-programme',witheld.programmewitheld.as_view(),name='result-witheld-programme'),
    path('result-witheld-scheme',witheld.schemewitheld.as_view(),name='result-witheld-scheme'),
    path('result-witheld-semester',witheld.semesterwitheld.as_view(),name='result-witheld-semester'),

    path('result-witheld-candideate',witheld.candidatewitheld.as_view(),name='result-witheld-candidate'),
    path('result-witheld-viewtable',witheld.Withheldview.as_view(),name='result-witheld-viewtable'),
    path('result-witheld-witheldadd',witheld.Withheldadd.as_view(),name='result-witheld-witheldadd'),
    path('result-publish-witheld' ,witheld.Withheldpublish.as_view(),name='result-publish-witheld'),
    path('result-witheld-witheldlist',witheld.Withheldlist.as_view(),name='result-witheld-witheldlist'),

    path('result-section',sectionresult.Sectionresult.as_view(),name='result-section'),
    path('result-section-exam',sectionresult.ExamFetch.as_view(),name='result-section-exam'),
    path('result-section-examyear',sectionresult.Examyear.as_view(),name='result-section-examyear'),
    path('result-section-collegewitheld',sectionresult.WitheldCollege.as_view(),name='result-section-college'),
    path('result-section-programme',sectionresult.programewitheld.as_view(),name='result-section-programme'),
    path('result-section-scheme',sectionresult.schemewitheld.as_view(),name='result-section-scheme'),
    path('result-section-semester',sectionresult.semesterwitheld.as_view(),name='result-section-semester'),
    path('result-section-candidate',sectionresult.candidatewitheld.as_view(),name='result-section-candidate'),
    
    path('result-section-sectionmodelveiw',sectionresult.SectionModalViewListing.as_view(),name='result-section-sectionmodelveiw'),

    path('tabulation_sheet',tabulation_sheet.ExtendedTabulationSheet.as_view(),name='tabulation_sheet'),
    path('tabulation_sheet_print',tabulation_sheet.ExtendedTabulationSheetPrint.as_view(),name='tabulation_sheet_print'),
    path('tabulation_sheet_examlist',tabulation_sheet.ExamList.as_view(),name='tabulation_sheet_examlist'),
    path('tabulation_sheet_exam_details',tabulation_sheet.ExamDetails.as_view(),name='tabulation_sheet_exam_details'),
    path('result-abstract-print', result_abstract.ResultAbstractPrint.as_view(), name='result-abstract-print'),
    path('white_sheet',tabulation_sheet.TabulationSheet.as_view(),name='white_sheet'),
    path('white_sheet_print',tabulation_sheet.TabulationSheetPrint.as_view(),name='white_sheet_print'),

    path('mark_regenerate',mark_regeneration.MarkRegeneration.as_view(),name='mark-regeneration'),

    path('mark_regenerate_exam_list',mark_regeneration.Examlist.as_view(),name='mark-regeneration-exam-list'),

    # path('adding-grace-mark', grace_mark.GraceMarkUpdation.as_view(),name='adding-grace-mark'),
    path('grace-mark', grace_mark.GraceMarkSemAndExamList.as_view(),name='grace-mark'),
    path('grace-mark-stud-mrk-list', grace_mark.StudentMarkViewListing.as_view(),name='grace-mark-stud-mrk-list'),
    path('grace-mark-upload', grace_mark.GraceMarkUpload.as_view(),name='grace-mark-upload'),
    path('grace-mark-eligibility-check', grace_mark.GraceEligibilityCheck.as_view(),name='grace-mark-eligibility-check'),
    path('grace-mark-list', grace_mark.GraceMarkList.as_view(),name='grace-mark-list'),
    path('grace-mark-update', grace_mark.GraceMarkUpdate.as_view(),name='grace-mark-update'),
    path('grace-mark-updte-eligibility-check', grace_mark.GraceUpdateEligibilityCheck.as_view(),name='grace-mark-updte-eligibility-check'),
    path('grace-mark-aprv', grace_mark.GraceMarkApprove.as_view(),name='grace-mark-aprv'),

    path('ranklist-top-three', rank_register.RankGenerateview.as_view(), name='ranklist-top-three'),
    path('programmegroup-fetch', rank_register.FetchPgrmGroup.as_view(), name='programmegroup-fetch'),
    path('programme-fetch', rank_register.ProgrammeFetch.as_view(), name='programme-fetch'),
    path('rank-scheme-list', rank_register.FetchSchemeList.as_view(), name='rank-scheme-list'),
    path('rank-semester-list', rank_register.FetchSemesterList.as_view(), name='rank-semester-list'),
    path('rank-exam-year-list', rank_register.FetchExamyearList.as_view(), name='rank-exam-list-month'),
    path('rank-exam-month', rank_register.FetchExamMonthlist.as_view(), name='rank-exam-month'),
    path('rank-exam-list', rank_register.FetchExamlist.as_view(), name='rank-exam-list'),
    path('rank-print',rank_register.RankGeneratePrint.as_view(),name='rank-print'),
    path('ranklist-top-ten', rank_register.RankGenerateTop10.as_view(), name='ranklist-top-ten'),
    path('ranklist-print-top-ten', rank_register.RankGenerateTop10Print.as_view(), name='ranklist-print-top-ten'),
    path('consolidated-tabulation-sheet',tabulation_sheet.ConsolidatedTabulationSheet.as_view(),name='consolidated-tabulation-sheet'),
    path('consolidated-tabulation-sheet-print',tabulation_sheet.ConsolidatedTabulationSheetPrint.as_view(),name='consolidated-tabulation-sheet-print'),
    path('revaluation-revised',tabulation_sheet.RevaluationRevisedSheet.as_view(),name='revaluation-revised'),
    path('revaluation-revised-sheet-print',tabulation_sheet.RevisedTabulationSheetPrint.as_view(),name='revaluation-revised-sheet-print'),
    path('smp-report',smp_report.SmpReport.as_view(),name='smp-report'),
    path('smp-release',smp_report.SmpRelease.as_view(),name='smp-release'),

    path('course-cancellation',cancellation.Cancellation.as_view(),name='course-cancellation'),
    path('paper-cancellation',cancellation.PaperCancellation.as_view(),name='paper-cancellation'),
    path('stud-namefetch',cancellation.StudNameFetch.as_view(),name='stud-namefetch'),
    path('provisional-rank-list',rank_register.ProvisionalRankView.as_view(),name='prov_rank_lis'),
    path('provisional-rank-list-top10',rank_register.ProvisionalRankViewTop10.as_view(),name='prov_rank_lis_top10'),
    path('provisional-rank-list-print',rank_register.ProvisionalRankListPrint.as_view(),name='prov_rank_lis_print'),


# REGENERATION

    path('result-regenerate',regenerate.Regenerate.as_view(),name='result-regenerate'),
    path('regenerate-prg-grp',regenerate.RegenerateProgrammeGroupList.as_view(),name='regenerate-prg-grp'),
    path('regenerate-prg-class',regenerate.RegenerateProgrammeClassList.as_view(),name='regenerate-prg-class'),
    path('result-regenerate-programme',regenerate.programmeregenerate.as_view(),name='result-regenerate-programme'),
    path('result-regenerate-scheme',regenerate.schemeregenerate.as_view(),name='result-regenerate-scheme'),
    path('result-regenerate-semester',regenerate.semesterregenerate.as_view(),name='result-regenerate-semester'),
    path('result-regenerate-exam',regenerate.ExamFetchRegenerate.as_view(),name='result-regenerate-exam'),
    path('result-regenerate-examyear',regenerate.RegenerateExamyear.as_view(),name='result-regenerate-examyear'),
    path('result-regenerate-college',regenerate.RegenerateCollege.as_view(),name='result-regenerate-college'),
    path('result-regenerate-candideate',regenerate.candidateregenerate.as_view(),name='result-regenerate-candideate'),
    path('result-regenerate-viewtable',regenerate.Regenerateview.as_view(),name='result-regenerate-viewtable'),
    path('result-regeneration',regenerate.ResultRegeneration.as_view(),name='result-regeneration'),


#CA SUPPLEMENTARY
    path('ca-supplement-scheme',casupplementary.CaSupplementaryscheme.as_view(),name='ca-supplement-scheme'),
    path('ca-supplement-list',casupplementary.CaSupplementaryList.as_view(),name='ca-supplement-list'),
    path('ca-supplement-sem',casupplementary.Casupplesem.as_view(),name='ca-supplement-sem'),
    path('ca-supplement-course',casupplementary.CasuppleCourseList.as_view(),name='ca-supplement-course'),
    path('ca-supplement-exam-reg',casupplementary.CasupplyExamRegistration.as_view(),name='ca-supplement-exam-reg'),
    path('ca-supplement-markview',casupplementary.CasupplenternalMarkView.as_view(),name='ca-supplement-markview'),
    path('ca-supplement-markeditview',casupplementary.CasuppleInternalMarkEditView.as_view(),name='ca-supplement-markeditview'),
    path('ca-supplement-markedit',casupplementary.CasuppleInternalMarkEdit.as_view(),name='ca-supplement-markedit'),
    path('ca-supplement-examcodefetch',casupplementary.CasupplyExamCodeFetch.as_view(),name='ca-supplement-examcodefetch'),
    path('ca-supplement-examreg-check',casupplementary.CasupplyExamRegCheck.as_view(),name='ca-supplement-examreg-check'),
    path('ca-supplement-mark-save',casupplementary.CasupplyMarkAllocation.as_view(),name='ca-supplement-mark-save'),
    path('ca-improvement',casupplementary.CaImprovement.as_view(),name='ca-improvement'),


#CA EDIT
    path('ca-edit-scheme',camarkedit.Caeditscheme.as_view(),name='ca-edit-scheme'),
    path('ca-edit-sem',camarkedit.Caeditsem.as_view(),name='ca-edit-sem'),
    path('ca-edit-course',camarkedit.CaeditCourseList.as_view(),name='ca-edit-course'),
    path('ca-edit-markview',camarkedit.CaeditinternalMarkView.as_view(),name='ca-edit-markview'),
    path('ca-edit-markeditview',camarkedit.CaeditInternalMarkEditView.as_view(),name='ca-edit-markeditview'),
    path('ca-edit-markedit',camarkedit.CaeditInternalMarkEdit.as_view(),name='ca-edit-markedit')


]