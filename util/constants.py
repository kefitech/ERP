import base64
import logging
import traceback

import requests
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from django.http import HttpResponse  # witten httpresponse
from rest_framework import status
from rest_framework.response import Response

from util.loggings import *

logger = logging.getLogger(__name__)

# HTTP_200_OK
# HTTP_201_CREATED
# HTTP_202_ACCEPTED
# HTTP_203_NON_AUTHORITATIVE_INFORMATION
# HTTP_204_NO_CONTENT
# HTTP_205_RESET_CONTENT
# HTTP_206_PARTIAL_CONTENT
# HTTP_207_MULTI_STATUS
# HTTP_208_ALREADY_REPORTED
# HTTP_226_IM_USED


# ================Error MSG=================================
BAD_GATEWAY = "Sorry! something went wrong"
CODE_EXISTS = "Sorry! COURSE CODE IS ALREADY EXISTS"


# ================Erro Code=================================
BAD_GATEWAY_ERROR_CODE = 1002
RIVER_ERROR_CODE = 1003
# ==========================================================

# =================Error for validation====================================

VALIDATION_ERROR_CODE = 1200
INTEGRITY_ERROR_CODE = 1400


#procedure_db='database_uat.ini'
#procedure_db='database_uat2.ini'
# procedure_db='database_staging.ini'
#procedure_db='database_qa.ini'
procedure_db = "database_prod.ini"

# =========================================================================
base_url = "https://examerp.keralauniversity.ac.in"

base_url_portal = "https://slcm.keralauniversity.ac.in/"
# =======================Error code for university========================

UNIV_DEPT_NOT_FOUND_ERROR_CODE = 1010

# ============================================================================

# ========================Error code for faculty =============================

FEC_NOT_FOUND_ERROR_CODE = 1011

FEC_DEPT_NOT_FOUND_ERROR_CODE = 1012

# ===========================================================================

# ========================Error code for school===============================

SCH_NOT_FOUND_ERROR_CODE = 1013

SCH_DEPT_NOT_FOUND_ERROR_CODE = 1014


# ============================================================================


# ========================Error code for Exam Calendar=====================================

EXAM_CAL_NOT_FOUND_ERROR_CODE = 1015
# ==========================================================================

# =======================States============================

STATE_ACTIVE = 1

ACTIVE_STATE = 1

PENDING_STATE = 2

VERIFIED_STATE = 41

APPROVED_STATE = 3

REVERT_STATE = 4

DELETE_STATE = 5

CANCEL_STATE = 6

EXAM_COMPLETED = 7

LECTURE_APPROVED = 8

HOD_APPROVED = 9

PRINCIPAL_APPROVED = 10

EXAM_CENTRE_ALLOCATED_STATE = 11

HALLTICKET_GENERATE_STATE = 12

HALLTICKET_PUBLISH_STATE = 13

INACTIVE_STATE = 14

CONDONATION_STATE = 15

ELIGIBILE_STATE = 16

INELIGIBLE_STATE = 17

CANCELLATION_BY_STUDENT = 69

CANCELLATION_DUE_TO_READMISSION=70


SMP_STATE = 26
SPECIAL_EXAM = 78

COMPLETED_STATE = 18

HALLTICKET_WITHHELD_STATE = 19

EXAM_RESCHEDULED_STATE = 20

EXAM_DATE_EXTENDED_STATE = 21

EXAM_PUBLISH_DATE = 5

EXAM_DATE_WITH_PENALTY_PURPOSE = "Exam Registration-with-penalty"
EXAM_DATE_WITH_SUPER_FINE_PURPOSE = "Exam Registration-with super fine"

DELETE = "DELETE"
COMPLETED = "COMPLETED"
EXAM_COMPLETED_STATUS = "EXAM COMPLETED"

PRESENT_STATE = 24

ABSENT_STATE = 25

SMP_STATE = 26

GENERATED = 27

RESULT_GENERATED = 45

MODERATION_COMPLETED = 46

MODERATION_IN_PROGRESS = 44

HEARING_SHEDULED = 29

SECOND_HEARING = 30

NOT_ATTENDED = 31

ALLOCATED = 32

RECEIVED = 33

DISTRIBUTED = 34

REJECTED = 35

EVALUATED = 36

DELIVERED_TO_CAMP = 37
DELIVERED_UNIVERSITY=39
COLLECTED=38
SUCCESS_STATE = 22
FAILED_STATE = 23

BUNDLE_HOLD =  43

PASSED = 48

FAILED = 47

FAIL = 49 
CASUPPREGISTRATION = 79
NOTIONALREGISTRATION = 74
UGCONSOLIDATED_ORIGINAL=103
CONSOLIDATED_ORIGINAL = 100
CSS_CONSOLIDATED = 103
RESULT_PUBLISHED=54
PERCENTAGE_CERTIFICATE = 102
PROVISIONAL_RANK_LIST_GENERATED = 82
MEMO_GENERATED_STATE = 58

SCRUTINY_MARK_CHANGE = 59

SCRUTINY_MARK_NO_CHANGE = 60

REVALUATION_MARK_CHANGE = 59

REVALUATION_MARK_NO_CHANGE = 60
REVALUATION_APPLICATION = "02"
REVALUATION_APPLICATIONID = 2

CLOSED = 61
PROCESSING=63
ACTIVE_AND_CLOSED=[1,61]
EXAM_CANCEL=[69,70,65,5]
SUBMITTED=65
ACCEPTED = 62
SUBMITTED =63
DISPATCHED = 64

RESULT_HOLD = 73

SCRUTINY_REVERT=83

CORE_ELECTIVE_PRACTICAL=[24,25]

COURSE_TYPE_DISSERTATION = 7

CAMP_FETCH_MSG="camp fetched successfully"
APPROVE_SUCCS_MSG="approved successfully"
SO_APPROVED = "SO APPROVED"
CE_APPROVED = "CE APPROVED"
PVC_APPROVED = "PVC APPROVED"

PASS_STATE = "PASS"
FAIL_STATE = "FAIL"


EXAM_TYPE_REGULAR = "101"
EXAM_TYPE_SUPPLEMENTARY = "103"
EXAM_TYPE_IMPROVEMENT = "102"
EXAM_TYPE_NOTIONAL="104"

# ==========================================================
# User Management Module
USER_REG_MSG = "User Registration Successfully completed"

STUDENT_LIST_FETCH_MSG = "Student List Fetched Succesfully"

EMAIL_EXIST_MSG = "Email already exist"

EMAIL_NOTEXIST_MSG = "Email doesnot exist"

MOBILE_EXIST_MSG = "Mobile No already exist"

MOBILE_NOTEXIST_MSG = "Mobile No does not exist"

EMP_EXIST_MSG = "Employee ID already exist"

EMP_NOTEXIST_MSG = "Employee ID does not exist"
# staff registration

STAFF_REG_ADD_MSG = "Staff successfully added"

STAFF_REG_FETCH_MSG = "Staff successfully fetched"

STAFF_REG_EXIT_MSG = "Staff already exit"

# Staff list

STAFF_REG_FETCH_MSG = "Staff successfully fetched"

STAFF_REG_EXIT_MSG = "Staff already exists"

STAFF_DELETE_MSG = "Staff successfully deleted"

STAFF_EDIT_MSG = "Staff successfully updated"

STAFF_DEACTIVATE_MSG = "Staff successfully deactivated"

# email validation

EMAIL_EXIT_MSG = "Email Already Exists"

EMAIL_NOTEXIT_MSG = "Email doesnot exist"

# campschedule date extension
EXTEND_SUCCESS_MSG="Date Extented Successfully"
PUSH_DOWN_MSG="Push Down To The Lecture Level"
# student list

STUDENT_LIST_FETCH_MSG = "Student list feteched successfully"

STUDENT_LIST_FETCH_FAILED="Student list fetch unsuccessful"

STUDENT_FETCH_MSG = "Student fetched successfully"

STUDENT_FETCH_FAILED = "Student fetch unsuccessful"

STUDENT_NOT_FOUND = "Student was not found"

STUD_EDIT_MSG = "Student details updated successfully"

STUD_DELETE_MSG = "Student Deleted Successfully"

