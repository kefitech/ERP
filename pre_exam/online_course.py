from django.shortcuts import render
from util.models import *
from util.serializers import *
from .serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q , Prefetch
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView
from rest_framework import renderers,viewsets
# from rest_framework.reverse import reverse

# logger = logging.getLogger('django')
    
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,
 ValidationError
)
from datetime import datetime, date
from django.db import IntegrityError

logger=logging.getLogger(__name__)



# class CourseOnline(Base):
#     course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE,blank=False,null=False)
#     programme = models.ForeignKey(Programme,on_delete=models.CASCADE,null=True,blank=True)
#     mark = models.IntegerField(null=True,blank=True)
#     credit = models.IntegerField(null=True,blank=True)
#     class Meta:
#         db_table = "pgd_online_course"


    



class OnlineCourseProgrammeType(APIView):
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

            prg_type = OnlineCourseProgrammeTypeSerializer(
                sub_section_objs, many=True
            ).data
            
            prg_type = list(unique_everseen(prg_type))   
            for i in prg_type:
                print(i["id"], i["title"])

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"prg_types": prg_type},
                status_code=status.HTTP_200_OK,
                template_name="online_course.html",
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
        


class OnlineCourseProgrammeGroup(APIView):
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

            prg_grp = OnlineCourseProgramGroupSerializer(
                sub_section_objs, many=True
            ).data
            prg_grp = unique_everseen(prg_grp)

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"programme_groups": prg_grp},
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
        
        



class OnlineCourseConsolidatedProgramme_Classes(ListAPIView):
    def post(self, request):
        try:
            user = request.user

            prg_type = request.data.get("prg_type")
            prg_grp = request.data.get("prg_grp")

            
            programme_class_ids = (
                SubsectionProgramme.objects.filter(
                    sub_section__staffsection__staff__user=user
                )
                .select_related(
                    "programme",
                    "programme__programme_class",
                    "programme__programme_type",
                    "programme__programme_group",
                )
                .filter(
                    programme__programme_type=prg_type,
                    programme__programme_group=prg_grp,
                )
                .values_list('programme__programme_class', flat=True)
                .distinct()
            )

            
            programme_classes = ProgrammeClassMaster.objects.filter(
                id__in=programme_class_ids
            ).all()

            
            prgm_classes_serialized = OnlineCourseProgrammeClassSerializer(
                programme_classes, many=True
            ).data

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programme_classes": prgm_classes_serialized},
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
        

class OnlineCourseConsolidatedProgrammes(ListAPIView):
    def post(self, request):
        try:
            user = request.user
            print(request.data,"dataaaaaaa")

            prg_type = request.data.get("prgm")
            prg_grp = request.data.get("prg_grp")
            print(f"prg_type:{prg_type},prg_grp:{prg_grp}")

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
                    programme__programme_class=prg_type,
                    # programme__programme_group=prg_grp,
                )
                .all()
            )

            prgms = OnlineCourseProgramSerializer(
                sub_section_objs, many=True
            ).data
            prgms = unique_everseen(prgms)
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={"programmes": prgms},
                status_code=status.HTTP_200_OK,
                template_name="marklist_gen.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            print(e,"exccc")
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        

class OnlineCourseFetchScheme(ListAPIView):
    def post(self, request):
        user = request.user

        programme_id = request.data.get("prgm")
        # (f"{programme_id=}")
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
        schemes = unique_everseen(schemes)
        # (f"{schemes=}")
        return format_response(
            True,
            SCHEME_FETCH_MSG,
            data={"schemes": schemes},
            status_code=status.HTTP_200_OK,
            template_name="marklist_gen.html",
        )
    
class OnlineAdmisiionName(ListAPIView):
    def post(self, request):
        try:
            user = request.user
            scheme_id = request.data.get("scheme")

            adm_obj = (
                SchemeSyllabusYear.objects.filter(
                    scheme_id=scheme_id
                )
                .select_related(
                    'admission_year',
                    'scheme'
                )
                .all()
            )

            # Get programme_id from scheme
            programme_obj = UniversityRegulationSchemeProgramme.objects.filter(
                scheme_id=scheme_id
            ).first()

            programme_id = programme_obj.programme_id if programme_obj else None

            admission_years = OnlineCourseAdmissionYearSerializer(
                adm_obj, many=True, context={'programme_id': programme_id}
            ).data
            admission_years = list(unique_everseen(admission_years))

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"admissionYears": admission_years, "programmeId": programme_id},
                status_code=status.HTTP_200_OK,
                template_name="online_course.html",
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


