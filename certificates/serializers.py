import base64
import json
from datetime import date, datetime
from multiprocessing import context
from django.db.models import Q

from django.db.models import F
from django.utils import timezone
from iteration_utilities import unique_everseen
from pytz import timezone
from rest_framework import serializers

from util.constants import *
from util.models import *
from cryptography.fernet import Fernet



def mark_decrypt(data):
    try:
        with open("pvt_key_me.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        decrypted_mark = f.decrypt(
            (str(data[2 : len(data) - 1]).encode())
        ).decode()
        return float(decrypted_mark)
    except Exception as e:
        return 0.0

class ProgrammeClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgrammeClassMaster

        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class ProgrammeCourseSerializer(serializers.ModelSerializer):

    course_id = serializers.CharField(source="course.id")
    course_code = serializers.CharField(source="course.code")
    course_name = serializers.CharField(source="course.title")


    class Meta:
        model = ProgrammeCourseSemester

        fields = ["course_id", "course_code", "course_name"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class DistrictSerializer(serializers.ModelSerializer):

    id = serializers.CharField(source="college_department.college.district.id")
    district = serializers.CharField(source="college_department.college.district.title")
    

    class Meta:
        model = CollegeProgramme

        fields = ["id", "district",]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class GenderSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserGenderMaster

        fields = ["id", "name"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class ReligionSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserReligionMaster

        fields = ["id", "name"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class AdmisnSerializer(serializers.ModelSerializer):

    class Meta:
        model = AdmissionYearMaster

        fields = ["id", "admission_year"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class CasteSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserCasteMaster

        fields = ["id", "name"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }




class ExamTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = ExamRegistrationTypeMaster

        fields = ["id", "name"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class AddressSerializers(serializers.ModelSerializer):
    add_id = serializers.CharField(source="id")
    district = serializers.CharField(source="district.title")
    district_id = serializers.CharField(source="district.id")
    province = serializers.CharField(source="province.title")
    province_id = serializers.CharField(source="province.id")
    country = serializers.CharField(source="country.title")
    country_id = serializers.CharField(source="country.id")

    class Meta:
        model = UserAddress
        fields = [
            "add_id",
            "address_type",
            "address_line_1",
            "address_line_2",
            "address_line_3",
            "zip_code",
            "district",
            "district_id",
            "province_id",
            "country_id",
            "province",
            "country",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class serializeruserprofiles(serializers.ModelSerializer):
    gender = serializers.CharField(source="gender.name", default="N.A")
    prof_id = serializers.CharField(source="id")

    email = serializers.CharField(source="user.email", read_only=True)
    photo_url = serializers.SerializerMethodField()
    date_of_birth = serializers.DateField(format="%d-%m-%Y")
    user_address = serializers.SerializerMethodField()

    class Meta:
        model = UserProfiles
        fields = [
            "prof_id",
            "full_name",
            "gender",
            "mobile_number",
            "land_number",
            "date_of_birth",
            "email",
            "photo_url",
            "user_address",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_photo_url(self, obj):
        # try:
        bytess = base64.b64decode(obj.profile_pic)
        image_url = base64.b64encode(bytess).decode()
        return image_url
        # except:
        #     return ""

    def get_user_address(self, obj):
        try:
            document = UserAddress.objects.filter(user_profile=obj.id).last()
            return AddressSerializers(document).data
        except:
            return "N.A"


class StudentDetailSerializers(serializers.ModelSerializer):

    candidate_code = serializers.CharField(
        source="student_details.candidate_code", default="NA"
    )
    candidate_firstname = serializers.CharField(
        source="student_details.student.user.first_name", default="NA"
    )
    candidate_lastname = serializers.CharField(
        source="student_details.student.user.last_name", default="NA"
    )
    college_code = serializers.CharField(
        source="colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code",
        default="NA",
    )

    college_name = serializers.CharField(
        source="colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name",
        default="NA",
    )
    programme_code = serializers.CharField(
        source="colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.code",
        default="NA",
    )
    programme_name = serializers.CharField(
        source="colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.name",
        default="NA",
    )
    programme_class = serializers.CharField(
        source="colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.programme_class.title",
        default="NA",
    )

    semester = serializers.CharField(
        source="colg_batch_prgm_sem.prgm_semester.semester.title", default="NA"
    )
    admission_year = serializers.CharField(
        source="student_details.admission_year.admission_year", read_only=True
    )
    community = serializers.CharField(
        source="student_details.student.community.name", read_only=True
    )
    scheme_code = serializers.SerializerMethodField()

    colg_bat_prg_sem_id = serializers.CharField(
        source="colg_batch_prgm_sem.id", default="NA"
    )

    class Meta:
        model = StudentSemester

        fields = (
            "id",
            "candidate_code",
            "candidate_firstname",
            "candidate_lastname",
            "college_code",
            "college_name",
            "programme_class",
            "programme_code",
            "programme_name",
            "semester",
            "admission_year",
            "community",
            "scheme_code",
            "colg_bat_prg_sem_id",
        )

    def get_college_code(self, obj):

        return (
            obj.stud_sem.order_by("-created_on")
            .first()
            .colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code
        )

    def get_college_name(self, obj):

        return (
            obj.stud_sem.order_by("-created_on")
            .first()
            .colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name
        )

    def get_programme_code(self, obj):
        return (
            obj.stud_sem.order_by("-created_on")
            .first()
            .colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.code
        )

    def get_programme_class(self, obj):
        return (
            obj.stud_sem.order_by("-created_on")
            .first()
            .colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.programme_class.title
        )

    def get_programme_name(self, obj):
        return (
            obj.stud_sem.order_by("-created_on")
            .first()
            .colg_batch_prgm_sem.college_batch_prgm.college_programm.programme.title
        )

    def get_semester(self, obj):
        val = obj.stud_sem.values(
            "colg_batch_prgm_sem__prgm_semester__semester__title"
        ).first()

        return val.get("colg_batch_prgm_sem__prgm_semester__semester__title")

    def get_scheme_code(self, obj):
        val = obj.student_details.admission_year.schemesyllabusyear_set.first()
        return val.scheme.code


class serializerstudentservicerequsts(serializers.ModelSerializer):

    application_name = serializers.CharField(
        source="student_service.name", default="NA"
    )
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    recognition_status = serializers.SerializerMethodField()
    application_code = serializers.CharField(
        source="student_service.code", default="NA"
    )
    student_personal = serializers.SerializerMethodField()
    payment_details = serializers.SerializerMethodField()
    commentsdicts = serializers.SerializerMethodField()

    class Meta:
        model = StudentServiceRequest
        fields = [
            "id",
            "student_details",
            "student_service",
            "purpose",
            "code",
            "application_name",
            "created_on",
            "created_by_id",
            "recognition_status",
            "application_code",
            "student_personal",
            "commentsdicts",
            "payment_details",
            "description",
        ]

    def get_recognition_status(self, obj):

        try:

            recognpaystatus = (
                StudentServiceRequestPaymentStatus.objects.filter(
                    student_service_request=obj.id
                ).first()
            )
            recstat = recognpaystatus.status.label

            if recstat == "FAILURE":
                return "FAILURE"
            elif recstat == "SUCCESS":
                return "SUCCESS"
            else:
                return "PRINCIPAL APPROVED"

        except:
            return "NA"

    def get_student_personal(self, obj):
        try:
            document = StudentSemester.objects.filter(
                student_details=obj.student_details
            ).last()
            return StudentDetailSerializers(document).data
        except:
            return "N.A"

    def get_payment_details(self, obj):
        try:
            payment = StudentServiceRequestPaymentStatus.objects.filter(
                student_service_request=obj.id
            ).first()
            return serializerrecognitionApplicationPaymentStatus(payment).data

        except:
            return "N.A"

    def get_commentsdicts(self, obj):
        try:

            s = obj.description

            dictionary = s

            return dictionary
        except:
            return "N.A"


class serializerrecognitionApplicationPaymentStatus(
    serializers.ModelSerializer
):
    payment_type_name = serializers.SerializerMethodField()
    date_of_payment = serializers.SerializerMethodField()

    class Meta:
        model = StudentServiceRequestPaymentStatus
        fields = [
            "id",
            "student_service_request",
            "system_unique_id",
            "payment_type",
            "amount_to_paid",
            "candidate_code",
            "description",
            "payment_type_name",
            "date_of_payment",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_payment_type_name(self, obj):
        try:
            payment_type_name = obj.payment_type.name
            return payment_type_name
        except:
            return "N.A"

    def get_date_of_payment(self, obj):
        try:
            date = tbl_payment_details.objects.filter(
                system_unique_id=obj.system_unique_id
            ).first()
            return date.last_updated_time.date().strftime("%d-%m-%Y")
        except:
            return "N.A"


class CourseTypeMasterserializer(serializers.ModelSerializer):
    class Meta:
        model = CourseTypeMaster
        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class SubCoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubCourseMaster
        fields = ["id", "name", "title", "course_type", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class CourseEditserializer(serializers.ModelSerializer):
    course_type = serializers.CharField(
        source="course_type.title", default="NA"
    )

    class Meta:
        model = CourseMaster
        fields = ["id", "title", "code", "course_type"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class ProgrammeClassSerializer(serializers.ModelSerializer):
    class Meta:

        model = ProgrammeClassMaster

        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class ProgrammeGroupSerializer(serializers.ModelSerializer):
    class Meta:

        model = ProgrammeGroupMaster

        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class ProgrammeTypeMasterSerializer(serializers.ModelSerializer):
    class Meta:

        model = ProgrammeTypeMaster

        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class ProgrammeMasterSerializer(serializers.ModelSerializer):
    class Meta:

        model = Programme

        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class CoursecheckSerializer(serializers.ModelSerializer):
    class Meta:

        model = CourseMaster

        fields = ["id", "title", "code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class AcademicProgrammeCourseSemesterSerializer(serializers.ModelSerializer):
    prg_cours_sem_id = serializers.CharField(source="id")

    class Meta:
        model = ProgrammeCourseSemester

        fields = [
            "prg_cours_sem_id",
            "programme_semester",
            "course",
            "course_order",
            "status",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class CourseSubCoursSerializer(serializers.ModelSerializer):
    sub_course_name = serializers.CharField(source="sub_course.name")
    sub_course_code = serializers.CharField(source="sub_course.code")
    sub_course_title = serializers.CharField(source="sub_course.title")

    class Meta:
        model = SubCourseMapper

        fields = [
            "id",
            "sub_course_name",
            "sub_course_code",
            "sub_course_title",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class AcademicCourseSerializer(serializers.ModelSerializer):
    prgm_course_sem_id = AcademicProgrammeCourseSemesterSerializer(many=True)
    # prgm_course_order = serializers.SerializerMethodField()
    course_type = serializers.CharField(
        source="course_type.title", default="NA"
    )

    sub_courses = CourseSubCoursSerializer(
        source="subcoursemapper_set", many=True
    )
    # sub_courses = serializers.SerializerMethodField()

    class Meta:
        model = CourseMaster

        fields = [
            "id",
            "name",
            "title",
            "description",
            "course_type",
            "code",
            "prgm_course_sem_id",
            "sub_courses",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    # def get_sub_courses(self, obj):
    #     sub_courses = obj.subcoursemapper_set.all().values("id")

    #     print("YYYYY", sub_courses)
    #     return sub_courses


class ProgrammeSemesterListSerializers(serializers.ModelSerializer):
    sem_id = serializers.CharField(source="semester.id")
    sem_title = serializers.CharField(source="semester.title")
    assigned_course_list = AcademicCourseSerializer(
        source="course_list", many=True
    )

    class Meta:
        model = ProgrammeSemester

        fields = [
            "id",
            "sem_id",
            "sem_title",
            "assigned_course_list",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


class CourseParamValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseParamsValue
        fields = ["id", "course_parmas_value", "description", "status"]

        extra_kwargs = {
            "course_parms_programme_type": {},
            "course": {},
            "sub_course": {},
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
            "status": {},
        }


class CourseParamSerializers(serializers.ModelSerializer):
    title = serializers.CharField(source="course_parms.title", default="NA")
    code = serializers.CharField(source="course_parms.code", default="NA")
    param_id = serializers.CharField(source="course_parms.id", default="NA")
    course_param_value = serializers.SerializerMethodField()

    class Meta:
        model = CourseParametersProgrammeType

        fields = ["id", "title", "code", "param_id", "course_param_value"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_course_param_value(self, obj):
        try:
            
            prgm_type = self.context["prgm_type"]
            course_id = self.context["course_id"]
            
            crs_param_val = CourseParamsValue.objects.filter(
                course_parms_programme_type_id=obj.id, course_id=course_id
            ).all()
            
            for i in crs_param_val:
                return i.course_parmas_value
        except:
            return "N.A"

        # crs_param=CourseParamValueSerializer(crs_param_val,many=True)


class CourseListSerializers(serializers.ModelSerializer):
    course_param = serializers.SerializerMethodField()
    course_type = serializers.CharField(
        source="course_type.title", default="NA"
    )

    class Meta:
        model = CourseMaster

        fields = ["id", "name", "code", "course_type", "course_param"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_course_param(self, obj):

        prgm_type = self.context["prgm_type"]
        course_id = self.context["course_id"]
        print("course", course_id)
        # serializer = self.get_serializer()
        # serializer.context["course_id"] =crs_id

        crs_param_val = CourseParametersProgrammeType.objects.filter(
            programme_type_id=prgm_type
        ).all()
        crs_param = CourseParamSerializers(
            crs_param_val,
            many=True,
            context={"prgm_type": prgm_type, "course_id": course_id},
        )
        return crs_param.data


class ProgrammeCourseMarkSemesterSerializer(serializers.ModelSerializer):

    sem_id = serializers.CharField(source="programme_semester.semester.id")
    sem_title = serializers.CharField(
        source="programme_semester.semester.title"
    )
    # course=CourseListSerializers(source ="programme_semester.course_list",many=True)
    course = serializers.SerializerMethodField()

    class Meta:
        model = ProgrammeCourseSemester

        fields = ("sem_id", "sem_title", "course")

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_course(self, obj):
        course_id = obj.course.id
        pgm_type_id = self.context["prgm_type"]
        course = CourseMaster.objects.all().filter(id=obj.course.id)
        serializer = CourseListSerializers(
            course,
            many=True,
            context={"prgm_type": pgm_type_id, "course_id": course_id},
        )
        # serializer = CourseListSerializers(course, many=True)

        return serializer.data


class SubsectionProgramTypeSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="programme.programme_type.id", default=0
    )
    title = serializers.CharField(
        source="programme.programme_type.title", default="NA"
    )

    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title")


class SubsectionProgramGroupSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="programme.programme_group.id", default=0
    )
    title = serializers.CharField(
        source="programme.programme_group.title", default="NA"
    )

    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title")


class SubsectionProgramSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(source="programme.id", default=0)
    title = serializers.CharField(source="programme.title", default="NA")
    code = serializers.CharField(source="programme.code", default="NA")

    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title","code")


class CollegeProgramSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="college_department.college.id", default=0
    )

    code = name = serializers.CharField(
        source="college_department.college.code", default="NA"
    )
    name = serializers.CharField(
        source="college_department.college.name", default="NA"
    )
    email = serializers.CharField(
        source="college_department.college.email", default="NA"
    )
    mobile = serializers.CharField(
        source="college_department.college.mobile_number", default="NA"
    )

    class Meta:
        model = CollegeProgramme
        fields = ("id", "code", "name", "email", "mobile")


class CollegeDistrictSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(source="district.id", default=0)

    code = serializers.CharField(source="district.code", default="NA")
    title = serializers.CharField(source="district.title", default="NA")

    class Meta:
        model = AffiliatedCollege
        fields = ("id", "code", "title")


class CollegeTypeSerializer(serializers.ModelSerializer):

    # id = serializers.IntegerField(source="id", default=0)

    # code = serializers.CharField(source="code", default="NA")
    # title = serializers.CharField(source="title", default="NA")

    class Meta:
        model = CollegeTypeMaster
        fields = ("id", "code", "title")

    id = serializers.IntegerField(
        source="college_department.college.id", default=0
    )

    code = name = serializers.CharField(
        source="college_department.college.code", default="NA"
    )
    name = serializers.CharField(
        source="college_department.college.name", default="NA"
    )
    email = serializers.CharField(
        source="college_department.college.email", default="NA"
    )
    mobile = serializers.CharField(
        source="college_department.college.mobile_number", default="NA"
    )

    class Meta:
        model = CollegeProgramme
        fields = ("id", "code", "name", "email", "mobile")


class CollegeSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="college_department.college.id", default=0
    )

    code = name = serializers.CharField(
        source="college_department.college.code", default="NA"
    )
    name = serializers.CharField(
        source="college_department.college.name", default="NA"
    )
    email = serializers.CharField(
        source="college_department.college.email", default="NA"
    )
    mobile = serializers.CharField(
        source="college_department.college.mobile_number", default="NA"
    )

    class Meta:
        model = CollegeProgramme
        fields = ("id", "code", "name", "email", "mobile")


class GradeCardSerializer(serializers.ModelSerializer):

    course_code = serializers.CharField(
        source="digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code"
    )
    course_type = serializers.CharField(
        source="digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id"
    )
    status = serializers.CharField(source="status.label")
    description = serializers.SerializerMethodField()


    class Meta:
        model = GradeCard
        fields = [
            "grade",
            "gpa",
            "grade_point",
            "credit_point",
            "status",
            "course_code",
            "course_type",
            "description",
        ]
        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_description(self,obj):
        try:
            return mark_decrypt(obj.description)
        except:
            return '-'
        
class SGPASerializer(serializers.ModelSerializer):

    total = serializers.SerializerMethodField()

    

    semester_id = serializers.CharField(
        source="student_semester.colg_batch_prgm_sem.prgm_semester.semester.id",
      
    )

    class Meta:
        model = SGPA
        fields = ["sgpa", "grade", "status", "total","semester_id","student_semester"]
        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def to_representation(self, instance):
            representation = super().to_representation(instance)
            # Convert fields from string to int
            representation['semester_id'] = int(representation['semester_id'])
            exam_reg = instance.exam_reg
            if exam_reg:    
                representation["exam"]=ExamRegistration.objects.filter(id = exam_reg.id,student_semester__id=representation["student_semester"]).values("exam__code","exam__title","exam__year","exam__month","exam__year").first()
            else:
                representation["exam"]=ExamRegistration.objects.filter(student_semester__id=representation["student_semester"]).values("exam__code","exam__title","exam__year","exam__month","exam__year").first()
            # Convert other fields as needed

            return representation

    def get_total(self, obj):
        try:
            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            lenth = len(obj.description) - 1
            plvfmark = obj.description[2:lenth]
            decrypted_message = f.decrypt((str(plvfmark).encode()))
            return decrypted_message.decode()
        except Exception as e:
            return ""


class StudentSerializer(serializers.ModelSerializer):
    candidate_code = serializers.CharField(source='student_semester.student_details.candidate_code')

    class Meta:
        model = ExamRegistration
        fields = ['candidate_code']


class AllSemSGPASerializer(serializers.ModelSerializer):

    total = serializers.SerializerMethodField()

    semester = serializers.CharField(
        source="student_semester.colg_batch_prgm_sem.prgm_semester.semester.title",
        default="NA",
    )
    semester_id = serializers.CharField(
        source="student_semester.colg_batch_prgm_sem.prgm_semester.semester.id",
        default="NA",
    )
    prgm_sem_id =  serializers.CharField(
        source="student_semester.colg_batch_prgm_sem.prgm_semester.id",
        default="NA")
    examtype= serializers.SerializerMethodField()

    class Meta:
        model = SGPA
        fields = ["semester","student_semester","sgpa","examtype", "grade", "status", "total","semester_id","prgm_sem_id","total_cp","core_credits_earned","elective_credits_earned","total_credits"]
        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }
        
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # Convert fields from string to int
        representation['semester_id'] = int(representation['semester_id'])
        exam_reg = instance.exam_reg
        if exam_reg:    
            representation["exam"]=ExamRegistration.objects.filter(id = exam_reg.id,student_semester__id=representation["student_semester"]).values("exam__code","exam__title","exam__year","exam__month","exam__year").first()
        else:
            representation["exam"]=ExamRegistration.objects.filter(student_semester__id=representation["student_semester"]).values("exam__code","exam__title","exam__year","exam__month","exam__year").first()
        # Convert other fields as needed

        return representation

    def get_total(self, obj):
        try:
            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            lenth = len(obj.description) - 1
            plvfmark = obj.description[2:lenth]
            decrypted_message = f.decrypt((str(plvfmark).encode()))
            return decrypted_message.decode()
        except Exception as e:
            logger.error(e,exc_info=True)
            return ""
    
    def get_examtype(self,obj):
        try:
            exam=obj.exam_reg
            examreg=ExamRegistrationCourseMapper.objects.filter(exam_registration=exam)
            for i in examreg:
                examtype=i.exam_type.name 
            return examtype
        except Exception as e:
            logger.error(e,exc_info=True)
            return ""


class StudentSemProgrammeSerializer(serializers.ModelSerializer):

    id = serializers.CharField(
        source="colg_batch_prgm_sem.prgm_semester.programme.id", default=True
    )

    title = serializers.CharField(
        source="colg_batch_prgm_sem.prgm_semester.programme.title",
        default="NA",
    )

    class Meta:
        model = StudentSemester
        fields = ["id", "title"]


class ConsolidatedStudentSemSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="colg_batch_prgm_sem.prgm_semester.semester.id",
        default="0",
    )

    title = serializers.CharField(
        source="colg_batch_prgm_sem.prgm_semester.semester.title",
        default="NA",
    )

    class Meta:
        model = StudentSemester
        fields = ["id", "title"]


class examregistrationSerializernew(serializers.ModelSerializer):
    exam_id = serializers.CharField(source="exam.id")
    exam_name = serializers.CharField(source="exam.title")
    exam_type = serializers.CharField(source="exam.exam_type.name")
    exam_code = serializers.CharField(source="exam.code")

    class Meta:
        model = ExamRegistration
        fields = ["exam_id", "exam_name", "exam_type", "exam_code"]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

class MarkGradeSerializers(serializers.ModelSerializer):
    semester=serializers.CharField(source="student_semester_course.student_semester.colg_batch_prgm_sem.prgm_semester.semester.title")
    crscode=serializers.CharField(source="student_semester_course.prgm_sem_course.course.code")
    crsname=serializers.CharField(source="student_semester_course.prgm_sem_course.course.name")
    examcode=serializers.CharField(source="exam_registration.exam.code")
    examtype=serializers.SerializerMethodField()
    camark=serializers.SerializerMethodField()
    caimp = serializers.SerializerMethodField()
    casup=serializers.SerializerMethodField()
    esamark = serializers.SerializerMethodField()
    moderation = serializers.SerializerMethodField()
    revaluationmark = serializers.SerializerMethodField()    
    scrutinymark = serializers.SerializerMethodField()
    gracemark = serializers.SerializerMethodField()
    grd=serializers.CharField(source="grade")
    gradepoint=serializers.CharField(source="gp")
    creditpoint=serializers.CharField(source="cp") 
    total=serializers.SerializerMethodField()
    status=serializers.SerializerMethodField()
    remark=serializers.SerializerMethodField()



    class Meta:
        model=GradeCardExtention
        fields=["semester","crscode","crsname","examcode","examtype","camark","caimp","casup","esamark","scrutinymark","gracemark","moderation","total","revaluationmark","grd","gradepoint","creditpoint","status","remark"]
        
    
    def get_examtype(self,obj): 
        try:
            courses=ExamRegistrationCourseMapper.objects.filter(exam_registration=obj.exam_registration,
                                                                      student_semester_course=obj.student_semester_course).first()
            if courses:
                examtype=courses.exam_type.name
                return examtype
                
            else:
                return '-'
        except Exception as e:
            logger.error(e,exc_info=True)
            return ""
        
    def get_camark(self,obj):
        try:
            
            camark=mark_decrypt(obj.ca_mrk) if obj.internal_mark_type_id is None else mark_decrypt(obj.ca_mrk_old)
            return camark
        except Exception as e:
            logger.error(e,exc_info=True)      

    def get_caimp(self,obj):
        try:
            camrkimp=mark_decrypt(obj.ca_mrk) if obj.internal_mark_type_id==2 else '-'          
            return camrkimp
        except Exception as e:
            logger.error(e,exc_info=True) 
    
    def get_casup(self,obj):
        try:
            camrksup=mark_decrypt(obj.ca_mrk) if obj.internal_mark_type_id==3 else '-'          
            return camrksup
        except Exception as e:
            logger.error(e,exc_info=True) 
#zzzz
    def get_esamark(self,obj):
        try:
            # print(obj.student_semester_course.prgm_sem_course.course.name)
            # print(obj.id)
            esamark=mark_decrypt(obj.esa_mrk)
            return esamark
        except Exception as e:
            logger.error(e,exc_info=True)       
    
    def get_moderation(self,obj):
        try:
            moderation=mark_decrypt(obj.moderation_mrk) if mark_decrypt(obj.moderation_mrk)!=0 else '-'
            return moderation
            
        except Exception as e:
            logger.error(e,exc_info=True) 
    
    def get_revaluationmark(self,obj):
        try:
            revaluationmark=mark_decrypt(obj.revaluation_mark) if mark_decrypt(obj.revaluation_mark)!=0 else '-'
            return revaluationmark
        except Exception as e:
            logger.error(e,exc_info=True) 

    def get_scrutinymark(self,obj):
        try:
            scrutinymark=mark_decrypt(obj.scrunity_mark) if mark_decrypt(obj.scrunity_mark)!=0 else '-'
            return scrutinymark
        except Exception as e:
            logger.error(e,exc_info=True)
    
    def get_gracemark(self,obj):
        try:
            gracemark=mark_decrypt(obj.grace_mrk) if mark_decrypt(obj.grace_mrk)!=0 else '-'
            return gracemark
        except Exception as e:
            logger.error(e,exc_info=True)    

    def get_total(self,obj):
        try:
            totalmark=mark_decrypt(obj.total_mark)
            return totalmark
        except Exception as e:
            logger.error(e,exc_info=True)

    def get_status(self,obj):
        try:
            status=obj.status_id

            if status==24:
                return "Present"
            elif status==25:
                return "Absent"
            elif status==48:
                return "Pass"
            elif status==49:
                return "Fail"
            else:
                return "-"
        except Exception as e:
            logger.error(e,exc_info=True)

    #Taking remarks such as witheld,notional,improvement,cancellation
    def get_remark(self,obj):
        try:
            
            
            withheldstatus=WithHeldStudentsCourse.objects.filter(digital_false_no__exam_registration_course__student_semester_course=obj.student_semester_course,
                                                                 status_id=1).first()
            
            if withheldstatus:
                if withheldstatus.status_id==1:
                    return 'Withheld'
            else:
                exmregcrsstat=ExamRegistrationCourseMapper.objects.filter(exam_registration=obj.exam_registration,
                                                    student_semester_course=obj.student_semester_course).first()

                if exmregcrsstat:
                    if exmregcrsstat.status_id==26:
                        return "Malpractice"
                    elif (exmregcrsstat.exam_type==2 and  exmregcrsstat.status_id in (24,25)):
                        return "Improvement"
                    elif exmregcrsstat.status_id in [5,65,66,69,70]:
                        remark_state = State.objects.get(id=exmregcrsstat.status_id)
                        return remark_state.label
                    elif exmregcrsstat.exam_type==4 :
                        return "Notional"
                    else:
                        return '-'
                else:
                    return '-'
        except Exception as e:
            logger.error(e,exc_info=True)



class ConsolidatedMarkSerializer(serializers.ModelSerializer):
    semester=serializers.CharField(source="student_semester_course.student_semester.colg_batch_prgm_sem.prgm_semester.semester.title")
    crscode=serializers.CharField(source="student_semester_course.prgm_sem_course.course.code")
    crsname=serializers.CharField(source="student_semester_course.prgm_sem_course.course.name")
    examcode=serializers.CharField(source="exam_registration.exam.code")
    examtype=serializers.SerializerMethodField()
    camark=serializers.SerializerMethodField()
    caimp = serializers.SerializerMethodField()
    casup=serializers.SerializerMethodField()
    esamark = serializers.SerializerMethodField()
    esamarkimp = serializers.SerializerMethodField()
    esamarksup=serializers.SerializerMethodField()
    grade= serializers.SerializerMethodField()
    total=serializers.SerializerMethodField()

    class Meta:
        model=GradeCardExtention
        fields=["semester","crscode","crsname","examcode","examtype","camark","caimp","casup","esamark","esamarkimp","esamarksup","grade","total"]
            
    def get_examtype(self,obj): 
        try:
            courses=ExamRegistrationCourseMapper.objects.filter(
                # exam_registration=obj.exam_registration,
                student_semester_course=obj.student_semester_course).first()
            if courses:
                examtype=courses.exam_type.name
                return examtype
                
            else:
                return '-'
        except Exception as e:
            logger.error(e,exc_info=True)
            return ""
        
    def get_camark(self,obj):
        try:
            
            camark=mark_decrypt(obj.ca_mrk) if obj.internal_mark_type_id is None else mark_decrypt(obj.ca_mrk_old)
            return camark
        except Exception as e:
            logger.error(e,exc_info=True)      

    def get_caimp(self,obj):
        try:
            camrkimp=mark_decrypt(obj.ca_mrk) if obj.internal_mark_type_id==2 else '-'          
            return camrkimp
        except Exception as e:
            logger.error(e,exc_info=True) 
    
    def get_casup(self,obj):
        try:
            camrksup=mark_decrypt(obj.ca_mrk) if obj.internal_mark_type_id==3 else '-'          
            return camrksup
        except Exception as e:
            logger.error(e,exc_info=True) 

#For taking regular exam marks.Take the greatest of esa mark , revision and scrutiny
    def get_esamark(self,obj):
        try:
            marks=[]
            exmregcrs=ExamRegistrationCourseMapper.objects.filter(
                                                    # exam_registration=obj.exam_registration,
                                                    student_semester_course=obj.student_semester_course,
                                                    exam_type_id=1).first()  #Regular
            marks.append(mark_decrypt(obj.revaluation_mark))
            marks.append(mark_decrypt(obj.scrunity_mark))

            gce=GradeCardExtention.objects.filter(digital_false_no__exam_registration_course=exmregcrs)
            if gce.exists():
                for i in gce:                    
                    marks.append(mark_decrypt(i.esa_mrk))                   
                esamark=max(marks)
                return esamark
                
            else:
                return '-'
            
        except Exception as e:
            logger.error(e,exc_info=True) 

#For taking imp exam marks.If esamarkimp is greater than rev and scrutiny marks then return it. Comparison with esamark regular is already done 
    def get_esamarkimp(self,obj):
        try:
            marks=[]
            exmregcrs=ExamRegistrationCourseMapper.objects.filter(
                                                    # exam_registration=obj.exam_registration,
                                                    student_semester_course=obj.student_semester_course,
                                                    exam_type_id=2).first() #improvement
            marks.append(mark_decrypt(obj.revaluation_mark))
            marks.append(mark_decrypt(obj.scrunity_mark))
            if exmregcrs:
                gce=GradeCardExtention.objects.filter(digital_false_no__exam_registration_course=exmregcrs)
                if gce.exists():
                    impmarks=mark_decrypt(gce.esa_mrk)
                    if all(impmarks>m for m in marks):
                        return impmarks
                    else:
                        return '-' 
                else:
                    return '-'                   
            else:
                return '-'       
                                            
        except Exception as e:
            logger.error(e,exc_info=True)      

#For taking supplementary marks for passed condition.If esamarksup is greater than rev and scrutiny marks then return it. Comparison with esamark regular is already done 
    def get_esamarksup(self,obj):
        try:
            marks=[]
            marks.append(mark_decrypt(obj.revaluation_mark))
            marks.append(mark_decrypt(obj.scrunity_mark))
            stu_sem_crs = StudentSemesterCourse.objects.filter(id=obj.student_semester_course_id).first()
            exmregcrs=ExamRegistrationCourseMapper.objects.filter(
                                                    # exam_registration=obj.exam_registration,
                                                    student_semester_course=obj.student_semester_course,
                                                    exam_type_id=3)
            if exmregcrs:  
                grdcrd=GradeCardExtention.objects.filter(digital_false_no__exam_registration_course__in=exmregcrs,
                                                        status_id=48).all()                                                    
                crs_pass_chk=StudentSemesterCourse.objects.filter(id=obj.student_semester_course_id,
                                                        status_id=48)
                if grdcrd and crs_pass_chk:
                    for j in grdcrd:
                        esamarksup=mark_decrypt(j.esa_mrk)
                        if all(esamarksup>m for m in marks):
                            return esamarksup
                        else:
                            return '-'
                else:
                    return '-'
            else:
                return '-'
            

        except Exception as e:
            logger.error(e,exc_info=True) 

    #For taking grade. The total mark should be the grade of highest mark of the subject out of imp,sup and reg
    def get_grade(self,obj):
        try:
            markgrade=[]
            stusemcrs=StudentSemesterCourse.objects.filter(
                                                    # exam_registration=obj.exam_registration,
                                                    id=obj.student_semester_course_id,
                                                    status_id=48
                                                    ) 
            if stusemcrs:
                for i in stusemcrs:
                    grdcrd=GradeCardExtention.objects.filter(student_semester_course=i,
                                                                status_id=48)
                    if grdcrd:
                        for j in grdcrd:
                            if j.student_semester_course.exam_reg_typ_id in [1,2,3] and j:
                                mark=mark_decrypt(j.total_mark)
                                grd=j.grade if j.grade else '-'
                                markgrade.append((mark,grd))
                        highestmark,grade=max(markgrade,key=lambda x:x[0])
                        
                    else:
                        grade='-'
                                    
                return grade
                    
            else:
                return '-'
                    
        except Exception as e:
            logger.error(e,exc_info=True)

    #For taking total mark. The total mark should be the highest mark of the subject out of imp,sup and reg
    def get_total(self,obj):
        try:
            mark=[]
            stusemcrs=StudentSemesterCourse.objects.filter(
                                                    # exam_registration=obj.exam_registration,
                                                    id=obj.student_semester_course_id,
                                                    status_id=48
                                                    ) 
            if stusemcrs:
                for i in stusemcrs:
                    grdcrd=GradeCardExtention.objects.filter(student_semester_course=i,
                                                                status_id=48)
                    if grdcrd:
                        for j in grdcrd:
                            if j.student_semester_course.exam_reg_typ_id in [1,2,3] and j:
                                totalmarklis=mark_decrypt(j.total_mark)
                                mark.append(totalmarklis)                            
                        totalmark=max(mark)
                    else:
                        totalmark='-'
                
                
                return totalmark
                    
            else:
                return '-'
                    
        except Exception as e:
            logger.error(e,exc_info=True)      


 
