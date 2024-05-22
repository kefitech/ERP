from rest_framework import serializers #importing restfrmaework
from util.models import *
from.models import *
from util.constants import *
import base64


class SectionSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    mobile = serializers.SerializerMethodField()
    empcode = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    desig = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    class Meta:
        model = StaffSection
        fields = ["name", "mobile", "empcode", "email","desig","status"]
    extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},


    }

    def get_name(self, obj):

        try:
            name = UserProfiles.objects.filter(user_id=obj.staff.user).first().full_name
            return name
        except:
            return "NA"

    def get_mobile(self, obj):

        try:
            mobile = UserProfiles.objects.filter(user_id=obj.staff.user).first().mobile_number
            return mobile
        except:
            return "NA"

    def get_empcode(self, obj):
        try:
            emp_code = StaffBase.objects.filter(user_id=obj.staff.user).first().employee_code
            return emp_code
        except:
            return "NA"

    def get_email(self, obj):
        try:
            email = UserProfiles.objects.filter( user_id=obj.staff.user).first().user.email
            return email
        except:
            return "NA"

    def get_desig(self,obj):
        try:
            designation = Group.objects.filter(user=obj.staff.user).all().values_list('name')
            # desig = str(designation)
            return designation
        except:
            return "NA"

    def get_status(self,obj):
        try:

            status = UserProfiles.objects.filter(user_id=obj.staff.user).first().user.is_active
            return status
        except:
            return "NA"

class SubSectionserializer(serializers.ModelSerializer):
    class Meta:
        model = SubsectionMaster
        fields = ["id","name"]


class SlzrUser(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['first_name','last_name','email','username']

class SlzrProfile(serializers.ModelSerializer):
    class Meta:
        model= UserProfiles
        fields=['mobile_number','gender_id']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},


        }
class SlzrProgramme(serializers.ModelSerializer):
    pclass=serializers.CharField(source='programme_class.title')

    class Meta:
        model=Programme
        fields=["id","code","title","pclass"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
class StudentListSerializer(serializers.ModelSerializer):

    code=serializers.SerializerMethodField()
    name=serializers.SerializerMethodField()
    email=serializers.SerializerMethodField()
    phone=serializers.SerializerMethodField()
    class Meta:
        model=StudentSemester
        fields=["code","name","email","phone"]
        #fields=["code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

            }
    def get_code(self,obj):
        try:
            code=StudentDetail.objects.filter(student_id=obj.student_details.student).first().candidate_code
            return code
        except:
                return "NA"

    def get_name(self,obj):
        try:
            name=UserProfiles.objects.filter(user_id=obj.student_details.student.user.id).first().full_name
            return name
        except:
                return "NA"

    def get_email(self,obj):
        try:
            email=User.objects.filter(id=obj.student_details.student.user.id).first().email
            return email
        except:
                return "NA"
    def get_phone(self,obj):
        try:
            phone=UserProfiles.objects.filter(user_id=obj.student_details.student.user.id).first().mobile_number
            return phone
        except:
                return "NA"

# class StudentDetailSerializer(serializers.ModelSerializer):

#     code=serializers.SerializerMethodField()
#     name=serializers.SerializerMethodField()
#     email=serializers.SerializerMethodField()
#     phone=serializers.SerializerMethodField()
#     fee_status=serializers.SerializerMethodField()
#     class Meta:
#         model=StudentDetail
#         fields=["code","name","email","phone","fee_status"]
#         #fields=["code"]
#         extra_kwargs ={
#             'created_on': {'write_only': True},
#             'updated_on': {'write_only': True},
#             'created_by': {'write_only': True},
#             'updated_by': {'write_only': True},

#             }
#     def get_code(self,obj):
#         try:
#             code=obj.candidate_code
#             return code
#         except:
#                 return "N/A"

#     def get_name(self,obj):
#         try:
#             name=UserProfiles.objects.filter(id=obj.student.user.id).first().full_name
#             return name
#         except:
#                 return "N/A"

#     def get_email(self,obj):
#         try:
#             email=User.objects.filter(id=obj.student.user.id).first().email
#             return email
#         except:
#                 return "N/A"
#     def get_phone(self,obj):
#         try:
#             phone=UserProfiles.objects.filter(id=obj.student.user.id).first().mobile_number
#             return phone
#         except:
#                 return "N/A"
#     def get_fee_status(self,obj):
#         try:
#             fstat=StudentBase.objects.filter(id=obj.student.id).first().fee_concession_status
#         except:
#             return "N/A"


