from util.models import *
from util.models import *
from util.serializers import *
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from util.constants import *
from util.pagination import *
from .serializers import *
from django.db.models import Subquery
from django.db.models import Sum
from django.core.exceptions import ValidationError
import logging
from django.db import transaction
import psycopg2
from psycopg2.extras import Json
from tabulation.moderation import config_uat2
import datetime
from django.utils import timezone
import pytz

logger=logging.getLogger(__name__)




class RevaluationStudRevert(APIView):
    def get(self, request):
        try:
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                status_code=status.HTTP_201_CREATED,
                template_name="rev_revert.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            # Returning error response in case of exception
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    def post(self, request):
        try:
            exam_id = request.data.get('exam_id')
            candidate_code = request.data.get('candidate_code')
            exam_obj = Examination.objects.filter(id=exam_id).first()
            if not exam_obj:
                return format_response(
                    False,
                    "Examination not found.",
                    {},
                    status_code=status.HTTP_404_NOT_FOUND,
                )

            exam_reg = ExamRegistration.objects.filter(
                exam=exam_obj,
                student_semester__student_details__candidate_code=candidate_code
            ).first()
            if not exam_reg:
                return format_response(
                    False,
                    "Exam registration not found for the given candidate code.",
                    {},
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            ex_rg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration=exam_reg)
            dfm_tab = DigitalFalseNumber.objects.filter(exam_registration_course__in= ex_rg_crs)
            rev_course=RevaluationCourse.objects.filter(digital_false_no__in=dfm_tab,revaluation_application__revaluation_application_type_id=2).exclude(status_id=78)
            rev_stud_details=[]
            for i in  rev_course:
                stud_rev_data={
                    "course":i.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name,
                    "rev_status":i.status.label,
                    "candidate_name": f"{i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.first_name} {i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.last_name}",
                    "candidate_code":i.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.candidate_code,
                    "stud_id":i.digital_false_no.id
                }
                rev_stud_details.append(stud_rev_data)

            # Returning success response with fetched data
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data=rev_stud_details,
                status_code=status.HTTP_200_OK,
                template_name="rev_revert.html",
            )

        except Exception as e:
            logger.error("An error occurred while processing the request: %s", e, exc_info=True)
            # Returning error response in case of exception
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
class RevaluationRevertSemFetch(APIView):
    def post(self, request):
        try:
            candidate_code = request.data.get('candidate_code')
            # Fetch the student semester details using the candidate code
            student_semesters = StudentSemester.objects.filter(
                student_details__candidate_code=candidate_code
            ).order_by('id')

            # Extracting semester codes
            semester_codes = [
                sem.colg_batch_prgm_sem.prgm_semester.semester.code
                for sem in student_semesters
            ]

            return format_response(
                success=True,
                message=FETCH_SUCCESS_MSG,
                data=semester_codes,
                status_code=status.HTTP_200_OK,
                template_name="rev_revert.html",
            )
        except Exception as e:
            logger.error(f"Unexpected error occurred: {e}", exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                data={},
                error_code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class RevaluationRevertExamDetailsFetch(APIView):
    def post(self, request):
        try:
            candidate_code = request.data.get('candidate_code')
            semester_code = request.data.get('semester_code')
            # Fetch the relevant student semester record with related exam details
            student_semester = StudentSemester.objects.select_related(
                'colg_batch_prgm_sem__prgm_semester__semester'
            ).filter(
                student_details__candidate_code=candidate_code,
                colg_batch_prgm_sem__prgm_semester__semester__code=semester_code
            ).first()
            
            # Using related_name 'exam_details' to access related exam details
            exam_codes = [
                {
                "exam_title":f"{exam.exam.title} ({exam.exam.code})",
                "exam_id":exam.exam.id
                }
                for exam in student_semester.exam_details.all()  # Reverse relation
            ]
            return format_response(
                success=True,
                message=FETCH_SUCCESS_MSG,
                data=exam_codes,
                status_code=status.HTTP_200_OK,
                template_name="rev_revert.html",
            )
        except Exception as e:
            logger.error(f"Unexpected error occurred: {e}", exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                data={},
                error_code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class RevaluationApplicationRevert(APIView):
    @transaction.atomic
    def post(self, request):
        try:
            # Logging the incoming request data
            
            candidate_code = request.data.get('candidate_code')
            exam_id = request.data.get('exam_id')
            revert_all_check = request.data.get('_revert_all')
            revert_candidate_values = request.POST.getlist('checkedcandidatevalues[]')  # Retrieve the list of selected candidates
            prog_code = candidate_code[0:3]
            rev_status = State.objects.get(id=78)
            
            
            if int(revert_all_check or 0) == 1:
                prog_sem = ProgrammeSemester.objects.filter(programme__code=prog_code, semester__code=1).first()
                stud_sem_details = StudentSemester.objects.filter(student_details__candidate_code=candidate_code, colg_batch_prgm_sem__prgm_semester=prog_sem).first()
                exm_reg = ExamRegistration.objects.filter(student_semester=stud_sem_details, exam_id=exam_id).first()
                rev_appl = RevaluationApplication.objects.filter(exam_registration=exm_reg, revaluation_application_type__code='02').first()
                rev_appl.status = rev_status
                rev_appl.comments = "Revaluation by Revert"
                rev_appl.save()
                stud_rev_paymnt_status = RevaluationPaymentStatus.objects.filter(revaluation_application=rev_appl, status_id__in=[22, 45]).first()
                stud_rev_paymnt_status.status = rev_status
                stud_rev_paymnt_status.comments = "Revaluation by Revert"
                stud_rev_paymnt_status.save()

            # Looping through the candidates to process each reversion
            for candidate_id in revert_candidate_values:
                # Retrieve bundles for the candidate based on digital_false_no
                bundle_candidate_ids = BundleCandidateMapper.objects.filter(digital_false_no=candidate_id).values_list('bundle_id', flat=True)
                
                # Filter bundles matching specific bundle_code pattern
                bundles = BundleMaster.objects.filter(
                    id__in=bundle_candidate_ids,
                    bundle_code__regex=r'^R?.+R.+$'
                ).values_list('id', flat=True)
                # Fetching the bundle candidates for reversion
                bundle_candidates = BundleCandidateMapper.objects.filter(bundle_id__in=bundles).all()
                for bundle_candidate in bundle_candidates:
                    # Update status and comments for the reverted bundle candidates
                    bundle_candidate.status = rev_status
                    bundle_candidate.comments = "Revert By The Student"
                    bundle_candidate.save()

                    # Fetching the corresponding examiners for the bundles
                    bundle_camp = BundleCamp.objects.filter(bundle_id__in=bundles).first()
                    bundle_examiners = BundleExaminer.objects.filter(bundle_camp=bundle_camp).all()
                    
                    # Reverting the examiner false number records
                    rev_examiner_false_nums = RevaluationExaminerFalseNumber.objects.filter(
                        bundle_examiner_id__in=bundle_examiners, digital_false_no=candidate_id
                    ).all()
                    
                    for rev_examiner_false_num in rev_examiner_false_nums:
                        if rev_examiner_false_num.status.id == EVALUATED:
                            # Reverting the marks of the examiner
                            rev_examiner_mark = RevaluationExaminerFalseNumberMark.objects.filter(
                                examiner_false_number=rev_examiner_false_num
                            ).first()
                            rev_examiner_mark.status = rev_status
                            rev_examiner_mark.comments = "Revert By The Student"
                            rev_examiner_mark.save()

                rev_next_levl_ = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no=candidate_id).first()
                rev_next_levl_.status = rev_status
                rev_next_levl_.comments = "Revert By The Student"
                rev_next_levl_.save()

                # Handle the next level of evaluation
                rev_next_level_eval = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(
                    digital_false_no_id=candidate_id
                ).first()
                
                if rev_next_level_eval:
                    rev_next_level_eval.status = rev_status
                    rev_next_level_eval.comments = "Revert By The Student"
                    rev_next_level_eval.save()
                
                # Fetch and revert the revaluation course, if applicable
                revaluation_course = RevaluationCourse.objects.filter(
                    digital_false_no=candidate_id,
                    revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION
                ).first()

                if revaluation_course and revaluation_course.status.id == RESULT_GENERATED:
                    revaluation_course.status = rev_status
                    revaluation_course.comments = "Revert By The Student"
                    revaluation_course.save()

                    # Generate result by deleting previous moderation and applying new one
                    comment_text = '& deleted for Revaluation res generation'
                    rev_course_obj = RevaluationCourse.objects.filter(pk=revaluation_course.id).first()
                    exam_reg_id = rev_course_obj.revaluation_application.exam_registration.id
                    input_data = {"exam_reg_id": exam_reg_id}
                    params = config_uat2()
                    
                    # Calling the stored procedure to delete moderation
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.moderation_delete_proc(%s, %s)", (Json(input_data), comment_text))
                    conn.commit()
                    conn.close()
                    print("Moderation deleted successfully.")

                    # Step 2: Apply moderation
                    digital_false_number = DigitalFalseNumber.objects.filter(id=rev_course_obj.digital_false_no.id).last()
                    programme_id = digital_false_number.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                    programme_type_id = digital_false_number.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                    programme_group_id = digital_false_number.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                    programme_class_id = digital_false_number.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
                    student_semester_id = digital_false_number.exam_registration_course.student_semester_course.student_semester.id
                    exam_obj = rev_course_obj.revaluation_application.exam_registration.exam
                    
                    # Fetching moderation details
                    moderation_definition = ModerationDefinition.objects.filter(exam=exam_obj).first()
                    moderation_status = ModerationStatus.objects.filter(moderation_definition=moderation_definition).first()
                    user_id = request.user.id
                    input_data = {
                        "programme_type": [programme_type_id],
                        "programme_group": [programme_group_id],
                        "programme_class": [programme_class_id],
                        "programme": [programme_id],
                        "moderation_definition": [moderation_definition.id],
                        "moderation_status": [moderation_status.id],
                        "student_semester": [student_semester_id],
                        "effected_by": [user_id]
                    }

                    # Calling the procedure to apply moderation
                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.moderation_effect_proc(%s, %s)", (Json(input_data), 'res'))
                    conn.commit()
                    result = cur.fetchone()
                    conn.close()
                    print("Moderation applied successfully:", result[0])

                    # Step 3: Generate result
                    result_gen_status = ResultGenerationStatus.objects.filter(exam=exam_obj).first()
                    input_data = {
                        "programme_type": [programme_type_id],
                        "programme_group": [programme_group_id],
                        "programme_class": [programme_class_id],
                        "programme": [programme_id],
                        "res_gen_status": [result_gen_status.id],
                        "student_semester": [student_semester_id],
                        "eval_type": [4]
                    }

                    conn = psycopg2.connect(**params)
                    cur = conn.cursor()
                    cur.execute("CALL uok.result_generate_proc(%s, %s)", (Json(input_data), 'res'))
                    conn.commit()
                    result = cur.fetchone()
                    conn.close()
                    print("Result generated successfully:", result[0])

            # Successfully processed the revert action
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data='Revaluation Revert Successfully Completed',
                status_code=status.HTTP_201_CREATED,
                template_name="rev_revert.html",
            )

        except Exception as e:
            # Log the error and return a failed response
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
