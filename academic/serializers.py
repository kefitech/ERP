import base64
import json
from datetime import date, datetime
from multiprocessing import context

from django.db.models import F
from django.utils import timezone
from iteration_utilities import unique_everseen
from pytz import timezone
from rest_framework import serializers

from util.constants import *
from util.models import *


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
    
    programme_classs = serializers.CharField(source="programme_class.title",default="NA")

    class Meta:   
        model = Programme

        fields = ["id", "title", "code","programme_duration_count","programme_classs"]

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
            "course_num",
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
    # prgm_course_sem_id = AcademicProgrammeCourseSemesterSerializer(many=True)

    prgm_course_sem_id = serializers.SerializerMethodField()
    course_order = serializers.SerializerMethodField()
    course_num = serializers.SerializerMethodField()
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
            "course_order",
            "course_num",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    # def get_sub_courses(self, obj):
    #     sub_courses = obj.subcoursemapper_set.all().values("id")

    #     return sub_courses

    def get_prgm_course_sem_id(self, obj):
        prg_sem_id = self.context.get("prgm_sem_id")
        prgm_crs_sem = ProgrammeCourseSemester.objects.filter(
            programme_semester_id=prg_sem_id, course_id=obj.id
        ).first()
        prgm_course_sem_id = -1
        if prgm_crs_sem:
            prgm_course_sem_id = prgm_crs_sem.id
        return prgm_course_sem_id

    def get_course_order(self, obj):
        prg_sem_id = self.context.get("prgm_sem_id")
        prgm_crs_sem = ProgrammeCourseSemester.objects.filter(
            programme_semester_id=prg_sem_id, course_id=obj.id
        ).first()
        course_order = -1
        if prgm_crs_sem:
            course_order = prgm_crs_sem.course_order
        return course_order

    def get_course_num(self, obj):
        prg_sem_id = self.context.get("prgm_sem_id")
        prgm_crs_sem = ProgrammeCourseSemester.objects.filter(
            programme_semester_id=prg_sem_id, course_id=obj.id
        ).first()
        course_num = -1
        if prgm_crs_sem:
            course_num = prgm_crs_sem.course_num
        return course_num


class AcademicProgrammeSemesterListSerializers(serializers.ModelSerializer):
    sem_id = serializers.CharField(source="semester.id")
    sem_title = serializers.CharField(source="semester.title")
    assigned_course_list = serializers.SerializerMethodField()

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

    def get_assigned_course_list(self, obj):
        prgm_sem_id = obj.id
        courses = AcademicCourseSerializer(
            obj.course_list,
            many=True,
            context={"prgm_sem_id": prgm_sem_id},
        ).data
        print(f"{courses=}")
        return courses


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
    status = serializers.SerializerMethodField()

    class Meta:
        model = CourseParametersProgrammeType

        fields = ["id", "title", "code", "param_id", "course_param_value","status"]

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
            if crs_param_val:
                for i in crs_param_val:
                   
                    return i.course_parmas_value
                   
            else:
                return "NA" 
        except:
            return "NA"

        # crs_param=CourseParamValueSerializer(crs_param_val,many=True)
    def get_status(self,obj):
        try:
            course_id = self.context["course_id"]
            statusval = CourseParamsValue.objects.filter(course_parms_programme_type_id=obj.id, course_id=course_id,status_id__label__in=['ACTIVE','PENDING']).all()
            for i in statusval:
               
                return i.status_id
        except:
            return "NA"
                
 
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
        
        # serializer = self.get_serializer()
        # serializer.context["course_id"] =crs_id

        crs_param_val = CourseParametersProgrammeType.objects.filter(
            programme_type_id=prgm_type
        ).all().order_by('course_parms__code')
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

    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title")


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

class CollegenewDistrictSerializer(serializers.ModelSerializer):
    # id = serializers.IntegerField(source="district.id", default=0)

    # code = serializers.CharField(source="district.code", default="NA")
    # title = serializers.CharField(source="district.title", default="NA")

    class Meta:
        model = AffiliatedCollege
        fields = ("id","name")
class CollegeDepartmentSerializer(serializers.ModelSerializer):
    # id = serializers.IntegerField(source="district.id", default=0)

    # code = serializers.CharField(source="district.code", default="NA")
    # title = serializers.CharField(source="district.title", default="NA")

    class Meta:
        model = UniversityDepartmentMaster
        fields = ("id","title")
class CollegeTypeSerializer(serializers.ModelSerializer):
    # id = serializers.IntegerField(source="id", default=0)

    # code = serializers.CharField(source="code", default="NA")
    # title = serializers.CharField(source="title", default="NA")

    class Meta:
        model = CollegeTypeMaster
        fields = ("id", "code", "title")
class ExamRegCountPrgmTypeSerializers(serializers.ModelSerializer):
    type_id=serializers.CharField(source="programme_type.id")
    group_id=serializers.CharField(source="programme_group.id")
    title=serializers.SerializerMethodField()
    # code=serializers.CharField()
    # description=serializers.CharField()

    class Meta:
        model=Programme

        fields=["type_id","group_id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
    def get_title(self, obj):
        try:
           
            prgm_type=obj.programme_type.title
            prgm_grp=obj.programme_group.title
           
            return prgm_type + "(" + prgm_grp + ")"
        except:
            return "NA"
class ExamRegCountPrgmGroupSerializer(serializers.ModelSerializer):
    programme_id=serializers.CharField(source="id")
    title=serializers.SerializerMethodField()
   
    class Meta:
        
        model=Programme
        fields=["programme_id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_title(self, obj):
        try:
           
            prgm_type=obj.programme_class.title
            prgm_grp=obj.name
            prgm_code=obj.code

            
            return prgm_type + "(" + prgm_grp + ")"+"(" + prgm_code + ")"
        except:
            return "NA"
class CampExmExamRegCountPrgmSemSerializer(serializers.ModelSerializer):
    exam_id=serializers.CharField(source='exam.id',default='NA')
    exam_title=serializers.CharField(source='exam.title',default='NA')
    exam_code=serializers.CharField(source='exam.code',default='NA')
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["id","exam_id","exam_title","exam_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

class ProgrammeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Programme

        fields = ["id","name","code","title",]

class ProgramCourseSerializer(serializers.ModelSerializer):
    program_name=serializers.CharField(source='programme_semester.programme.name',default='NA')
    program_code=serializers.CharField(source='programme_semester.programme.code',default='NA')
    programme_class=serializers.CharField(source='programme_semester.programme.programme_class.id',default='NA')
    # program_type=serializers.CharField(source='programme_semester.programme.programme_type.id',default='NA')
    semester=serializers.CharField(source='programme_semester.semester.code',default='NA')
    scheme=serializers.CharField(source='scheme.name',default='NA')
    course_code=serializers.CharField(source='course.code',default='NA')
    course_name=serializers.CharField(source='course.name',default='NA')
    course_type=serializers.CharField(source='course.course_type.id',default='NA')
    course_typename=serializers.CharField(source='course.course_type.title',default='NA')
    course_typecode=serializers.CharField(source='course.course_type.code',default='NA')

    class Meta:
        model=ProgrammeCourseSemester
        fields = ["program_name","program_code","programme_class","semester","scheme","course_code","course_name","course_order","course_type",
                  "course_typename","course_typecode","programme_class"]