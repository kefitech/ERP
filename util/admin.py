# from django.contrib import admin
# from .models import *

# class UniversityDepartmentMasterAdmin(admin.ModelAdmin):
#     list_display = ('id','code','title')
# admin.site.register(UniversityDepartmentMaster,UniversityDepartmentMasterAdmin)

# class SchemeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','name','title')
# admin.site.register(SchemeMaster,SchemeMasterAdmin)

# class AdmissionYearMasterAdmin(admin.ModelAdmin):
#     list_display = ('id','admission_year','academic_year')
# admin.site.register(AdmissionYearMaster,AdmissionYearMasterAdmin)

# class SyllabusUnitAdmin(admin.ModelAdmin):
#     list_display=('id','code','name')
# admin.site.register(SyllabusMaster,SyllabusUnitAdmin)

# class ProgrammeClassMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(ProgrammeClassMaster,ProgrammeClassMasterAdmin)

# class ProgrammeTypeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(ProgrammeTypeMaster,ProgrammeTypeMasterAdmin)

# class ProgrammeCategoryMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','category','title')
# admin.site.register(ProgrammeCategoryMaster,ProgrammeCategoryMasterAdmin)

# class ProgrammeGroupMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(ProgrammeGroupMaster,ProgrammeGroupMasterAdmin)

# class ProgrammeDurationMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(ProgrammeDurationMaster,ProgrammeDurationMasterAdmin)

# class CourseTypeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(CourseTypeMaster,CourseTypeMasterAdmin)

# class ProgrammeAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(Programme,ProgrammeAdmin)

# class CourseMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title','name')
# admin.site.register(CourseMaster,CourseMasterAdmin)


# class SemesterMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(SemesterMaster,SemesterMasterAdmin)

# class ProgrammeSemesterMappingAdmin(admin.ModelAdmin):
#     list_display = ('id','programme','semester')

# admin.site.register(ProgrammeSemesterMapping,ProgrammeSemesterMappingAdmin)

# class CollegeTypeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(CollegeTypeMaster,CollegeTypeMasterAdmin)

# class CollegeCategoryMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(CollegeCategoryMaster,CollegeCategoryMasterAdmin)

# class DepartmentMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(DepartmentMaster,DepartmentMasterAdmin)

# class AddressTypeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(AddressTypeMaster,AddressTypeMasterAdmin)

# class CollegeDepartmentMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(Country)

# class ProvinceAdmin(admin.ModelAdmin):
#     list_display=('id','code','name','country')
# admin.site.register(Province,ProvinceAdmin)

# class DistrictAdmin(admin.ModelAdmin):
#     list_display=('id','code','province')
# admin.site.register(District,DistrictAdmin)

# class UniversityAddressMasterAdmin(admin.ModelAdmin):
#     list_display=('id','univeristy','address_type','district','province')
# admin.site.register(UniversityAddressMaster,UniversityAddressMasterAdmin)

# class UniversityMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','name')
# admin.site.register(UniversityMaster,UniversityMasterAdmin)

# class UniversitySchoolMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(UniversitySchoolMaster,UniversitySchoolMasterAdmin)

# class UniversityFacultyMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(UniversityFacultyMaster,UniversityFacultyMasterAdmin)

# class UserIdentityTypeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','name')
# admin.site.register(UserIdentityTypeMaster,UserIdentityTypeMasterAdmin)

# class UserGenderMasterAdmin(admin.ModelAdmin):
#     list_display=('id','gender_code','gender_name')
# admin.site.register(UserGenderMaster,UserGenderMasterAdmin)

# class UserReligionMasterAdmin(admin.ModelAdmin):
#     list_display=('id','religion_code','religion_name')
# admin.site.register(UserReligionMaster,UserReligionMasterAdmin)

# class UserCasteMasterAdmin(admin.ModelAdmin):
#     list_display=('id','caste_code','caste_name','religion')
# admin.site.register(UserCasteMaster,UserCasteMasterAdmin)

# class UserSubcasteMasterAdmin(admin.ModelAdmin):
#     list_display=('id','sub_caste_code','sub_caste_name')
# admin.site.register(UserSubcasteMaster,UserSubcasteMasterAdmin)

# class UserQualificationLevelMasterAdmin(admin.ModelAdmin):
#     list_display=('id','qualification_level_code','qualification_level_name')
# admin.site.register(UserQualificationLevelMaster,UserQualificationLevelMasterAdmin)

# class UserQualificationsAdmin(admin.ModelAdmin):
#     list_display=('id','qualification_code','qualification_name','qualification_level')
# admin.site.register(UserQualifications,UserQualificationsAdmin)