#     # def get_religion(self,obj):
#     #     try:
#     #         religion
# class CollegeTeacherSerializer(serializers.ModelSerializer):
#     name=serializers.SerializerMethodField()
#     mobile=serializers.SerializerMethodField()
#     email= serializers.CharField(source='teacher.user.email')


#     class Meta:
#         model = CollegeTeacher
#         fields = ["id","user_id","name","beneficiary_id","date_of_appointment","date_of_relieve","designation", "mobile", "email"]
#         extra_kwargs = {
#             'created_on': {'write_only': True},
#             'updated_on': {'write_only': True},
#             'created_by': {'write_only': True},
#             'updated_by': {'write_only': True},
#         }
#     def get_name(self,object):
#         user=User.objects.filter(id=object.teacher.user.id).first()
#         fullname = user.get_full_name()
#         if user.groups.filter(name='Principal').exists():
#             design="Principal"
#         elif user.groups.filter(name='Head of the Department').exists():
#             design="Head of the Department"
#         else:
#             design="Head of the Department"
#         return fullname.title() +"("+design+")"

#     def get_mobile(self,object):
#         profile=UserProfiles.objects.filter(user_id=object.teacher.user.id).first()
#         return profile.mobile_number
class TeacherDetailsViewSerializer(serializers.ModelSerializer):
    rank = serializers.CharField(source='rank.name')
    name = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    college = serializers.SerializerMethodField()
    designation = serializers.SerializerMethodField()
    assigned_courses = serializers.SerializerMethodField()

    class Meta:
        model = TeacherBase
        fields = ['id','beneficiary_id','rank','date_of_appointment', 'name', 'profile', 'designation', 'college', 'assigned_courses']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }

    def get_name(self, obj):
        return obj.user.first_name + " " + obj.user.last_name

    def get_profile(self, obj):
        try:
            user_prf = UserProfiles.objects.filter(user_id=obj.user.id).first()
            return UserProfileForTeacherSerializer(user_prf).data
        except Exception as e:
            return {}

    def get_college(self, obj):
        try:
            return CollegeTeacher.objects.filter(teacher_id=obj.id).first().college.name
        except Exception as e:
            return 'NA'

    def get_designation(self, obj):
        try:
            return obj.user.groups.values_list('name', flat = True)[0]
        except Exception as e:
            return 'NA'

    def get_assigned_courses(self, obj):
        try:
            colg_tchr = CollegeTeacher.objects.filter(teacher_id=obj.id, status_id=ACTIVE_STATE).first()
            colg_tchr_prgrm = CollegeTeacherProgramme.objects.filter(college_teacher_id=colg_tchr.id, status_id=ACTIVE_STATE).values_list('id').distinct()
            colg_pgrm_course_tchr = CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm_id__in=colg_tchr_prgrm).values_list('colg_batch_cors_id').distinct()
            colg_prgrm_course = CollegeProgrammeCourse.objects.filter(pk__in=colg_pgrm_course_tchr).distinct()
            prgm_cors_sem_set = [pg.prgm_cors_sem for pg in colg_prgrm_course]
            return ProgramCourseListSerializers(prgm_cors_sem_set, many=True).data
        except Exception as e:
            print(e)
            return {}
class TeacherServiceHistorySerializer(serializers.ModelSerializer):

    service_history = serializers.SerializerMethodField()

    class Meta:
        model = TeacherServiceHistory
        fields = ['id', 'teacher_id', 'service_history', 'service_years']

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_service_history(self, obj):
        year = ""
        month = ""
        if obj.service_years and int(obj.service_years)  > 0:
            year =  obj.service_years + " years "
        if obj.service_month and int(obj.service_month)  > 0:
            month =  obj.service_month + " months"
        return year + month
