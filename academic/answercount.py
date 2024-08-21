import json
from re import template
from django.db.models import  Q
from rest_framework import status  # basically sent back status
from rest_framework.generics import ListAPIView
from util.constants import *
from util.models import *
from util.pagination import *
from util.serializers import *
from .serializers import *
from iteration_utilities import unique_everseen


class BundleCountPrgmType(ListAPIView):
    def get(self,request):
        try:
           
            pgm_type=ExamRegCountPrgmTypeSerializers(Programme.objects.filter(status_id=ACTIVE_STATE).all(), 
                many = True
            ).data
            pgm_type  = list(unique_everseen(pgm_type))
            exclude_titles = {"CSS(PG)", "CBCS(PG)", "CBCS(UG)"}
            # Filter out dictionaries with specific titles
            pgm_type_filtered = [item for item in pgm_type if item['title'] not in exclude_titles]
            return format_response(
                True, 
                'success', 
                data = {
                    'pgm_type':pgm_type_filtered
                },
                status_code=status.HTTP_200_OK,
                template_name="exam_code.html",
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_code.html')    
class BundleCountPrgmGroup(ListAPIView):
    def post(self,request):
        try:
            pgm_typ_id=request.data.get('programme_type_id')
            pgm_grp_id=request.data.get('programme_group_id')
            programme_obj=Programme.objects.filter(programme_type_id=pgm_typ_id,programme_group_id=pgm_grp_id).order_by('code').all()
            programmes=ExamRegCountPrgmGroupSerializer(programme_obj,many=True).data
            data={
                "pgm_classes":programmes,
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='exam_code.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_code.html')
class BundleCountPrgmSchemes(ListAPIView):
    def post(self,request):
        try:
            
            pgm_id=request.data.get('programme_id')
           
            scheme_obj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=pgm_id).all()
            schemes=UniversityRegulationSchemeProgrammeNewSerializer(scheme_obj,many=True).data
            programme_semester_obj=ProgrammeSemester.objects.filter(programme_id=pgm_id).all()
            semesters=ProgrammeSemesterSerializer(programme_semester_obj,many=True).data
          
            data={
                "schemes":schemes,
                "semesters":semesters
            }
           
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='exam_code.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_code.html')
class BundleCountExaminations(ListAPIView):
    def post(self,request):
        try:
            pgm_id=request.data.get('prg_id')
            scheme_id=request.data.get('scheme_id')
            sem_id=request.data.get('semester_id')

            exam_programme_semester_mapping_obj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme_id=pgm_id,programme_semester__semester_id=sem_id,scheme_id=scheme_id,exam__status=ACTIVE_STATE).all()
            exams=CampExmExamRegCountPrgmSemSerializer(exam_programme_semester_mapping_obj,many=True).data


            data={
                "exams":exams
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='exam_code.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='exam_code.html')
        
class Exam_code(ListAPIView):
    def post(self,request):
        try:
            exam_code = request.data['examcode']
            pgm_id=request.data.get('prg_id')
            sem_id=request.data.get('semesterid')

            exam_obj=Examination.objects.get(code=exam_code)

            qp_exm_obj=QuestionPaperExamMapper.objects.filter(exam=exam_obj).all()
            prog_obj=Programme.objects.get(id=pgm_id)
            sem_obj=SemesterMaster.objects.get(id=sem_id)
            progm_sem=ProgrammeSemester.objects.filter(programme=prog_obj,semester=sem_obj).first()


            qp_list=[]
            for  i in qp_exm_obj:
                qp_list.append(i.qp.qp_code)
            bundle_master_obj=BundleMaster.objects.filter(qp_code__in=qp_list,programme_course_semester__programme_semester=progm_sem,exam_center__isnull=False).all()
            bundle_data_list=[]
            for bundle_detailes in bundle_master_obj:
                if bundle_detailes.exam_center is not None:
                    bundle_dict={
                        'College_Name':bundle_detailes.exam_center.College.name,
                        'College_Code':bundle_detailes.exam_center.College.code,
                        'Course_Name':f"{bundle_detailes.programme_course_semester.course.name}({bundle_detailes.programme_course_semester.course.code})",
                        'Bundle_code':bundle_detailes.bundle_code,
                        'Answer_Script':bundle_detailes.total_count
                    }
                    bundle_data_list.append(bundle_dict)
            
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data=bundle_data_list,
                status_code=status.HTTP_200_OK,
                template_name=None
            )
        except Exception as e:
            logger.error(e, exc_info=True)  # Log the error
            return format_response(
                False,
                BAD_GATEWAY,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

      
      
      

        