STUD_DEACTIVATE_MSG = "Student Deactivated Successfully"

EXAM_CENTRE_PRIORITY = 1

EXAM_CENTRE_ALLOCATE = "Allocated"

EXAM_CENTRE_NOT_ALLOCATE = "Not available"

EXAM_CENTRE_ALLOCATE_CHANGED = "Deleted"
CAMP_SCHEDULE_APPROVE_SUCCESS_MSG = "Camp Schedule Allocation Successfull"
CAMP_SCHEDULE_EXAM_APPROVE_SUCCESS_MSG = (
    "Camp Schedule Exam Approved Successfully"
)
CAMP_SCHEDULE_EXAM_APPROVE_FAIL_MSG = "Camp Schedule Exam Already Approved"
SUBCAMP_FETCH_SUCCESS_MSG = "Sub Camp Fetch Successfull"
CHAIRMAN_ALLOCATION_SUCCESS_MSG = "Chairman Allocation Successfull"
CHAIRMAN_ALLOCATION_COURSEWISE_SUCCESS_MSG = (
    "Chairman Allocation Coursewise Successfull"
)
DISTRICT_SUCCESS_MSG = "District Fetch Successfull"
COLLEGE_SUCCESS_MSG = "College Fetch Successfull"
TCHR_UNMATCH_MSG="The teacher not belongs to this college"
# ==================User management ========================================================#

# User Login Msg

USR_LOGIN_SUCCESS_MSG = "User successfully logged in"

USR_LOGIN_FAILURE_MSG = (
    "You have entered wrong username or password.Please try again"
)

USR_LOGOUT_SUCCESS_MSG = "User successfully logged out"

USR_LOGOUT_FAILURE_MSG = "Logout Failed"

USR_PASSWORD_UPDATE_SUCCESS_MSG = "Password changed successfully"

USR_PASSWORD_UPDATE_FAILURE_MSG = (
    "Sorry, but we are having trouble to update the password"
)

USR_PASSWORD_RESET_SUCCESS_MSG = "Your password has been reset successfully"

USR_PASSWORD_RESET_FAILURE_MSG = (
    "Sorry, but we are having trouble to reset password"
)

USR_NOT_FOUND = "Sorry, there is no such user exist"

USR_CAPTCHA_VALID = "Access code matched"

USR_CAPTCHA_INVALID = "Access code does not match or expired"

USR_NOT_FOUND = "User not found"

FETCH_SUCCESS_MSG = "Successfully fetched"

FETCH_FAIL_MSG = "Failed to fetch"

EXAMREG_TEACHER_APPROVAL_SUCCESS_MSG = "Successfully approved"

EMAIL_SENT_SUCCESS_MSG = "We have sent you a link to reset your password"

EMAIL_SENT_FAILURE_MSG = "Sorry! Invalid Mail Id"

USR_EMAIL_VALID_CHECK = "Please enter a valid email address"

USR_EMAIL_TOKEN_CHECK_FAILURE_MSG = (
    "Token is not valid, please request a new one"
)

USR_EMAIL_TOKEN_CHECK_SUCCESS_MSG = "Credentials are valid"

USR_SESSION_CREATED = "Session Created"

USR_PASSWORD_RESET_FAILED_MSG = "Password reset failed"

USR_ACCESS_DENIED = "Access denied"

APPROVAL_SUCCESS_MSG = "Examiners_pool Approval Successfull"
PASSWORD_SUCCSS_MSG="Password Reset Successfully"
COORDINATOR_SUCCSS_MSG="coordinator chairman added successfully"
ZONAL_SUCCSS_MSG="zonal chaiman added successfully"
EXT_SUCCSS_MSG="External examiner added successfully"
EXAMINER_DELETED_MESSAGE="External examiner deleted successfully"

# ================================Groups===========================================#
STUDENT = "Student"

TEACHER = "Teacher"

HEAD_OF_THE_DEPARTMENT = "Head of the Department"

LECTURE = "Lecture"

PRINCIPAL = "Principal"

CHIEF_SUPERENTENDANT = "Chief Suprentendant"

TEACHER_ID = 3

HEAD_OF_DEPARTMENT_ID = 5

LECTURE_ID = 6

PRINCIPAL_ID = 2
ADDITIONAL_EXAMINER_ID = 28
CHIEF_SUPERENTENDANT_ID = 4
CHIEF_EXAMINER = 27
CHIEF_EXAMINER_ID = 27
SECTION_OFFICER = 10
CONTROLLER_OF_EXAMINER = 20
SECTION_OFFICER_DATACELL = 35
SECTION_OFFICER_M_AND_C = 29
SECTION_OFFICER_M_AND_C_III = 32
SECTION_OFFICER_Tabulation = 31
SECTION_OFFICER_REVALUATION = "Section Officer (Revaluation)"
SECTION_OFFICER_PRINTING = "Section Officer(SLCM)"
# =====================================================================================#
# ==============================Fetch ==========================================#
FETCH_SUCCESS_MSG = "Successfully fetched the details"

FETCH_FAIL_MSG = "Sorry, but we are having trouble to fetch details"
# =============================================================================#

# staff registration

STAFF_REG_ADD_MSG = "Staff successfully added"

STAFF_REG_FETCH_MSG = "Staff successfully fetched"

STAFF_REG_EXIT_MSG = "Staff already exit"

# student list

STUDENT_LIST_FETCH_MSG = "Student list feteched successfully"

STUDENT_FETCH_MSG = "Student fetched successfully"

# Email

EMAIL_CONTENT_MSG = "We are happy to inform you that a profile has been created in the Kerela university examination system.Kindly update your profile with the given link. The username and password are given below."


# ============================================================================================#

# ===============Pagination Link============================
NEXT_LINK = "next"


PREV_LINK = "previous"

INTERNAL_TEACHER = 1
EXTERNAL_TEACHER = 2

# ==============Academic Management===================================

# Program Type Master Msg

PRGTYPE_SUCCESS_ADD_MSG = "program type added sucessfully"

PRGCAT_SUCCESS_ADD_MSG = "program catogery added sucesfully"

PRG_SUCCESS_ADD_MSG = "program  added sucesfully"


PRGDUR_SUCCESS_ADD_MSG = "program duration added sucessfully"

PRGDUR_ALREADY_EXIST = "program duration already exists"

PRGCAT_ALREADY_EXIST = "program catogery already exists"

PRG_ALREADY_EXIST = "program  already exists"

PRGTYPE_ALREADY_EXIST = "program type already exists"

PRGCL_ALREADY_EXIST = "program class already exists"


PRGGRP_ALREADY_MSG = "program group already exists"

PRGGRP_SUCCESS_ADD_MSG = "program group added sucessfully"

PRGTYPE_SUCCESS_FETCH_MSG = "program type fetched sucessfully"
# ===========================================================
# course type messages
COURSE_TYPE_FETCH_SUCcESS_MSG = "Course type sucessfully fetched"

COURSE_TYPE_NOT_FOUND = "Course type not found"

COURSE_TYPE_UPDATE_SUCCESS_MSG = "Course type  updated sucessfully"

COURSE_TYPE_ADD_SUCcESS_MSG = "Course type added sucessfully"

COURSE_TYPE_DEL_MSG = "Course type deleted"

COURSE_TYPE_ALREADY_MSG = "Course type already exists"
PROGRAMME_COURSE_MAPPING = "Programme Course Mapped Successfully"

# course type message
COURSE_FETCH_SUCcESS_MSG = "Course sucessfully fetched"

COURSE_NOT_FOUND = "Course not found"

COURSE_UPDATE_SUCCESS_MSG = "Course updated sucessfully"

COURSE_ADD_SUCcESS_MSG = "Course added sucessfully"

COURSE_STATUS_SUCcESS_MSG = "Course status changed sucessfully"

COURSE_DEL_MSG = "Course deleted"

COURSE_ALREADY_MSG = "Course already exists"


COURSE_NOT_FOUND_ERROR_CODE = 1011
# ===========================================================


# University Constants

UNIVERSITY_DEPARTMENT_CODE = "universityDepartmentCode"

# ----------------------------------------------------
# University Master Msg

UNIV_SUCCESS_ADD_MSG = "University successfully added"