class ProgramCourseListSerializers(serializers.ModelSerializer):

    course_name=serializers.SerializerMethodField()
    course_id=serializers.IntegerField(source="course.id",read_only=True)
    course_code=serializers.CharField(source="course.code",read_only=True)

    class Meta:
        model = ProgrammeCourseSemester

        fields = ["id","course_name","course_id","course_code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
    def get_course_name(self,obj):
        # if obj.sub_course:
        #     return obj.course.name +" ("+ obj.sub_course.name +")"
        # else:
        return obj.course.name

class TeacherDetailsSerializers(serializers.ModelSerializer):
    email = serializers.SerializerMethodField()
    gender = serializers.SerializerMethodField()
    class Meta:
        model = UserProfiles
        fields=("id","full_name","mobile_number","gender","date_of_birth","email","photo_url")
    def get_email(self,obj):
        try:
            email = User.objects.filter(user=obj.user.email).first()
            return  email.title()
        except:
         return obj.user.email

    def get_gender(self,obj):
            gender_data = UserProfiles.objects.filter(id = obj.id).values("gender").first()

            if gender_data :

                if gender_data.get("gender"):
                    gndr = UserGenderMaster.objects.filter(id=gender_data.get("gender")).first()
                    return gndr.name
                else:

                    return ''
            else:

                return ''
class CampFullListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CampMaster
        fields = ['id', 'camp_name', 'camp_district', 'camp_code']



class TeacherSemesterRegistrationStatusSerializer(serializers.ModelSerializer):

    teacher_details = TeacherDetailsViewSerializer(source='teacher')
    camp_preference = serializers.SerializerMethodField()
    teacher_question_answers = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    status = serializers.CharField(source="status.label")
    teacher_service_history_ug = serializers.SerializerMethodField()
    teacher_service_history_pg = serializers.SerializerMethodField()
    academic_year = serializers.CharField(source="academic_year.admission_year")
    user_id=serializers.CharField(source="teacher.user.id")

    class Meta:
        model = TeacherSemesterRegistrationStatus
        fields = ['id', 'term', 'teacher', 'description', 'academic_year', 'created_at', 'status', 'camp_preference', \
            'teacher_question_answers', 'teacher_service_history_ug', 'teacher_service_history_pg', 'teacher_details',
            'user_id']

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_created_at(self, obj):
        try:
            return obj.created_on.date()
        except Exception as e:
            return 'NA'

    def get_camp_preference(self, obj):
        try:
            colg_tchr = CollegeTeacher.objects.filter(teacher_id=obj.teacher_id).first()
            camp = TeacherCampPreference.objects.filter(college_teacher_id=colg_tchr.id, status_id=ACTIVE_STATE).first()
            return CampFullListSerializer(camp.camp).data
        except Exception as e:
            return 'NA'

    def get_teacher_question_answers(self, obj):
        try:
            tchr_qus_res = TeacherIndexQuestionsRespone.objects.filter(
                teacher_id=obj.teacher_id,
                status_id=ACTIVE_STATE
            ).distinct()
            return TeacherIndexQuestionsResponeSerializer(tchr_qus_res, many=True).data
        except Exception as e:
            return 'NA'

    def get_teacher_service_history_ug(self, obj):
        try:
            tchr_servce_hist = TeacherServiceHistory.objects.filter(
                teacher_id = obj.teacher_id,
                status_id = ACTIVE_STATE,
                programme_group__title = UG_PGM
            ).first()
            return  TeacherServiceHistorySerializer(tchr_servce_hist).data
        except Exception as e:
            return None

    def get_teacher_service_history_pg(self, obj):
        try:
            tchr_servce_hist = TeacherServiceHistory.objects.filter(
                teacher_id = obj.teacher_id,
                status_id = ACTIVE_STATE,
                programme_group__title = PG_PGM
            ).first()
            return  TeacherServiceHistorySerializer(tchr_servce_hist).data
        except Exception as e:
            return None



class TeacherIndexQuestionsResponeSerializer(serializers.ModelSerializer):

    question_desc = serializers.CharField(source="question.question")
    stud_details = serializers.SerializerMethodField()

    class Meta:
        model = TeacherIndexQuestionsRespone
        fields = ['id', 'teacher_id', 'question_id', 'answer', 'question_desc', 'stud_details']

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_stud_details(self, obj):
        details = {}
        if obj.id == 3:
            tchr_kinsfolk = TeachersKinsfolk.objects.filter(
                teacher_id=obj.teacher_id,
                status_id=ACTIVE_STATE
            ).first()
            if tchr_kinsfolk:
                details['code'] = tchr_kinsfolk.candidate_code
                details['name'] = tchr_kinsfolk.student_name
                return details
            else:
                return details
        else:
            return details

class UserProfileForTeacherSerializer(serializers.ModelSerializer):
    gender = serializers.CharField(source="gender.name")
    date_of_birth = serializers.SerializerMethodField()
    photo_url = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()

    class Meta:
        model = UserProfiles
        fields = ['gender', 'date_of_birth', 'photo_url', 'mobile_number', 'land_number', 'email']

    def get_date_of_birth(self, obj):
        try:
            return obj.date_of_birth.date()
        except Exception as e:
            return 'NA'

    def get_photo_url(self, obj):
        try:
            return obj.photo_url.url
        except Exception as e:
            return 'NA'

    def get_email(self, obj):
        try:
            return obj.user.email
        except Exception as e:
            return 'NA'

class BankSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserBankDetails
        fields = ['bank_code', 'bank_name', 'bank_branch', 'account_number', 'ifsc_code']

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
class CourseByBeneficiarySerializers(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    college =serializers.SerializerMethodField()
    user_group = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    service_history_ug = serializers.SerializerMethodField()
    service_history_pg = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    camp_role = serializers.SerializerMethodField()
    address=serializers.SerializerMethodField()
    photo_url = serializers.SerializerMethodField()
    # user_group = serializers.CharField(source='user.groups.name')
    class Meta:
        model = TeacherBase
        fields = ['beneficiary_id','id','full_name','college','user_group','course', \
            'service_history_ug', 'service_history_pg', 'profile', 'user_id', 'camp_role','address','photo_url']

    extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

    }

    def get_full_name(self, obj):
        try:
            full_name = UserProfiles.objects.filter(user=obj.user).first().full_name
            return  full_name.title()
        except Exception as e:
            return obj.user.username

    def get_profile(self, obj):
        profl = TeacherDetailsSerializers(UserProfiles.objects.filter(user=obj.user).first()).data
        return  profl
    def get_photo_url(self,obj):
            try:
                usrprofl = UserProfiles.objects.filter(user = obj.user).first()
                bytess = base64.b64decode(usrprofl.profile_pic)
                image_url = base64.b64encode(bytess).decode() 
                return image_url
            except:
                return ''  
    def get_college(self, obj):
        try:
            college = CollegeTeacher.objects.filter(
                teacher_id = obj.id,
                status_id=ACTIVE_STATE
            ).first()

            return college.college.name + '(' + college.college.code + ')'
        except Exception as e:
            return 'N.A'

    def get_user_group(self, obj):
        try:
            grp_name = Group.objects.filter(user=obj.user).distinct()
            grp = []
            for x in grp_name:
                grp.append(x.id)
            if PRINCIPAL_ID in grp:
                return 'Principal'
            elif HEAD_OF_DEPARTMENT_ID in grp:
                return 'HOD'
            elif LECTURE_ID in grp:
                return 'Lecture'
            else:
                return 'Teacher'

        except Exception as e:
            return 'N.A'

    def get_course(self, obj):
        try:
            collegetech = CollegeTeacher.objects.get(teacher_id=obj.id)
            collegetechprg = CollegeTeacherProgramme.objects.get(
                college_teacher_id= collegetech.id
            )
            collegprgcour = CollegeProgrammeCourseTeacher.objects.filter(
                teacher_prgm_id=collegetechprg.id
            ).last()
            return collegprgcour.colg_batch_cors.prgm_cors_sem.course.title + '(' + collegprgcour.colg_batch_cors.prgm_cors_sem.course.code + ')'
        except Exception as e:
            return 'N.A'

    def get_service_history_ug(self, obj):
        servce_ug = TeacherServiceHistory.objects.filter(
            teacher_id = obj.id,
            programme_group_id = UG_PGM
        ).first()
        if servce_ug:
            return TeacherServiceHistorySerializer(servce_ug).data
        else:
            return 'N.A'

    def get_service_history_pg(self, obj):
        servce_pg = TeacherServiceHistory.objects.filter(
            teacher_id = obj.id,
            status_id = ACTIVE_STATE,
            programme_group_id = PG_PGM
        ).first()
        if servce_pg:
            return TeacherServiceHistorySerializer(servce_pg).data
        else:
            return 'N.A'

    def get_camp_role(self, obj):
        try:
            camp_role = CampRoleAllocation.objects.filter(
                camp_user_id = obj.user_id,
                status_id = ACTIVE_STATE
            )
        except Exception as e:
            return 'N.A'

    def get_address(self, obj):
        try:
            addr = UserAddress.objects.filter(user_profile__user=obj.user).first()
            return  addr.address_line_1+" ,"+addr.address_line_2+" ,"+addr.address_line_3+" ,"+addr.district+" ,"+addr.zip_code
        except Exception as e:
            return "NA"



class ProgrammeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Programme
        fields = ['id', 'name']


class ProgrammeMasterSerializers(serializers.ModelSerializer):
    
    class Meta:
        model=Programme
        fields=["id","title","code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


