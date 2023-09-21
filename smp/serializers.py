import base64
import datetime
import json
import threading
from datetime import datetime as dt
from functools import reduce

from cryptography.fernet import Fernet
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from django.conf import settings

# from.models import * # importing modeles we created
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.db.models import F
from django.http import JsonResponse
from django.utils import timezone
from django.utils.encoding import (
    DjangoUnicodeDecodeError,
    force_str,
    smart_bytes,
    smart_str,
)
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers  # importing restfrmaework
from rest_framework.exceptions import AuthenticationFailed
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
)

from util.constants import *
from util.models import *  # importing modeles we created


# ====================================================SMP LISTING  STARTS===============================================
class SmpStudentDetailslistingSerializer(serializers.ModelSerializer):

    # date=serializers.SerializerMethodField()
    candidate_code = serializers.CharField(
        source="digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.candidate_code"
    )
    candidateName = serializers.SerializerMethodField()
    examcenter = serializers.SerializerMethodField()
    status = serializers.CharField(source="status.label")
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    course = serializers.CharField(
        source="digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name"
    )
    created_by = serializers.CharField(source="created_by.get_full_name")
    exam_year = serializers.CharField(
        source="digital_false_no.exam_registration_course.exam_registration.exam.year"
    )
    exam_month = serializers.CharField(
        source="digital_false_no.exam_registration_course.exam_registration.exam.month"
    )
    is_debarred = serializers.SerializerMethodField()
    debarred_from = serializers.SerializerMethodField()

    debarred_to = serializers.SerializerMethodField()

    final_decision = serializers.CharField(default="NA")

    class Meta:
        model = SmpReport
        fields = [
            "id",
            "candidateName",
            "candidate_code",
            "examcenter",
            "smp_reason",
            "status",
            "created_on",
            "course",
            "created_by",
            "exam_year",
            "exam_month",
            "is_debarred",
            "debarred_from",
            "debarred_to",
            "final_decision",
        ]

    def get_candidateName(self, obj):
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        usr_data = (
            UserProfiles.objects.filter(user=user).values("full_name").first()
        )
        if usr_data:
            return usr_data.get("full_name")
        else:
            return "NA"

    def get_examcenter(self, obj):  #
        try:
            exam = (
                obj.digital_false_no.exam_registration_course.exam_registration.exam
            )
            examcenter = (
                ExaminationCenterExamMapping.objects.filter(exam=exam)
                .first()
                .exam_center.name
            )
            return examcenter
        except:
            return "NA"

    def get_is_debarred(self, obj):
        today = timezone.now().date()
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        is_debarred = DebarredUsers.objects.filter(
            user=user, debarred_form__lte=today, debarred_to__gte=today
        ).exists()
        return is_debarred

    def get_hearing_date(self, obj):
        hearing_date = ""
        temp_obj = obj.smphearingdates_set.first()
        if temp_obj:
            hearing_date = temp_obj.date_of_hearing.strftime("%d-%m-%Y")
        return hearing_date

    def get_debarred_from(self, obj):
        today = timezone.now().date()
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        debarred = DebarredUsers.objects.filter(user=user).first()
        if debarred:
            from_date = debarred.debarred_form.strftime("%Y-%m-%d")
            return from_date
        return "NA"

    def get_debarred_to(self, obj):
        today = timezone.now().date()
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        debarred = DebarredUsers.objects.filter(user=user).first()
        if debarred:
            to_date = debarred.debarred_to.strftime("%Y-%m-%d")
            return to_date
        return "NA"


class SmpStudentsinglefetchSerializer(serializers.ModelSerializer):
    smpImages = serializers.SerializerMethodField()
    examcenter = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    course = serializers.CharField(
        source="digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name"
    )
    programme = serializers.CharField(
        source="digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.name"
    )
    exam_year = serializers.CharField(
        source="digital_false_no.exam_registration_course.exam_registration.exam.year"
    )
    exam_month = serializers.CharField(
        source="digital_false_no.exam_registration_course.exam_registration.exam.month"
    )
    is_debarred = serializers.SerializerMethodField()
    debarred_from = serializers.SerializerMethodField()

    debarred_to = serializers.SerializerMethodField()

    class Meta:
        model = SmpReport
        fields = [
            "id",
            "programme",
            "course",
            "created_by",
            "smp_reason",
            "examcenter",
            "smpImages",
            "exam_year",
            "exam_month",
            "is_debarred",
            "debarred_from",
            "debarred_to",
        ]

    def get_examcenter(self, obj):
        try:
            exam = (
                obj.digital_false_no.exam_registration_course.exam_registration.exam
            )
            examcenter = (
                ExaminationCenterExamMapping.objects.filter(exam=exam)
                .first()
                .exam_center.name
            )
            return examcenter
        except:
            return "NA"

    def get_smpImages(self, obj):

        temp = (
            SmpEvidence.objects.filter(smp_report=obj)
            .all()
            .values_list("image_url")
        )
        print(temp)
        photo_urls = (
            SmpEvidence.objects.filter(smp_report=obj)
            .all()
            .values_list("image_url")
        )
        print(f"{photo_urls=}")

        return list(
            map(lambda url: f"{settings.BASE_FILE_PATH}{url[0]}", photo_urls)
        )

    def get_created_by(self, obj):
        try:
            user = obj.created_by
            return UserProfiles.object.filter(user=user).first().full_name
        except:
            return obj.created_by.username

    def get_is_debarred(self, obj):
        today = timezone.now().date()
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        is_debarred = DebarredUsers.objects.filter(
            user=user, debarred_form__lte=today, debarred_to__gte=today
        ).exists()
        return is_debarred

    def get_hearing_date(self, obj):
        hearing_date = ""
        temp_obj = obj.smphearingdates_set.first()
        if temp_obj:
            hearing_date = temp_obj.date_of_hearing.strftime("%d-%m-%Y")
        return hearing_date

    def get_debarred_from(self, obj):
        today = timezone.now().date()
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        debarred = DebarredUsers.objects.filter(
            user=user, debarred_form__lte=today, debarred_to__gte=today
        ).first()
        if debarred:
            from_date = debarred.debarred_form.strftime("%Y-%m-%d")
            return from_date
        return "NA"

    def get_debarred_to(self, obj):
        today = timezone.now().date()
        user = (
            obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        )
        debarred = DebarredUsers.objects.filter(
            user=user, debarred_form__lte=today, debarred_to__gte=today
        ).first()
        if debarred:
            to_date = debarred.debarred_to.strftime("%Y-%m-%d")
            return to_date
        return "NA"


# ====================================================SMP LISTING ENDS ===============================================


class SubSectionCollegeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubsectionCollege
        fields = "__all__"


class CollegeCourseSerializers(serializers.ModelSerializer):
    course_id = serializers.CharField(source="prgm_cors_sem.course.id")
    course_name = serializers.CharField(source="prgm_cors_sem.course.name")

    class Meta:
        model = CollegeProgrammeCourse
        fields = ["course_id", "course_name"]
        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }
