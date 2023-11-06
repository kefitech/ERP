import ast
import json
from django.db.models import Prefetch
from django.utils import timezone
from iteration_utilities import unique_everseen
from venv import create

# from numpy import delete
from rest_framework import status  # basically sent back status
from rest_framework.generics import ListAPIView
from river.models import State
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from academic.serializers import (
    AcademicCourseSerializer,
    AcademicProgrammeSemesterListSerializers,
    CollegeDistrictSerializer,
    CollegeProgramSerializer,
    CollegeTypeSerializer,
    SubsectionProgramGroupSerializer,
    SubsectionProgramSerializer,
    SubsectionProgramTypeSerializer,
)
from util.constants import (
    ACTIVE,
    BAD_GATEWAY,
    BAD_GATEWAY_ERROR_CODE,
    DELETE,
    PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
    COLLEGE_ALREADY_UPLOADED,
    PROGRAMME_COURSE_MAPPING,
    PROGRAMME_FETCH_SUCCESS_MSG,
    SCHEME_FETCH_MSG,
    SEMESTER_FETCH_SUCCESS_MSG,
    format_response,
    logger,
)

from util.models import (
    AffiliatedCollege,
    CollegeProgramme,
    CollegeTypeMaster,
    CourseMaster,
    Programme,
    ProgrammeCourseSemester,
    ProgrammeSemester,
    ProgrammeTypeMaster,
    SubsectionProgramme,
    UniversityRegulationSchemeProgramme,
    UniversityDepartmentMaster,
    AffiliatedCollege,
    CollegeDepartment,
    CollegeBatchProgramme,
    CollegeTeacherProgramme,
    Batch,
    AdmissionYearMaster
)
from util.serializers import (
    ProgrammeSerializers,
    ProgrammeTypeMasterSerializers,
    UniversityRegulationSchemeProgrammeNewSerializer,
)
class CollegebatchProgrammeMapping(ListAPIView):
    

    def get(self, request):
        try:

            user = request.user

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_type"
                )
                .all()
            )

            prg_type = SubsectionProgramTypeSerializer(
                sub_section_objs, many=True        
            ).data
            prg_type = unique_everseen(prg_type)

            college_obj = AffiliatedCollege.objects.select_related(
                "district"
            ).all()
            districts = CollegeDistrictSerializer(college_obj, many=True).data
            districts = list(unique_everseen(districts))
            clg_type_obj = CollegeTypeMaster.objects.all()
            dept=UniversityDepartmentMaster.objects.all().order_by('code').values('id','title')
            clg_types = CollegeTypeSerializer(clg_type_obj, many=True).data
            clg_types = list(unique_everseen(clg_types))
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                    "programme_type": prg_type,
                    "districts": districts,
                    "clg_types": clg_types,
                    "dept": dept,
                },
                status_code=status.HTTP_200_OK,
                template_name="collbatch_program.html",
            )
        except Exception as e:
            print(e)
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class CollegebatchProgrammeGroup(ListAPIView):
    def post(self, request):
        try:

            user = request.user

            prg_type = request.data.get("prg_type")

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_group",
                )
                .filter(programme__programme_type=prg_type)
                .all()
            )

            prg_grp = SubsectionProgramGroupSerializer(
                sub_section_objs, many=True
            ).data
            prg_grp = unique_everseen(prg_grp)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programme_groups": prg_grp},
                status_code=status.HTTP_200_OK,
                template_name="collbatch_program.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class SubsectionProgram(ListAPIView):
    def post(self, request):
        try:

            user = request.user

            prg_type = request.data.get("prg_type")
            prg_grp = request.data.get("prg_grp")

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_type",
                    "programme__programme_group",
                )
                .filter(
                    programme__programme_type=prg_type,
                    programme__programme_group=prg_grp,
                )
                .order_by('programme__code')
                .all()
            )

            prgms = SubsectionProgramSerializer(
                sub_section_objs, many=True
            ).data
            prgms = unique_everseen(prgms)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programmes": prgms},
                status_code=status.HTTP_200_OK,
                template_name="collbatch_program.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class ProgrammeWiseCollegeFetch(ListAPIView):
    def post(self, request):
        try:

            user = request.user
            prgm = request.data.get("prgm")
            district_id = request.data.get("district")
            college_code = request.data.get("collge_code")
          

            
            state = State.objects.get(label='ACTIVE')
            clg_prgms = CollegeProgramme.objects.select_related(
                "programme",
                "college_department__college",
                
            ).all()
            if prgm:
                clg_prgms = clg_prgms.filter(programme_id=prgm,status_id=state.id).all()
            

         
               
            clgs = CollegeProgramSerializer(clg_prgms, many=True).data
            clgs = unique_everseen(clgs)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"colleges": clgs},
                status_code=status.HTTP_200_OK,
                template_name="collbatch_program.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class CollgbatchUpload(ListAPIView):
    
    def post(self, request):
        try:
            
            college_list = request.data.get('collegelist', [])
           
            prgm = request.data.get("prgm")
          
            batch=request.data.get("batch")
            
         
            user = request.user
            created_by = user
            created_on = timezone.now()
            state = State.objects.get(label='ACTIVE')
            admcodeobj=AdmissionYearMaster.objects.last()
           
            admcode=admcodeobj.code
         
            admyearexistancecheck=AdmissionYearMaster.objects.filter(admission_year=batch).exists()
          
            
            batchcodeobj=Batch.objects.last()
           
            batchcode=batchcodeobj.code
            
            admyearobj = None 
            if not admyearexistancecheck:
                admyearobj=AdmissionYearMaster(
                    created_on=created_on,
                    code = int(admcode) + 1,
                    admission_year=batch,
                    created_by=created_by,
                    status_id=state.id
                )

                admyearobj.save()
               
            else:
                # If AdmissionYearMaster exists, retrieve it for further processing
                admyearobj = AdmissionYearMaster.objects.get(admission_year=batch)
               
            batchexistancecheck=Batch.objects.filter(academic_year_id=admyearobj.id).exists()
          
            batchyearobj = None 
            if not batchexistancecheck:
                batchyearobj=Batch(
                    created_on=created_on,
                    code = int(batchcode) + 1,
                    academic_year_id=admyearobj.id,
                    title="Batch"+batch,
                    display_name="Batch"+batch,
                    created_by=created_by,
                    status_id=state.id
                )
                batchyearobj.save()
               
            else:
               
                batchyearobj = Batch.objects.get(academic_year_id=admyearobj.id)
              

            
            new_batch=[]
            for i in college_list:
               
                collprgmobj=CollegeProgramme.objects.filter(  college_department__college__code=i,programme_id=prgm)
               
                for collprgmid in collprgmobj:
                
                    colprg=collprgmid.id
                  
                    
                    admobj=AdmissionYearMaster.objects.filter(admission_year=batch)
                
                    if admobj.exists(): 
                        for admid in admobj:
                            
                            batchobj=Batch.objects.filter(academic_year_id=admid.id)
                           
                            if batchobj.exists() :
                                for batchid in batchobj:
                                  
                                    prgmbatchexistcheck=CollegeBatchProgramme.objects.filter(college_programm_id=colprg,batch_id=batchid.id).exists()
                                  
                                    if not prgmbatchexistcheck:
                                        new_batch.append(CollegeBatchProgramme(
                                            created_on=timezone.now(),
                                            created_by=created_by,
                                            college_programm_id=colprg,
                                            batch_id=batchid.id,
                                            status_id=state.id,
                                            
                           
                                        ))
                    
            
            if new_batch:
                CollegeBatchProgramme.objects.bulk_create(new_batch)
                return format_response(True, PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG, status_code=status.HTTP_200_OK, template_name='collegebatch_program.html')
            else:
                return format_response(False, COLLEGE_ALREADY_UPLOADED, status_code=status.HTTP_200_OK, template_name='collegebatch_program.html')
                                       
        except Exception as e:
            # Handle exceptions appropriately
           return format_response(False, str(e), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

