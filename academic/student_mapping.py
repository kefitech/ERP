# import json

import ast
import json
from django.db.models import Prefetch
from django.utils import timezone
from iteration_utilities import unique_everseen

# from numpy import delete
from rest_framework import status  # basically sent back status
from rest_framework.generics import ListAPIView
from river.models import State

from academic.serializers import (
    AcademicCourseSerializer,
    AcademicProgrammeSemesterListSerializers,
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
    SubsectionProgramme,
    UniversityRegulationSchemeProgramme,
)
from util.serializers import (
    ProgrammeSerializers,
    ProgrammeTypeMasterSerializers,
    UniversityRegulationSchemeProgrammeNewSerializer,
)


class StudentMapping(ListAPIView):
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

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programme_type": prg_type},
                status_code=status.HTTP_200_OK,
                template_name="student_bulk_upload.html",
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
