from util.models import *
from util.serializers import *
from rest_framework.views import APIView  # For creating API views
from rest_framework import status  # For returning HTTP status codes
from util.constants import *
from util.urls import *

# Class-based view for handling Programme Class list requests
class qplistview(APIView):
    # GET method to fetch all Programme Classes
    def get(self, request):
        try:
            # Fetching all ProgrammeClassMaster records from the database
            prog_class_obj = ProgrammeClassMaster.objects.all()
            
            # Returning success response with fetched data
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data=prog_class_obj,
                status_code=status.HTTP_201_CREATED,
                template_name="qplist_detailes.html",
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

    # POST method to fetch semester and batch details based on Programme Class ID
    def post(self, request):
        try:
            # Extracting programme class ID from the request data
            prog_class_id = request.data.get('programme_class_id')
            prog_class_obj = ProgrammeClassMaster.objects.filter(id=prog_class_id).first()
            prog_obj = Programme.objects.filter(programme_class=prog_class_obj).first()
            program_sem_obj = ProgrammeSemester.objects.filter(programme=prog_obj).all()
            batch_obj = AdmissionYearMaster.objects.all()
            
            # Preparing batch ID list
            batch_id_list = [batch.admission_year for batch in batch_obj]
            
            # Preparing semester list
            sem_list = [sem.semester.code for sem in program_sem_obj]
            
            # Returning success response with fetched data
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={'sem_list': sem_list, 'batch_id_list': batch_id_list},
                status_code=status.HTTP_200_OK,
                template_name="qplist_detailes.html",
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

# Class-based view for handling detailed QP list requests
class QpListDetailes(APIView):
    # POST method to fetch detailed QP list
    def post(self, request):
        try:
            # Extracting programme class ID, semester, and batch from the request data
            prog_class_id = request.data.get('program_class')
            semester = request.data.get('semester')
            batch = request.data.get('year')
            
            prog_class_obj = ProgrammeClassMaster.objects.filter(id=prog_class_id).first()
            prog_obj = Programme.objects.filter(programme_class=prog_class_obj).all()
            program_sem_obj = ProgrammeSemester.objects.filter(programme__in=prog_obj, semester__code=semester).all()
            prog_course_sem = ProgrammeCourseSemester.objects.filter(programme_semester__in=program_sem_obj).all()
            
            # Preparing programme course list
            prog_course_list = [crs.course.id for crs in prog_course_sem]
            
            # Fetching bundle master objects and filtering unique QP codes
            bundle_master_obj_filter = BundleMaster.objects.filter(programme_course_semester__in=prog_course_sem).all()
            qpcode_list_filter = list(set(qpcode.qp_code for qpcode in bundle_master_obj_filter))
            
            qp_exm_obj = QuestionPaperExamMapper.objects.filter(qp__qp_code__in=qpcode_list_filter).all()
            exm_obj_list = list(set(exm_id.exam.id for exm_id in qp_exm_obj))
            exm_obj = Examination.objects.filter(id__in=exm_obj_list, year=batch).all()
            qp_exm_obj = QuestionPaperExamMapper.objects.filter(exam__in=exm_obj).all()
            qp_list = [i.qp.qp_code for i in qp_exm_obj]
            bundle_master_obj = BundleMaster.objects.filter(qp_code__in=qp_list).all()
            
            # Preparing QP list details and CSV data
            qp_list_detailes = []
            qp_detailes_csv = []
            for crs_id in prog_course_list:
                Total_number_of_bundles = 0
                Total_number_of_answerscript = 0
                Qp_code = None
                course = None
                for bundle_detailes in bundle_master_obj:
                    if crs_id == bundle_detailes.programme_course_semester.course.id:
                        if bundle_detailes.exam_center is not None:
                            Qp_code = bundle_detailes.qp_code
                            course = f"{bundle_detailes.programme_course_semester.course.name}({bundle_detailes.programme_course_semester.course.code})"
                            Total_number_of_bundles += 1
                            Total_number_of_answerscript += bundle_detailes.total_count
                            bundle_code = bundle_detailes.bundle_code
                            no_of_answer_script_each_bundle = bundle_detailes.total_count
                            qp_list_detailes_csv = {
                                'qp_code': Qp_code,
                                'course': course,
                                'bundle_code': bundle_code,
                                'no_of_answer_script_each_bundle': no_of_answer_script_each_bundle
                            }
                            qp_detailes_csv.append(qp_list_detailes_csv)
                if Qp_code and course:
                    qplist = {
                        'qp_code': Qp_code,
                        'course': course,
                        'No_of_bundles': Total_number_of_bundles,
                        'No_of_Answer_Script': Total_number_of_answerscript
                    }
                    qp_list_detailes.append(qplist)
            
            # Returning success response with fetched data
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={'qp_list_detailes': qp_list_detailes, 'qp_detailes_csv': qp_detailes_csv},
                status_code=status.HTTP_200_OK,
                template_name="qplist_detailes.html",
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