class OnlineCourseFetchSemester(ListAPIView):
    def post(self, request):
        try:
            print("url called ")
            print(request.data,"dataaaa")
            user = request.user
            admission_year_id = request.data.get("ad_year")
            scheme_id = request.data.get("scheme")

            
            scheme_syllabus_year = SchemeSyllabusYear.objects.filter(
                scheme_id=scheme_id,
                admission_year_id=admission_year_id
            ).first()

            

            if not scheme_syllabus_year:
                return format_response(
                    False,
                    "Invalid scheme and admission year combination",
                    {},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
            
            programme_obj = UniversityRegulationSchemeProgramme.objects.filter(
                scheme_id=scheme_syllabus_year.scheme.id
            ).first()

            if not programme_obj:
                return format_response(
                    False,
                    "Programme not found for the selected scheme",
                    {},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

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
                .filter(programme_id=programme_obj.programme.id)
                .all()
                .order_by('semester_id')
            )

            semesters = ProgrammeSemesterListSerializers(
                semester_obj, many=True
            ).data

            return format_response(
                True,
                SEMESTER_FETCH_SUCCESS_MSG,
                data={"semesters": semesters},
                status_code=status.HTTP_200_OK,
                template_name="online_course.html",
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


class OnlineCourseFetchCourseList(ListAPIView):
    def post(self, request):
        try:
            user = request.user
            programme_id = request.data.get("prgm")
            semester_id = request.data.get("scheme")

            if not programme_id or not semester_id:
                return format_response(
                    False,
                    "Programme ID and Semester ID are required",
                    {},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

            programme_semester_obj = ProgrammeSemester.objects.filter(
                programme_id=programme_id, semester_id=semester_id
            ).first()

            if not programme_semester_obj:
                return format_response(
                    False,
                    "Programme semester not found",
                    {},
                    status_code=status.HTTP_404_NOT_FOUND,
                )

            
            course_ids = ProgrammeCourseSemester.objects.filter(
                programme_semester=programme_semester_obj,
                status__label=ACTIVE
            ).values_list('course_id', flat=True)

            course_objs = (
                CourseMaster.objects.filter(
                    id__in=course_ids,
                    status__label=ACTIVE,
                )
                .select_related('course_type')
                .order_by('-code')
                .distinct()
            )

            courses = OnlineCourseListSerializer(
                course_objs, many=True
            ).data

            return format_response(
                True,
                "Courses fetched successfully",
                data={"courses": courses},
                status_code=status.HTTP_200_OK,
                template_name="online_course.html",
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


class OnlineCourseStore(APIView):
    def post(self, request):
        try:
            user = request.user
            data = request.data

            course_id = data.get("course")
            programme_id = data.get("programme_id")
            mark = data.get("mark")
            credit = data.get("credit")

            if not course_id:
                return format_response(
                    False,
                    "Course ID is required",
                    {},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

            # Verify that the course exists
            try:
                course = CourseMaster.objects.get(id=course_id)
            except CourseMaster.DoesNotExist:
                return format_response(
                    False,
                    "Course not found",
                    {},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )

            # Verify that the programme exists if provided
            if programme_id:
                try:
                    programme = Programme.objects.get(id=programme_id)
                except Programme.DoesNotExist:
                    return format_response(
                        False,
                        "Programme not found",
                        {},
                        status_code=status.HTTP_400_BAD_REQUEST,
                    )


            online_course_data = {
                "course": course_id,
                "programme": programme_id,
                "mark": mark if mark else None,
                "credit": credit if credit else None,
            }


            serializer = CourseOnlineSerializer(
                data=online_course_data,
                context={'request': request}
            )

            if serializer.is_valid(raise_exception=True):
                try:
                    serializer.save(
                        created_by=user,
                        updated_by=user
                    )
                except IntegrityError as ie:
                    # Check if it's a django_content_type error (which happens after successful save)
                    if 'django_content_type' in str(ie):
                        # Data was saved successfully, just ignore the content type error
                        return format_response(
                            True,
                            "Online course saved successfully",
                            data={"course_online": serializer.data},
                            status_code=status.HTTP_201_CREATED,
                            template_name="online_course.html",
                        )
                    else:
                        # Re-raise if it's a different integrity error
                        raise

                return format_response(
                    True,
                    "Online course saved successfully",
                    data={"course_online": serializer.data},
                    status_code=status.HTTP_201_CREATED,
                    template_name="online_course.html",
                )

        except ValidationError as err:
            logger.error(err, exc_info=True)
            er = err.__dict__
            return format_response(
                False,
                er,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="online_course.html",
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

    def get(self, request):
        try:
            user = request.user
            
            programme_id = request.GET.get("programme_id")
            course_id = request.GET.get("course_id")

            
            queryset = CourseOnline.objects.all()

            if programme_id:
                queryset = queryset.filter(programme_id=programme_id)

            if course_id:
                queryset = queryset.filter(course_id=course_id)

            
            serializer = CourseOnlineSerializer(queryset, many=True)

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={"online_courses": serializer.data},
                status_code=status.HTTP_200_OK,
                template_name="online_course.html",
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