UNIV_FETCH_SUCCESS_MSG = "University successfully fetched"

UNIV_UPDATE_SUCCESS_MSG = "University successfully updated"

UNIV_DELETE_MSG = "University  successfully deleted"

UNIV_NOT_FOUND = "University not found"


# Department Msg
DEPT_SUCCESS_ADD_MSG = "Department successfully added"

DEPTS_FETCH_SUCCESS_MSG = "Departments successfully fetched"

DEPT_FETCH_SUCCESS_MSG = "Department successfully fetched"

DEPT_UPDATE_SUCCESS_MSG = "Department successfully updated"

DEPT_DELETE_MSG = "Department  successfully deleted"

DEPT_NOT_FOUND = "Department not found"

DEPT_EXIT_MSG = "Department already exists"

# Faculty Master Msg

FEC_SUCCESS_ADD_MSG = "Faculty successfully added"

FEC_FETCH_SUCCESS_MSG = "Faculty successfully fetched"

FEC_UPDATE_SUCCESS_MSG = "Faculty successfully updated"

FEC_DELETE_MSG = "Faculty successfully deleted"

FEC_NOT_FOUND = "Faculty not found"

FEC_EXIT_MSG = "Faculty already exists"


# Faculty Department Msg

FEC_DEPT_SUCCESS_ADD_MSG = "Faculty Department successfully added"

FEC_DEPT_FETCH_SUCCESS_MSG = "Faculty Departments successfully fetched"

FEC_DEPT_UPDATE_SUCCESS_MSG = "Faculty Department successfully updated"

FEC_DEPT_DELETE_MSG = "Faculty Department  successfully deleted"

FEC_DEPT_NOT_FOUND = "Faculty Department not found"

FEC_DEPT_EXIT_MSG = "Faculty department already exists"

# School Master Msg

SCH_SUCCESS_ADD_MSG = "School successfully added"

SCH_FETCH_SUCCESS_MSG = "School successfully fetched"

SCH_UPDATE_SUCCESS_MSG = "School successfully updated"

SCH_DELETE_MSG = "School  successfully deleted"

SCH_NOT_FOUND = "School not found"


SCH_EXIT_MSG = "School already exists"

# School Department  Msg

SCH_DEPT_SUCCESS_ADD_MSG = "School department successfully added"

SCH_DEPT_FETCH_SUCCESS_MSG = "School department  successfully fetched"

SCH_DEPT_UPDATE_SUCCESS_MSG = "School department successfully updated"

SCH_DEPT_DELETE_MSG = "School department successfully deleted"

SCH_DEPT_NOT_FOUND = "School department not found"


SCH_DEPT_EXIT_MSG = "School department already exists"


# =============================================================================

# =========================Pre-Examination=====================================

# Exam Calendar msg

EXAM_CAL_SUCCESS_ADD_MSG = "Exam calendar successfully added"

EXAM_CAL_FETCH_SUCCESS_SUCCESS_MSG = "Exam calendar successfully fetched"

EXAM_CAL_UPDATE_SUCCESS_MSG = "Exam calendar successfully updated"

EXAM_CAL_DELETE_MSG = "Exam calendar successfully deleted"

EXAM_CAL_NOT_FOUND = "Exam calendar not found"

EXAM_CAL_APPD_MSG = "Exam calendar approved successfully"


# Condonation msg


PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG = (
    "Programme Category  sucessfully fetched"
)

PROGRAMME_FETCH_SUCCESS_MSG = "Programme  sucessfully fetched"

COLLEGE_FETCH_SUCCESS_MSG = "College  sucessfully fetched"

SEMESTER_FETCH_SUCCESS_MSG = "Semester  sucessfully fetched"

EXAM_FETCH_SUCCESS_MSG = "Exam  sucessfully fetched"

YEAR_FETCH_SUCCESS_MSG = "Year  sucessfully fetched"

STUDENT_FETCH_SUCCESS_MSG = "Student  sucessfully fetched"

# ==============================================================================
# ==========================Questionpaper=============================
APPROVE = "APPROVE"
QUESTION_PAPER_APPROVED_SUCCESS_MSG = "Question paper approved Sucessfully"
QUESTION_PAPER_DELETED = "Question paper deleted Sucessfully"


# =================================Camp management =================================

# Camp management Constants
ACTIVE = "ACTIVE"
VERIFIED = "VERIFIED"
NONE = "None"
REVERT = "REVERT"
APPROVED = "APPROVE"
PENDING = "PENDING"
TRUE = "true"
FALSE = "false"
ZERO = "0"
NOTAVAILABLE = "Not Available"
CAMP_OFFICER = "Administrative Officer"
CAMP_ASSISTANT = "Camp Assistant"
PERMANENT = "Permanent"

UG_PGM = 3
PG_PGM = 4
OTHER = 5

UG_PGM_TITLE = "UG"
PG_PGM_TITLE = "PG"

PGM_TYPE_CODE_NEW_GEN = "16"
PGM_TYPE_CODE_PG_REG = "20"

PGM_CLASS_CODE_MBA = "205"
PGM_CLASS_CODE_MCA = "306"
PGM_CLASS_CODE_MPES = 18

CAMP_MASTER_SUCCESS_ADD_MSG = "Camp successfully added"

CAMP_MASTER_FETCH_SUCCESS_MSG = "Camp successfully fetched"

CAMP_MASTER_UPDATE_SUCCESS_MSG = "Camp successfully updated"

CAMP_MASTER_DELETE_MSG = "Camp successfully deleted"

CAMP_MASTER_NOT_FOUND = "Camp not found"

CAMP_MASTER_EXISTS = "Camp already exists"

CAMP_MASTER_APPROVEL_SUCCESS_MSG = "Camp successfully approved"

CAMP_MASTER_REVERT_SUCCESS_MSG = "Camp successfully reverted"

# ==============================================================================


# =================================Camp mobile api starts=================================flag

EMAIL_NOT_REGISTERED = (
    "Unable to send OTP , email id not registered for this user"
)

MFA_FAILURE_MSG = "Invalid OTP"

MFA_SUCCESS_MSG = "MFA  verification completed successfully"

USER_NAME_REQUIRED_MSG = "User name required"

USER_PASSWORD_REQUIRED_MSG = "Password required"

INVALID_USER_MSG = "Invalid USER"

INVALID_PASSWORD_MSG = "You have entered wrong password"

INTERNAL_SERVER_ERROR = "Internal server error"

CAMP_DETAILS_FETCH_SUCCESS_MSG = " Camp details fetched successfully "

CAMP_BUNDLE_DETAILS_FETCH_SUCCESS_MSG = "Bundle details fetched successfully"

UNABLE_TO_APPROVE = "Unable to approve"

UNABLE_TO_REJECT = "Unable to reject"

CAMP_BUNDLE_DETAILS_APPROVE_SUCCESS_MSG = (
    "You have successfully recieved the bundle"
)

CAMP_BUNDLE_DETAILS_REJECT_SUCCESS_MSG = (
    "You have successfully update the rejection reason"
)


CANDIDATE_DETAILS_SUCCESS_MSG = "candidate details fetched successfully "

QP_CODE_CAMP_SUCCESS_MSG = "QP code fetched successfully "

CAMP_INVALID = "Please enter a valid camp id"

CAMP_NO_DATA = "Details not found for this camp"

QP_INVALID = "Qp Id invalid"

EXAMINER_DETAILS_EMPTY_MSG = "Examiner details empty"

EXAMINER_FETCH_SUCCESS_MSG = "Additonal examiners list fetched successfully "

# =================================Camp mobile api end  ==================================

# ===================================Answer Sheet Print View=====================================
ANSWER_SHEET_PRINT_SUCCESS_MSG = (
    "Answer Sheet Printing Successfully Completed."
)
ANSWER_SHEET_PRINT_FAILURE_MSG = "Answer Sheet Printing Failed."
ANSWER_SHEET_BUNDLE_SUCCESS_MSG = (
    "Answer Sheet Bundle Allocation Successfully Completed."
)
ANSWER_SHEET_INVALID_SEQUENCE_NUMBER_MSG = (
    "Invalid Sequence Number, Please try again."
)