# class UserQualificationSubjectMasterAdmin(admin.ModelAdmin):
#     list_display=('id','subject_code','subject_name','qualification')
# admin.site.register(UserQualificationSubjectMaster,UserQualificationSubjectMasterAdmin)

# class ExamCalendarActivityMasterAdmin(admin.ModelAdmin):
#     list_display=('id','code','name')
# admin.site.register(ExamCalendarActivityMaster,ExamCalendarActivityMasterAdmin)

# class ExaminationTypeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','exam_type_code','exam_type_name')
# admin.site.register(ExaminationTypeMaster,ExaminationTypeMasterAdmin)

# class ExaminationSeasonMasterAdmin(admin.ModelAdmin):
#     list_display=('id','season_code','season_title')
# admin.site.register(ExaminationSeasonMaster,ExaminationSeasonMasterAdmin)

# class ExaminationPurposeMasterAdmin(admin.ModelAdmin):
#     list_display=('id','purpose_code','purpose_name')
# admin.site.register(ExaminationPurposeMaster,ExaminationPurposeMasterAdmin)

# class ExaminationQuestionPaperDeliveryMasterAdmin(admin.ModelAdmin):
#     list_display=('id','questionpaper_delivery_code','questionpaper_delivery_name')
# admin.site.register(ExaminationQuestionPaperDeliveryMaster,ExaminationQuestionPaperDeliveryMasterAdmin)

# class UniversityRegulationMasterAdmin(admin.ModelAdmin):
#     list_display=('id','regulation_code','regulation_title')
# admin.site.register(UniversityRegulationMaster,UniversityRegulationMasterAdmin)

# class SchemeSyllabusYearAdmin(admin.ModelAdmin):
#     list_display=('id','scheme','syllabus','academic_year')
# admin.site.register(SchemeSyllabusYear,SchemeSyllabusYearAdmin)

# class ProgrammeCourseSemesterAdmin(admin.ModelAdmin):
#     list_display=('id','programme_semester','course')
# admin.site.register(ProgrammeCourseSemester,ProgrammeCourseSemesterAdmin)

# class IntegratedProgrammeAdmin(admin.ModelAdmin):
#     list_display=('id','programme','child_programme','child_program_sequence')
# admin.site.register(IntegratedProgramme,IntegratedProgrammeAdmin)

# class CourseProgrammeClassAdmin(admin.ModelAdmin):
#     list_display=('id','course','programme_class')
# admin.site.register(CourseProgrammeClass,CourseProgrammeClassAdmin)

# class SyllabusDetailsAdmin(admin.ModelAdmin):
#     list_display=('id','programme_course_semester','syllabus','instructional_hours')
# admin.site.register(SyllabusDetails,SyllabusDetailsAdmin)

# class SyllabusUnitAdmin(admin.ModelAdmin):
#     list_display=('id','syllabus_details','unit_name','unit')
# admin.site.register(SyllabusUnit,SyllabusUnitAdmin)

# class FeeCategoryAdmin(admin.ModelAdmin):
#     list_display=('id','code','title','name')
# admin.site.register(FeeCategory,FeeCategoryAdmin)

# class FeeParametersAdmin(admin.ModelAdmin):
#     list_display=('id','code','name','title')
# admin.site.register(FeeParameters,FeeParametersAdmin)

# class FeeDefinitionAdmin(admin.ModelAdmin):
#     list_display=('id','country','region_code','fee_parameter','fee_category','programme_semester')
# admin.site.register(FeeDefinition,FeeDefinitionAdmin)

# class CollegeAdmin(admin.ModelAdmin):
#     list_display=('id','code','name','category','district')
# admin.site.register(College,CollegeAdmin)

# class CollegeDepartmentAdmin(admin.ModelAdmin):
#     list_display=('id','college','department')
# admin.site.register(CollegeDepartment,CollegeDepartmentAdmin)

# class UniversityFacultyDepartmentAdmin(admin.ModelAdmin):
#     list_display=('id','faculty','department')
# admin.site.register(UniversityFacultyDepartment,UniversityFacultyDepartmentAdmin)

# class UniversitySchoolDepartmentAdmin(admin.ModelAdmin):
#     list_display=('id','school','department')
# admin.site.register(UniversitySchoolDepartment,UniversitySchoolDepartmentAdmin)



# class UniversityDepartmentProgrammeAdmin(admin.ModelAdmin):
#     list_display=('id','programme_course_semester','department')
# admin.site.register(UniversityDepartmentProgramme,UniversityDepartmentProgrammeAdmin)

