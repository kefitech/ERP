# import json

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
)
from util.serializers import (
    ProgrammeSerializers,
    ProgrammeTypeMasterSerializers,
    UniversityRegulationSchemeProgrammeNewSerializer,
)


class CollProgramMapping(ListAPIView):
    """Course Mapping class view."""

    def get(self, request):
        try:

            user = request.user

            sub_section_objs = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_type",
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
                template_name="college_programme_mapping.html",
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


class CollegeProgrammeGroup(ListAPIView):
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
                template_name="college_programme_mapping.html",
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
# class CollegeDepartment(ListAPIView):
#      def post(self, request):
#         try:

#             dept=UniversityDepartmentMaster.objects.filter.all()

#             return format_response(
#                 True,
#                 PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
#                 data={"programme_groups": dept},
#                 status_code=status.HTTP_200_OK,
#                 template_name="college_programme_mapping.html",
#             )
#         except Exception as e:
#             logger.error(e, exc_info=True)
#             return format_response(
#                 False,
#                 BAD_GATEWAY,
#                 {},
#                 BAD_GATEWAY_ERROR_CODE,
#                 status_code=status.HTTP_400_BAD_REQUEST,
#             )

class SubsectionProgrammes(ListAPIView):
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
                template_name="college_programme_mapping.html",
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


class ProgrammeWiseCollegesFetch(ListAPIView):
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
                "college_department__college__district",
            ).all()
            if prgm:
                clg_prgms = clg_prgms.filter(programme_id=prgm,status_id=state.id).all()
            if district_id:
                clg_prgms = clg_prgms.filter(
                    college_department__college__district_id=district_id
                ).all()
            if college_code:
                clg_prgms = clg_prgms.filter(
                    college_department__college__code=college_code
                ).all()

            # if college_type_id:
            #     clg_prgms = clg_prgms.filter(
            #         college_department__college__college_type_id=college_type_id
            #     ).all()
               
            clgs = CollegeProgramSerializer(clg_prgms, many=True).data
            clgs = unique_everseen(clgs)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"colleges": clgs},
                status_code=status.HTTP_200_OK,
                template_name="college_programme_mapping.html",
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

class CollgmapUpload(ListAPIView):
    
    def post(self, request):
        try:
          
            college_list = request.data.get('collegelist', [])
           
            prgm = request.data.get("prgm")
            dept = request.data.get("dept")
           
            user = request.user
            created_by = user
            created_on = timezone.now()

            college_programmes_to_create = []  # List to store college programmes to be created

            for i in college_list:
               
                collobj= AffiliatedCollege.objects.filter(code=i).first()
               
                deptobj=CollegeDepartment.objects.filter(college_id=collobj,department_id=dept).first()
                
                collegeexsistancecheck = CollegeProgramme.objects.filter(college_department_id=deptobj, programme_id=prgm).exists()
               
                if not collegeexsistancecheck:
                    collobj= AffiliatedCollege.objects.filter(code=i).first()
                   
                    deptobj=CollegeDepartment.objects.filter(college_id=collobj.id,department_id=dept).first()
                  
                    new_department=[]
                    state = State.objects.get(label='ACTIVE')
                    if deptobj is None:
                        new_department.append(CollegeDepartment(
                            created_on=timezone.now(),
                            created_by=created_by,
                            college_id=collobj.id,
                            department_id=dept,
                            status_id=state.id,
                           
                        ))
                    CollegeDepartment.objects.bulk_create(new_department)
                    deptobj=CollegeDepartment.objects.filter(college_id=collobj.id,department_id=dept).first()
                   
                   
                    

                    college_programmes_to_create.append(CollegeProgramme(
                        created_on=timezone.now(),
                        created_by=created_by,
                        college_department_id=deptobj.id,
                        status_id=state.id,
                        programme_id=prgm
                    ))

            if college_programmes_to_create:
                CollegeProgramme.objects.bulk_create(college_programmes_to_create)
                return format_response(True, PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG, status_code=status.HTTP_200_OK, template_name='college_programme_mapping.html')

            return format_response(False, COLLEGE_ALREADY_UPLOADED, status_code=status.HTTP_200_OK, template_name='college_programme_mapping.html')
        except Exception as e:
            # Handle exceptions appropriately
            return format_response(False, str(e), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
       
class CollgDelete(ListAPIView):
    def post(self, request):
        try:
            user = request.user
          
            today = timezone.now()
            code = request.data.get('code')
            dept = request.data.get("dept")
           
            collobj= AffiliatedCollege.objects.filter(code=code).first()
           

            deptobj=CollegeDepartment.objects.filter(college_id=collobj,department_id=dept).first()
           
            state = State.objects.get(label='DELETE')
            
            prgm = request.data.get("prgm")
           
            collprgobj = CollegeProgramme.objects.filter(college_department_id=deptobj, programme_id=prgm).first()
           
            collbatchexistance=CollegeBatchProgramme.objects.filter(college_programm_id=collprgobj).exists()
           
            collteachexistance=CollegeTeacherProgramme.objects.filter(college_programm_id=collprgobj).exists()
           
            if not collbatchexistance and not collteachexistance:
                
                deleted_count= CollegeProgramme.objects.filter(college_department_id=deptobj, programme_id=prgm).update(status_id=state.id)
              
                if deleted_count>0:
                    return format_response(
                        True,
                        "Successfully Deleted",
                        data={"success":True},
                        status_code=status.HTTP_200_OK,
                        template_name="college_programme_mapping.html",
                    )
                

        except Exception as e:
            # Handle exceptions appropriately
            return format_response(False, str(e), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
       
    