# =====================================Attendence upload extend end date=============================
ENDDATE_SUCCESS_EXTENDED = (
    "Last date for attendance entry has been extended successfully"
)
CA_DATE_EXTENDED = "Last date for ca mark entry has been extended successfully"
# ==================================================================================================

# =================================Sub Camp management =================================

# Sub Camp Constants

SUB_CAMP_MASTER_SUCCESS_ADD_MSG = "Sub Camp successfully added"

SUB_CAMP_MASTER_FETCH_SUCCESS_MSG = "Sub Camp successfully fetched"

SUB_CAMP_MASTER_UPDATE_SUCCESS_MSG = "Sub Camp successfully updated"

SUB_CAMP_MASTER_DELETE_MSG = "Sub Camp successfully deleted"

SUB_CAMP_MASTER_NOT_FOUND = "Sub Camp not found"

SUB_CAMP_MASTER_EXISTS = "Sub Camp already exists"

SUB_CAMP_MASTER_APPROVEL_SUCCESS_MSG = "Sub Camp successfully approved"

ALREADY_RECIEVED_MSG = "Bundle already received"

ALREADY_REJECTED_MSG = "Bundle already rejected"

ANSWER_SHEET_REPORT_SUCCESS_MSG = (
    "Answer sheet evaluation report fetched successfully"
)

EXAMINER_INVALID = "Enter a valid examiner "

SUB_CAMP_MASTER_REVERT_SUCCESS_MSG = "Sub Camp successfully reverted"

# ==============================================================================


# Camp type master management Constants

CAMP_TYPE_MASTER_SUCCESS_ADD_MSG = "Camp type successfully added"

CAMP_TYPE_MASTER_FETCH_SUCCESS_MSG = "Camp type successfully fetched"

CAMP_TYPE_MASTER_UPDATE_SUCCESS_MSG = "Camp type successfully updated"

CAMP_TYPE_MASTER_DELETE_MSG = "Camp type successfully deleted"

CAMP_TYPE_MASTER_NOT_FOUND = "Camp type not found"

CAMP_TYPE_MASTER_EXISTS = "Camp type already exists"

# ==============================================================================


# Camp Schedule management Constants

CAMP_SCHEDULE_SUCCESS_ADD_MSG = "Camp scheduled successfully "

CAMP_SCHEDULE_FETCH_SUCCESS_MSG = "Camp schedule successfully fetched"

CAMP_SCHEDULE_UPDATE_SUCCESS_MSG = "Camp schedule successfully updated"

CAMP_SCHEDULE_DELETE_MSG = "Scheduled camp successfully deleted"

CAMP_SCHEDULE_NOT_FOUND = "Camp schedule not found"

CAMP_SCHEDULE_EXISTS = "Camp schedule already exists"

CAMP_SCHEDULE_DATE_FETCH_SUCCESS_MSG = "Successfully fetched"

CAMPSCHEDULE_APPROVEL_SUCCESS_MSG = "Camp schedule successfully approved"

CAMPSCHEDULE_REVERT_SUCCESS_MSG = "Camp schedule successfully reverted"

LANGUAGE_COURSE = "Language Course"
FOUNDATION_COURSE = "Foundation Course"
COMPLEMENTARY_COURSE = "Complementary Course"
CORE_COURSE = "Core Course "
OPEN_COURSE = "Open Course"
ELECTIVE_COURSE = "Elective Course"
CORE_COUSE_PG = "Core Course - PG"
DISCIPLINE_SPECIFIC_ELECTIVE_PG = "Discipline Specific Elective - PG"
GENERIC_COURSE_PG = "Generic Course - PG"
ADDITIONAL_LANGUAGE = "Additional Language"
CORE_COURSE_PART_I = "Core Course - Part I"
CORE_COURSE_PART_II = "Core Course - Part II"
FOUNDATION_COURSE_PART_I = "Foundation Course - Part I"

# ==============================================================================

# Chairman Allocation constant

CHAIRMAN = "Chairman"

CHAIRMAN_ALLOCATION_UPDATE_SUCCESS_MSG = (
    "Chairman allocation successfully updated"
)

CHAIRMAN_ALLOCATION_FETCH_SUCCESS_MSG = (
    "Chairman role allocation successfully fetched"
)

CHAIRMAN_ALLOCATION_DELETE_MSG = (
    "Chairman role allocation successfully deleted"
)

CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND = "Chairman not found"

CHAIRMAN_ROLL_ALLOCATION_SUCCESS_ADD_MSG = (
    "Chairman allocation  successfully added"
)

CHAIRMAN_ROLL_ALLOCATION_EXISTS = "Chairman allocation  already exists"

CHAIRMAN_FETCH_SUCCESS_MSG = "Chairman successfully fetched"

PGRM_LIST_FETCH_SUCCESS_MSG = "Program successfully fetched"

PRGM_NOT_FOUND = "There is no program exists"

COURSE_FETCH_SUCCESS_MSG = "Course successfully fethced"

COURSE_NOT_FOUND = "Course not found"

CAMP_FETCH_SUCCESS_MSG = "Camp successfully fethced"
OPDETAIL_MSG="op details updated successfully"

# ==============================================================================

# Deputy Chairman constant

INTERNALMARK_UPDATE="Internal Mark Updated Successfully"
DEPUTY_CHAIRMAN = "Deputy Chairman"

DEPUTY_CHAIRMAN_FETCH_SUCCESS_MSG = "Deputy chairman successfully fetched"

DEPUTY_CHAIRMAN_ROLE_ALLOCATION_NOT_FOUND = "Deputy chairman not found"

DEPUTY_CHAIRMAN_ALLOCATION_SUCCESS_ADD_MSG = (
    "Deputy Chairman added successfully"
)

DEPUTY_CHAIRMAN_ALLOCATION_UPDATE_SUCCESS_MSG = (
    "Deputy chairman updated successfully "
)

DEPUTY_CHAIRMAN_ROLE_ALLOCATION_EXISTS = "Deputy chairman already exists"

DEPUTY_CHAIRMAN_DELETE_MSG = "Deputy chairman successfully deleted"

DEPUTY_CHAIRMAN_UPDATE_SUCCESS_MSG = "Deputy chairman successfully updated"

DEPUTY_CHAIRMAN_APPROVEL_SUCCESS_MSG = "Deputy chairman successfully approved"

DEPUTY_CHAIRMAN_REVERT_SUCCESS_MSG = "Deputy chairman successfully reverted"
# ==============================================================================

# Camp Official Allocation Constant


CAMP_OFFICIALS_ALLOCATION_FETCH_SUCCESS_MSG = (
    "Camp official successfully fetched"
)

CAMP_OFFICIALS_ALLOCATION_SUCCESS_ADD_MSG = (
    "Camp Official allocation successfully completed"
)

CAMP_OFFICALS_ALLOCATION_EXISTS = "Camp official  already exists"

CAMP_OFFICALS_ALLOCATION_SUCCESS_MSG = "Camp officials successfully fetched"

CAMP_OFFICIAL_ALLOCATION_UPDATE_SUCCESS_MSG = (
    "Camp officials successfully updated"
)

CAMPOFFICIAL_ALLOCATION__FETCH_SUCCESS_MSG = (
    "Camp officials successfully fetched"
)

CAMPOFFICIAL_ALLOCATION_DELETE_MSG = "Camp officials successfully deleted"

CAMPOFFICIAL_ROLE_ALLOCATION_NOT_FOUND = "Camp official not found"

CAMPOFFICIAL_APPROVEL_SUCCESS_MSG = "Camp official successfully approved"

CAMPOFFICIAL_REVERT_SUCCESS_MSG = "Camp official successfully reverted"

# ==============================================================================

# Camp Examiner Allocation Constant

CHIEF_EXAMINER = "Chief Examiner"

ADDITIONAL_EXAMINER = "Additional Examiner"


CAMP_EXAMINER_FETCH_SUCCESS_MSG = "Camp examiner successfully fetched"

CAMP_EXAMINER_ALLOCATION_SUCCESS_MSG = "Examiner allocated successfully"

CAMP_EXAMINER_ALLOCATION_EXISTS = "Camp examiner already exists"

CAMP_EXAMINER_ALLOCATION_UPDATE_SUCCESS_MSG = (
    "Camp examiner allocation successfully updated"
)