# class UserProfilesAdmin(admin.ModelAdmin):
#     list_display=('id','user','full_name','mobile_phone')
# admin.site.register(UserProfiles,UserProfilesAdmin)

# class UserAddressAdmin(admin.ModelAdmin):
#     list_display=('id','user_profile','address_type','district','city_name')
# admin.site.register(UserAddress,UserAddressAdmin)

# class UserQualificationIssueAuthorityAdmin(admin.ModelAdmin):
#     list_display=('id','authority_code','authority_name')
# admin.site.register(UserQualificationIssueAuthority,UserQualificationIssueAuthorityAdmin)

# class StudentBaseAdmin(admin.ModelAdmin):
#     list_display=('id','user','pin_number','fee_concession_status')
# admin.site.register(StudentBase,StudentBaseAdmin)

# class ExamCalendarAdmin(admin.ModelAdmin):
#     list_display=('id','calendar_code','calendar_name','academic_year')
# admin.site.register(ExamCalendar,ExamCalendarAdmin)


# class ExamCalendarGroupAdmin(admin.ModelAdmin):
#     list_display=('id','calendar','calendar_heading','programme_group','programme_type')
# admin.site.register(ExamCalendarGroup,ExamCalendarGroupAdmin)

# class ExamCalendarPartAdmin(admin.ModelAdmin):
#     list_display=('id','calendar_part_code','calendar_part_name','calendar_group','programme')
# admin.site.register(ExamCalendarPart,ExamCalendarPartAdmin)

# class ExamCalendarDataAdmin(admin.ModelAdmin):
#     list_display=('id','calendar_part','activity','duration_type')
# admin.site.register(ExamCalendarData,ExamCalendarDataAdmin)

# class ExamNotificationAdmin(admin.ModelAdmin):
#     list_display=('id','notification_title','notification_order_number')
# admin.site.register(ExamNotification,ExamNotificationAdmin)

# class CollegeAddressAdmin(admin.ModelAdmin):
#     list_display=('id','user','college','department','address_type')
# admin.site.register(CollegeAddress,CollegeAddressAdmin)

# class AcademicCalendarAdmin(admin.ModelAdmin):
#     list_display=('id','academic_calendar_code','academic_calendar_title')
# admin.site.register(AcademicCalendar,AcademicCalendarAdmin)

# class ExaminationAdmin(admin.ModelAdmin):
#     list_display=('id','code','exam_title','exam_type','question_paper_delivery_type','season')
# admin.site.register(Examination,ExaminationAdmin)

# class ExaminationAdmissionYearAdmin(admin.ModelAdmin):
#     list_display=('id','exam','admission_year')
# admin.site.register(ExaminationAdmissionYear,ExaminationAdmissionYearAdmin)

# class ExaminationDatesAdmin(admin.ModelAdmin):
#     list_display=('id','purpose','exam','start_date','end_date')
# admin.site.register(ExaminationDates,ExaminationDatesAdmin)

# class ExaminationScheduleAdmin(admin.ModelAdmin):
#     list_display=('id','programme_semester_course','exam','start_date','end_date')
# admin.site.register(ExaminationSchedule,ExaminationScheduleAdmin)

# class UniversityRegulationParamsAdmin(admin.ModelAdmin):
#     list_display=('id','code','title')
# admin.site.register(UniversityRegulationParams,UniversityRegulationParamsAdmin)

# class UniversityRegulationSchemeProgrammeAdmin(admin.ModelAdmin):
#     list_display=('id','scheme','programme','regulation')
# admin.site.register(UniversityRegulationSchemeProgramme,UniversityRegulationSchemeProgrammeAdmin)

# # class UniversityRegulationSchemeProgrammeParamsAdmin(admin.ModelAdmin):
# #     list_display=('id','params','params_value','regulation_scheme_pgm')
# # admin.site.register(UniversityRegulationSchemeProgrammeParams,UniversityRegulationSchemeProgrammeParamsAdmin)

# class ExamCalendarProgrammeAdmin(admin.ModelAdmin):
#     list_display=('id','exam_calendar','programme','semester')
# admin.site.register(ExamCalendarProgramme,ExamCalendarProgrammeAdmin)


# class CalendarProgrammeActivityAdmin(admin.ModelAdmin):
#     list_display=('id','calendar_programme','calendar_activity')
# admin.site.register(CalendarProgrammeActivity,CalendarProgrammeActivityAdmin)

