# import json

import ast
import json
from util.constants import *
from rest_framework.views import APIView
from django.db.models import Prefetch
from django.utils import timezone
from iteration_utilities import unique_everseen
from django.shortcuts import render
# from numpy import delete
from rest_framework import status  # basically sent back status
from rest_framework.generics import ListAPIView
from river.models import State

from academic.serializers import (
    AcademicCourseSerializer,
    AcademicProgrammeSemesterListSerializers,
    ProgrammeSerializer,
    ProgramCourseSerializer
)
from util.constants import (
    ACTIVE,
    BAD_GATEWAY,
    BAD_GATEWAY_ERROR_CODE,
    DELETE,
    PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
    PROGRAMME_COURSE_MAPPING,
    PROGRAMME_FETCH_SUCCESS_MSG,
    SCHEME_FETCH_MSG,
    SEMESTER_FETCH_SUCCESS_MSG,
    format_response,
    logger,
)

from util.models import (
    CourseMaster,
    Programme,
    ProgrammeCourseSemester,
    ProgrammeSemester,
    ProgrammeTypeMaster,
    UniversityRegulationSchemeProgramme,
)
from util.serializers import (
    ProgrammeSerializers,
    ProgrammeTypeMasterSerializers,
    UniversityRegulationSchemeProgrammeNewSerializer,
)


class CourseMapping(ListAPIView):
    """Course Mapping class view."""

    def get(self, request):
        try:
            user = request.user
            prg_typ_obj = ProgrammeTypeMaster.objects.all().exclude(
                status__label=DELETE
            )
            prg_type = ProgrammeTypeMasterSerializers(
                prg_typ_obj, many=True
            ).data

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programme_type": prg_type},
                status_code=status.HTTP_200_OK,
                template_name="programme_course_mapping.html",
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

    def post(self, request):
        user = request.user

        today = timezone.now()
        prg_cours_mappings = ast.literal_eval(
            request.data.get("prg_cours_map")
        )

        # prg_sem_ids = set(
        #     map(lambda x: x.get("prgm_sem_id"), prg_cours_mappings)
        # )
        # prg_cours_sems = set(
        #     ProgrammeCourseSemester.objects.filter(
        #         programme_semester_id__in=prg_sem_ids
        #     )
        #     .all()
        #     .values_list("programme_semester_id", flat=True)
        # )
        for prg_cours in prg_cours_mappings:
            courses = prg_cours.get("courses")
            for course in courses:
                prg_crs = ProgrammeCourseSemester.objects.filter(
                    programme_semester_id=prg_cours.get("prgm_sem_id"),
                    course_id=course.get("course_id"),
                ).first()

                if prg_crs is None:
                    prg_crs = ProgrammeCourseSemester(
                        programme_semester_id=prg_cours.get("prgm_sem_id"),
                        course_id=course.get("course_id"),
                        created_by=user,
                        created_on=today,
                    )

                else:
                    prg_crs.updated_by = user
                    prg_crs.updated_on = today
                course_num = course.get("course_num")
                course_order = course.get("course_order")
                prg_crs.course_num = course_num if course_num != "" else None
                prg_crs.course_order = (
                    course_order if course_num != "" else None
                )

                prg_crs.save()

        return format_response(
            True,
            PROGRAMME_COURSE_MAPPING,
            data={},
            status_code=status.HTTP_200_OK,
            template_name="programme_course_mapping.html",
        )


# ============================================================


class FetchProgramme(ListAPIView):
    def post(self, request):
        user = request.user

        programme_type_id = request.data.get("prg_type")
        programme_group_id = request.data.get("prg_grp")
        prgm_obj = Programme.objects.filter(
            programme_type_id=programme_type_id,
            programme_group_id=programme_group_id,
        ).all()

        prgms = ProgrammeSerializers(prgm_obj, many=True).data
        return format_response(
            True,
            PROGRAMME_FETCH_SUCCESS_MSG,
            data={"programmes": prgms},
            status_code=status.HTTP_200_OK,
            template_name="programme_course_mapping.html",
        )