CAMP_EXAMINER_ALLOCATION_DELETE_MSG = (
    "Camp examiner allocation successfully deleted"
)

CAMP_EXAMINER_ROLE_ALLOCATION_NOT_FOUND = "Camp examiner not found"

CAMP_EXAMINER_APPROVEL_SUCCESS_MSG = "Camp examiner successfully approved"

CAMP_EXAMINER_REVERT_SUCCESS_MSG = "Camp examiner successfully reverted"

EXAMINER_POOL_CREATION_SUCCESS_MSG = (
    "Examiner pool creation successfully completed."
)

EXAMINER_POOL_CREATION_PREFFERED_CAMP_ERROR_MSG = (
    "Selected Examiners Preffered Camp not found."
)
# ===================================================================================

# Examnotification msg

EXAM_NOTI_SUCESS_ADD_MSG = "Exam notification successfully added"

EXAM_NOT_MAP_SUCESS_ADD_MSG = "Exam notification mapper successfully added"

EXAM_NOTI_FETCH_SUCESS_ADD_MSG = "Exam notification fetched successfully "

EXAM_NOTIMAP_FETCH_SUCESS_ADD_MSG = "Exam notification fetched successfully "

EAXM_NOT_SUCESS_ADD_MSG = "Exam notification added successfully"

EXAM_NOTI_SUCESS_FEYCH_MSG = "Exam notification successfully fetched"

EXAM_REG_SUCESS_FETCH_MSG = "Exam registration details successfully fetched"

NOT_APP_SUCCESS_MSG = "Exam notification approved successfully"

NOT_DEL_SUCCESS_MSG = "Exam notification deleted successfully"

EXAM_NOTI_NOT_FOUND_MSG = "Exam notification not found"

EXAM_NOT_UPDATE_SUCCESS_MSG = "Exam notification successfully updated"

TEACHER_FETCH_SUCESS_MSG = "Teachers list successfully fetched"

SUP_ALL_SUCC_MSG = "Chief Superintendent successfully allocated"

SUPT_ALLO_ALREADY_MSG = "Chief Superintendent already allocated"

# ==============================================================================

# Exam configuration msg
EXAM_ADD_SUCCESS_MSG = "Exam created successfully"
EXAM_FETCH_SUCCESS_MSG = "Exam successfully fetched"
COURSE_FETCH_SUCCESS_MSG = "Courses successfully fetched"
PRGM_NOT_FOUND_MSG = "Programme not exist"
EXAM_APPROVE_SUCCESS_MSG = "Exam approved successfully"
EXAM_EXIST_MSG = "Exam already configured for this semester"
EXAM_EXIST_APPROVE_MSG = "Already an exam is approved for this semester"

# Exam Schedule Configuration msg

EXAM_SCHLD_ADD_SUCCESS_MSG = "Exam schedule created successfully"
EXAM_SCHLD_FETCH_SUCCESS_MSG = "Exam successfully fetched"
COURSE_SCHLD_FETCH_SUCCESS_MSG = "Courses successfully fetched"
EXAM_SCHLD_APPROVE_SUCCESS_MSG = "Schedule approved successfully"
EXAM_SCHLD_DELETE_SUCCESS_MSG = "Schedule deleted successfully"
EXAM_SCHLD_REVERT_SUCCESS_MSG = "Schedule reverted successfully"
EXAM_SCHLD_PAGE_LOAD_MSG = "Schedule page loaded successfully"
EXAM_WISE_PRGM_SEM = "Program and semester fetched successfully"
EXAM_SCHLD_EDIT_SUCCESS_MSG = "Schedule updated successfully"


# WITH HELD
COURSE_WITHELD_SUCCESS_MSG = "Course witheld sucessfully"
WITHELD_PRG_GROUP_FECTH = "Witheld program group fetched"
WITHELD_EXAM_FECTH = "Witheld exam fetched sucessfully"
WITHELD_PRG_FECTH = "Witheld prg fetched sucessfully"
WITHELD_SCHEME_FECTH = "Witheld Scheme fetched sucessfully"
WITHELD_SEM_FECTH = "Witheld semester fetched sucessfully"
WITHELD_CAD_DETAILS = "Witheld candidates fetched sucessfully"
WITHELD_EXMYER_FECTH = "Wiheld examyear fetched sucessfully"
WITHELD_COLLEGE_FECTH = "witheld college fetched sucessfully"

# Hallticket msg
HALLTICKET_ADD_SUCCESS_MSG = "Halltickets published successfully"
COLG_BTCH_PRGM_SUCCESS_MSG = "College Batch Progamme successfully"
HALLTICKET_FETCH_SUCCESS_MSG = "Halltickets fetched successfully"
COLLEGE_FETCH_SUCCESS_MSG = "Colleges fetched successfully"
CLG_DEPTS_FETCH_SUCCESS_MSG = "College departments fetched successfully"
EXAM_CNTR_FETCH_SUCCESS_MSG = "College center fetched successfully"
EXAM_CODE_FETCH_SUCCESS_MSG = "Exam code fetched successfully"
HALLTICKET_EXIST_MSG = "Halltickets already exist"
EXAM_REG_NOT_COMPLETED = "Please publish after exam registration completed"

EXAM_CENTRE_ALLOCATED = "Exam center allocated successfully"

HALLTICKET_GENRTD_ALLOCATED = "Hallticket generated successfully"

SCHEDULE_NOT_FOUND = "Time table not scheduled"

HALLTICKET_WITHHELD = "Hallticket Withheld successfully"
HALLTICKET_NOT_FOUND_MSG = "Halltickets not available"

HALLTICKET_WITHHELD_CMD = "Hallticket Withhelded"

SCHEDULE_APPROVAL_NOT = "Schedule approval not completed"
# Exam Reschdule
# Exam Reschdule

EXAM_RESHL_SUCCESS_MSG = "Exam re-scheduled successfully"

EXAM_RESHL_APPROVE_MSG = "Re-schduled exam approved successfully"

EXAM_REGISTRATION = 1

EXAM_WITH_SUPR_FINE = 3

EXAM_WITH_PENALITY = 4

NOTIONAL_REG = 4
# Deputy Chairman Allocation constant

PROGRAM_FETCH_SUCCESS_MSG = "Program successfully fetched"

# Question blueprint

SYLLABUS_FETCH_MSG = "syllabus list successfully fetched"

SCHEME_FETCH_MSG = "Scheme list successfully fetched"
SEMESTER_FETCH_SUCCESS_MSG = "Semester list successfully fetched"
SYLLABUS_FETCH_SUCCESS_MSG = "Syllabus list succesfully fetched"
PROGRAM_CLASS_FETCH_SUCCESS_MSG = "program calss successfully fetched"
# Smp Qrcode
STUD_DETAILS_FETCH_SUCESS_MSG = "Student details fetched successfully"
STUD_DETAILS_FETCH_FAILED_MSG = "Student details fetched  failed"
REMOVE_SUCCESS_MESSAGE="Role Removed Successfully"
ROLL_ASSIGN_SUCCESS_MSG="Role ASsign Successfully"
USER_FETCH_MSG="successfully fetch details"
# SMP File Upload
DURING_EXAMINATION = "During Examination"

FILE_UPLOAD_SUCCESS_MSG = "File uploaded successfully"

FILE_UPLOAD_FAILED_MSG = "File upload failed"

SMP_IMG_STORAGE = "pegado/media/smpimgs/"


# SMP Report

SMP_FETCH_SUCCESS_MSG = "SMP details fetched successfully"

SMP_FETCH_FAILED_MSG = "SMP details fetching failed"

# smp report web


SPM_REPORT_PAGE_LOAD_MSG = "SMP Report page loaded successfully"

CANDIDATE_CODE_ERROR = "Please enter a valid Candidate Code"

STUD_DETAIL_FETCH_SUCCESS = "Student Details fetched successfully"

SMP_REPORT_SUCCESS_MSG = "SMP reported successfully"

SMP_REPORT_FAILED = "SMP reporting failed"

# smp listing

SPM_LIST_PAGE_LOAD_MSG = "SMP List page loaded successfully"

STUD_DETAIL_EMPTY_MSG = "Smp Students empty for this examination"

