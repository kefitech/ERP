from django.urls import path,include
  
from .import camp
from .import campmobile
from .import campschedule
from .import camp_schedule_new
from .import subcamp
from .import assigndeputy
from .import assignexaminer
from .import examiners_pool
from .import camp_wise_tchr_count
from .import campschd_extension,bundledetails,camp_closure
urlpatterns = [
    
    path('camp-master-mgmt',camp.CampMasterManagement.as_view(),name='camp-master'),
    path('camp-master-update/<pk>',camp.CampMasterUpdate.as_view(),name='camp-master-update'),
    path('camp-master-list',camp.CampMasterList.as_view(),name='camp-list'),
    
    path('camp-approval-datalist',camp.CampMasterApprovalDataListing.as_view(),name="camp-approval-datalist"),
    path('camp-filter-approval',camp.CampMasterApprovalData.as_view(),name="camp-filter-approval"),
    path('camp-data/<pk>',camp.CampMasterObjectData.as_view(),name="camp-data"),
    path('camp-approval',camp.CampMasterApproval.as_view(),name="camp-approval"),

    path('subcamp-master-mgmt',subcamp.SubCampMasterManagement.as_view(),name='sub-camp-master'),
    path('subcamp-master-update/<pk>',subcamp.SubCampMasterUpdate.as_view(),name='subcamp-master-update'),
    path('camp-type-master-mgmt',camp.CampTypeMasterManagement.as_view(),name='camp-type-master'),
    
    
    path('subcamp-approval-datalist',subcamp.SubCampMasterApprovalDataListing.as_view(),name="subcamp-approval-datalist"),
    path('subcamp-filter-approval',subcamp.SubCampMasterApprovalData.as_view(),name="subcamp-filter-approval"),
    path('subcamp-data/<pk>',subcamp.SubCampMasterObjectData.as_view(),name="subcamp-data"),
    path('subcamp-approval',subcamp.SubCampMasterApproval.as_view(),name="subcamp-approval"),



    #--------------camp_schedule_start--------------------------------------------#
    # path('api/v1/camp-schedule-mgmt',campschedule.CampConfigurationManagement.as_view(),name='camp-schedule'),
    # path('api/v1/camp-schedule-update/<pk>',campschedule.CampConfigurationUpdate.as_view(),name="camp-schedule-update"),
    # path('api/v1/camp-schedule-dateandyear',campschedule.CampScheduleDateAndYearFetch.as_view(),name='camp-schedule-dateandyear'),
    # path('api/v1/camp-schedule-chairmancourselist',campschedule.ScheduledChairmanList.as_view(),name='camp-schedule-chairmancourselist'),
    path('sub-camp-listss',campschedule.SubCampLists1.as_view(),name="sub-camp-listss"),
    path('camp-schedule-mgmt',campschedule.CampConfigurationManagement.as_view(),name='camp-schedule'),
    path('camp-schedule-update/<pk>',campschedule.CampConfigurationUpdate.as_view(),name="camp-schedule-update"),
    path('camp-schedule-dateandyear',campschedule.CampScheduleDateAndYearFetch.as_view(),name='camp-schedule-dateandyear'),
    path('camp-schedule-chairmancourselist',campschedule.ScheduledChairmanList.as_view(),name='camp-schedule-chairmancourselist'),
    path('camp-schedule-prgcoursetypecourseselect',campschedule.PrgCoursetypeCourseSelect.as_view(),name='prgcoursetypecourseselect'),
    path('camp-schedule-programlist',campschedule.ProgrammeList.as_view(),name='programlist'),
    path('camp-schedule-degreetypeprogramlist',campschedule.DegreeTypewiseProgramList.as_view(),name='degreetype-programlist'),
    path('schedule-programlist',campschedule.ExamWiseProgmList.as_view(),name='schedule-programlist'), #programme list from exam
     
    path('schedule-approval-datalist',campschedule.CampScheduleApprovalDataListing.as_view(),name="schedule-approval-datalist"),
    path('schedule-approval',campschedule.CampSchduleApproval.as_view(),name="schedule-approval"),
    path('schedule-data/<pk>',campschedule.CampScheduleObjectData.as_view(),name="schedule-data"),
    path('schedule-filter-approval',campschedule.CampScheduleApprovalData.as_view(),name="schedule-filter-approval"), 
   
    path('programclasswise-program-list/<pk>',camp.ProgramClassWiseProgramList.as_view(),name="programclasswise-program-list"),
    path('programcoursetypewise-course-list',camp.ProgramCourseTypeWiseCourseList.as_view(),name="programcoursetypewise-course-list"),
    path('chairman-list',camp.ChairmanList.as_view(),name="chairman-list"),
    path('program-list',camp.ProgramList.as_view(),name="program-list"),
    path('programwise-course-list',camp.ProgramWiseCourseList.as_view(),name="programwise-course-list"),
    path('schedule-camp-list',camp.ScheduledCampList.as_view(),name="schedule-camp-list"),
    path('schedule-cousre-list',camp.ScheduledCourseList.as_view(),name="schedule-course-list"),
    # path('schedule-programlist',campschedule.ExamWiseProgmList.as_view(),name='schedule-programlist'),

    path('camp-official-allocation-mgmt',camp.CampOfficialsAllocationManagement.as_view(),name='camp-official-allocation-add'),
    path('camp-official-allocation-mgmt/fetchofficials',camp.CampOfficialsEdit.as_view(),name='camp-official-Edit'),    
    path('camp-official-allocation-update/<pk>',camp.CampOfficialAllocationUpdate.as_view(),name='camp-official-allocation-update'),
    path('camp-official-allocation-mgmt/sec',camp.Campsectionuser.as_view(),name='camp-officl-alocation depended'),
    path('sub-camp-lists',camp.SubCampLists.as_view(),name="sub-camp-lists"),
    path('sub-camp-schedule-list',camp.SubCampsheduleList.as_view(),name="sub-camp-schedule-list"),
    
    path('officials-approval-datalist',camp.CampOfficialsApprovalDataListing.as_view(),name="officials-approval-datalist"),
    path('officials-approval',camp.CampRolesApproval.as_view(),name="officials-approval"),
    path('officials-data/<pk>',camp.CampOfficialsObjectData.as_view(),name="officials-data"),
    path('officials-filter-approval',camp.CampOfficialsApprovalData.as_view(),name="officials-filter-approval"),
    path('design',camp.DesignationCheck.as_view(),name="design"),

    # path('api/v1/deputy-chairman-list',camp.DeputyChairmanList.as_view(),name="deputy-chairman-list"),
    path('deputy-chairman-update/<pk>',assigndeputy.DeputyChairmanUpdate.as_view(),name='deputy-chairman-update'),
    path('deputy-chairman-allocation-mgmt',assigndeputy.DeputyChairmanAllocationManagement.as_view(),name="deputy-chairman-allocation-mgmt"),
    path('camp-schedule-deputychairmancourselist',assigndeputy.ScheduledDeputyChairmanList.as_view(),name='camp-schedule-deputychairmancourselist'),
    
   
    path('deputy-approval',assigndeputy.DeputyChairmanApproval.as_view(),name="deputy-approval"),
    path('deputy-data/<pk>',assigndeputy.DeputyChairmanObjectData.as_view(),name="deputy-data"),
    path('deputy-approval-datalist',assigndeputy.DeputyChairmanApprovalDataListing.as_view(),name="deputy-approval-datalist"),
    path('deputy-filter-approval',assigndeputy.DeputyChairmanApprovalData.as_view(),name="deputy-filter-approval"),

    
    path('examiner-allocation-mgmt',assignexaminer.ExaminerAllocationManagement.as_view(),name="examiner-allocation-mgmt"),
    path('examiner-allocation-update/<pk>',assignexaminer.ExaminerAllocationUpdate.as_view(),name="examiner-allocation-update"),

    path('schedule-course-list',assignexaminer.ScheduleCourseList.as_view(),name="schedule-course-list"),
    path('examiner-filter-approval',assignexaminer.ExaminerApprovalData.as_view(),name="examiner-filter-approval"), 
    path('examiner-approval-datalist',assignexaminer.ExaminerApprovalDataListing.as_view(),name="examiner-approval-datalist"),
    path('examiner-data/<pk>',assignexaminer.ExaminerObjectData.as_view(),name="examiner-data"),
    path('examiner-approval',assignexaminer.ExminersApproval.as_view(),name="examiner-approval"),

    path('sub-camp-list',assignexaminer.CampWiseSubCampList.as_view(),name="sub-camp-list"),
    path('sub-camp-course-list',assignexaminer.SubCampCourseList.as_view(),name="sub-camp-course-list"),
    path('camp-course-college-list',assignexaminer.CourseCampCollegeCheifExaminerList.as_view(),name="camp-course-college-list"),
    path('additionalexaminer-list',assignexaminer.AdditionalExaminerList.as_view(),name="additionalexaminer-list"),
    path('collegelist',assignexaminer.CollegeList.as_view(),name="collegelist"),

    path('api/v1/user/camp-login',campmobile.CAMPLogin.as_view(),name="camp-login"),
    path('api/v1/user/camp-logout',campmobile.CAMPLogout.as_view(),name="camp-logout"),
    path('api/v1/user/camp-details',campmobile.CAMPDetails.as_view(),name="camp-details"),

    path('api/v1/user/camp-bundle-list',campmobile.Bundlefetch.as_view(),name="camp-bundle-details"),


    path('api/v1/user/camp-bundle-approve',campmobile.Bundleapprove.as_view(),name="camp-bundle-approve"),
    path('api/v1/user/camp-bundle-rejection',campmobile.Bundlereject.as_view(),name="camp-bundle-rejection"),
    path('api/v1/user/camp-as-distribution',campmobile.Anssheetdistribution.as_view(),name="camp-bundle-distribution"), 
    path('api/v1/user/camp-fetch-examiners',campmobile.Campexaminerfetch.as_view(),name="camp-fetch-examiners"), 
    path('api/v1/user/camp-fetch-qpcode',campmobile.Qpcodefetchcamp.as_view(),name="camp-fetch-distribution"), 
    path('api/v1/user/camp-evaluation-report-new',campmobile.Campevaluationreport.as_view(),name="camp-evaluation-report-new"), 
    path('api/v1/user/camp-mfa-verification',campmobile.Campotpcheck.as_view(),name="camp-mfa-verification"), 

    path('subcamplst',assigndeputy.SubCampList.as_view(),name="subcamplst"),
    path('schedulecourselist',assigndeputy.ScheduleCourseLists.as_view(),name="schedulecourselist"),
    path('sub-camp-course-listdpty',assigndeputy.SubCampCourseList.as_view(),name="sub-camp-course-listdpty"),
    
    # Examiners-pool urls
    path('api/v1/programme-by-class-group-type', examiners_pool.ProgrammeByClassGroupTypeList.as_view(), name="programme-by-class-group-type"),
    path('api/v1/sem-by-scheme', examiners_pool. SemBySchemeListSyll.as_view(), name="sem-by-scheme"),
    path('api/v1/exam-by-pgm-sem', examiners_pool.ExamByProgramSemList.as_view(), name="exam-by-pgm-sem"),
    path('api/v1/exam-by-pgm-college', examiners_pool.ExamProgramCollegeList.as_view(), name="exam-by-pgm-college"),
    path('api/v1/exam-course-list', examiners_pool.SemExamTeachersCourseList.as_view(), name="exam-course-list"),
    path('teachers-student-course-list', examiners_pool.ExamTeachersList.as_view(), name="teachers-student-course-list"),
    path('teachers-student-course-list-print/<pk1>/<pk2>/<pk3>/<pk4>', examiners_pool.ExamTeachersListPrintView.as_view(), name="teachers-student-course-list-print"),

    path('exam-teachers-courses', examiners_pool.ExamTeachersCourseList.as_view(), name="exam-teachers-courses"),
    path('exam-teachers-courses-print/<pk>',examiners_pool.ExamTeachersCourseListPrint.as_view(),name = 'exam-teachers-courses-print'),
    path('examination-pool-creation-list', examiners_pool.ExaminationPoolCreationList.as_view(),name="examination-pool-creation-list"),
    path('api/v1/course-list-by-exam', examiners_pool.CourseListByExam.as_view(), name="course-list-by-exam"),
    path('api/v1/college-list-by-district', examiners_pool.CollegeListByDistrict.as_view(), name="college-list-by-district"),
    path('api/v1/college-list-by-beneficiary-id', examiners_pool.CollegeListByBeneficiary_Id.as_view(), name="college-list-by-beneficiary-id"),
    path('api/v1/teacher-list-by-district-college', examiners_pool.TeacherListByDistrictCollege.as_view(), name="teacher-list-by-district-college"),
    path('api/v1/examiners-pool-creation-list', examiners_pool.ExaminationPoolCreation.as_view(), name="examiners-pool-creation-list"),
    path('api/v1/examiners-pool-bulk-upload', examiners_pool.ExaminersPoolBulkUpload.as_view(), name="examiners-pool-bulk-upload"),

    path('examiners-pool-creation', examiners_pool.ExaminersPoolCreationView.as_view(), name="examiners-pool-creation"),
    path('examiners-pool-list', examiners_pool.ExaminersPoolListView.as_view(), name="examiners-pool-list"),
    path('api/v1/teacher-by-exam', examiners_pool.TeacherByExam.as_view(), name="teacher-by-exam"),
    path('api/v1/examiners_pool_approval', examiners_pool.ExaminersPoolApprovalView.as_view(), name="examiners_pool_approval"),
    path('examiners_pool_list_print/<pk1>/<pk2>/<pk3>', examiners_pool.ExaminersPoolListPrintView.as_view(), name="examiners_pool_list_print"),


    path('examiner-allocation-mgmt-new',assignexaminer.ExaminerAllocationManagementNew.as_view(),name="examiner-allocation-mgmt-new"),
    path('api/v1/schedule-course-list',assignexaminer.ScheduleCourseListNew.as_view(),name="schedulecourselistnew"),
    path('api/v1/college-wise-programme-list', assignexaminer.CollegeWiseProgrammeList.as_view(), name="college-wise-programe-list"),
    path('api/v1/college-programme-wise-teacher', assignexaminer.TeacherListByCollegeProgramme.as_view(), name="college-programme-wise-teacher"),
    path('api/v1/ae-examiner-college-programme-wise-teacher', assignexaminer.AETeacherListByCollegeProgramme.as_view(), name="ae-examiner-college-programme-wise-teacher"),
    path('api/v1/assign-chief-examiner', assignexaminer.CheifExaminerAllocation.as_view(), name="assign-chief-examiner"),
    path('api/v1/remove-examiner', assignexaminer.ExaminerDeletion.as_view(), name="remove-examiner"),
    path('api/v1/assign-additional-examiner', assignexaminer.AdditionalExaminerAllocation.as_view(), name="assign-additional-examiner"),
    path('api/v1/assign-additional-examiner-by-id', assignexaminer.AdditionalExaminerAllocationByID.as_view(), name="assign-additional-examiner-by-id"),
    # path('examiner-allocation-update/<pk>',assignexaminer.ExaminerAllocationUpdate.as_view(),name="examiner-allocation-update"),
    path('examiner-bulk-approval', assignexaminer.ExminersBulkApproval.as_view(), name="examiner-bulk-approval"),
    path('api/v1/program-wise-college-list', assignexaminer.ProgrammeWiseCollegeList.as_view(), name="program-wise-college-list"),

    ####________________________________________________________camp schedule new url__________________________________________________________________####
    path('camp-schedule-management',camp_schedule_new.CampScheduleAPI.as_view(),name='schedule-camp-management'),
    path('camp-schedule-list',camp_schedule_new.CampScheduleListAPI.as_view(),name='schedule-camp-list'),
    path('campschedulelistapproval',camp_schedule_new.CampScheduleListApprovalAPI.as_view(),name='campschedulelistapproval'),
    path('camp-schedule-exam-allocation',camp_schedule_new.CampScheduleExamAllocationAPI.as_view(),name='schedule-exam-allocation'),
    path('exam-data',camp_schedule_new.ExamAllocationAPI.as_view(),name='exam-data'),
    path('schedule-exam-data-allocation',camp_schedule_new.CampScheduleExamDataAllocationAPI.as_view(),name='schedule-exam-data-allocation'),
    path('camp-schedule-exam-list',camp_schedule_new.CampScheduleExamDataAllocationListAPI.as_view(),name='schedule-exam-data-allocation-list'),
    path('subcamplist' ,camp_schedule_new.SubCampLists.as_view(),name='subcamplist'),
    path('subcamschedulelist',camp_schedule_new.SubCampCourseList.as_view(),name='subcamschedulelist'),
    path('schedule-exam-data-allocation-approve',camp_schedule_new.CampScheduleExamDataAllocationApproveAPI.as_view(),name='schedule-exam-data-allocation-approve'),
   ####________________________________________________________ChairMan Listing Course Wise and Programme Wise__________________________________________________________________####
    path('camp-schedule-chairman-allocation',camp_schedule_new.CampChairmanAllocationAPI.as_view(),name='chairman-allocation'),
    path('chairman-prgm-wise',camp_schedule_new.CampChairmanAllocationProgrmmeWiseAPI.as_view(),name='chairman-prgm-wise'),

    path('chairman-district',camp_schedule_new.DistrictAPI.as_view(),name='chairman-district'),
    path('chairman-college',camp_schedule_new.CollegeAPI.as_view(),name='chairman-college'),
    path('chairman-programme',camp_schedule_new.ProgrammeAPI.as_view(),name='chairman-programme'),
    path('api/v1/college-programme-wise-chairman', camp_schedule_new.ChairmanListByCollegeProgramme.as_view(), name="college-programme-wise-chairman"),
    ####________________________________________________________Assign ChairMan by Course and ID __________________________________________________________________####
    path('api/v1/assign-chairman', camp_schedule_new.ChairmanAllocation.as_view(), name="assign-chairman"),
    path('api/v1/chairman-by-id', camp_schedule_new.ChairmanAllocationByID.as_view(), name="chairman-by-id"),

    path('camp-schedule-exam-allocation-new',camp_schedule_new.CampScheduleExamAllocationNewAPI.as_view(),name='schedule-exam-allocation-new'),
    path('camp-schedule-prgm-type',camp_schedule_new.CampScheduleProgrammeTypeAPI.as_view(),name='camp-schedule-prgm-type'),
    path('camp-schedule-prgm-group',camp_schedule_new.CampScheduleProgrammeGroupAPI.as_view(),name='camp-schedule-prgm-group'),
    path('camp-schedule-prgm-sem',camp_schedule_new.CampScheduleSemesterAPI.as_view(),name='camp-schedule-prgm-sem'),
    path('camp-schedule-prgm-sem-exam',camp_schedule_new.CampSchedulePrgmSemExamAPI.as_view(),name='camp-schedule-prgm-sem-exam'),
    path('remove-chairman', camp_schedule_new.ChairmanDeletion.as_view(), name="remove-chairman"),
    path('chairman-list-approval', camp_schedule_new.ChairmanListApproval.as_view(), name="chairman-list-approval"),

    path('campwise-tchr-count', camp_wise_tchr_count.CampWiseTchrCntview.as_view(), name='campwise-tchr-count'),

############################url for select all##########################################

    path('api/v1/all-college-list-by-district', assignexaminer.CollegeListByDistrict.as_view(), name="all-college-list-by-district"),
    path('api/v1/all-department-list-by-college', assignexaminer.DepartmentByColllege.as_view(), name="all-department-list-by-college"),
    path('api/v1/all-teachers-list-by-department', assignexaminer.TeachersByDepartment.as_view(), name="all-teachers-list-by-department"),

############################url for campschedule extension##########################################   
    path('campschd-extend', campschd_extension.CampScheduleExtendAPI.as_view(), name="campschd-extend"),
    path('subcamp-list-extend', campschd_extension.CampWiseExtendSubCampList.as_view(), name="subcamp-list-extend"),

    path('camp-scedule-extend', campschd_extension.SubCampschdlList.as_view(), name='camp-scedule-extend'),
    path('camp-scedule-endate', campschd_extension.CampschdEndate.as_view(), name='camp-scedule-endate'),
    path('date-extension', campschd_extension.DateExtension.as_view(), name='date-extension'),
############################url for bundledetails##########################################   
    path('bundle-details', bundledetails.BundleDetails.as_view(), name="Bundle-Details"),
    path('decrypted-bundle-details', bundledetails.DecryptedBundleDetails.as_view(), name="decrypted-bundle-details"),
############################url for camp-closure##########################################   
    path('camp-closure-managementNew', camp_closure.CampClosureManagementNew.as_view(), name="CampClosureManagementNew"),
    path('camp-closure-subcamplist', camp_closure.CampClosureSubCampList.as_view(), name="CampClosureSubCampList"),
    path('camp-closure-subcamp-courselist', camp_closure.CampClosureSubCampCourseList.as_view(), name="CampClosureSubCampCourseList"),
    path('camp-closure-function', camp_closure.CampClosureFunction.as_view(),name="CampClosureFunction"),
    path('cam-reopen-function', camp_closure.CamReopenFunction.as_view(),name="CamReopenFunction"),


]