class FetchScheme(ListAPIView):
    def post(self, request):
        user = request.user

        programme_id = request.data.get("prgm")
        prgm_obj = (
            UniversityRegulationSchemeProgramme.objects.filter(
                programme_id=programme_id
            )
            .all()
            .exclude(status__label=DELETE)
        )

        schemes = UniversityRegulationSchemeProgrammeNewSerializer(
            prgm_obj, many=True
        ).data
        return format_response(
            True,
            SCHEME_FETCH_MSG,
            data={"schemes": schemes},
            status_code=status.HTTP_200_OK,
            template_name="programme_course_mapping.html",
        )


class FetchSemester(ListAPIView):
    def post(self, request):
        user = request.user

        programme_id = request.data.get("prgm")
        semester_obj = (
            ProgrammeSemester.objects.prefetch_related(
                Prefetch(
                    "course_list",
                    queryset=CourseMaster.objects.filter(
                        prgm_course_sem_id__status__label=ACTIVE,
                        status__label=ACTIVE,
                    ),
                ),
                Prefetch(
                    "course_list__prgm_course_sem_id",
                    queryset=ProgrammeCourseSemester.objects.filter(
                        status__label=ACTIVE,
                    ),
                ),
            )
            .filter(programme_id=programme_id)
            .all()
        )

        semesters = AcademicProgrammeSemesterListSerializers(
            semester_obj, many=True
        ).data

        # semesters = list(map(lambda semester: list(semester), semesters))

        # print(f"{semesters=}")

        for semester in semesters:
            semester["assigned_course_list"] = list(
                unique_everseen(semester["assigned_course_list"])
            )

        return format_response(
            True,
            SEMESTER_FETCH_SUCCESS_MSG,
            data={"semesters": semesters},
            status_code=status.HTTP_200_OK,
            template_name="programme_course_mapping.html",
        )

    def delete(self, request, *args, **kwargs):
        user = request.user
        today = timezone.now()
        prg_sem_cors_id = request.data.get("course")

        prg_sem_cors = ProgrammeCourseSemester.objects.filter(
            id=prg_sem_cors_id
        ).delete()
        # prg_sem_cors = [1]
        # print(f"{prg_sem_cors=}")
        if prg_sem_cors[0] <= 0:
            return format_response(
                False,
                "No Records to delete",
                data={},
                status_code=status.HTTP_200_OK,
                template_name="programme_course_mapping.html",
            )

        return format_response(
            True,
            "Successfully Deleted",
            data={},
            status_code=status.HTTP_200_OK,
            template_name="programme_course_mapping.html",
        )


class CourseFetch(ListAPIView):
    def post(self, request):
        course_code = request.data.get("course")
        courses_obj = CourseMaster.objects.filter(
            code__icontains=course_code
        ).exclude(status__label=DELETE)
        courses = AcademicCourseSerializer(courses_obj, many=True).data
        # print(json.dumps(courses, indent=4))

        return format_response(
            True,
            "Successfully Fetched",
            data={"courses": courses},
            status_code=status.HTTP_200_OK,
            template_name="programme_course_mapping.html",
        )

class ProgrammeCourse(APIView):

    def get(self,request):
        try:
            user = request.user

            prgms_objs=Programme.objects.all()
            
            prgms=ProgrammeSerializer(prgms_objs,many=True).data

            
           

            return render(
                    request,
                    "scheme_prg.html",
                    context={"progrm": prgms}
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

    def post(self,request):
        try:
            prgm_id=request.data["prgm"]
            scheme_id=request.data["scheme"]
            sem_id=request.data["sem"]

            print(prgm_id,"|",scheme_id,"|",sem_id)


            progrm_cours_obj=ProgrammeCourseSemester.objects.filter(
                programme_semester__programme_id=prgm_id,
                programme_semester_id=sem_id,
                scheme_id=scheme_id
            )

            progm_course=ProgramCourseSerializer(progrm_cours_obj,many=TRUE).data
            
            
            data={
                "progmcourse":progm_course,
                
            }

            return format_response(
                True,
            SCHEME_FETCH_MSG,
            data=data,
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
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
        