HEARING_SHEDULE_SUCCESS_MSG = "Hearing date sheduled successfully"

HEARING_SHEDULE_FAIL_MSG = "Hearing date sheduling failed"

FINAL_DECISION_FAIL_MSG = "Final decision already taken for this candidate"

SPM_FINAL_DECISION_SUCCESS_MSG = "Final decision submitted successfully"

# ==============================================================================

# Payment Methods
EXAMREG_INTEGRATED_GATEWAY = "Integrated Payment Gateway"
EXAMREG_EPAYMENT_PORTAL = "Kerala University- ePayment Portal"
FEE_COCESSION_NAME = "Fee Concession"
EXAM_FEE_CONCESSON_TYP = "Fee Concession registration"
FEE_COCESSION_CODE = "103"


# ==================================QUSESTION BANK====================================

USER = "user"
GROUP = "group"
PANEL = "panel"
PANELS = "panels"
CENTERS = "centers"
PANELID = "panel_id"
USR_LIST = "usr_list"
CENTER_ID = "center_id"
DESIGN_ID = "design_id"
PENDING_STATS = "PENDING"
CENTER_LIST = "center_list"
DESIGNATIONS = "designations"
ASSIGN_LIST = "assign_list"
PANEL_DESIG = "panel_desig"
PANEL_MEMBER_LIST = "panel_member_list"
PANEL_MEMBER_ID = "panel_member_id"
INSPECTION_START_DATE = "inspection_start_date"
INSPECTION_END_DATE = "inspection_end_date"
VALIDATION_FAILS = "Validation fails."
PANEL_MEMBR_CENTR_ALLOC_SUCCESS_MSG = (
    "Panel member center allotted successfully"
)
PANEL_DESIG_FETCH_SUCCESS_MSG = "Panel designation fetched successfully "

PANEL_MEMBR_ALLOCATION_FAIL = "Already member allocated to the center"

PANEL_MEMBR_CENTR_UPDATE_SUCCESS_MSG = (
    "Panel member center successfully updated"
)

PANEL_MEMBR_CENTR_DELETE_SUCCESS_MSG = (
    "Panel member center successfully deleted"
)

CENTER_FETCH_SUCCESS_MSG = "Center successfully fethced"

PANEL_MEMBR_ALLOCATION_SUCCESS_MSG = (
    "Panel member allocation successfully completed"
)
INVALID_QRCODE = "Invalid QR code"
QUS_CONTRIBUTOR_INVITE_SUCCESS_MSG = (
    "Question contributor invited successfully"
)
QUS_CONTRIBUTOR_PROGRAMME_LIST_SUCCESS_MSG = "Programmes fetched successfully."
QUS_CONTRIBUTOR_SCHEME_SYLLABUS_LISTING_SUCCESS_MSG = (
    "Successfully listout scheme and syllabus."
)
QUS_CONTRIBUTOR_COURSE_LISTING_SUCCESS_MSG = "Successfully list out courses ."
QUS_CONTRIBUTOR_COURSE_SUBMIT_SUCCESS_MSG = (
    "Contributor courses selected successfully."
)
QUS_CONTRIBUTOR_INVITE_FAILURE_MSG = (
    "Sending invitation failed.Please try again."
)
PANEL_LIST_SUCCESS_MSG = "Successfully list out panels."
PANEL_APPROVAL_SUCCESS_MSG = "Panel list approved successfully."
PANEL_PREVIEW_SUCCESS_MSG = "Panel list viewed successfully."
SETTER_PANEL_NAME = "SETTER PANEL"
SMP_PANEL_NAME = "SMP PANEL"
GROUP_ID = 20  # assistant
PENDING_STATUS = "PENDING"
APPROVE_STATUS = "APPROVE"
COMMON_MODERATION = "Common Moderation"
SUBJECT_MODERATION = "Subject Moderation"

USER_LOGIN_SUCCESS_MSG = "Login successfully."
USER_LOGOUT_SUCCESS_MSG = "Logout successfully."
USER_PASSWORD_UPDATE_SUCCESS_MSG = "Password changed successfully."
SMP_GROUP_NAME = "SMP"
TEACHER_GROUP_NAME = "Teacher"
SMP_PROFILE_SUCCESS_MSG = "Profile fetched successfully."
ROUTE_LIST_SUCCESS_MSG = (
    "Routes and corresponding college details fetched successfully"
)
ROUTE_LIST_FAILED_MSG = (
    "Routes and corresponding college details failed to  fetch"
)
REASON_LIST_SUCCESS_MSG = "SMP reason fetched."
REASON_LIST_FAILED_MSG = "SMP reason fetched failed."
SMP_SUBMIT_SUCCESS_MSG = "SMP reason submitted successfully."
SMP_SUBMIT_FAILED_MSG = "SMP submitted failed."
SMP_FILTER_SUCCESS_MSG = "Filter details fetched successfully."
SMP_FILTER_FAILED_MSG = "Filter details fetched failed."
COLLEGE_DETAILS = "collegeDetails"
DATES = "Dates"
QUESTION_PAPER_LIST_FETCHED = "Question paper list feched Sucessfully"


PANEL_LIST = "panellist"
DESGNATION = "designation"
SEASON = "season"
GROUPDATAS = "groupdatas"
TYPEDATAS = "typedatas"
CLASSDATAS = "classdatas"
PANEL_MEMBR_EXM_CENTER = "panel_membr_exam_center"
PANEL_MEBR_LIST = "panel_membr_list"
PANEL_DETAILS = "panel_details"
PANLNAME = "panel_name"
COURSE_FETCH_SUCCESS_MSG = "Course successfully fetched."

PANEL_FETCH_SUCCESS_MSG = "Panel successfully fethced"

QUESTION_PAPER_PANEL_ADD_SUCCESS_MSG = "Panel created successfully"

SCHEME_FETCH_SUCCESS_MSG = "Scheme successfully fethced"

PREVIEW_DATA_FETCH_SUCCESS_MSG = "Preview data fetched successfully"

EDIT_DATA_FETCH_SUCCESS_MSG = "Panel edit data fetched successfully"

QUESTION_PAPER_PANEL_UPDATE_SUCCESS_MSG = "Panel updated sucessfully"

PANEL_DELETE_MSG = "Panel deleted sucessfully"

PANEL_NOT_FOUND = "Panel does not exits"

EXAM_SHEDULE_ERROR = "Exam not sheduled please shedule it "

PANEL_EXISTS = "Panel with same name already exists"

EXAM_EMPTY_MESSAGE = "Coudnt fetch exams due to mapping issue"

PANEL_VIEW_FETCH_SUCCESS_MSG = "Panel view successfully fethced"

PANEL_ROLES = [
    "SMP",
    "SMP Convenor",
    "SMP Member",
    "Question Paper Setter Chairman",
    "Question Paper Setter Member",
]

##################MODERATION########################333

MODERATION_LIST_FETCH_SUCCESS_MSG = "Moderation list fetched sucessfully"
MODERATION_VIEW_FETCH_SUCCESS_MSG = "Moderation view fetched sucessfully"
MODERATION_DEF_MODEL_FETCH_SUCCESS_MSG = (
    "Moderation defenition model fetched sucessfully"
)

MODERATION_APPORVE_SUCCESS_MSG = "Moderation approved successfully"
MODERATION_DELETE_SUCCESS_MSG = "Moderation delete successfully."

MODERATION_CANNOT_DELETE = "You cannot delete this moderaton."
# ==================================QUSESTION BANK====================================

# ==================================CD UNIT===========================================


ARTICLE_REQUEST_MSG = "Article request added sucessfully"

ARTICLE_REQUEST_FETCH_SUCCESS_MSG = "Article fetched added sucessfully"


# ===============================QN PAPER UPLOAD=======================================

SETTER_PANEL_NAME = "SETTER PANEL"

NOT_PANEL_MEMBER = "You are not allotted to any panel"

PERMISSION_DENIED = "You do not have permission to perform this task"
QN_PAPER_UPLOAD_SUCCESS_MSG = "Question paper uploaded successfully"

COURSES_FETCH_SUCCESS_MSG = "Courses successfully fetched"

