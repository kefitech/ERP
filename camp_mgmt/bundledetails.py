from django.shortcuts import render, redirect
from util.models import *
from util.serializers import *
from iteration_utilities import unique_everseen
from camp_mgmt.serializers import *
from rest_framework.views import APIView
from rest_framework import status
from util.constants import *
from util.pagination import *
from rest_framework.generics import ListAPIView

logger = logging.getLogger(__name__)

class BundleDetails(APIView):
    """Handles the BundleDetails Template"""

    def get(self, request):
        """Returns a BundleDetails template"""
        try:
            # Return the template for re-admission
            return format_response(
                success=True,
                message="success",
                status_code=status.HTTP_201_CREATED,
                template_name="camp_management/camp_schedule/bundledetailftech.html",
            )
        except Exception as e:
            # Log the error with traceback for debugging
            logger.error("Error fetching BundleDetails template", exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

class DecryptedBundleDetails(ListAPIView):
    """Handles decryption and fetching of bundle details"""

    def post(self, request):
        try:
            # Fetching the bundle ID and bundle code from POST request
            bundleidval = request.POST.get("bundleid")
            bundlecd = request.POST.get("bcode")

            # Decrypt the bundle ID if the bundle code is 'SA'
            if bundlecd == "SA":
                with open("pbl_bnd_key.pem", "r") as privatefile:
                    private_key = privatefile.read()
                f = Fernet(private_key)
                lenth = len(bundleidval) - 1
                myStr = bundleidval[2:lenth]
                decrypted_message = f.decrypt((str(myStr).encode()))
                bundleid = decrypted_message.decode()
                bundleobj = BundleMaster.objects.filter(id=bundleid).first()
            elif bundlecd == "CA":
                # Fetch the bundle object using the bundle code
                bundleobj = BundleMaster.objects.filter(
                    bundle_code=bundleidval
                ).first()
            # Fetching related data for the bundle
            bundle_state = State.objects.get(id=bundleobj.status.id)
            cllg_details = None
            if bundleobj.exam_center is not  None:
                exm_cnter_obj = ExaminationCenter.objects.get(id=bundleobj.exam_center.id)
                cllg_details = AffiliatedCollege.objects.filter(id=exm_cnter_obj.College.id).values_list('name', flat=True).first()
            qp_obj = QuestionPaper.objects.filter(qp_code=bundleobj.qp_code).all()
            qp_id_list = [qp_id.id for qp_id in qp_obj]
            
            qpexammpper = QuestionPaperExamMapper.objects.filter(qp__in=qp_id_list)
            exam_id_details = [exam_id.exam.id for exam_id in qpexammpper]
            exam_schdule_obj = ExaminationSchedule.objects.filter(
                exam__in=exam_id_details,
                programme_semester_course=bundleobj.programme_course_semester.id
            ).first()

            bundle_candidate_mapp_obj = BundleCandidateMapper.objects.filter(bundle=bundleobj.id).all()
            digital_falseid_list = [digital_false_id.digital_false_no.id for digital_false_id in bundle_candidate_mapp_obj]
            digital_false_num_obj = DigitalFalseNumber.objects.filter(id__in=digital_falseid_list).all()
            candidate_details = [cand.created_by.username for cand in digital_false_num_obj]

            # Determine the range of candidate codes
            candidate_first = candidate_details[0]
            candidate_last = candidate_details[-1]
            candidate_range = f"({candidate_first}--{candidate_last})"
            print(candidate_range)
            if bundleobj.exam_center is None:
                type_of_bundle="UniversityBundle"
            else:
                type_of_bundle="CollegeBundle"
            # Preparing the response data
            bundle_data = {
                'bundle_code': bundleobj.bundle_code,
                'No_of_Anshwer_Sheet': bundleobj.total_count,
                'bundle_status': bundle_state.label,
                'date_of_exam': exam_schdule_obj.start_date,
                'examcode': exam_schdule_obj.exam.code,
                'candidate_code': candidate_details,
                'candidatecode_range': candidate_range,
                'type_of_bundle':type_of_bundle
            }
            # Add college name only if it's not None
            if cllg_details is not None:
                bundle_data['collage_name'] = cllg_details
            bundle_data_list = [bundle_data]



            # Return the formatted response with bundle data
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data=bundle_data_list,
                status_code=status.HTTP_200_OK,
                template_name="camp_management/camp_schedule/bundledetailftech.html",
            )
        except Exception as e:
            # Log the error with traceback for debugging
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name='camp_management/camp_schedule/bundledetailftech.html'
            )