UPLOAD_ERROR = "Please upload files correctly"

PREVIEW_SUCCESS = "Preview data successfully fetched"

QP_PATTERN_SYLLABUS_MSG = "Qp patten and syllabus link successfully fetched"

SYLLABUS_FETCH_MSG = "syllabus list successfully fetched"

SCHEME_FETCH_MSG = "Scheme list successfully fetched"

VALIDATION_ERRORS = "Please enter all the fields  correctly"


# ======================================================================================


# ===============================QN PAPER CODE ENTER=======================================

EXAM_DETAILS_FETCH_SUCCESS_MSG = "Exam Details successfully fetched"

QP_CODE_SUCCESS_MSG = "Question Code  successfully added"

COURSE_FETCH_SUCCESS_MSG_QPCODE = "Course Details successfully fetched"

# =========================================================================================

# ===============================CD Mobile Api=======================================#

OTP_SENT_SUCCESS_MSG = "We have sent you a OTP to reset your password"

OTP_SEND_FAILURE_MSG = "Sorry, but we are having trouble to send OTP"

USR_PASSWORD_SEND_AND_RESET_SUCCESS_MSG = "Your password has been reset successfully and new password send to your email"

USR_OTP_INVALID = "OTP does not match"

USR_OLD_PASSWORD_FAILURE_MSG = (
    "You have entered wrong old password.Please try again"
)

MESSENGER = "Messenger"

CD_PROFILE_SUCCESS_MSG = "Profile fetched successfully."

# Bundle Generation
BUNDLE_FETCH_SUCCESS_MSG = "Bundle Fetched Successfully"
BUNDLE_NOT_FOUND_MSG = "Bundle Not Found"
BUNDLE_ALLOCATED_MSG = "Bundle allocated successfully"

BUNDLE_COLLECTED = "COLLECTED"
BUNDLE_GENERATED = "GENERATED"


BUNDLE_CANCEL_SUCCESS="Bundle Cancelled Successfully"
# plvf mark
PLVFMARK_ALREDAY_ADD_MSG = "Project mark already entered"
PLVFMARK_ADD_SUCCESS_MSG = "Project mark successfully added"
PLVF_APPROVE_SUCCESS_MSG = "Project mark approved succesfully"
PLVFMARK_ALREDAY_APPROVED = "Project mark already approved"
ASO_NOT_APPROVED = "ASO not published"
HOD_NOT_APPROVED = "HOD not approved"
PROJ_UPLOAD_DATE_EXT = "Project Upload Rejected"

PLVF_ADDITNL_TYPE_CODE_INTERNSHIP = '100'
PLVF_ADDITNL_TYPE_CODE_PROJECT_VIVA  = '101'

# =================================== semester registration ===============================================
SEMREG_ADD_SUCCESS_MSG = "Semester registration succesfully scheduled"
SEMREG_EDIT_SUCCESS_MSG = "Semester registration schedule successfully edited"
SEMREG_DELETE_SUCCESS_MSG = (
    "Semester registration schedule successfully deleted"
)
SEMREG_APPROVE_SUCCESS_MSG = (
    "Semester registration schedule approved successfully"
)
SEMREG_REVERT_SUCCESS_MSG = "Semester registration successfully reverted"

# ==================User Profile================================

STAFF_FETCH_MSG = "Staff fetched successfully"

EXAM_DURATION_CODE = 111

NOTATIONAL_REGISTRATION = 4


ESA_PASS_MINIMUM_CODE = 112

MAX_CA_COURSE_PARAM_CODE=110 # 107(old) changed to 110

MAX_ESA_COURSE_PARAM_CODE=109 # 108(old) changed to 109

VIVA_PASS_MIN = 117

MAX_VIVA_MARK = 118
# ==========================================================================
QUEST_BLUE_NOT_GENERATE = "Question paper blue print not found"
QUEST_NOT_GENERATE = "Question paper not generated"
EXAM_SCHLD_NOT_FOUND = "Schedule not found"
HALL_NOT_ALLOTES = "Hall not alloted"


INTERNALMARK_PRINT_SUCCESS_MSG = "Internal mark print successfully"
INTERNALMARK_NOT_PUSHLISH_MSG = "Please publish the internal Mark"

# Tabulation==========================================================

MOD_DEF_SUCCESS_MSG = "Moderation definition added"
MOD_EXAM_SUCCESS_MSG = "Exams successfully fetched"
GRANTED = "GRANTED"
REGULAR = "01"
MOD_EFFECT_SUCCESS_MSG = "Moderation successfully effected"
MODERATION_CODE_01 = "Regular Exam"
MODERATION_CODE_02 = "Revaluation"
MODERATION_CODE_03 = "Scrutiny"
MODERATION_CODE_03 = "Grace marks"
RESULT_GEN_SUCCESS_MSG = "Result successfully generated"
MOD_EFFECT_ALREADY_MSG = "Moderation already effected"
RES_PUBLISH_SUCCESS_MSG = "Result successfully published"
RES_ALREADY_PUBLISH_MSG = "Result already published"
RES_NOT_PUBLISH_MSG = "Result not published yet"
RESULT_ALREADY_GEN_SUCCESS_MSG = (
    "Result already generated. Mark regeneration not possible."
)


# ===================================Student Result View Rev==========
STUDENT_RESULT_SUCCESS_MSG = "Student Result succesfully fetched"

# GraceMark==========================================================

PRGM_NOT_FOUND_CAND_MSG = "Please enter a candidate code that contains in your program."
GRACE_ALREADY_UPLD = "Grace cannot be given twice for a paper for the same type."
GRACE_SUCESSFULLY_UPLD_MSG = "Grace mark successfully upoaded"
EMPTY_IP_DATA = "Sorry! You are not given any input data."
GRACE_SUCESSFULLY_UPDT_MSG = "Grace mark successfully updated."
GRACE_SUCESSFULLY_APPROVED_MSG = "Grace mark successfully Approved."

# Revaluation==========================================================

REV_SEC_LVL_NOT_ELIGIBLE = "Answersheet not eligible for second level revaluation"
ANS_FETCH_MSGG = "success"

REV_MRK_CMP_FIRST = "Please add the comparison percentage"

REV_MARK_COMPARE_FIRST_LVL = 125
REV_MARK_COMPARE_SCND_LVL = 126
REV_APPLN_TYPE_REVALUATION = "02"

MEMO_TYPE_CODE_REVALUATION = "102"
# Scrutiny==========================================================
REV_APPLN_TYPE_SCRUTINY = "03"
SCRUTINY_SMP_OR_ABSENT = "Student status Absent or SMP"
SCRUTINY_NOT_APPLIED = "Student did not apply for scrutiny"

UNAUTHORIZED_USER =   "Unauthorized"
SCRUTINY_MARK_INVALID = "Mark entered is not valid."
SCRUTINY_MARK_EXISTS = "Scrutiny mark for the student already exists."
SCRUTNY = "Scrutiny"
ESA_PASS_MINIMUM = "ESA Pass Minimum"
ESA_PASS_MINIMUM_NOT_EXISTS = "ESA Pass Minimum not Exists"
SCRUTINY_MARK_UPDATED = "scrutiny mark updated."
VALID_QRCODE = "QR code is valid."
NO_APPROVAL_AVAILABLE_FOR_USER = "Approval Not available for user"

BENEFICIARY_ID_INVALID = "Invalid Beneficiary id."

MEMO_TYPE_CODE_SCRUTINY = "100"
SCRUTINY_INITIAL_MEMO = "100"
SCRUTINY_STATUS_MEMO = "101"


SCURUTINY_MEMO_SEND = 58
MEMO_NOT_GENERATED = "Memo not yet generated."

SCRUTINY_COMPLETION_ERROR_MSG = "Sorry! evaluation of all courses applied for scrutiny is not completed for selected student. Not able to publish result and generate memo."

SCRUTINY_APPLN = 1
REVALUATION_APPLN = 2

NO_MARK_ENTRY = "No mark"
FIRST_LEVEL = 1
SECOND_LEVEL = 2
THIRD_LEVEL = 3
PROF_ESA = 5

PGM_GRP_CODE_UG = 10
PGM_GRP_CODE_PG = 11

# Fee Management==========================================================

SUCCESS_STATUS = 22
PAYMENT_TYPE_EAPY = 2
PAYMENT_TYPE_INTEGRATED = 1
PAYMENT_TYPE_CONCESSION = 3

# Project report upload==========================================================

PROJECT_COURSE_CODE = [206]
PROJECT_REPORT_APPR_MSG = "Project report has been successfully approved"
PROJECT_REPORT_RJCT_MSG = "Project report has been successfully rejected"
# PROJECT_QP_CODE = "PROJ007"
QP_CODE_NOT_FOUND = "QP Code Not Found."

# ==========Fuctions=============================

# Memo==========================================================

SMPMEMO = "SMPMEMO"


# MarkList=======================

MRK_PUBLISH_MSG = "Successfully published the marklist"
MRK_GENERATE_MSG = "Successfully generated the marklist"

COLLEGE_ALREADY_UPLOADED="college details are already uploaded"


# COURSE PARAM CODES =======================

MAX_CA_COURSE_PARAM_CODE=110 # 107(old) changed to 110
MAX_ESA_COURSE_PARAM_CODE=109 # 108(old) changed to 109
COURSE_PARAM_TOTAL_ESA = 109
COURSE_PARAM_ESA_PASS_MIN = 112
COURSE_PARAM_CREDIT = 116

##=============================== API REQUEST TYPE ===============================##

ERP_API_TYPE_STUDENT_CERTIFICATE = "Student Certificate"
ERP_API_TYPE_STUDENT_RESULT_VIEW = "Student Result View"

##=============================== API REQUEST TYPE ===============================##
ELECTIVE_COURSE_TYPE = [6]
CORE_COURSE_TYPE = [115,16,18,4,10]
INTERNAL_ONLY_COURSE_TYPE = [13, 8]
##=============================== Programmme Class IDs ===============================##

B_TECH = 6
BCOM_LLB = 10
BA_LLB = 11
BBA_LLB = 12
LLB = 13
B_ED = 15
BPED = 17
BA_HON=7
MBA = 14
MCA = 16
MPES = 18
LLB_LIST=[13,12,11,10]

##----- Programme Type ID -----##
NEW_GEN = 7
PG_REGULAR_SEM = 11
BA_HONOURS = 12
CSS = 5
HONOURS = 12
PROFESSIONAL = 8
FYUGP = 13
#================================ Credit Programetypes ==============================#

CREDIT_TYPE = [5,8,7,10]
PRACTICAL_CRS_TYPES = [8,9,24,25]

##=============================== Programmme Class IDs ===============================##

# for custom response
def format_response(
    success,
    message,
    data={},
    error_code=0,
    status_code=status.HTTP_200_OK,
    template_name=None,
    data1=None,
):
    if error_code == 0:
        return Response(
            {"success": success, "message": message, "data": data},
            status_code,
            template_name=template_name,
        )
    else:
        return Response(
            data={
                "success": success,
                "errorCode": error_code,
                "message": message,
                "data": data,
            },
            status=status_code,
            template_name=template_name,
        )


# for pagination response
def pagination_response(
    success,
    message,
    link={"next": None, "previous": None},
    data={},
    error_code=0,
    status_code=status.HTTP_200_OK,
    template_name=None,
):
    if error_code == 0:
        return Response(
            {
                "success": success,
                "message": message,
                "link": link,
                "data": data,
            },
            status_code,
            template_name=template_name,
        )
    else:
        return Response(
            {
                "success": success,
                "errorCode": error_code,
                "message": message,
                "link": link,
                "data": data,
            },
            status_code,
        )


def current_datetime():
    c_date = datetime.now().astimezone(to_zone).strftime("%Y-%m-%d %H:%M:%S")
    cur_date = dt.strptime(c_date, "%Y-%m-%d %H:%M:%S")
    return cur_date


# ===================================================


# class Counter:
#     count = 0

#     def increment(self):
#         self.count += 1
#         return ''

#     def decrement(self):
#         self.count -= 1
#         return ''

#     def double(self):
#         self.count *= 2
#         return ''


PRACTICAL = 8
BTECH_CORS_PARM = 21
NEWGENUG_CORS_PARM = 22
EXTERNAL_MAX = 8
INTERNAL_MAX = 7
CREDITS = 10
WORKSHOPS = [7,15]

ORIGINAL_MARK_LIST = "Original Mark List"


# Encrypt function
def txt_encrypt(message):
    message = str(message)

    with open("public_key.pem", "rb") as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(), backend=default_backend()
        )
    msg_in_bytes = str.encode(message)  # string to byte conversion

    try:
        encrypted = public_key.encrypt(
            msg_in_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        txt_in_str = base64.b64encode(encrypted).decode(
            "utf-8"
        )  # byte to string & encode string using Base64
        return txt_in_str

    except Exception as e:
        print(e)
        logger.error(e, exc_info=True)



OPEN_COURSE_CODE = 204


#Exam Registration Count
STUDENTS_NOT_REGISTERED="No One is Registered"


# regenerate

COURSE_REGENERATE_SUCCESS_MSG = "Result regenerated sucessfully"
COURSE_WITHELD_SUCCESS_MSG = "Course witheld sucessfully"
REGENERATE_PRG_GROUP_FECTH = "Regenerate program group fetched"

##--- Old Student QR Regular Expression Pattern ---##
OLD_STUD_QR_RE_PATTERN = r'\d+\|[A-Z] \d{4}'


####==================================================TEACHER COURSE ALLOCATION================================================####

TEACHER_COURSE_ALLOCATION_DATES_ASSIGNED = "Successfully assigned Teacher Course Allocation dates!"

TEACHER_COURSE_ALLOCATION_DATES_APPROVED = "Teacher Course Allocation schedule approved!"

TEACHER_COURSE_ALLOCATION_DATES_EXTENDED = "Teacher Course Allocation Dates extended!"

TEACHER_COURSE_ALLOCATION_DATES_DELETED = "Teacher Course Allocation Dates deleted!"

TEACHER_COURSE_ALLOCATION_DATES_EDITED = "Teacher Course Allocation Dates edited!"

CE_APPROVAL_COMPLETED = "Approval completed successfully!"

CONTROLLER_APPROVED = 51

TEACHER_EXISTS = "One of the selected teachers already exist in another course!"

TEACHER_LIST_GENERATED = "Teacher list Generated!"

TEACHER_PROFILE_UPDATE_DATE_EXISTS = "Profile updation date for this term of this academic year already exists!"

TEACHER_PROFILE_UPDATE_DATES_CREATED = "Profile updation date for this term is created!"

TEACHER_PROFILE_UPDATE_DATES_EDITED = "Profile updation dates are changed!"

TEACHER_PROFILE_UPDATE_DATES_EXTENDED = "Profile updation date extended!"

TEACHER_PROFILE_UPDATE_DATE_DELETED = "Profile updation date deleted!"

#====================================================== TEACHER CAMP ALLOCATION ===========================================================####

TEACHER_CAMP_ALLOCATED = "Camp allocated successfully!"

TEACHER_DETAILS_CHANGED = "Teacher details changed successfully!"

REQUESTED=76
RECEIVEDATCOLLEGE = 77
DISPATCHEDFROMUNIVERSITY=75

OP_ALREADY_IN_USE = "Given OP ticket number is already in use!"
REG_SUCCESSFUL = "Application registered successfully!"
PROGRAM_INELIGIBLE = "This programme does not have revaluation!"
INVALID_EXAMCODE = "The examcode entered is invalid. Please enter the correct examcode!"

#####====== S4 MCOM ======#####
MCOM_FIN_1 = "CO 242F"
MCOM_FIN_2 = "CO 243F"
MCOM_MAR_1 = "CO 242M"
MCOM_MAR_2 = "CO 243M"
#####=====================#####

#####====== S3 MCOM ======#####
MCOM_FIN_3 = "CO 232 F"
MCOM_FIN_4 = "CO 233 F"
MCOM_FIN_5 = "CO 234 F"
MCOM_MAR_3 = "CO 231 M"
MCOM_MAR_4 = "CO 232 M"
MCOM_MAR_5 = "CO 233 M"
MCOM_MAR_6 = "CO 234 M"
#####=====================#####