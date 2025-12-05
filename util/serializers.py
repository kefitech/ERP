from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import * 
import base64
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from django.utils import timezone
from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import smart_str, force_str, smart_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.http import JsonResponse
from django.db.models import F,Q
from functools import reduce
from rest_framework.authtoken.models import Token
from django.conf import settings
from iteration_utilities import unique_everseen
from num2words import num2words
from datetime import date

import threading
from cryptography.fernet import Fernet

from simple_history.utils import bulk_create_with_history,bulk_update_with_history
#=================================User Login View=====================================================#

class UserLoginSerializers(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = ["id","username","email","password"]
       
     
#=====================================================================================================#



#==================================Change Password Serializer=========================================#



class ChangePasswordSerializer(serializers.Serializer):
    model = User

    # """
    # Serializer for password change endpoint.
    # """
    
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    
       

#=====================================================================================================#


#===========================Reset Password Email Request Serializer===================================#


class ResetPasswordEmailRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(min_length=2)

    class Meta:
        fields = ['email']

#=====================================================================================================#


#=========================Set New Password Serializer=================================================#

class SetNewPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(
        min_length=4, max_length=68, write_only=True)
    token = serializers.CharField(
        min_length=6, max_length=68, write_only=True)
    uidb64 = serializers.CharField(
        min_length=1, max_length=20, write_only=True)
    
    
  

    class Meta:
        fields = ['password','token','uidb64']

    def validate(self, attrs):
        
        try:
            password = attrs.get('password')
            
            token = attrs.get('token')
            uidb64 = attrs.get('uidb64')
            id = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(id=id)
            if not PasswordResetTokenGenerator().check_token(user, token):
                raise AuthenticationFailed('The reset link is invalid', 401)

            user.set_password(password)
            user.save()

            return (user)
        except Exception as e:
            raise AuthenticationFailed('The reset link is invalid', 401)
        return super().validate(attrs)

#=====================================================================================================#
 
#==========================================profile serializer ===================================================================================#

class AddressSerializer(serializers.ModelSerializer):
    add_id = serializers.CharField(source='id')
    district=serializers.CharField(source='district.title')
    district_id=serializers.CharField(source='district.id')
    province=serializers.CharField(source='province.title')
    province_id=serializers.CharField(source='province.id')
    country=serializers.CharField(source='country.title')
    country_id=serializers.CharField(source='country.id')
    class Meta:
        model = UserAddress
        fields = ["add_id","address_type","address_line_1","address_line_2","address_line_3","zip_code","district","district_id","province_id","country_id","province","country"]

        extra_kwargs = {
           'created_on': {'write_only': True},
           'updated_on': {'write_only': True},
           'created_by': {'write_only': True},
           'updated_by': {'write_only': True},
        }
class QualificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserQualificationMaster

        fields = ["id","name","code"]
class UserBankSerializer(serializers.ModelSerializer):
    # user = serializers.CharField(source='user.id')
    # bank_id = serializers.CharField(source='id')
    class Meta:
        model = UserBankDetails
        fields = ["bank_name","bank_branch","account_number","ifsc_code"]

        extra_kwargs = {
           'created_on': {'write_only': True},
           'updated_on': {'write_only': True},
           'created_by': {'write_only': True},
           'updated_by': {'write_only': True},
        }

class serializeruserprofile(serializers.ModelSerializer):
    gender = serializers.CharField(source='gender.name', default='N.A')
    prof_id = serializers.CharField(source='id')
    user_addrs = AddressSerializer(many=True)
    qualification = QualificationSerializer(many=True)
    bank_details = serializers.SerializerMethodField()
    referral_code = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()

    class Meta:
        model = UserProfiles
        fields = ["prof_id","full_name","gender","mobile_number","land_number","user_addrs",
            "qualification", "bank_details", "referral_code", "created_at"]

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

    def get_bank_details(self, obj):
        bnk = UserBankSerializer(UserBankDetails.objects.filter(user=obj.user).first())
        return bnk.data

    def get_referral_code(self, obj):
        try:
            teacher_ben_id = TeacherBase.objects.filter(
                status_id=ACTIVE_STATE,
                user=obj.user
            ).first().beneficiary_id
            return teacher_ben_id
        except Exception as e:
            return "N.A"


class SerializerUser(serializers.ModelSerializer): 
    user_prf = serializeruserprofile(many=True)


    class Meta:
        model = User
        fields =['id','first_name','last_name','email','username','user_prf']
        extra_kwargs = {
           'created_on': {'write_only': True},
           'updated_on': {'write_only': True},
           'created_by': {'write_only': True},
           'updated_by': {'write_only': True},    
        }




class ProfileSerializer(serializers.ModelSerializer):

    
    class Meta:
        model = UserProfiles
        fields = ['id','mobile_number']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

    
        }

#======================================================================================================================================================#


#+++++++++++++++++Academic +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


#=========================Programme Class Master Serializers================================================
class ProgrammeClassMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeClassMaster

        fields=["id","title","code","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

#===========================Programme Type Master Serializers=================================================
class ProgrammeTypeMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeTypeMaster

        fields=["id","code","title","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

#===========================Programme Group Master Serializers=======================================================
class ProgrammeGroupMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeGroupMaster

        fields=["id","title","code","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class ProgrammeTypeGroupMasterSerializers(serializers.ModelSerializer):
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




#========================Programme Duration Master Serializers=============================================
class ProgrammeDurationMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeDurationMaster

        fields=["code","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

#==========================Programme Category Master Serializers===================================================
class ProgrammeCategoryMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeCategoryMaster

    
        fields=["code","title","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
#============================Programme Master Serializers===================================================================
class ProgrammeMasterSerializers(serializers.ModelSerializer):
    
    class Meta:
        model=Programme
        fields=["id","code","title","short_description","description","programme_class","programme_type","programme_group","programme_duration","programme_duration_count"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }



#===========================Course Type Master Serializer==================================================================
class CourseTypeMasterSerializer(serializers.ModelSerializer):

    class Meta:
        model = CourseTypeMaster
        fields = ["id","title","description","code"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status': {},
            }


#=========================Course  Master serializer=======================================#
class CourseMasterSerializer(serializers.ModelSerializer):
    status = serializers.CharField(source="status.label", read_only=True)
    course_type = serializers.CharField(source="course_type.title")

    class Meta:
        model = CourseMaster
        fields = ["id", "name", "title", "description", "course_type", "code", "status"]

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'comments': {'write_only': True},
            'status': {},
            'prgm_course_sem_id' : {'read_only': True},
        }


#=========================Course  Master Details serializer=======================================#
class CourseMasterDetailsSerializer(serializers.ModelSerializer):

    course_programme_type = serializers.SerializerMethodField()
    sub_course = serializers.SerializerMethodField()
    course_class = serializers.SerializerMethodField()
    course_group = serializers.SerializerMethodField()
    course_param_values = serializers.SerializerMethodField()
    course_type = serializers.SerializerMethodField()
    course_history = serializers.SerializerMethodField()

    class Meta:
        model = CourseMaster
        fields = '__all__'

    def get_course_programme_type(self, obj):
        try:
            course_param_id = CourseParamsValue.objects.filter(course_id=obj.id)[0].course_parms_programme_type_id
            return CourseParametersProgrammeType.objects.get(id=course_param_id).programme_type.title
        except Exception as e:
            return 'NA'

    def get_course_type(self, obj):
        return obj.course_type.title


    def get_sub_course(self, obj):
        subcourse = SubCourseMaster.objects.filter(pk__in=SubCourseMapper.objects.filter(course_id=obj.id).values('sub_course_id').distinct())
        return CourseMasterDetailsSerializer(subcourse, many=True).data

    def get_course_param_values(self, obj):
        param_value_list = []
        try:
            param_values = CourseParamsValue.objects.filter(course_id=obj.id).distinct()
            for val in param_values:
                param_value_list.append({CourseParameters.objects.get(id=val.course_parms_programme_type_id).title : val.course_parmas_value})
        except Exception as e:
            pass
        return param_value_list


    def get_course_class(self, obj):
        try:
            return ProgrammeClassMaster.objects.get(id=CourseProgrammeClass.objects.get(course_id=obj.id).programme_class_id).title
        except Exception as e:
            return 'NA'

    def get_course_group(self, obj):
        try:
            return ProgrammeGroupMaster.objects.get(id=CourseProgrammeGroup.objects.get(course_id=obj.id).programme_group_id).title
        except Exception as e:
            return 'NA'

    def get_course_history(self, obj):
        return 


#=========================Course  Master serializer=======================================#
class SubCourseMasterSerializer(serializers.ModelSerializer):
    sub_course_param_values = serializers.SerializerMethodField()

    class Meta:
        model = SubCourseMaster
        fields = ["id", "name", "title", "description", "course_type", "code", "sub_course_param_values"]

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'sub_course_param_values': {'read_only': True},
            'status': {},
        }

    def get_sub_course_param_values(self, obj):
        param_value_dict = {}
        # param_values = CourseParamsValue.objects.filter(course_id=obj.id).distinct()
        # for val in param_values:
        #     param_value_dict.update( {CourseParameters.objects.get(id=val.course_parms_programme_type_id).title : val.course_parmas_value} )
        return param_value_dict

#=========================Course  Parsms Value Master serializer=======================================#
class CourseParamsValueSerializer(serializers.ModelSerializer):

    class Meta:
        model = CourseParamsValue
        fields = ["id", "course_parmas_value", "description"]

        extra_kwargs = {
            'course_parms_programme_type': {},
            'course': {},
            'sub_course': {}, 
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status': {},
        }

#=========================Sub Course  Parsms Value Master serializer=======================================#
class SubCourseParamsValueSerializer(serializers.ModelSerializer):

    class Meta:
        model = SubCourseParamsValue
        fields = ["id", "course_parms", "course_parms_value", "sub_course_mapper", "description"]

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status': {},
        }


#=========================Course Parameter Program Type serializer=======================================#
class CourseParamsProgramTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = CourseParametersProgrammeType
        fields = ["id", "course_parms", "programme_type"]

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status': {},
        }



#=========================Course Programme Class Master Serializer=======================================#
class ProgrammeClassMasterSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProgrammeClassMaster
        fields = '__all__'

#=========================Course Programme Group Master Serializer=======================================#
class ProgrammeGroupMasterSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProgrammeGroupMaster
        fields = '__all__'


#=========================Course Programme Class Serializer=======================================#
class CourseProgrammeClassSerializer(serializers.ModelSerializer):

    class Meta:
        model = CourseProgrammeClass
        fields = ["id", "programme_class"]

        extra_kwargs = {
            'course': {},
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status': {},
        }


#=========================Course Programme Group Serializer=======================================#
class CourseProgrammeGroupSerializer(serializers.ModelSerializer):

    class Meta:
        model = CourseProgrammeGroup
        fields = ["id", "programme_group"]

        extra_kwargs = {
            'course': {},
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status': {},
        }


#=========University Department Master Serializer======================

class UniversityDepartmentMasterSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = UniversityDepartmentMaster

        fields = ["id","code","title","short_description","description"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }

#======================================================================


#==================University Faculty Master Serializer=============


class FacultyMasterSerilaizers(serializers.ModelSerializer):
    class Meta:
        model = UniversityFacultyMaster

        fields = ["id","code","title","short_description","description"]
        
        extra_kwargs = {

        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
#=======================================================================


#==============University Faculty Department Serializer ===============================


class FacultyDepartmentSerializer(serializers.ModelSerializer):
    class Meta:

        model = UniversityFacultyDepartment

        fields = ["id","faculty","department"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

#============================================================================


#=============================University School Master Serializer====================================================================================


class SchoolMasterSerilaizer(serializers.ModelSerializer):
    class Meta:
        model = UniversitySchoolMaster

        fields = ["id","code","title","short_description","description"] 

        extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }



#=====================University school department serailizer=================================

class SchoolDepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = UniversitySchoolDepartment

        fields = ["id","school","department"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }
        
#===========================================================================================



#+++++++++++++++++++++++++++++Academic Ends+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++




#+++++++++++++++++++++++++++++++++Pre-Examination+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++


#=====================================================================#
#                         Exam Calendar Start                         #
#=====================================================================#

class ExaminationCalendarActivityMasterSerializer(serializers.ModelSerializer):
    
   
    class Meta:
        model = ExaminationCalendarActivityMaster

        fields = ["id","name"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }



class ExamCalendarProgrammeActivitySerializer(serializers.ModelSerializer):
    calendar_activity = serializers.CharField(source='calendar_activity.name')
    date = serializers.DateField(format="%d-%m-%Y")

    class Meta:
        model = ExaminationCalendarProgrammeActivity

        fields = ["calendar_activity","date"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }


class ExamCalPrgmSerializer(serializers.ModelSerializer):
    activity_list = ExamCalendarProgrammeActivitySerializer(many=True,read_only=True)
    program_grp = serializers.CharField(source='programme.programme_group.code')
    program_type = serializers.CharField(source='programme.programme_type.title')
    program_cls = serializers.CharField(source='programme.programme_class.title')
    semester = serializers.CharField(source='semester.name')
    programme = serializers.CharField(source='programme.name')
    
    class Meta:
        model = ExaminationCalendarProgramme

        fields = ["programme","program_grp","program_type","program_cls","semester","activity_list"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }




class ExamCalendarSerializer(serializers.ModelSerializer):
   
    academic_year = serializers.CharField(source='academic_year.academic_year')
    calendar_programme = ExamCalPrgmSerializer(many=True, read_only=True)
    status = serializers.CharField(source='status.label')
    created_on_date = serializers.DateTimeField(source='created_on',format="%d-%m-%Y")
    class Meta:
        model = ExaminationCalendar

        fields = ["id","name","code","academic_year","created_on_date","description","calendar_programme","status"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }

class CalendarDeleteSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = ExaminationCalendar
 
        fields = ["id","comments","updated_by","updated_on"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
class CalendarProgramDeleteSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = ExaminationCalendarProgramme
 
        fields = ["id","comments","updated_by","updated_on"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
class CalendarProgramActivityDeleteSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = ExaminationCalendarProgrammeActivity
 
        fields = ["id","comments","updated_by","updated_on"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields =['name']

class CalendarHistorySerializer(serializers.ModelSerializer):
     updated_by = serializers.CharField(source='history_user.username')
     created_by = serializers.CharField(source='created_by.username')
     designation = GroupSerializer(source='history_user.groups',many=True)
     updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     class Meta:
       
       model =   HistoricalExaminationCalendar
       fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]


class ExaminationHistorySerializer(serializers.ModelSerializer):
     updated_by = serializers.SerializerMethodField()
     created_by = serializers.SerializerMethodField()
     designation = GroupSerializer(source='history_user.groups',many=True)
     updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     class Meta:       
       model =   HistoricalExamination
       fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]
     def get_updated_by(self,object):
         user=User.objects.filter(id=object.history_user.id).first()
         return user.get_full_name()
     def get_created_by(self,object):
         user=User.objects.filter(id=object.created_by.id).first()
         return user.get_full_name()

#for list

class CalendarActivityMstListSerializer(serializers.ModelSerializer):
    
   
    class Meta:
        model = ExaminationCalendarActivityMaster

        fields = ["id","name"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }



class CalendarActivityListSerializer(serializers.ModelSerializer):
    calendar_activity = serializers.CharField(source='calendar_activity.name')
    date = serializers.DateField(format="%d-%m-%Y")

    class Meta:
        model = ExaminationCalendarProgrammeActivity

        fields = ["calendar_activity","date"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }


class CalPrgmListSerializer(serializers.ModelSerializer):
    activity_list = CalendarActivityListSerializer(many=True,read_only=True)
    program_grp = serializers.CharField(source='programme.programme_group.code')
    program_type = serializers.CharField(source='programme.programme_type.title')
    program_cls = serializers.CharField(source='programme.programme_class.title')
    semester = serializers.CharField(source='semester.name')
    programme = serializers.CharField(source='programme.name')
    
    class Meta:
        model = ExaminationCalendarProgramme

        fields = ["programme","program_grp","program_type","program_cls","semester","activity_list"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }




class CalendarListSerializer(serializers.ModelSerializer):
   
    academic_year = serializers.CharField(source='academic_year.academic_year')
    calendar_programme = CalPrgmListSerializer(many=True, read_only=True)
    status = serializers.CharField(source='status.label')
    created_on_date = serializers.DateTimeField(source='created_on',format="%d-%m-%Y")
    class Meta:
        model = ExaminationCalendar

        fields = ["id","name","code","academic_year","created_on_date","description","calendar_programme","status"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }

#=====================================================================#
#                         Exam Calendar End                           #
#=====================================================================#
#=============================================================================================================================


#=============================================================================================================================




#=====================================================Camp management=========================================================#s
 
#=================Camp Master Serializer======================
 
class CampMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model = CampMaster
 
        fields = ["id","camp_name","camp_disp_name","camp_district","camp_landmark","camp_type"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }

#=================Sub Camp Master Serializer======================
 
class SubCampMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model = SubCampMaster
 
        fields = ["id","name","camp","display_name","district","land_mark"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }              

 #=================Camp Type Master Serializer======================
 
class CampTypeMasterSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampTypeMaster
 
        fields = ["id","name"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
        
class DistrictSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = District
 
        fields = ["id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
    
        }
    
        
#=================Camp schedule Serializer======================
 
class CampScheduleSerializers(serializers.ModelSerializer):
    
    # camp_display_name = serializers.SerializerMethodField()
    
    class Meta:
        
        model = CampSchedule
 
        fields = ["id","sub_camp","start_date","end_date","month","year","camp_display_name"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }

    # def get_camp_display_name(self, obj):
    #     return obj.camp_display_name.title()
        
        
class CampScheduleCourseMappingSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = CampScheduleCourse
 
        fields = ["id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        'camp_schedule': {},
        'course_id':{}
        
    
        }
        
class CampSecduleCouresSerializer(serializers.ModelSerializer):
    couser_id = serializers.CharField(source='exam_schedule.programme_semester_course.course.id')
    couser_name = serializers.CharField(source='exam_schedule.programme_semester_course.course.title')
    class Meta:
        model = CampScheduleCourse
        fields = ["couser_id","couser_name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
      
        
class CampScheduleProgrammappingSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = CampScheduleProgramme
 
        fields = ["id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        'camp_schedule': {'write_only': True}
    
        }
        
        
        
class CampScheduleUpdateSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampSchedule
 
        fields = ["id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        'end_date': {'write_only': True},
        'start_date': {'write_only': True}       
        
    
        }
        
        

        

        
        
class ProgrammeGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgrammeGroupMaster
        fields = ['id','title']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
        
class ProgSerializer(serializers.ModelSerializer):
 
    class Meta:
        model = Programme
        fields = ['id','title']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

#=================Camp Approval Serializer======================

class CampMasterApprovalSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampMaster
 
        fields = ["id","comments","updated_by","updated_on"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
         
        }


class UpdateSerializer(serializers.ModelSerializer):
    updated_by = serializers.CharField(source='history_user.first_name')
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y")
    updated_time = serializers.DateTimeField(source="updated_on", format=" %H:%M:%S")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %H:%M:%S")
    class Meta:
        model = HistoricalCampMaster
        fields = ["id","comments","created_on","history_user","updated_by","designation","updated_on","updated_time"]

class CampSerializers(serializers.ModelSerializer):
    camp_type_title=serializers.CharField(source="camp_type.name")
    district_name=serializers.CharField(source="camp_district.title")
    class Meta:
        model = CampMaster
 
        fields = ["id","camp_name","camp_code","camp_disp_name","camp_district","camp_landmark","camp_type","camp_type_title","district_name","status"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}     
        } 

class CampMasterApprovalDataSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="created_by.first_name",read_only=True)
    user_id=serializers.IntegerField(source="created_by.id",read_only=True)
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    class Meta:
        model = CampMaster

        fields = ["id","created_on","created_by","user_name","camp_disp_name","user_id","status","camp_district"]

class CampMasterFilterSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="created_by.first_name",read_only=True)
    status_name = serializers.CharField(source='status.label')
    
    district_name=serializers.CharField(source="camp_district.title")
    created_on = serializers.DateTimeField(format="%Y-%m-%d ")
    class Meta:
        model = CampMaster

        fields = ["id","created_on","district_name","status","camp_disp_name","created_by","user_name","status_name"]  


class SubcampData(serializers.ModelSerializer):
    district=serializers.CharField(source="district.title")
    class Meta:
        model = SubCampMaster
        fields = ["name","display_name","district","land_mark","code"]
#=================Sub Camp Approval Serializer======================

class SubCampHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.CharField(source='history_user.first_name')
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y")
    updated_time = serializers.DateTimeField(source="updated_on", format=" %H:%M:%S")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %H:%M:%S")
    class Meta:
        model = HistoricalSubCampMaster
        
        fields = ["id","comments","created_on","history_user","updated_by","designation","updated_on","updated_time"]

class SubCampMasterApprovalSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = SubCampMaster
 
        fields = ["id","comments","updated_by","updated_on"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
            
        }
class SubCampSerializers(serializers.ModelSerializer):
    maincamp=serializers.CharField(source="camp.camp_disp_name")
    maincampcode=serializers.CharField(source="camp.camp_code")
    camp_type_title=serializers.CharField(source="camp.camp_type.name")
    district_name=serializers.CharField(source="district.title")
    class Meta:
        model = SubCampMaster
 
        fields = ["id","name","code","camp","display_name","district","land_mark","status","district_name","camp_type_title","maincamp","maincampcode"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
           
        }  

       
class SubCampMasterApprovalDataSerializers(serializers.ModelSerializer):
    maincamp=serializers.CharField(source="camp.camp_disp_name")
    user_name=serializers.CharField(source="created_by.first_name",read_only=True)
    user_id=serializers.IntegerField(source="created_by.id",read_only=True)
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    class Meta:
        model = SubCampMaster

        # fields = '__all__'
        fields = ["id","created_on","created_by","user_name","display_name","user_id","status","maincamp"]



class SubCampMasterFilterSerializers(serializers.ModelSerializer):
    maincamp=serializers.CharField(source="camp.camp_disp_name")
    user_name=serializers.CharField(source="created_by.first_name",read_only=True)
    status_name = serializers.CharField(source='status.label')
    
    district_name=serializers.CharField(source="district.title")
    created_on = serializers.DateTimeField(format="%Y-%m-%d ")
    class Meta:
        model = SubCampMaster

        # fields = '__all__'
        fields = ["id","created_on","district_name","status","display_name","created_by","user_name","status_name","maincamp"]
    


#=================Roll Allocation Approval Serializer======================
class OfficialsAllocationSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    user_name_last=serializers.CharField(source="camp_user.last_name",read_only=True)
    user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    course_name=serializers.CharField(source="camp_course.course.name",read_only=True)
    course_id=serializers.IntegerField(source="camp_course.id",read_only=True)
    designation=serializers.CharField(source="camp_group.group.name",read_only=True)
    camp_name=serializers.CharField(source="camp_schedule.sub_camp.name",read_only=True)
    start_date=serializers.DateField(source="camp_schedule.start_date",format="%d-%m-%Y",read_only=True)
    # startdate=serializers.DateField(source="camp_schedule.start_date",format="%d-%m-%Y")
    end_date=serializers.DateField(source="camp_schedule.end_date",format="%d-%m-%Y",read_only=True)
    camp_code=serializers.CharField(source="camp_schedule.sub_camp.code",read_only=True)
    district=serializers.CharField(source="camp_schedule.sub_camp.district.title",read_only=True)
    class Meta:
        model = CampRoleAllocation

        fields = ["id","user_name","user_name_last","user_id","course_name","course_id","camp_name","start_date","end_date","camp_code","status","district","designation"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }

class RoleHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y")
    updated_time = serializers.DateTimeField(source="updated_on", format=" %H:%M:%S")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %H:%M:%S")
    class Meta:
        model = HistoricalCampRoleAllocation
        fields = ["id","comments","created_on","history_user","updated_by","designation","updated_on","updated_time","created_by"]
    def get_updated_by(self,object):
         user=User.objects.filter(id=object.history_user.id).first()
         return user.get_full_name()
    def get_created_by(self,object):
         user=User.objects.filter(id=object.created_by.id).first()
         return user.get_full_name()


class RoleAllocationApprovalSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampRoleAllocation
 
        fields = ["id","comments","updated_by","updated_on","status_id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
     
        }

class DeputyChairmanApprovalDataSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="created_by.first_name",read_only=True)
    user_id=serializers.IntegerField(source="created_by.id",read_only=True)
    class Meta:
        model = CampRoleAllocation

        fields = ["id","created_on","created_by","user_name","user_id","status"]

class RoleAllocationFilterDataSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="created_by.first_name",read_only=True)
    user_id=serializers.IntegerField(source="created_by.id",read_only=True)
    created_on = serializers.DateTimeField(format="%Y-%m-%d ")
    class Meta:
        model = CampRoleAllocation

        fields = ["id","created_on","created_by","user_name","user_id","status"]


   

class ProgramClassProgramListSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = Programme
 
        fields = ["id","title","programme_class"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
       
        
    
        }
        
class CourseSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CourseMaster
 
        fields = ["id","name"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
       
        }
        
        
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


class ChairmanAllocationSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampRoleAllocation
 
        fields = ["id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        'camp_course_id':{},
        'camp_user_id':{}
        
    
        }

        
class UserListSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = User
 
        fields = ["id","first_name","last_name"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }
        
        
class CampScheduleCampSerializers(serializers.ModelSerializer):
    subcamp_name=serializers.CharField(source="sub_camp.name",read_only=True)
    subcamp_id=serializers.IntegerField(source="sub_camp.id",read_only=True)
    subcamp_display_name=serializers.CharField(source="sub_camp.display_name",read_only=True)
    
    class Meta:
        model = CampSchedule
        fields = ["subcamp_name","subcamp_id","subcamp_display_name","camp_display_name","id"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
        
class CampScheduleCourseSerializers(serializers.ModelSerializer):
    # course_name=serializers.CharField(source="course.name",read_only=True)
    # course_id=serializers.IntegerField(source="course.id",read_only=True)
    course_name=serializers.CharField(source="exam_schedule.programme_semester_course.course.name",read_only=True)
    course_id=serializers.IntegerField(source="exam_schedule.programme_semester_course.course.id",read_only=True)
    course_code=serializers.CharField(source="exam_schedule.programme_semester_course.course.code",read_only=True)
    program_name=serializers.CharField(source="exam_schedule.programme_semester_course.programme_semester.programme.title")
    program_code=serializers.CharField(source="exam_schedule.programme_semester_course.programme_semester.programme.code")
    program_id=serializers.IntegerField(source="exam_schedule.programme_semester_course.programme_semester.programme.id",read_only=True)
    program_class=serializers.CharField(source="exam_schedule.programme_semester_course.programme_semester.programme.programme_class.title")

    class Meta:
        model = CampScheduleCourse
        fields = ["program_id","program_class","course_name","course_id","course_code", "camp_schedule_id","program_name","program_code"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
class CampPrgmSerializers(serializers.ModelSerializer):
    # course_name=serializers.CharField(source="course.name",read_only=True)
    # course_id=serializers.IntegerField(source="course.id",read_only=True)
    course_name=serializers.CharField(source="exam_schedule.programme_semester_course.course.name",read_only=True)
    course_id=serializers.IntegerField(source="exam_schedule.programme_semester_course.course.id",read_only=True)
    course_code=serializers.CharField(source="exam_schedule.programme_semester_course.course.code",read_only=True)
    
    class Meta:
        model = CampScheduleCourse
        fields = ["course_name","course_id","course_code"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
class CampSchedulePrgmSerializers(serializers.ModelSerializer):
    
    # course_name=serializers.CharField(source="exam_schedule.programme_semester_course.course.name",read_only=True)
    course_id=serializers.IntegerField(source="exam_schedule.programme_semester_course.course.id",read_only=True)
    # course_code=serializers.CharField(source="exam_schedule.programme_semester_course.course.code",read_only=True)
    program_name=serializers.CharField(source="exam_schedule.programme_semester_course.programme_semester.programme.title")
    program_code=serializers.CharField(source="exam_schedule.programme_semester_course.programme_semester.programme.code")
    program_id=serializers.IntegerField(source="exam_schedule.programme_semester_course.programme_semester.programme.id",read_only=True)
    class Meta:
        model = CampScheduleCourse
        fields = ["program_id","program_name","program_code","camp_schedule_id","course_id"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    # def get_course(self,object):
    #     course=CampPrgmSerializers(object,many=True).data
    #     return course
        

class CampScheduleSubcampSerializers(serializers.ModelSerializer):
    # subcamp_name=serializers.CharField(source="sub_camp.name",read_only=True)
    # subcamp_id=serializers.IntegerField(source="sub_camp.id",read_only=True)
    class Meta:
        model = CampSchedule
        fields = ["id","camp_display_name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }

class ChairmanlistAllocationSerializers(serializers.ModelSerializer):
    
    user_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    course_name=serializers.CharField(source="camp_course.name",read_only=True)
    course_id=serializers.IntegerField(source="camp_course.id",read_only=True)
    program_name=serializers.CharField(source="camp_program.title",read_only=True)
    program_id=serializers.IntegerField(source="camp_program.id",read_only=True)
    
    class Meta:
        model = CampRoleAllocation
 
        fields = ["id","user_name","user_id","course_name","course_id","program_name","program_id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
        
class ExamSerializermonthyear(serializers.ModelSerializer):
    
    class Meta:
        model = Examination

        fields = ["id","title","code","month","year"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
           
        }


class ExamNameSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Examination

        fields = ["id","title","code","month","year"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
           
        }


class ExamPrgmSemSerializer(serializers.ModelSerializer):
    prg_title = serializers.CharField(source="programme_semester.programme.title")
    prg_id = serializers.CharField(source="programme_semester.programme.id")
    prg_code = serializers.CharField(source="programme_semester.programme.code")
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["prg_id","prg_title","prg_code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
           
        }


class TeacherServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherServiceHistory
        fields=['service_years','service_month']
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }


class ScheduleTeacherSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher_prgm.college_teacher.teacher.user.first_name')
    teacher_last= serializers.CharField(source='teacher_prgm.college_teacher.teacher.user.last_name')
    teacher_id = serializers.CharField(source='teacher_prgm.college_teacher.teacher.user.id')
    benefiary_id = serializers.CharField(source='teacher_prgm.college_teacher.teacher.beneficiary_id')
    service_status = serializers.SerializerMethodField()
    full_name_data = serializers.SerializerMethodField()
    class Meta:
        model = CollegeProgrammeCourseTeacher
        fields =['teacher_name','teacher_id','benefiary_id','teacher_last','service_status','full_name_data']
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
    def get_service_status(self,object):
        tech_base = TeacherBase.objects.filter(user=object.teacher_prgm.college_teacher.teacher.user).first()
        tech_service = TeacherServiceHistory.objects.filter(teacher=tech_base).all()
        techserviceserializer=TeacherServiceSerializer(tech_service,many=True)
        return techserviceserializer.data


    def get_full_name_data(self,object):
        try:
            full_name = UserProfiles.objects.filter(user=object.teacher_prgm.college_teacher.teacher.user).first().full_name
            return  full_name.title()
        except:    
         return object.user.username

class ExaminerallocationDataobjectSerializers(serializers.ModelSerializer):
    first_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    last_name=serializers.CharField(source="camp_user.last_name",read_only=True)
    contact = serializers.SerializerMethodField()
    # user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    class Meta:
        model = CampRoleAllocation
        fields = ["first_name","last_name","contact","id"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }

    def get_contact(self,obj):

        usr_profile = UserProfiles.objects.filter(user_id = obj.camp_user.id)
        return usr_profile[0].mobile_number

class ExaminerFilterDataSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    user_id=serializers.IntegerField(source="created_by.id",read_only=True)
    created_on = serializers.DateTimeField(format="%Y-%m-%d ")
    start_date=serializers.CharField(source="camp_schedule.start_date",read_only=True)
    end_date=serializers.CharField(source="camp_schedule.end_date",read_only=True)
    camp_name=serializers.CharField(source="camp_schedule.camp_display_name",read_only=True)
    subcamp_name=serializers.CharField(source="camp_schedule.sub_camp.name",read_only=True)
    camp_code=serializers.CharField(source="camp_schedule.sub_camp.code",read_only=True)
    district=serializers.CharField(source="camp_schedule.sub_camp.district.title",read_only=True)
    course_name=serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.course.name",read_only=True)
    chief_examiner=camp_code=serializers.CharField(source="camp_user.username",read_only=True)
    class Meta:
        model = CampRoleAllocation
        fields = ["id","created_on","created_by","user_name","course_name","user_id","status","start_date","end_date","district","camp_code","subcamp_name","camp_name","chief_examiner"]
#=================CampOfficialallocation===============================================================

class CampRoleAllocationSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampRoleAllocation
        
        fields = ["camp_user"]      
        extra_kwargs = {
            'camp_group':{},
            
            'camp_schedule': {},
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

        
        
        }


class CollegeProgrammeCourseSerializers(serializers.ModelSerializer):
    collge_id = serializers.CharField(source="colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.id")
    collge_name = serializers.CharField(source="colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name")
    class Meta:
        model = CollegeProgrammeCourse
        fields = ["collge_id","collge_name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }


class CampOfficialAllocationSerializers(serializers.ModelSerializer):
    
    user_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    designation=serializers.CharField(source="camp_group.group.name",read_only=True)
    camp=serializers.CharField(source="camp_schedule.sub_camp.name",read_only=True)

    class Meta:
        model = CampRoleAllocation
 
        fields = ["id","user_name","user_id","designation","camp"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }


class GroupListSerializers(serializers.ModelSerializer):
    class Meta:
        model = Group

        fields = ["id","name"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }

class CampOfficialAllocationUpdateSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampRoleAllocation
 
        fields = ["id","camp_user"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }



#============================  START  Deputy Chairman Allocation  =============================#



class DeputyChairmanlistAllocationSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    user_lastname=serializers.CharField(source="camp_user.last_name",read_only=True)
    user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    chairman_name=serializers.CharField(source="parent.camp_user.first_name",read_only=True)
    chairman_lastname=serializers.CharField(source="parent.camp_user.last_name",read_only=True)
    course_name=serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.course.name",read_only=True)
    #course_type=serializers.CharField(source="camp_course.course.course_type.title",read_only=True)
   # course_id=serializers.IntegerField(source="camp_course.id",read_only=True)
    camp_name=serializers.CharField(source="camp_schedule.sub_camp.name",read_only=True)
    maincamp_name=serializers.CharField(source="camp_schedule.sub_camp.camp.camp_name",read_only=True)
    startdate=serializers.DateField(source="camp_schedule.start_date",format="%d-%m-%Y")
    enddate=serializers.DateField(source="camp_schedule.end_date",format="%d-%m-%Y")
   # program_name=serializers.CharField(source="camp_schedule.program_list.title",read_only=True)
    class Meta:
        model = CampRoleAllocation
        fields = ["id","user_name","user_id","course_name","camp_name","startdate","enddate","status","chairman_name","maincamp_name","user_lastname","chairman_lastname"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }


class CampRoleAllocationSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = CampRoleAllocation
 
        fields = ["id","camp_user","camp_schedule","camp_course"]
       
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }


#============================  END  Deputy Chairman Allocation  ===============================#

#============================  Camp Schedule Approval  ===============================#       

class ScheduleFilterSerializers(serializers.ModelSerializer):
    subcamp_name=serializers.CharField(source="sub_camp.name",read_only=True)
    campdisplay_name=serializers.CharField(source="sub_camp.camp.camp_name")
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    address = serializers.SerializerMethodField()
    #courselist=CourseSerializer(source="course_list",many=True) 
    class Meta:
        model = CampSchedule

        fields = ["id","subcamp_name","start_date","end_date","status","campdisplay_name","camp_display_name","address"]
    def get_address(self,obj):
        camp_id = obj.sub_camp.camp.id
        data = CampMasterAddress.objects.filter(camp_id = camp_id)
        for i in data:
            return i.address_line_1
class CampScheduleApprovalSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampSchedule

        fields = ["id","comments","updated_by","updated_on"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
     
        }

class CampSchDataSerializers(serializers.ModelSerializer):
    class Meta:
        model = CampSchedule
        fields = ["id","camp_display_name","start_date","end_date"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }

class ScheduleHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%Y-%m-%d ")
    updated_time = serializers.DateTimeField(source="updated_on", format=" %H:%M:%S")
    created_on = serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    
    class Meta:
        model = HistoricalCampSchedule
        fields = ["id","comments","created_on","history_user","updated_by","designation","updated_on","updated_time"]
    def get_updated_by(self,object):
        user=User.objects.filter(id=object.history_user.id).first()
        return user.get_full_name()

       
#=============================  Get Exam  ===============================================#

class FeeSerializer(serializers.ModelSerializer):
    fee_param=serializers.CharField(source="fee_parameter.name")
    fee_cat=serializers.CharField(source="fee_category.name")
    class Meta:
        
        model=FeeDefinition
        fields=["id","fee_param","fee_cat","amount"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }  

class ProgrammeSemesterExamSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source='programme.name')
    semester_id=serializers.CharField(source='semester.id')
    semester=serializers.CharField(source='semester.title')
    # fee_list=FeeSerializer(many=True)
    # fee_list_data = serializers.SerializerMethodField()
    class Meta:
        model = ProgrammeSemester

        fields = ["programme","semester_id","semester"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    # def get_fee_list_data(self,object):
        
    #     fee_data =FeeDefinition.objects.filter(programme_semester=object.id).order_by('fee_parameter__name')
   
    #     fee_data_serial=FeeSerializer(fee_data,many=True)
    #     return fee_data_serial.data


class SchemeMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchemeMaster

        fields = ["id","title"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }


class ExamScheduleSerializer(serializers.ModelSerializer):
    course=serializers.CharField(source='programme_semester_course.course.name')
    prgm = serializers.CharField(source='programme_semester_course.programme_semester.programme.title')
    sem = serializers.CharField(source='programme_semester_course.programme_semester.semester.title')
    course_exam_type=serializers.CharField(source='exam_type.name')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    # status = serializers.SerializerMethodField()
    class Meta:
        model = ExaminationSchedule

        fields = ["id","programme_semester_course","prgm","sem","start_date","end_date","time_display_name","start_time","end_time","course","course_exam_type","status"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }



class ExamDateSerializer(serializers.ModelSerializer):
    purpose_name=serializers.CharField(source='purpose.name')
    title=serializers.CharField(source='exam.title')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    status=serializers.CharField(source='status.label')
    class Meta:
        model = ExaminationDate
        fields = ["purpose_name","start_date","end_date","title","status"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'exam':{},
            'status':{}
            }

class ExamAdmissionYearSerializer(serializers.ModelSerializer):
    admission_year=serializers.CharField(source="admission_year.admission_year")
    class Meta:
        model = ExaminationAdmissionYear

        fields = ["admission_year"]


        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status':{}
            }

class ExamProgrammeSemesterMappingSerializer(serializers.ModelSerializer):
    programme_id=serializers.CharField(source="programme_semester.programme.id")
    programme=serializers.CharField(source="programme_semester.programme.title")
    programme_code=serializers.CharField(source="programme_semester.programme.code")
    semester_id=serializers.CharField(source="programme_semester.semester.id")
    semester=serializers.CharField(source="programme_semester.semester.title")
    scheme_id=serializers.CharField(source="scheme.id")
    scheme=serializers.CharField(source="scheme.name")
    programme_type=serializers.CharField(source="programme_semester.programme.programme_type.title")
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["scheme","semester","programme","scheme_id","semester_id","programme_id","programme_type","programme_code"]        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }



class ExamSerializer(serializers.ModelSerializer):
    purpose_list=ExamDateSerializer(many=True)
    schedule_list=ExamScheduleSerializer(many=True)
    exam_type=serializers.CharField(source="exam_type.name")
    season=serializers.CharField(source="season.title")
    qp_delivery_type=serializers.CharField(source="question_paper_delivery_type.name")
    admission_yr=ExamAdmissionYearSerializer(many=True)
    prgm_sem=ProgrammeSemesterExamSerializer(many=True)
    prgm_details=ExamProgrammeSemesterMappingSerializer(many=True)
    status = serializers.CharField(source='status.label')
    sch_status = serializers.SerializerMethodField()
    purpose_status = serializers.SerializerMethodField()
    class Meta:
        model = Examination

        fields = ["id","sch_status","purpose_status","title","exam_type","qp_delivery_type","season","month","year","code","purpose_list","schedule_list","prgm_details","admission_yr","prgm_sem","status"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }
    @staticmethod
    def setup_eager_loading(queryset):
        """ Perform necessary eager loading of data. """
        queryset = queryset.prefetch_related('admission_yr','prgm_sem','prgm_details')
        return queryset
    def get_sch_status(self,object):
        exm_schld =ExaminationSchedule.objects.filter(exam=object.id,status__label__in=["ACTIVE","PENDING"])
        exm_schld_serial=ExamScheduleSerializer(exm_schld,many=True)
        return exm_schld_serial.data

    def get_purpose_status(self,object):
        exm_purpo =ExaminationDate.objects.filter(exam=object.id,status__label__in=["ACTIVE","PENDING"])
        exm_purpo_serial=ExamDateSerializer(exm_purpo,many=True)
        return exm_purpo_serial.data

class ExamSingleFtechSerializer(serializers.ModelSerializer):
    
    exam_type=serializers.CharField(source="exam_type.name")
    season=serializers.CharField(source="season.title")
    qp_delivery_type=serializers.CharField(source="question_paper_delivery_type.name")
    admission_yr=ExamAdmissionYearSerializer(many=True)
    prgm_sem=ProgrammeSemesterExamSerializer(many=True)
    prgm_details=ExamProgrammeSemesterMappingSerializer(many=True)
    status = serializers.CharField(source='status.label')
    # sch_status = serializers.SerializerMethodField()
    purpose_status = serializers.SerializerMethodField()
    class Meta:
        model = Examination

        fields = ["id","purpose_status","title","exam_type","qp_delivery_type","season","month","year","code","prgm_details","admission_yr","prgm_sem","status"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }
    @staticmethod
    def setup_eager_loading(queryset):
        """ Perform necessary eager loading of data. """
        queryset = queryset.prefetch_related('admission_yr','prgm_sem','prgm_details')
        return queryset
    # def get_sch_status(self,object):
    #     exm_schld =ExaminationSchedule.objects.filter(exam=object.id,status__label__in=["ACTIVE","PENDING"])
    #     exm_schld_serial=ExamScheduleSerializer(exm_schld,many=True)
    #     return exm_schld_serial.data

    def get_purpose_status(self,object):
        exm_purpo =ExaminationDate.objects.filter(exam=object.id,status__label__in=["ACTIVE","PENDING"])
        exm_purpo_serial=ExamDateSerializer(exm_purpo,many=True)
        return exm_purpo_serial.data


class ProgrammeSemesterExamFeeSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source='programme.name')
    semester=serializers.CharField(source='semester.title')
    fee_list=FeeSerializer(many=True)
    fee_list_data = serializers.SerializerMethodField()
    prgsem_id = serializers.CharField(source='id')
    class Meta:
        model = ProgrammeSemester

        fields = ["prgsem_id","programme","fee_list","fee_list_data","semester"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_fee_list_data(self,object):
        
        fee_data =FeeDefinition.objects.filter(programme_semester=object.id).order_by('fee_parameter__name')
        
        fee_data_serial=FeeSerializer(fee_data,many=True)
        return fee_data_serial.data

class ExamFeeFtechSerializer(serializers.ModelSerializer):
    
    
    prgm_sem=ProgrammeSemesterExamFeeSerializer(many=True)
    
    class Meta:
        model = Examination

        fields = ["id","prgm_sem"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }
      
class AdmissionYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdmissionYearMaster

        fields = ["id","admission_year"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }



class ExamScheduleEditSerializer(serializers.ModelSerializer):
    course=serializers.CharField(source='programme_semester_course.course.name')
    courseid=serializers.CharField(source='programme_semester_course.id')
    course_exam_type=serializers.CharField(source='exam_type.name')
    start_date = serializers.DateField(format="%Y-%m-%d")
    end_date = serializers.DateField(format="%Y-%m-%d")

    class Meta:
        model = ExaminationSchedule

        fields = ["id","programme_semester_course","start_date","end_date","time_display_name","start_time","end_time","course","courseid","course_exam_type"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }
class ExamDateExtensionSerializer(serializers.ModelSerializer):
    purpose_list=serializers.SerializerMethodField()
    schedule_list=ExamScheduleSerializer(many=True)
    exam_type=serializers.CharField(source="exam_type.name")
    season=serializers.CharField(source="season.title")
    qp_delivery_type=serializers.CharField(source="question_paper_delivery_type.name")
    admission_yr=ExamAdmissionYearSerializer(many=True)
    prgm_sem=ProgrammeSemesterExamSerializer(many=True)
    prgm_details=ExamProgrammeSemesterMappingSerializer(many=True)
    status = serializers.CharField(source='status.label')
    class Meta:
        model = Examination

        fields = ["id","title","exam_type","qp_delivery_type","season","month","year","code","purpose_list","schedule_list","prgm_details","admission_yr","prgm_sem","status"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }
    def get_purpose_list(self,object):
        date=ExaminationDate.objects.filter(exam_id=object.id,status__label__in=["ACTIVE","DATE EXTENDED"]).order_by('-purpose_id')
        purpose_list=ExamDateSerializer(date,many=True)
        return purpose_list.data

class ExamDateEditSerializer(serializers.ModelSerializer):
    purpose_name=serializers.CharField(source='purpose.name')
    purpose_id=serializers.CharField(source='purpose.id')
    class Meta:
        model = ExaminationDate
        fields = ["id","purpose_name","start_date","end_date","purpose_id"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'exam':{},
            'status':{}
            }

class ExamProgrammeSemesterMappingEditSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source="programme_semester.programme.title")
    programme_code=serializers.CharField(source="programme_semester.programme.code")
    semester=serializers.CharField(source="programme_semester.semester.title")
    semester_id=serializers.CharField(source="programme_semester.semester.id")
    programme_type=serializers.CharField(source="programme_semester.programme.programme_type.title")
    scheme_title=serializers.CharField(source="scheme.title")
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields = ["scheme","scheme_title","semester","semester_id","programme","programme_type","programme_code","id"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class ExamAdmissionYearEditSerializer(serializers.ModelSerializer):
    admission_year=serializers.CharField(source="admission_year.admission_year")
    admissionid=serializers.CharField(source="admission_year.id")
    class Meta:
        model = ExaminationAdmissionYear

        fields = ["admissionid","admission_year"]


        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status':{}
            }
class ProgrammeSemesterEditExamSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source='programme.name')
    programme_id=serializers.CharField(source='programme.id')
    programme_type=serializers.CharField(source='programme.programme_type.title')
    programme_group=serializers.CharField(source='programme.programme_group.title')
    programme_class=serializers.CharField(source='programme.programme_class.title')
    semester=serializers.CharField(source='semester.title')
    fee_list=FeeSerializer(many=True)
    class Meta:
        model = ProgrammeSemester

        fields = ["programme","programme_id","semester","fee_list",'programme_group','programme_class','programme_type']

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class ExamEditSerializer(serializers.ModelSerializer):
    purpose_list=ExamDateEditSerializer(many=True)
    schedule_list=ExamScheduleEditSerializer(many=True)
    exam_type=serializers.CharField(source="exam_type.name")
    exam_type_id=serializers.CharField(source="exam_type.id")
    season=serializers.CharField(source="season.title")
    seasonid=serializers.CharField(source="season.id")
    qp_delivery_type=serializers.CharField(source="question_paper_delivery_type.name")
    qp_delivery_type_id=serializers.CharField(source="question_paper_delivery_type.id")
    admission_yr=ExamAdmissionYearEditSerializer(many=True)
    prgm_sem=ProgrammeSemesterEditExamSerializer(many=True)
    prgm_details=ExamProgrammeSemesterMappingEditSerializer(many=True)
    class Meta:
        model = Examination

        fields = ["id","title","code","exam_type","exam_type_id","qp_delivery_type","qp_delivery_type_id","season","seasonid","month","year","code","purpose_list","schedule_list","prgm_details","admission_yr","prgm_sem"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }
    @staticmethod
    def setup_eager_loading(queryset):
        """ Perform necessary eager loading of data. """
        queryset = queryset.prefetch_related('admission_yr','prgm_sem','prgm_details')
        return queryset

class ExaminationPurposeMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=ExaminationPurposeMaster
        fields =  ["id","name","code"]
class ExamDateHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    class Meta:
    
        model =   HistoricalExaminationDate
        fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]
    def get_updated_by(self,object):
        user=User.objects.filter(id=object.history_user.id).first()
        return user.get_full_name()
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()

#============================#
#      Exam Reshedule start  #
#============================#


class ExamRecheduleSerializer(serializers.ModelSerializer):
   
    class Meta:
        model = ExaminationSchedule

        fields = ["id","comments","updated_by","updated_on"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }
class ExamProgrammeSemesterMappingSeri(serializers.ModelSerializer):
    scheme = serializers.CharField(source='scheme.name')
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["id","scheme"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }

            
class ExamRecheduleListSerializer(serializers.ModelSerializer):
    prgm_details = ExamProgrammeSemesterMappingSeri(many=True,source='exam.prgm_details')
    course=serializers.CharField(source='programme_semester_course.course.name')
    course_id =serializers.CharField(source='programme_semester_course.course.id')
    exam =serializers.CharField(source='exam.title')
    exam_id =serializers.CharField(source='exam.id')
    exam_code =serializers.CharField(source='exam.code')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    status = serializers.CharField(source='status.label')
    prgm_typ = serializers.CharField(source='programme_semester_course.programme_semester.programme.programme_type.title')
    prgm_grp = serializers.CharField(source='programme_semester_course.programme_semester.programme.programme_group.title')
    prgm_cls = serializers.CharField(source='programme_semester_course.programme_semester.programme.programme_class.title')
    prgmme = serializers.CharField(source='programme_semester_course.programme_semester.programme.title')
    sem = serializers.CharField(source='programme_semester_course.programme_semester.semester.title')
    class Meta:
        model = ExaminationSchedule

        fields = ["id","start_date","end_date","course_id","exam_id","time_display_name","start_time","end_time","course","exam","exam_code","status","prgm_typ","prgm_cls","prgm_grp","prgmme","prgm_details","sem"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }
class ExamProgrammeSemesterTwoMappingSeri(serializers.ModelSerializer):
    scheme = serializers.CharField(source='scheme.name')
    prgm_typ = serializers.CharField(source='programme_semester.programme.programme_type.title')
    prgm_grp = serializers.CharField(source='programme_semester.programme.programme_group.title')
    prgm_cls = serializers.CharField(source='programme_semester.programme.programme_class.title')
    prgmme = serializers.CharField(source='programme_semester.programme.title')
    sem = serializers.CharField(source='programme_semester.semester.title')
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["id","scheme","prgm_typ","prgm_cls","prgm_grp","prgmme","sem"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }


class ExamRecheduleListTwoSerializer(serializers.ModelSerializer):
    prgm_details = ExamProgrammeSemesterTwoMappingSeri(many=True,source='exam.prgm_details')
    course=serializers.CharField(source='programme_semester_course.course.name')
    course_id =serializers.CharField(source='programme_semester_course.course.id')
    exam =serializers.CharField(source='exam.title')
    exam_id =serializers.CharField(source='exam.id')
    exam_code =serializers.CharField(source='exam.code')
    
    status = serializers.CharField(source='status.label')
   
    class Meta:
        model = ExaminationSchedule

        fields = ["id","course_id","exam_id","course","exam","exam_code","status","prgm_details"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }
class ExamScheduleDateSerialzer(serializers.ModelSerializer):
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    status = serializers.CharField(source='status.label')
    class Meta:
        model = ExaminationSchedule

        fields = ["id","start_date","end_date","exam_id","status","time_display_name"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }


class RecheduleListViewSerializer(serializers.ModelSerializer):
    course_id =serializers.CharField(source='programme_semester_course.course.id')
    prgm_details = ExamProgrammeSemesterMappingSeri(many=True,source='exam.prgm_details')
    exam =serializers.CharField(source='exam.title')
    exam_code =serializers.CharField(source='exam.code')
    exam_id =serializers.CharField(source='exam.id')
    course=serializers.SerializerMethodField()
    prgm_typ = serializers.CharField(source='programme_semester_course.programme_semester.programme.programme_type.title')
    prgm_grp = serializers.CharField(source='programme_semester_course.programme_semester.programme.programme_group.title')
    prgm_cls = serializers.CharField(source='programme_semester_course.programme_semester.programme.programme_class.title')
    prgmme = serializers.CharField(source='programme_semester_course.programme_semester.programme.title')
    sem = serializers.CharField(source='programme_semester_course.programme_semester.semester.title')
    month = serializers.CharField(source='exam.month')
    year = serializers.CharField(source='exam.year')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    status = serializers.CharField(source='status.label')
   
    class Meta:
        model = ExaminationSchedule

        fields = ["id","start_date","end_date","exam_id","course_id","course","status","time_display_name","prgm_typ","prgm_cls","prgm_grp","prgmme","prgm_details","sem","month","year","exam","exam_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }
    def get_course(self,obj):
        if obj.programme_semester_course.sub_course:
            return obj.programme_semester_course.course.name +" ("+ obj.programme_semester_course.sub_course.name +")"
        else:
            return obj.programme_semester_course.course.name

   
    # exam =serializers.CharField(source='exam.title')
    # exam_code =serializers.CharField(source='exam.code')
    # exam_id =serializers.CharField(source='exam.id')
    
    # status = serializers.CharField(source='status.label')
   
    # class Meta:
    #     model = ExaminationSchedule

    #     fields = ["id","exam_id","status","exam","exam_code"]

    #     extra_kwargs ={
    #         'created_on': {'write_only': True},
    #         'updated_on': {'write_only': True},
    #         'created_by': {'write_only': True},
    #         'updated_by': {'write_only': True}
            
    #         }


class ExamScheduleHistorySerializer(serializers.ModelSerializer):
     updated_by = serializers.SerializerMethodField()
     created_by = serializers.SerializerMethodField()
     designation = GroupSerializer(source='history_user.groups',many=True)
     updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     course= serializers.CharField(source='programme_semester_course.course.name')
     class Meta:
       
       model =  HistoricalExaminationSchedule
       fields = ["id","comments","created_by","created_on","course","designation","history_user","updated_by","updated_on"]
     def get_updated_by(self,object):
         user=User.objects.filter(id=object.history_user.id).first()
         return user.get_full_name()
     def get_created_by(self,object):
         user=User.objects.filter(id=object.created_by.id).first()
         return user.get_full_name()


class ExamScheduleSingleSerializer(serializers.ModelSerializer):
    course= serializers.CharField(source='programme_semester_course.course.name')
    exam = serializers.CharField(source='exam.title')
    exam_code = serializers.CharField(source='exam.code')
    prgm_code = serializers.CharField(source='programme_semester_course.programme_semester.programme.code')
    prgmme = serializers.CharField(source='programme_semester_course.programme_semester.programme.title')
    course_exam_type=serializers.CharField(source='exam_type.name')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    class Meta:
        model = ExaminationSchedule

        fields = ["id","programme_semester_course","start_date","end_date","exam","time_display_name","start_time","end_time","course","course_exam_type","prgm_code","prgmme","exam_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }


#============================#
#      Exam Reshedule end    #
#============================#

class ExamPrgSemListSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source="programme_semester.programme.title")
    programme_code=serializers.CharField(source="programme_semester.programme.code")
    semester=serializers.CharField(source="programme_semester.semester.title")
    scheme=serializers.CharField(source="scheme.name")
    programme_type=serializers.CharField(source="programme_semester.programme.programme_type.title")
    programme_group=serializers.CharField(source="programme_semester.programme.programme_group.title")
    programme_class=serializers.CharField(source="programme_semester.programme.programme_class.title")
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["scheme","semester","programme","programme_type","programme_group","programme_class","programme_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }





class ExamListSerializer(serializers.ModelSerializer):
 
    exam_type=serializers.CharField(source="exam_type.name")
    season=serializers.CharField(source="season.title")
    qp_delivery_type=serializers.CharField(source="question_paper_delivery_type.name")
    admission_yr=ExamAdmissionYearSerializer(many=True)
    prgm_details=ExamPrgSemListSerializer(many=True)
    status = serializers.CharField(source="status.label")
    
    class Meta:
        model = Examination

        fields = ["id","title","exam_type","qp_delivery_type","season","month","year","code","prgm_details","admission_yr","status"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
        }
    @staticmethod
    def setup_eager_loading(queryset):
        """ Perform necessary eager loading of data. """
        queryset = queryset.prefetch_related('admission_yr','prgm_sem','prgm_details')
        return queryset
# ==================Prgm wise semester course list ======================================#

class SemesterMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = SemesterMaster

        fields = ["title","code","id", "name"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model=CourseMaster

        fields=["id","name","title","description","course_type","code","prgm_course_sem_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }


class ExamProgrammeCourseSemesterSerializer(serializers.ModelSerializer):
    prg_cours_sem_id=serializers.CharField(source='id')
    class Meta:
        model=ProgrammeCourseSemester

        fields=["prg_cours_sem_id","programme_semester","course","course_order"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }

class CourseSerializer(serializers.ModelSerializer):
    prgm_course_sem_id = ExamProgrammeCourseSemesterSerializer(many=True)
    # prgm_course_order = serializers.SerializerMethodField()
    class Meta:
        model=CourseMaster

        fields=["id","name","title","description","course_type","code","prgm_course_sem_id"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }
    # def get_prgm_course_order(self,object):
    #     course_order = ProgrammeCourseSemester.objects.filter(course=object).order_by('course_order')
    #     course_order_seril = ExamProgrammeCourseSemesterSerializer(course_order,many=True)
    #     return course_order_seril.data

class ProgrammeCourseSemesterNew(serializers.ModelSerializer):
    prgm_course_sem_id =serializers.CharField(source='id')
    course_id = serializers.CharField(source='course.id')
    course_name = serializers.CharField(source='course.name')
    course_type_code = serializers.CharField(source='course.course_type.code')
    duaration = serializers.SerializerMethodField()
    class Meta:
        model=ProgrammeCourseSemester

        fields=["prgm_course_sem_id","course_id","course_name","course_type_code","duaration"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }
    def get_duaration(self,obj):
        coursparam=CourseParameters.objects.filter(programme_type=obj.programme_semester.programme.programme_type,code=EXAM_DURATION_CODE).first()
        coursparamval=CourseParamsValue.objects.filter(course_parms=coursparam,course=obj.course_id).first()
        if(coursparamval):
            duaration_value=coursparamval.course_parmas_value
        else:
            duaration_value="180"
        return duaration_value


class SemesterwiseCourse(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')
    prgm_id = serializers.CharField(source='programme.id')
    # sem_code=serializers.CharField(source='semester.code')
    prgm_cours=ProgrammeCourseSemesterNew(many=True)
    # course_list=CourseSerializer(many=True)
    prgm_course_order = serializers.SerializerMethodField()
   
    
    class Meta:
        model = ProgrammeSemester

        fields = ["id","sem_id","prgm_id","sem_title","prgm_cours","prgm_course_order"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_prgm_course_order(self,obj):

        course_id = []
        course_data_id = []
        course_type_id = [13]
        prgm_course_order = ProgrammeCourseSemester.objects.filter(programme_semester=obj).order_by("course_order")
       
        for prg_cour in prgm_course_order:
            cour_id = prg_cour.course.id
            course_data_id.append(cour_id)
        course_data = CourseMaster.objects.filter(id__in =course_data_id).filter(~Q(course_type__in=course_type_id))

        prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(programme_semester=obj,course__in=course_data).order_by("course_order")
        
        prgm_course_order_serl = ProgrammeCourseSemesterNew(prgm_sem_cour_final,many=True)

        return prgm_course_order_serl.data

class ProgrammeSemesterSerializer(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')
    sem_code=serializers.CharField(source='semester.code')
    # course_list=CourseSerializer(many=True)  
    
    class Meta:
        model = ProgrammeSemester

        fields = ["id","sem_id","sem_title","sem_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

# class ProgrammeSemesterSchemeSerializer(serializers.ModelSerializer):
#     semester=ProgrammeSemesterSerializer(source="programme_semester")
#     class Meta:
#         model = ProgrammeSemesterScheme

#         fields = ["semester"]

#         extra_kwargs ={
#             'created_on': {'write_only': True},
#             'updated_on': {'write_only': True},
#             'created_by': {'write_only': True},
#             'updated_by': {'write_only': True},
            
#             }

class ProgrammeSerializers(serializers.ModelSerializer):
    programme_id=serializers.CharField(source="id")
    class Meta:
        
        model=Programme
        fields=["programme_id","title","code","status"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
class ProgrammeScritinySerializers(serializers.ModelSerializer):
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

# ==================Get Examination types ================================================#

class CalendarAdmissionYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdmissionYearMaster

        fields = ["id","admission_year","academic_year"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }


class ExaminationTypeMasterSerializer(serializers.ModelSerializer):
    
    class Meta:
        
        model=ExaminationTypeMaster
        fields=["id","name"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }  
# ==================Get Exam Question Paper Delivery types =======================#

class ExamQpDeliverySerializer(serializers.ModelSerializer):
    
    class Meta:
        
        model=ExaminationQuestionPaperDeliveryMaster
        fields=["id","name"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }  
        
class ExaminationPurposeSerializer(serializers.ModelSerializer):
    
    class Meta:
        
        model=ExaminationPurposeMaster
        fields=["id","name"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }  
        
# ==================   Exam Configuration ================================================#

class ExamAddSerializer(serializers.ModelSerializer):
    class Meta:
        model = Examination

        fields = ["title","exam_type","question_paper_delivery_type","season","month","year"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }

class ExamAddProgrammeSemesterMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields = ["programme_semester","scheme"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            "exam":{},
            'status':{}
            }

class ExamAddAdmissionYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExaminationAdmissionYear

        fields = ["exam","admission_year"]


        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status':{}
            }


#===========================================exam notification=============================================

class ExamNotificationMapperSerializer(serializers.ModelSerializer):
    class Meta:
        model=ExaminationNotificationProgrammeMapper
        fields=["programme","semester"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
class ExamNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model=ExaminationNotification
        fields=["title","date","order_number"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class ExamNotificationHistorySerializer(serializers.ModelSerializer):
     updated_by = serializers.SerializerMethodField()     
     created_by = serializers.SerializerMethodField()
     created_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     updated_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     created_by = serializers.CharField(source='created_by.username')
     designation = GroupSerializer(source='history_user.groups',many=True)
     class Meta:
       
       model =   HistoricalExaminationNotificationProgrammeMapper
       fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]
     def get_updated_by(self,object):
         user=User.objects.filter(id=object.history_user.id).first()
         return user.get_full_name()
     def get_created_by(self,object):
         user=User.objects.filter(id=object.created_by.id).first()
         return user.get_full_name()

class ExamNotificationviewSerailizer(serializers.ModelSerializer):
    id=serializers.IntegerField(source="notification.id")
    title=serializers.CharField(source="notification.title")
    date=serializers.DateField(source="notification.date",format="%d-%m-%Y")
    order_number=serializers.CharField(source="notification.order_number")
    notification_url=serializers.CharField(source="notification.notification_url")
    programme_name=serializers.CharField(source="programme.title")
    semester=serializers.CharField(source="semester.title")
    created_by = serializers.SerializerMethodField()
    label=serializers.CharField(source="status.label")
    created_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    class Meta:
        model=ExaminationNotificationProgrammeMapper
        fields=["notification","programme","semester","id","title","date","order_number","notification_url","programme_name","semester","status_id","label","created_on","created_by","updated_on","comments"]   
    
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()


class ExamNotificationListSerailizer(serializers.ModelSerializer):
    id=serializers.IntegerField(source="notification.id")
    title=serializers.CharField(source="notification.title")
    date=serializers.DateField(source="notification.date",format="%d-%m-%Y")
    order_number=serializers.CharField(source="notification.order_number")
    notification_url=serializers.CharField(source="notification.notification_url")
    label=serializers.CharField(source="status.label")
    class Meta:
        model=ExaminationNotificationProgrammeMapper
        fields=["notification","programme","semester","id","title","date","order_number","notification_url","label"]   
    
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class CollgeTeacherSerializer(serializers.ModelSerializer):  
    name=serializers.CharField(source="teacher.user.first_name",read_only=True)
    designation = GroupSerializer(source='teacher.user.groups',many=True)
    user_id= serializers.CharField(source='teacher.user_id')
    beneficiary_id = serializers.CharField(source='teacher.beneficiary_id')
    date_of_appointment=serializers.CharField(source='teacher.date_of_appointment')
    date_of_relieve=serializers.CharField(source='teacher.date_of_relieve')
    class Meta:
        model = CollegeTeacher
        fields = ["id","user_id","name","beneficiary_id","date_of_appointment","date_of_relieve","designation"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }

#========================exam registration view=========================================================
class ExaminationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Examination
        fields=["id","title","code","exam_type","question_paper_delivery_type","season","month","year"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }


class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserProfiles
        fields = ["id","full_name","mobile_phone","id_proof_type","id_proof_details","gender","date_of_birth","sub_caste","caste"]

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }


class UserSerializer(serializers.ModelSerializer):
    #
    profile = UserProfileSerializer(many=True, read_only=True)
    class Meta:
        model = User
        fields = ('profile',)


class StudentBaseSerializer(serializers.ModelSerializer):

    class Meta:
        model=StudentBase
        fields=["user","pin_number","fee_concession_status"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class StudentSemesterSerializer(serializers.ModelSerializer):
    sem = StudentBaseSerializer(many=True, read_only=True, source='student')

    
    class Meta:
        model=StudentSemester
        fields=["student","colg_batch_prgm_sem","sem"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class ExamRegistrationSerializer(serializers.ModelSerializer):

    month=serializers.CharField(source='exam.month')
    exam_title=serializers.CharField(source='exam.exam_title')
    student=serializers.CharField(source='student_semester.student')
    id=serializers.CharField(source='student_semester.student.user.id')
    profile=serializers.CharField(source='student_semester.student.user.profile')
    class Meta:
        model=ExamRegistration
        fields=["exam","student_semester","month","exam_title","student","id","profile"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 


class ExamRegistrationCourseMappingSerializer(serializers.ModelSerializer):
    
    name=serializers.CharField(source='student_semester_course.prgm_sem_course.course.name')
    code=serializers.CharField(source='student_semester_course.prgm_sem_course.course.code')
    class Meta:

        model=ExamRegistrationCourseMapper
        fields=['name','code']

    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        } 




#========================ex_quscontrib course selection start===================================

 
class QuestionContributorProgrammeSerializer(serializers.ModelSerializer):

    programme_id = serializers.IntegerField(source = 'programme.id')
    title = serializers.CharField(source = 'programme.title')
    code = serializers.CharField(source = 'programme.code')
    semester_list = ProgrammeSemesterSerializer(source = 'programme.semester_list',many=True)

    class Meta :      
      model = QuestionContributorProgramme
      fields = ["programme_id","title","code","semester_list"]
      
      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class QuestionContributorSerializer(serializers.ModelSerializer):    
  
    contributor_programmes = QuestionContributorProgrammeSerializer(many=True)
    class Meta :
      model = QuestionContributor
      fields = ["contributor_programmes"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class QuestionContributorCourseSerializer(serializers.ModelSerializer):  
    class Meta :
      model = QuestionContributorCourse
      fields = ["qus_contributor_prgm"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
#========================ex_quscontrib course selection end========================================

#========================panel serializers=========================================================

class PanelSubsectionProgrammeSerializer(serializers.ModelSerializer): 
    id = serializers.CharField(source="programme.programme_group.id",read_only=True)
    title = serializers.CharField(source="programme.programme_group.title",read_only=True)

    class Meta :
      model = SubsectionProgramme  
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelSubsectionProgrammetypeSerializer(serializers.ModelSerializer): 
    id = serializers.CharField(source="programme.programme_type.id",read_only=True)
    title = serializers.CharField(source="programme.programme_type.title",read_only=True)

    class Meta :
      model = SubsectionProgramme  
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelSubsectionProgrammeclassSerializer(serializers.ModelSerializer): 
    id = serializers.CharField(source="programme.programme_class.id",read_only=True)
    title = serializers.CharField(source="programme.programme_class.title",read_only=True)

    class Meta :
      model = SubsectionProgramme  
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelGroupFetchSerializer(serializers.ModelSerializer): 
    group_name=serializers.CharField(source="group.name",read_only=True)

    class Meta :
      model = PanelDesignation   
      fields = ["group","group_name","id","no_of_members"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelMemberFetchSerializer(serializers.ModelSerializer):   
    username=serializers.CharField(source="user.first_name",read_only=True)
    user_id=serializers.CharField(source="user.id",read_only=True)
    desig_name=serializers.CharField(source="panel_desig.group.name",read_only=True)

    class Meta :
      model = PanelMember   
      fields = ["user_id","username","id","panel_desig_id","desig_name"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},  
      }    


class ExaminationCenterSerializer(serializers.ModelSerializer): 
    name = serializers.CharField(source='College.name')
    class Meta :
      model = ExaminationCenter
      fields = ["id","name","code"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelMemberSerializer(serializers.ModelSerializer):
  members_list = serializers.CharField(source = 'user')
  class Meta:
    model = PanelMember
    fields = ["members_list"]

    extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class PanelMemberExamCentreSerializer(serializers.ModelSerializer):
    panel_name = serializers.CharField(source = 'panel_membr.panel_desig.panel.name')
    status = serializers.CharField(source='status.label')
    panel_member_list=serializers.SerializerMethodField()
    inspection_start_date = serializers.DateField(format="%d-%m-%Y")
    inspection_end_date = serializers.DateField(format="%d-%m-%Y")
    class Meta:
        model  = PanelMemberExamCentre
        fields = ["id","panel_name","status","inspection_start_date","inspection_end_date","panel_member_list"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
    def get_panel_member_list(self,obj):
        start_date=obj.inspection_start_date
        end_date=obj.inspection_end_date
        uniq= obj.exam_center.panel_membr_list.all().filter(panel_member_exm_center__inspection_start_date=start_date,panel_member_exm_center__inspection_end_date=end_date).exclude(panel_member_exm_center__status=DELETE_STATE).annotate(panel_member=F("user__first_name")).values_list("panel_member").distinct()
        uniqobj=reduce(lambda x,y:x+y,uniq)
        return uniqobj
    
    
class PanelExaminationCenterSerializer(serializers.ModelSerializer):  
    panel_details=PanelMemberExamCentreSerializer(many=True,source="panel_membr_exam_center")
    class Meta :
      model = ExaminationCenter
      fields = ["name","code","panel_details"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class ProgrammeGroupMasterPanelSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeGroupMaster

        fields=["id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


class ProgrammeTypeMasterPanelSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeTypeMaster

        fields=["title","id"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }



class ProgrammeClassMasterPanelSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeClassMaster

        fields=["title","id"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


class PanelMasterSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelMaster
      fields = ["id","name","description","heighest_desig_id","panel_type"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class PanelDesignationSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelDesignation   
      fields = []

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelExaminationSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelExamination  
      fields = []

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

       

class PanelExaminationCourseSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelExaminationCourse
      fields = []

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class ExaminationSeasonMasterSerializer(serializers.ModelSerializer):  
    class Meta :
      model = ExaminationSeasonMaster
      fields = ["id","title"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelMasterListSerializer(serializers.ModelSerializer):  
    status = serializers.CharField(source='status.label')

    class Meta :
      model = PanelMaster
      fields = ["id","name","code","status"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class PanelMastersingleSerializer(serializers.ModelSerializer): 
    
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    created_by = serializers.CharField(source='created_by.username')
    class Meta :
      model = PanelMaster
      fields = ["id","name","code","created_on","created_by"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class PanelHistorySerializer(serializers.ModelSerializer):#for history

     updated_by = serializers.CharField(source='history_user.username')
     comments = serializers.CharField()
     updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     class Meta:
       
       model =   HistoricalPanelMaster
       fields = ["id","comments","updated_by","updated_on"]

       extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }




class PanelDesignationeditorSerializer(serializers.ModelSerializer):  
    grp_name = serializers.CharField(source='group.name')
    class Meta :
      model = PanelDesignation   
      fields = ["group","no_of_members","grp_name"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }





class PanelDesignationeditSerializer(serializers.ModelSerializer):  
    grp_id = serializers.CharField(source='group.id')
    class Meta :
      model = PanelDesignation   
      fields = ["grp_id","no_of_members","order"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }




class PanelMastereditSerializer(serializers.ModelSerializer):

    panel_designation = PanelDesignationeditSerializer(read_only = True,many=True)


   
    class Meta :
      model = PanelMaster
      fields = ["panel_designation"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelMasterSelectSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelMaster
      fields = ["name","id"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelMemberAssignSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelMember
      fields = []

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelMemberEditFetchSerializer(serializers.ModelSerializer):   
    username=serializers.CharField(source="user.first_name",read_only=True)
    user_id=serializers.CharField(source="user.id",read_only=True)
    desig_name=serializers.CharField(source="panel_desig.group.name",read_only=True)
    usr_fullname = serializers.SerializerMethodField()
    beneficiary_id = serializers.SerializerMethodField()

    class Meta :
      model = PanelMember   
      fields = ["user_id","username","id","panel_desig_id","desig_name","usr_fullname","beneficiary_id"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},  
      }  


    def get_usr_fullname(self,obj):
        usr_data = UserProfiles.objects.filter(user = obj.user).values("full_name").first()       
        if usr_data :
            return usr_data.get("full_name")  
        else:
            return ''

    def get_beneficiary_id(self,obj):
        usr_data = TeacherBase.objects.filter(user = obj.user).values("beneficiary_id").first()

        if usr_data :
            return usr_data.get("beneficiary_id")  
        else:
            return ''



class UserListPanelSerializers(serializers.ModelSerializer):
    usr_fullname = serializers.SerializerMethodField()
    beneficiary_id = serializers.SerializerMethodField()
    class Meta:
        model = User
 
        fields = ["usr_fullname","id","beneficiary_id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }

    def get_usr_fullname(self,obj):
        usr_data = UserProfiles.objects.filter(user = obj).values("full_name").first()       
        if usr_data :
            return usr_data.get("full_name")  
        else:
            return ''

    def get_beneficiary_id(self,obj):
        usr_data = TeacherBase.objects.filter(user = obj).values("beneficiary_id").first()

        if usr_data :
            return usr_data.get("beneficiary_id")  
        else:
            return ''

class PanelTypeMasterSerializer(serializers.ModelSerializer):  
    class Meta :
      model = PanelTypeMaster
      fields = ["id","name"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelMasterDesigSerializer(serializers.ModelSerializer):  
    panel_designation = serializers.SerializerMethodField()
    
    class Meta :
      model = PanelMaster
      fields = ["panel_designation"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

    def get_panel_designation(self,obj):
        panel_data = PanelDesignation.objects.filter(panel = obj,status__pk__in=[PENDING_STATE,APPROVED_STATE]).values("group__name","no_of_members")
        return panel_data   


class PanelSelectedMemberExamCentreSerializer(serializers.ModelSerializer):


    panel_member_lists = serializers.CharField(source='panel_membr.id')
    class Meta:
        model  = PanelMemberExamCentre
        fields = ["id","panel_member_lists"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }  


class ProgrammePanelSerializers(serializers.ModelSerializer):
    class Meta:
        model=Programme

        fields=["id","title","code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
        
class CoursePanelSerializers(serializers.ModelSerializer):
    class Meta:
        model=CourseMaster

        fields=["id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class SchemepanelMasterSerializers(serializers.ModelSerializer):

    class Meta :
        model = SchemeMaster

        fields = ["id","title"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
#==============================panel serializer ends=======================================

#==============================qp upload serializer starts================================

class QpSyllabusMasterSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = SyllabusMaster
 
        fields = ["id","title","syllabus_pdf_path"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
        }


class QuestionPaperUploadSerializer(serializers.ModelSerializer):  
    class Meta :
      model = QuestionPaperUpload
      fields = []

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class QuestionPaperBluePrintLevelSerializer(serializers.ModelSerializer):
    qn_level = serializers.CharField(source = 'question_level.name')
    qndiff_level = serializers.CharField(source = 'diff_level.name')

    
    class Meta:
        model = QuestionPaperBluePrintLevel
 
        fields = ["qn_level","qndiff_level","maximum_questions"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
        }




class QuestionPaperpartSerializer(serializers.ModelSerializer):
    qp_level = QuestionPaperBluePrintLevelSerializer(read_only = True,many=True)
    
    class Meta:
        model = QuestionPaperBluePrintPart
 
        fields = ["qp_level","part_name","description","mark","maximum_questions","mandatory_questions"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
        }


class QuestionPaperBluePrintPreviewMasterSerializer(serializers.ModelSerializer):
    qp_part = QuestionPaperpartSerializer(read_only = True,many=True)
    
    class Meta:
        model = QuestionPaperBluePrintMaster
 
        fields = ["pattern_name","id","maximum_mark","qp_part"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
        }


class PanelMemberListqpSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source = 'course.title')
    course_id = serializers.CharField(source = 'course.id')

    class Meta:
        model = PanelExaminationCourse
        fields = ["title","course_id"]
    
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }


class QuestionblueprintschemeSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source = 'scheme.title')
    scheme_id = serializers.CharField(source = 'scheme.id')


    class Meta:
       
        model=QuestionPaperBluePrintMaster
        fields=["scheme_id","title"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            
            } 

class QuestionblueprintsyllabusSerializer(serializers.ModelSerializer):

    title = serializers.CharField(source = "syllabus.name")
    syllabus_id = serializers.CharField(source = "syllabus.id")



    class Meta :
      model = SchemeSyllabusYear
      fields = ["title","syllabus_id"]

      extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        
        } 

class QuestionPaperBluePrintfetchSerializer(serializers.ModelSerializer):

    
    class Meta:
        model = QuestionPaperBluePrintMaster
 
        fields = ["pattern_name","id"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
        }

#==============================qp upload serializer ends==================================


#===========programme wise scheme wise syllabus list start==============================

class SchemeSyllabusYearSerializer(serializers.ModelSerializer):
    syllabus_paths = serializers.CharField(source = "syllabus.syllabus_pdf_path")
    syllabus_name = serializers.CharField(source = "syllabus.name")
    admission_year = serializers.CharField(source = "admission_year.admission_year")
    admission_year_id=serializers.CharField(source = "admission_year.id")


    class Meta :
      model = SchemeSyllabusYear
      fields = ["syllabus","syllabus_paths","syllabus_name","admission_year","admission_year_id"]

class SchemeMasterSerializers(serializers.ModelSerializer):
    syllabus_list = SchemeSyllabusYearSerializer(many =True)
    class Meta :
      model = SchemeMaster
      fields = ["id","name","syllabus_list"]
      
class UniversityRegulationSchemeProgrammeSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source = "scheme.id")
    name = serializers.CharField(source = "scheme.name")
    prgm_id=serializers.CharField(source = "programme.id")
    prgm_name=serializers.CharField(source = "programme.name")
    syllabus_list = SchemeSyllabusYearSerializer(many =True,source = "scheme.syllabus_list")

    class Meta :
      model = UniversityRegulationSchemeProgramme
      fields= ["id","name","prgm_id","prgm_name","syllabus_list"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class UniversityRegulationSchemeProgrammeNewSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source = "scheme.id")
    name = serializers.CharField(source = "scheme.name")

    class Meta :
      model = UniversityRegulationSchemeProgramme
      fields= ["id","name"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

#===========programme wise scheme wise syllabus list end===============================

###======================question contributor course select api===========================###


#========================question contributor programme list ==============================


class QuestionContributorProgrammeSerializer(serializers.ModelSerializer):

    programme_id = serializers.IntegerField(source = 'programme.id')
    title = serializers.CharField(source = 'programme.title')     

    class Meta :      
      model = QuestionContributorProgramme
      fields = ["programme_id","title"]

      
      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class QuestionContributorSerializer(serializers.ModelSerializer):    
  
    contributor_programmes = QuestionContributorProgrammeSerializer(many=True)
    class Meta :
      model = QuestionContributor
      fields = ["contributor_programmes"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }




#================= syllabus wise semester course selection api =================================

class CourseListSerializers(serializers.ModelSerializer):
    class Meta:
        model=CourseMaster

        fields=["id","name"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }

class ProgrammeSemesterListSerializers(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')  
    course_list=CourseSerializer(many=True)  
    
    class Meta:
        model = ProgrammeSemester

        fields = ["sem_id","sem_title","course_list"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class ProgrammeCourseSemesterSerializer(serializers.ModelSerializer):
    
    sem_id=serializers.CharField(source='programme_semester.semester.id')
    sem_title=serializers.CharField(source='programme_semester.semester.title')   
    course_list=CourseListSerializers(source = "programme_semester.course_list",many=True) 
   
    
    class Meta:
        model = ProgrammeCourseSemester
 
      
        fields = ("sem_id","sem_title","course_list")
 
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
   }



class SyllabusDetailsSerializer(serializers.ModelSerializer):
    
    programme_course_semester = ProgrammeCourseSemesterSerializer()

    class Meta :
      model = SyllabusDetails      
      fields=["id","syllabus","programme_course_semester"]

    
      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class SyllabusMasterSerializer(serializers.ModelSerializer):
    semester =ProgrammeCourseSemesterSerializer(source = "prgm_course_semester",many =True)

    class Meta:
      model = SyllabusMaster
      fields = ("id","semester")

    
      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


#=========== programme wise scheme wise syllabus list ========================================


class prgmwiseProgrammeCourseSemesterSerializer(serializers.ModelSerializer):
    prgm_sem_id=serializers.CharField(source='programme_semester.id')    
    sem_id=serializers.CharField(source='programme_semester.semester.id')
    sem_title=serializers.CharField(source='programme_semester.semester.title') 
    course_list=CourseListSerializers(source = "programme_semester.course_list",many=True)   
   
    
    class Meta:
        model = ProgrammeCourseSemester
 
      
        fields = ("prgm_sem_id","sem_id","sem_title","course_list")
 
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
   }
class prgmwiseSyllabusDetailsSerializer(serializers.ModelSerializer):
    
    programme_course_semester = prgmwiseProgrammeCourseSemesterSerializer()

    class Meta :
      model = SyllabusDetails      
      fields=["id","syllabus","programme_course_semester"]

    
      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class prgmwiseSchemeSyllabusYearSerializer(serializers.ModelSerializer):
    syllabus_paths = serializers.CharField(source = "syllabus.syllabus_pdf_path")
    name = serializers.CharField(source = "syllabus.name")
    admission_year = serializers.CharField(source = "admission_year.admission_year")
    semlist=prgmwiseSyllabusDetailsSerializer(many=True,source="syllabus.semlist")

    class Meta :
      model = SchemeSyllabusYear
      fields = ["syllabus","name","syllabus_paths","admission_year","semlist"]
  
      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class ProgrammeSemesterExamAddSerializer(serializers.ModelSerializer):
   
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')
   
    class Meta:
        model = ProgrammeSemester

        fields = ["sem_id","sem_title"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    

class ProgrammeSemesterSchemeExamSerializer(serializers.ModelSerializer):
   
    exam_id=serializers.CharField(source='exam.id')
    exam_title=serializers.CharField(source='exam.title')
    exam_code=serializers.CharField(source='exam.code')
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["exam_id","exam_title","exam_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    

class PrgmwiseUniversityRegulationSchemeProgrammeSerializer(serializers.ModelSerializer):
    
    id = serializers.CharField(source = "scheme.id")
    name = serializers.CharField(source = "scheme.name")
    prgm_name=serializers.CharField(source = "programme.name")
    syllabus_list = prgmwiseSchemeSyllabusYearSerializer(many =True,source = "scheme.syllabus_list")


    class Meta :
      model = UniversityRegulationSchemeProgramme
      fields= ["id","name","prgm_name","syllabus_list"]


      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
#===================question contributor programme wise course add to db section =============
class QuestionContributorCourseSerializer(serializers.ModelSerializer):  
    class Meta :
      model = QuestionContributorCourse
      fields = ["qus_contributor_prgm"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



###==========question contributor course select api end============================###


###===================* QusContributor programme select api start *===============================###

class ProgrammeListSerializer(serializers.ModelSerializer):


  class Meta:
    model = Programme
    fields = ("id","name","programme_type","programme_group")


    extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }


###===================* QusContributor programme select api end *===============================###

### =================Hallticket=============================#####

class ExamProgrammeSemesterHallticketSerializer(serializers.ModelSerializer):
   
    programme=serializers.CharField(source="programme_semester.programme.title")
    semester=serializers.CharField(source="programme_semester.semester.title")
    scheme=serializers.CharField(source="scheme.name")
    programme_id=serializers.CharField(source="programme_semester.programme.id")
    semester_id=serializers.CharField(source="programme_semester.semester.id")
    scheme_id=serializers.CharField(source="scheme.id")
   
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["scheme","semester","programme","programme_id","semester_id","scheme_id"]        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
class ExamHallticketSerializer(serializers.ModelSerializer):
   
    prgm_details=ExamProgrammeSemesterHallticketSerializer(many=True)
   
    class Meta:
        model = Examination

        fields = ["id","prgm_details"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'code':{},
            'status':{}
            }

class ExamRegistrationHallSerializer(serializers.ModelSerializer):

    month=serializers.CharField(source='exam.month')
    exam_title=serializers.CharField(source='exam.title')
    student=serializers.CharField(source='student_semester.student')
    id=serializers.CharField(source='student_semester.student.user.id')
    profile=serializers.CharField(source='student_semester.student.user.profile')
    class Meta:
        model=ExamRegistration
        fields=["exam","student_semester","month","exam_title","student","id","profile"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 



class ExmPrgmSemSerializer(serializers.ModelSerializer):
    exam_register = ExamRegistrationHallSerializer(many=True,source='exam.exam_register')
    scheme = serializers.CharField(source='scheme.name')
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["id","scheme","exam_register"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }


class ExaminationScheduleSerializer(serializers.ModelSerializer):
    exam_type=serializers.CharField(source='exam_type.name')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    start_time_final = serializers.SerializerMethodField()
    end_time_final = serializers.SerializerMethodField()
    class Meta:
        model = ExaminationSchedule
        fields = ['id','start_date','start_time_final','end_time_final','end_date','time_display_name','start_time','end_time','exam_type']
        
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_start_time_final(self,obj):
        sch = ExaminationSchedule.objects.filter(id=obj.id).first()
        time_data = sch.start_time
        time =datetime.datetime.strptime(time_data, "%H:%M")
        final_time = dt.strftime(time,'%I:%M %p')
        
        return final_time

    def get_end_time_final(self,obj):
        if obj.programme_semester_course.sub_course:
            sch = ExaminationSchedule.objects.filter(programme_semester_course__course_id=obj.programme_semester_course.course_id).exclude(id=obj.id).first()
            time_data = sch.end_time
            time =datetime.datetime.strptime(time_data, "%H:%M")
            final_time = dt.strftime(time,'%I:%M %p')          
            return final_time
        else:
            sch = ExaminationSchedule.objects.filter(id=obj.id).first()
            time_data = sch.end_time
            time =datetime.datetime.strptime(time_data, "%H:%M")
            final_time = dt.strftime(time,'%I:%M %p')          
            return final_time





class ExaminationScheduleNewSerializer(serializers.ModelSerializer):
    exam_type=serializers.CharField(source='exam_type.name')
    # exam_name=serializers.CharField(source='exam.title')
    exam_name=serializers.SerializerMethodField()
    exam_code=serializers.CharField(source='exam.code')
    start_date = serializers.DateField(format="%d-%m-%Y")
    end_date = serializers.DateField(format="%d-%m-%Y")
    start_time_final = serializers.SerializerMethodField()
    end_time_final = serializers.SerializerMethodField()
    course=serializers.SerializerMethodField()
    time_display=serializers.SerializerMethodField()
    class Meta:
        model = ExaminationSchedule
        fields = ['id',"time_display",'start_date','start_time_final','end_time_final','end_date','time_display_name','start_time','end_time','exam_type','course','exam_name','exam_code']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    def get_exam_name(self,obj):
        exam_name_obj = Examination.objects.filter(id=obj.exam.id).first()
        if(len(exam_name_obj.title)>75):
            exam_name=exam_name_obj.title[0:65]+"..."
            return exam_name
        return exam_name_obj.title

    def get_start_time_final(self,obj):
        sch = ExaminationSchedule.objects.filter(id=obj.id).first()
        time_data = sch.start_time
        time =datetime.datetime.strptime(time_data, "%H:%M")
        final_time = dt.strftime(time,'%I:%M %p')
        return final_time
    def get_end_time_final(self,obj):
        sch = ExaminationSchedule.objects.filter(id=obj.id).first()
        time_data = sch.end_time
        time =datetime.datetime.strptime(time_data, "%H:%M")
        final_time = dt.strftime(time,'%I:%M %p')
        return final_time
    def get_time_display(self,obj):
        sch = ExaminationSchedule.objects.filter(id=obj.id).first()
        time_datastart = sch.start_time
        times =datetime.datetime.strptime(time_datastart, "%H:%M")
        final_time_start = dt.strftime(times,'%I:%M %p')
        time_data = sch.end_time
        time =datetime.datetime.strptime(time_data, "%H:%M")
        final_time_end = dt.strftime(time,'%I:%M %p')
        return final_time_start+"-"+final_time_end   
    def get_course(self,obj):
        course_type_id = [8,7,13]
        if obj.programme_semester_course.sub_course:
            return obj.programme_semester_course.course.name +" ("+ obj.programme_semester_course.sub_course.name +")"
        else:
            return obj.programme_semester_course.course.name

        # course = CourseMaster.objects.filter(id=obj.programme_semester_course.course.id).exclude(course_type_id__in=course_type_id).first()
        # return course.title

# class examregistrationcourseSerializer(serializers.ModelSerializer):
#     name=serializers.CharField(source='student_semester_course.prgm_sem_course.course.name')
#     code=serializers.CharField(source='student_semester_course.prgm_sem_course.course.code')
#     prgm_sem_course=serializers.CharField(source='student_semester_course.prgm_sem_course.id')
#     schedule=ExaminationScheduleSerializer(source='student_semester_course.prgm_sem_course.schedule',many=True)
#     class Meta:

#         model=ExamRegistrationCourseMapper
#         fields=['id','name','code','prgm_sem_course','schedule']

#     extra_kwargs ={
#         'created_on': {'write_only': True},
#         'updated_on': {'write_only': True},
#         'created_by': {'write_only': True},
#         'updated_by': {'write_only': True},
        
#         } 
class examregistrationcourseSerializer(serializers.ModelSerializer):
    name=serializers.CharField(source='course.name')
    code=serializers.CharField(source='course.code')
    course_type_id=serializers.CharField(source='course.course_type.id')
    prgm_sem_course=serializers.CharField(source='id')
    # schedule=ExaminationScheduleSerializer(many=True)
    schedule = serializers.SerializerMethodField()
    class Meta:

        model=ProgrammeCourseSemester
        fields=['id','name','code','prgm_sem_course','schedule','course_type_id']

    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        } 
    def get_schedule(self,obj):
        # for FYUGP student - begins *******************************************     
        # schedule = ExaminationSchedule.objects.filter(exam_id=self.context['exam_id'], programme_semester_course=obj,status__label__in=["ACTIVE"])
        if len(obj.course_num)>=9:
            schedule = ExaminationSchedule.objects.filter(exam_id=self.context['exam_id'], status__label__in=["ACTIVE"])
        else:
            schedule = ExaminationSchedule.objects.filter(exam_id=self.context['exam_id'], programme_semester_course=obj,status__label__in=["ACTIVE"]) 
        # for FYUGP student - ends *******************************************
        if schedule:
            schedule_serl = ExaminationScheduleSerializer(schedule,many=True)
            return schedule_serl.data
        else:
            return ''
class ExamCenterSerializer(serializers.ModelSerializer):
    center_id = serializers.CharField(source='exam_center.id')
    center=serializers.SerializerMethodField()
    # center = serializers.CharField(source='exam_center.name')
    class Meta:
        model=ExamRegistrationCentreMapper
        fields=["id","center_id","center"]
    def get_center(self,object):
        examcenter=ExaminationCenter.objects.filter(id=object.exam_center.id).first()
        return examcenter.name +" "+"("+examcenter.code+")"

from django.db.models import Q

class examregistrationSerializer(serializers.ModelSerializer):
    
    month=serializers.CharField(source='exam.month')
    exam_id=serializers.CharField(source='exam.id')
    exam_title=serializers.CharField(source='exam.title')
    exam_code=serializers.CharField(source='exam.code')
    exam_type=serializers.CharField(source='exam.exam_type.name')
    exam_type_id=serializers.CharField(source='exam.exam_type.id')
    # registered_courses = examregistrationcourseSerializer(many=True)
    exam_center_id = ExamCenterSerializer(many=True)
    registered_courses = serializers.SerializerMethodField()
    qr_data = serializers.SerializerMethodField()

    class Meta:
        model=ExamRegistration
        fields=["id","exam","student_semester_id","month","exam_center_id","exam_id","exam_title","exam_code","exam_type","exam_type_id","registered_courses", "qr_data"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 
    
    # def get_registered_courses(self,obj):
    #     exam_reg = ExamRegistrationCourseMapper.objects.filter(exam_registration=obj)
    #     print("exam_reg",exam_reg)
    #     course_id = []
    #     course_data_id = []
    #     course_type_id = [8,7,13]
    #     for reg in exam_reg:
    #         stud_sem_cour = StudentSemesterCourse.objects.filter(id=reg.student_semester_course.id).first()
            
    #         prgm_sem_cour = ProgrammeCourseSemester.objects.filter(id=stud_sem_cour.prgm_sem_course.id).first()
    #         course_id.append(prgm_sem_cour.id)
        
    #     prgm_sem_cour_2 = ProgrammeCourseSemester.objects.filter(id__in=course_id).order_by("course_order")
        
    #     for prg_cour in prgm_sem_cour_2:
    #         cour_id = prg_cour.course.id
    #         cour_typ_id = prg_cour.course.course_type.id
    #         course_data_id.append(cour_id)
       
    #     # course_data = CourseMaster.objects.filter(id__in =course_data_id).filter(~Q(course_type__in=course_type_id))
    #     course_data = CourseMaster.objects.filter(id__in =course_data_id)
    #     prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(id__in=course_id,course__in=course_data).order_by("course_order")
    #     prgm_sem_cour_serl = examregistrationcourseSerializer(prgm_sem_cour_final,many=True)
    #     return prgm_sem_cour_serl.data
    def get_registered_courses(self,obj):
        exam_reg = ExamRegistrationCourseMapper.objects.filter(exam_registration=obj)

        course_id = []
        course_data_id = []
        course_type_id = [8,7,9,13,19]
        stud_sem_id = []
        if obj.student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_class.code == '201':
            for reg in exam_reg:
                stud_sem_cour = StudentSemesterCourse.objects.filter(id=reg.student_semester_course.id).first()
                
                prgm_sem_cour = ProgrammeCourseSemester.objects.filter(id=stud_sem_cour.prgm_sem_course.id).first()
                course_id.append(prgm_sem_cour.id)
        
            prgm_sem_cour_2 = ProgrammeCourseSemester.objects.filter(id__in=course_id).order_by("course_order")
            
            for prg_cour in prgm_sem_cour_2:
                cour_id = prg_cour.course.id
                cour_typ_id = prg_cour.course.course_type.id
                course_data_id.append(cour_id)
           
            course_data = CourseMaster.objects.filter(id__in =course_data_id).filter(~Q(course_type__in=course_type_id))
            # course_data = CourseMaster.objects.filter(id__in =course_data_id)
            prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(id__in=course_id,course__in=course_data).order_by("course_order")
            # courses =[]
            # for i in prgm_sem_cour_final:
            #     print(i)
            #     if i.sub_course:
            #         courses.append(i.sub_course.name)
            #     else:
            #         courses.append(i.course.name)
            prgm_sem_cour_serl = examregistrationcourseSerializer(prgm_sem_cour_final,many=True, context={"exam_id": self.context['exam_id']})
            return prgm_sem_cour_serl.data
        else:   
            for reg in exam_reg:
                if reg.exam_type.name == 'Regular':
                    stud_sem_cour = StudentSemesterCourse.objects.filter(id=reg.student_semester_course.id)

                    for i in stud_sem_cour:
                        stud_sem_id.append(i.student_semester.id)
                        sem_course = StudentSemesterCourse.objects.filter(student_semester__id__in = stud_sem_id)
                        for cors in sem_course:
                            prgm_cors = ProgrammeCourseSemester.objects.filter(id= cors.prgm_sem_course.id)
                            for cors_id in prgm_cors:
                                course_id.append(cors_id.id)
                        prgm_sem_cour = ProgrammeCourseSemester.objects.filter(id=i.prgm_sem_course.id)
                        for j in prgm_sem_cour:
                            course_id.append(j.id)
                    course_id = [*set(course_id)]
                else:
                    stud_sem_cour = StudentSemesterCourse.objects.filter(id=reg.student_semester_course.id).first()
                
                    prgm_sem_cour = ProgrammeCourseSemester.objects.filter(id=stud_sem_cour.prgm_sem_course.id).first()
                    course_id.append(prgm_sem_cour.id)
            
            prgm_sem_cour_2 = ProgrammeCourseSemester.objects.filter(id__in=course_id).order_by("course_order")
            for prg_cour in prgm_sem_cour_2:
                cour_id = prg_cour.course.id
                cour_typ_id = prg_cour.course.course_type.id
                course_data_id.append(cour_id)
           
            # course_data = CourseMaster.objects.filter(id__in =course_data_id).filter(~Q(course_type__in=course_type_id))
            course_data = CourseMaster.objects.filter(id__in =course_data_id)
            prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(id__in=course_id,course__in=course_data).order_by("course_order")
            prgm_sem_cour_serl = examregistrationcourseSerializer(prgm_sem_cour_final,many=True, context={"exam_id": self.context['exam_id']})
            return prgm_sem_cour_serl.data
    
    def get_qr_data(self,obj):
        with open ("fernet_key.pem", "r") as privatefile:
            private_key = privatefile.read()
        fernet_pvt_key = Fernet(private_key.encode())
        pvt_key_bytes = bytes(str(obj.id), 'utf-8')
        qr_data = fernet_pvt_key.encrypt(pvt_key_bytes)
        return str(qr_data)


class HallticketStudentSemesterSerializer(serializers.ModelSerializer):
    qr_code = serializers.CharField(source ='student_details.qr_code_url')
    student_details_id = serializers.CharField(source ='student_details.id')
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student_name = serializers.CharField(source ='student_details.student.user.username')
    student_full_name = serializers.SerializerMethodField()
    student_image = serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
    semester = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.semester.code')
    programme = serializers.SerializerMethodField()
    # programme = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.programme.name')
    programme_id = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.programme.id')
    examregister = serializers.SerializerMethodField()
    class Meta:
        model = StudentSemester
        fields = ['examregister','id','student_id','student_name','student_full_name','student_details_id','candidate_code','student_image','qr_code','semester','programme','programme_id','exam_details']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_examregister(self,obj):
        exam_reg = ExamRegistration.objects.filter(student_semester_id=obj.id, exam_id=self.context['exam_id']).all()
        exam_register = examregistrationSerializer(exam_reg, many=True, context={"exam_id": self.context['exam_id']})
        return exam_register.data

    def get_student_image(self,obj):
        studdetails=StudentDetail.objects.filter(id=obj.student_details_id).first()
        college_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id',flat=True).filter(student_details_id=obj.student_details_id).first()
        c_code=studdetails.candidate_code
        # admissionyear=studdetails.admission_year.admission_year
        prgm_code= c_code[0:3]
        admisyr = int(c_code[3:5])
        adyr = AdmissionYearMaster.objects.values('admission_year')
        
        admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
        
        if admissionYear:
            admissionyear = admissionYear[0]
        
        #col_code=AffiliatedCollege.objects.get(id=college_id).code
        col_code = c_code[5:8]
        try:
            image_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
            # if url.exists():
            #     image_url = url
            # else:
            #     image_url = settings.BASE_FILE_PATH+'media/photo/'+str(admityear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
            

            return image_url  
        except:
            return ""
        
    def get_student_full_name(self,obj):
        return obj.student_details.student.user.student_image.first().full_name

    def get_programme(self,object):
        programme=Programme.objects.filter(id=object.colg_batch_prgm_sem.prgm_semester.programme_id).first()
        prg_class=programme.programme_class.title
        prg_name=programme.name
        prg_code=programme.code
        return (prg_class +" "+prg_name+" "+"("+prg_code+")")

class CollegeSerializer(serializers.ModelSerializer):
        
    class Meta:
        model=AffiliatedCollege
        fields=["id","name","code"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class CollegeDepartmentSerializer(serializers.ModelSerializer):
    department = serializers.CharField(source ='department.id')
    department_name = serializers.CharField(source ='department.title')
    college_dept=serializers.CharField(source ='id')
    class Meta:
        model=CollegeDepartment
        fields=["college_dept","department","department_name"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class CollegeProgrammeSerializer(serializers.ModelSerializer):
    college_dept = serializers.CharField(source ='college_department.id')
    college_programme=serializers.CharField(source ='id')
    programme_id = serializers.CharField(source ='programme.id')
    programme_name =serializers.CharField(source ='programme.name')
    programme_code =serializers.CharField(source ='programme.code')
    class Meta:
        model=CollegeProgramme
        fields=["college_dept","college_programme","programme_id","programme_name","programme_code"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            } 

class CollegeBatchProgrammeSemesterSerilaizer(serializers.ModelSerializer):
    college_name = serializers.CharField(source ='college_batch_prgm.college_programm.college_department.college.name')
    college_id = serializers.CharField(source ='college_batch_prgm.college_programm.college_department.college.id')
    college_code = serializers.CharField(source ='college_batch_prgm.college_programm.college_department.college.code')
    dept_name = serializers.CharField(source ='college_batch_prgm.college_programm.college_department.department.title')
    colg_batch_prgm_sem = serializers.CharField(source ='id')
    class Meta:
        model=CollegeBatchProgrammeSemester
        fields=["colg_batch_prgm_sem","college_name","dept_name","college_code","college_id"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class HallticketProgrammeSemesterSerializer(serializers.ModelSerializer):
    college = CollegeBatchProgrammeSemesterSerilaizer(many=True)
    # college = CollegeBatchProgrammeSemesterSerilaizer(source='programme_semester.college',many=True)
    prgm_name = serializers.CharField(source='programme.name')
    semester = serializers.CharField(source='semester.name')

    class Meta:
        model=ProgrammeSemester
        fields=["id","prgm_name","semester","college"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }  

class HallTicketInstructionMasterSerializer(serializers.ModelSerializer):
        
    class Meta:
        model=HallTicketInstructionMaster
        fields=["id","instruction"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 
class ProgrammeWiseColgSerializer(serializers.ModelSerializer):
    college_dept = serializers.CharField(source ='college_department.id')
    college_name = serializers.CharField(source ='college_department.college.name')
    college_code = serializers.CharField(source ='college_department.college.code')
    college_id = serializers.CharField(source ='college_department.college.id')
    college_programme=serializers.CharField(source ='id')
    programme_id = serializers.CharField(source ='programme.id')
    programme_name =serializers.CharField(source ='programme.name')
    class Meta:
        model=CollegeProgramme
        fields=["college_id","college_name","college_dept","college_programme","programme_id","programme_name","college_code"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class ProgrammeSpecificInstructionMasterSerializer(serializers.ModelSerializer):
        
    class Meta:
        model=ProgrammeSpecificInstructionMaster
        fields=["id","instruction"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class ExamCenterStudentSerializer(serializers.ModelSerializer):
    center_id = serializers.CharField(source='exam_center.id')
    center = serializers.CharField(source='exam_center.name')
    student_sem_id = serializers.CharField(source='exam_registration.student_semester.id')
    student_name = serializers.CharField(source='exam_registration.student_semester.student_details.student.user')
    candidate_code = serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    status = serializers.CharField(source='status.label')
    class Meta:
        model=ExamRegistrationCentreMapper
        fields=["id","center_id","center","student_sem_id","student_name","candidate_code","status"]

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class ExamCenterMappingSerializer(serializers.ModelSerializer):
    exam_id = serializers.CharField(source='exam.id')
    exam_code = serializers.CharField(source='exam.code')
    class Meta:
        model=ExaminationCenterExamMapping
        fields=["id","exam_code","exam_id"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 

class HallticketPuplishSerializer(serializers.ModelSerializer):
    
    class Meta:
        model=HallTicket
        fields=["exam","exam_type","exam_center"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 


### =================Hallticket=============================#####

class FeeSerializer(serializers.ModelSerializer):
    fee_param=serializers.CharField(source="fee_parameter.name")
    fee_cat=serializers.CharField(source="fee_category.name")
    class Meta:
        
        model=FeeDefinition
        fields=["id","fee_param","fee_cat","amount"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }  
class FeeCategoryserilizer(serializers.ModelSerializer):
    class Meta:
    
        model=FeeCategory
        fields=["id","title","code","name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
    }  


#=================================**panel list approval api start**==========================#

class DesignationHierarchySerializer(serializers.ModelSerializer):

  group_name = serializers.CharField(source = 'group.name')  
  class Meta :
    model = DesignationHierarchy
    fields = ["parent","group","group_name"]
    extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
  

class PanelMemberListSerializer(serializers.ModelSerializer):
  members_list = serializers.CharField(source = 'user')

  class Meta:
    model = PanelMember
    fields = ["members_list"]

    extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelDesigSerializer(serializers.ModelSerializer):  
  group_name = serializers.CharField(source = "group.name")
  group_id = serializers.CharField(source = "group.id")

  

  class Meta :
    model = PanelDesignation
    fields = ["id","group_name","group_id"]
    
    extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class PanelExamCourseSerializer(serializers.ModelSerializer):
  course_title = serializers.CharField(source ="course.title")
  class Meta:
    model = PanelExaminationCourse
    fields = ["course_title"]
  
    extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelExamSerializer(serializers.ModelSerializer):
  exam_name = serializers.CharField(source = "exam.title")
  panel_exam_course = PanelExamCourseSerializer(many = True)

  class Meta :
    model = PanelExamination
    fields = ["exam_name","panel_exam_course"]

    extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class PanelListSerializer(serializers.ModelSerializer):
  panel_examination = PanelExamSerializer(many =True)
  panel_designation =PanelDesigSerializer(many = True)
  status = serializers.CharField(source='status.label')
  heighest_desig_name = serializers.CharField(source = "heighest_desig_id.name")
  heighest_desig_id = serializers.CharField(source = "heighest_desig_id.id")
  created_on = serializers.DateTimeField(format="%Y-%m-%d")
  panel_member = serializers.SerializerMethodField()
  
  class Meta:
    model = PanelMaster
    fields = ["id","name","code","status","created_on","panel_examination","heighest_desig_id","heighest_desig_name","panel_member","panel_designation"]

   
    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

  def get_panel_member(self,obj):
    panl_desig_id = obj.heighest_desig_id.pnl_desig.filter(group_id = obj.heighest_desig_id ,panel_id = obj.id).values('id')
   

    member_list = PanelMember.objects.filter(panel_desig_id__in = panl_desig_id).values('user__username').distinct()
    
    return member_list
   
    

#=================================**panel approval api end** ===========================#


# ======================================**SMP Profile View Apis  start**===================================###



class StaffBaseSerializer(serializers.ModelSerializer):
  class Meta:
    model = StaffBase
    fields = [""]

class UserProfileStaffSerializer(serializers.ModelSerializer):#flag
    photo_urls = serializers.SerializerMethodField()
    class Meta:
        
        model = UserProfiles
        fields = ["user","full_name","photo_urls","mobile_number","land_number"]

        extra_kwargs = {  
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }

    def get_photo_urls(self,obj):
        photo_urls = base64.b64encode(base64.b64decode(obj.profile_pic  )).decode()  
        return photo_urls



class UserBaseSerializer(serializers.ModelSerializer): 

  student_image = UserProfileStaffSerializer(many=True)

  class Meta:
    model = User
    fields = ["id","username","student_image"]
    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class CollegeTeacherSerializer(serializers.ModelSerializer):      
    name=serializers.SerializerMethodField()
    mobile=serializers.SerializerMethodField()
    designation = GroupSerializer(source='teacher.user.groups',many=True)
    user_id= serializers.CharField(source='teacher.user_id')
    email= serializers.CharField(source='teacher.user.email')
    beneficiary_id = serializers.CharField(source='teacher.beneficiary_id')
    date_of_appointment=serializers.CharField(source='teacher.date_of_appointment')
    date_of_relieve=serializers.CharField(source='teacher.date_of_relieve')

    class Meta:
        model = CollegeTeacher
        fields = ["id","user_id","name","beneficiary_id","date_of_appointment","date_of_relieve","designation", "mobile", "email"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
        }
    def get_name(self,object):
        user=User.objects.filter(id=object.teacher.user.id).first()
        fullname = user.get_full_name()
        if user.groups.filter(name='Principal').exists():                
            design="Principal"
        elif user.groups.filter(name='Head of the Department').exists():                
            design="Head of the Department"
        else:                
            design="Head of the Department"
        return fullname.title() +"("+design+")"

    def get_mobile(self,object):
        profile=UserProfiles.objects.filter(user_id=object.teacher.user.id).first()
        return profile.mobile_number


class TeacherBaseSerializer(serializers.ModelSerializer):
  teacher_name = CollegeTeacherSerializer(many =True)
  class Meta:
    model =TeacherBase

    fields = ["id","teacher_name"]

    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class CollegeUserSerializer(serializers.ModelSerializer):
  teacher_user_id_set = TeacherBaseSerializer(many = True)
  class Meta:
    model = User
    fields = ["id","username","teacher_user_id_set"]

    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


#=================================**SMP Profile View Apis end** ==============================#

#=================================**SMP Route List Apis start ** ==============================#





class ExaminationCenterExamMappingSerializer(serializers.ModelSerializer):  
  semester = serializers.SerializerMethodField() 
  exam = serializers.CharField(source = "exam.title")

  class Meta:
    model = ExaminationCenterExamMapping
    fields = ["exam","semester"]
    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},    
    }

  def get_semester(self,obj):
    exm_prgm_sem = ExamProgrammeSemesterMapping.objects.get(exam = obj.exam).programme_semester.semester.name
    return exm_prgm_sem
    



class PanelMemberExamCentreCollegeSerializer(serializers.ModelSerializer):  
  college_name = serializers.CharField(source = "exam_center.College.name")
  college_id = serializers.CharField(source = "exam_center.College.id")
  college_code = serializers.CharField(source = "exam_center.College.code")  
  exam_list = serializers.SerializerMethodField() 
  college_address=serializers.SerializerMethodField() 
  time = serializers.SerializerMethodField() 

  class Meta:
    model = PanelMemberExamCentre
   
    fields = ["college_name","college_id","college_code","college_address","time","exam_list"]
    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


  def get_time(self,obj):
    time = "9:30 AM-12:30 PM"
    return time

  def get_exam_list(self,obj):
    exm_cntr_maping = ExaminationCenterExamMapping.objects.filter(exam_center = obj.exam_center)
    return ExaminationCenterExamMappingSerializer(exm_cntr_maping,many = True).data


  def get_college_address(self,obj):
    
    clg_add = CollegeAddress.objects.get(college_id = obj.exam_center.College)
    
    return '{} {} {} {} {} '.format(clg_add.address_line_1, clg_add.address_line_2,clg_add.address_line_3,clg_add.city_name,clg_add.zip_code) 
      

#===============**SMP Route List Apis end ** ==============================#


#========================= **SMP Reason List api start **==================#

class SmpReasonMasterSerializer(serializers.ModelSerializer):
  reason = serializers.CharField(source = "name")
  reason_code = serializers.CharField(source = "code")
  reason_id = serializers.CharField(source = "id")

  class Meta:
    model = SmpReasonMaster
    fields = ["reason_id","reason_code","reason"]
#========================= **SMP Reason List api end **==================#

#========================= **SMP Submit api start **==================#

class SmpReportSerializer(serializers.ModelSerializer):
  class Meta:
    model = SmpReport
    fields = ['id']

#========================= **SMP Submit api end **==================#



#========================= **SMP Filter api start **==================#
class PanelMemberExamCentreFilterDateSerializer(serializers.ModelSerializer):  
   
  date = serializers.CharField(source = "inspection_start_date")  
  # data = serializers.SerializerMethodField()  

  class Meta:
    model = PanelMemberExamCentre
   
    fields = ["date"]
    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class PanelMemberExamCentreFilterSerializer(serializers.ModelSerializer):  
  college_name = serializers.CharField(source = "exam_center.College.name")
  college_id = serializers.CharField(source = "exam_center.College.id")
  college_code = serializers.CharField(source = "exam_center.College.code")  
  date = serializers.CharField(source = "inspection_start_date")  
  

  class Meta:
    model = PanelMemberExamCentre
   
    fields = ["college_name","college_id","college_code","date"]
    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


#========================= **SMP Filter api end **==================#


#========================= **SMP Report  api starts  **==================#
class SmpReportGetSerializer(serializers.ModelSerializer):

    college=serializers.SerializerMethodField()
    college_code=serializers.SerializerMethodField()
    college_id=serializers.SerializerMethodField()
    exam=serializers.CharField(source='digital_false_no.exam_registration_course.exam_registration.exam.title')
    course=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name')
    programme=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.name')
    semester=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.semester.name')
    photo = serializers.SerializerMethodField()
    time=serializers.SerializerMethodField()
    date=serializers.SerializerMethodField()
    smpImages=serializers.SerializerMethodField()
    candidate_id=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.candidate_code')
    candidateName = serializers.SerializerMethodField()
   
    class Meta:
        model=SmpReport
        fields=["candidateName","candidate_id","college","college_id","college_code","date","time","exam","semester","course","programme","photo","smp_reason","smpImages"]
        
    def get_candidateName(self,obj):
        user = obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        usr_data = UserProfiles.objects.filter(user =user).values("full_name").first()       
        if usr_data :
            return usr_data.get("full_name")  
        else:
            return ''

    def get_college(self,obj):
        try:
            clg = obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name
            return clg
        except:
            return ""    

    def get_college_id(self,obj):
        try:
            clg = obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.id
            return clg
        except:
            return ""  


    def get_college_code(self,obj):
        try:
            clg = obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code
            return clg
        except:
            return ""  

    def get_date(self,obj):
        try:
            exam=obj.digital_false_no.exam_registration_course.exam_registration.exam
            start_date = ExaminationSchedule.objects.filter(exam=exam).first().start_date.strftime("%d-%m-%Y")            
            return  start_date
        except:
            return ""  

    def get_time(self,obj):
        try:
            exam=obj.digital_false_no.exam_registration_course.exam_registration.exam
            start_time = time = ExaminationSchedule.objects.filter(exam=exam).first().start_time 
            stime =datetime.datetime.strptime(start_time, "%H:%M")
            finals_time = dt.strftime(stime,'%I:%M %p')  
            end_time = ExaminationSchedule.objects.filter(exam=exam).first().end_time  
            etime =datetime.datetime.strptime(end_time, "%H:%M")
            finale_time = dt.strftime(etime,'%I:%M %p')      
            return  finals_time + "-" + finale_time     
        except:
            return ""  

    def get_photo(self,obj):
        try:
            user = obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
            photo_urls = UserProfiles.objects.filter(user =user).first().photo_url     
            return photo_urls
        except:
            return ''   
    def get_smpImages(self,obj):  
        photo_urls = SmpEvidence.objects.filter(smp_report=obj).all().values_list("image_url")  
        return list(map(lambda url: url[0], photo_urls))

#========================= **SMP Report  api ends  **==================#


#============================================SMP WEB UPLOAD=======================================================

class SMPStudentDetalisSerilaizer(serializers.ModelSerializer):
    photo=serializers.SerializerMethodField()
    candidate_name=serializers.SerializerMethodField()
    date=serializers.SerializerMethodField()
    programme=serializers.CharField(source='exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.name')
    college=serializers.CharField(source='exam_registration_course.student_semester_course.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    course=serializers.CharField(source='exam_registration_course.student_semester_course.prgm_sem_course.course.name')
    
    class Meta:

        model=DigitalFalseNumber 
        fields=["id","candidate_name","college","programme","course","date","photo"]

    def get_photo(self,obj):
        try:   
            user = obj.exam_registration_course.student_semester_course.student_semester.student_details.student.user
            photo_url = UserProfiles.objects.filter(user=user).first().profile_pic  
            photo_urls = base64.b64encode(base64.b64decode(photo_url)).decode()          
            return photo_urls

        except:
            return ""       

    def get_date(self,obj):
        try:
            exam=obj.exam_registration_course.exam_registration.exam
            start_date = ExaminationDate.objects.filter(exam=exam).first().start_date    
            return  start_date.strftime('%d-%m-%Y ')
        except:
            return ""

    def get_candidate_name(self,obj):
        user = obj.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        usr_data = UserProfiles.objects.filter(user =user).values("full_name").first()       
        if usr_data :
            return usr_data.get("full_name")  
        else:
            return ''

#============================================SMP WEB UPLOAD=======================================================      
#====================================================SMP LISTING  STARTS===============================================
class SmpStudentDetailslistingSerializer(serializers.ModelSerializer):

    # date=serializers.SerializerMethodField()
    candidate_code=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.candidate_code')
    candidateName = serializers.SerializerMethodField()
    examcenter = serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    created_on = serializers.DateTimeField(format="%d-%m-%Y")

   
    class Meta:
        model=SmpReport
        fields=["id","candidateName","candidate_code","examcenter","smp_reason","status","created_on"]
        
    def get_candidateName(self,obj):
        user = obj.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details.student.user
        usr_data = UserProfiles.objects.filter(user =user).values("full_name").first()       
        if usr_data :
            return usr_data.get("full_name")  
        else:
            return 'NA'

    def get_examcenter(self,obj):#
        try:
            exam=obj.digital_false_no.exam_registration_course.exam_registration.exam
            examcenter=ExaminationCenterExamMapping.objects.filter(exam=exam).first().exam_center.name      
            return examcenter
        except:
            return "NA"   

class SmpStudentsinglefetchSerializer(serializers.ModelSerializer):
    smpImages=serializers.SerializerMethodField()
    examcenter = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    course=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name')
    programme=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.name')
   
    class Meta:
        model=SmpReport
        fields=["id","programme","course","created_by","smp_reason","examcenter","smpImages"]       

    def get_examcenter(self,obj):
        try:
            exam=obj.digital_false_no.exam_registration_course.exam_registration.exam
            examcenter=ExaminationCenterExamMapping.objects.filter(exam=exam).first().exam_center.name      
            return examcenter
        except:
            return "NA"
    def get_smpImages(self,obj):
        try:  
            photo_urls = SmpEvidence.objects.filter(smp_report=obj).all().values_list("smp_image")  
            return list(map(lambda url: base64.b64encode(base64.b64decode(url[0])).decode(), photo_urls)) 
        except:
            return "NA"  
    def get_created_by(self,obj):
        try:
            user=obj.created_by          
            return UserProfiles.object.filter(user=user).first().full_name
        except:
            return  obj.created_by.username     
#====================================================SMP LISTING ENDS ===============================================



#============Absentee Statement================
class AbsenteeStmntExamRegistrationSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source = 'student_semester.student_details.candidate_code')
    exam_registration_type = serializers.SerializerMethodField()
    programme_course_semester_status=serializers.SerializerMethodField()
    class Meta:
        model = ExamRegistration
        fields = ["student_semester","student_name","candidate_code","exam_registration_type","status","programme_course_semester_status"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

    def get_programme_course_semester_status(self,obj):
        try:
            return obj.registered_courses.first().status
        except:
            return("NA")
       
    def get_exam_registration_type(self,obj):
        try:
            return obj.registered_courses.first().exam_type.name
        except:
            return ("NA")
    def get_student_name(self,obj):
        try:
            return obj.student_semester.student_details.student.user.student_image.first().full_name
        except:
            return ("NA")

class AbsenteeStmntExamRegistrationSerializerNew(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source = 'exam_registration.student_semester.student_details.candidate_code')
    exam_registration_type = serializers.SerializerMethodField()
    exam_registration_id = serializers.SerializerMethodField()
    exam_registration_status = serializers.SerializerMethodField()
    class Meta:
        model = ExamRegistrationCourseMapper
        fields = ["exam_registration_id","student_name","candidate_code","exam_registration_type","exam_registration_status"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
        
    def get_exam_registration_type(self,obj):
        return obj.exam_type.name

    def get_exam_registration_id(self,obj):
        return obj.exam_registration.id
    
    def get_exam_registration_status(self,obj):
        return obj.status.label
        
    def get_student_name(self,obj):
        return obj.exam_registration.student_semester.student_details.student.user.get_full_name()

class AbsenteeListSerializer(serializers.ModelSerializer):
    exam_title = serializers.CharField(source = 'exam.title')
    exam_center=serializers.CharField(source = 'exam_center.name')
    exam_center_code=serializers.CharField(source = 'exam_center.code')
    course=serializers.CharField(source = 'programme_course_semester.course.name')
    programme=serializers.CharField(source = 'programme_course_semester.programme_semester.programme.name')
    total_present = serializers.SerializerMethodField()
    total_absent = serializers.SerializerMethodField()
    total_smp = serializers.SerializerMethodField()
    class Meta:
        model = AbsenteeStatementReport
        fields = ["exam_center","exam_title","exam","id","total_smp","total_absent","total_present","course","programme","exam_center_code"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
        
    def get_total_smp(self,obj):
        exam_reg = ExamRegistration.objects.filter(exam_id =obj.exam.id)        
        exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=obj.exam_center.id)
        stud_cour_sem = StudentSemesterCourse.objects.filter(prgm_sem_course = obj.programme_course_semester.id).exclude(exam_reg_typ_id=NOTATIONAL_REGISTRATION).all()
        exam_reg_lsit=[]
        for i in exam_cener:
            reg_id = i.exam_registration.id
            exam_reg_lsit.append(reg_id)
        exam_centr_cours = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_lsit,student_semester_course__in = stud_cour_sem,status_id=SMP_STATE)
        return exam_centr_cours.count()

    def get_total_absent(self,obj):
        exam_reg = ExamRegistration.objects.filter(exam_id =obj.exam.id)        
        exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=obj.exam_center.id)
        stud_cour_sem = StudentSemesterCourse.objects.filter(prgm_sem_course = obj.programme_course_semester.id).exclude(exam_reg_typ_id=NOTATIONAL_REGISTRATION).all()
        exam_reg_lsit=[]
        for i in exam_cener:
            reg_id = i.exam_registration.id
            exam_reg_lsit.append(reg_id)
        exam_centr_cours = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_lsit,student_semester_course__in = stud_cour_sem,status_id=ABSENT_STATE)
        return exam_centr_cours.count()
    
    def get_total_present(self,obj):
        exam_reg = ExamRegistration.objects.filter(exam_id =obj.exam.id)        
        exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=obj.exam_center.id)
        stud_cour_sem = StudentSemesterCourse.objects.filter(prgm_sem_course = obj.programme_course_semester.id).exclude(exam_reg_typ_id=NOTATIONAL_REGISTRATION).all()
        exam_reg_lsit=[]
        for i in exam_cener:
            reg_id = i.exam_registration.id
            exam_reg_lsit.append(reg_id)
        exam_centr_cours = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_lsit,student_semester_course__in = stud_cour_sem,status_id=PRESENT_STATE)
        return exam_centr_cours.count()


class ChiefSuperintendentAllocationSerializer(serializers.ModelSerializer):
    name=serializers.SerializerMethodField()  
    group=serializers.CharField(source="group.name",read_only=True)
    exam_center=serializers.CharField(source="exam_center.College.name",read_only=True)
    college_code=serializers.CharField(source="exam_center.College.code",read_only=True)
    status=serializers.CharField(source='status.label')
    contact=serializers.SerializerMethodField()
    district=serializers.SerializerMethodField()

    class Meta:
        model=ChiefSuperintendentAllocation        
        fields=["id","exam_center","group","name","relieve_date","status","contact","district","college_code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_contact(self,obj):
        try:
            user=UserProfiles.objects.filter(user=obj.user).first()
            return user.mobile_number
        except:
            return("NA")
    def get_district(self,obj):
        try:
            examcenter=ExaminationCenter.objects.filter(id=obj.exam_center_id).first()
            college=AffiliatedCollege.objects.filter(id=examcenter.College_id).first()
            districtname=college.district.title
            return districtname
        except:
            return("NA")
    def get_name(self,obj):
        try:
            user=User.objects.filter(id=obj.user_id).first()
            return user.get_full_name()
        except:
            return("NA")

class ChiefSuperintendentAllocationHistorySerializer(serializers.ModelSerializer):
     updated_by = serializers.CharField(source='history_user.username')
     created_by = serializers.CharField(source='created_by.username')
     designation = GroupSerializer(source='history_user.groups',many=True)
     updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     class Meta:
        model=HistoricalExaminationCalendar
        fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]

        
class ExaminationCenterSerializer(serializers.ModelSerializer): 
    collegeid=serializers.CharField(source='College.id',read_only=True)
    collegename=serializers.CharField(source='College.name',read_only=True)

    class Meta :
      model = ExaminationCenter
      fields = ["id","name","code","collegeid","collegename"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


#====================Dashboard===============================#

class MenuSerializer(serializers.ModelSerializer):

    class Meta:
        model = Menu
        fields = ['id','title','redirect_url','icon',"menu_order"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class MenuPermissionMapperSerializer(serializers.ModelSerializer):
    # menu_name=serializers.CharField(source = 'menu.title')
    id=serializers.CharField(source = 'menu.id')
    title=serializers.CharField(source = 'menu.title')
    redirect_url=serializers.CharField(source = 'menu.redirect_url')
    icon=serializers.CharField(source = 'menu.icon')
    menu_order=serializers.CharField(source = 'menu.menu_order')
    parent=serializers.IntegerField(read_only=True,source='menu.parent.id')
    main_menu=MenuSerializer(source='menu.parent')
    # main_menu = serializers.PrimaryKeyRelatedField(source='menu.parent',read_only=True)
    # group = serializers.CharField(source = 'auth_permission.permission_id')
    class Meta:
        model = MenuPermissionMapper
        fields = ["id","title","redirect_url","icon","menu_order","parent","main_menu"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

# class MenuPermissionMapperSerializer(serializers.ModelSerializer):
#     # menu_name=serializers.CharField(source = 'menu.title')
#     id=serializers.CharField(source = 'menu_id')
#     title=serializers.CharField(source = 'menu__title')
#     redirect_url=serializers.CharField(source = 'menu__redirect_url')
#     icon=serializers.CharField(source = 'menu__icon')
#     menu_order=serializers.CharField(source = 'menu__menu_order')
#     parent=serializers.IntegerField(read_only=True,source='menu__parent')
#     main_menu = serializers.SerializerMethodField()
#     # group = serializers.CharField(source = 'auth_permission.permission_id')
#     class Meta:
#         model = MenuPermissionMapper
#         fields = ["id","title","redirect_url","icon","menu_order","parent","main_menu"]
#         extra_kwargs = {
#           'created_on': {'write_only': True},
#           'updated_on': {'write_only': True},
#           'created_by': {'write_only': True},
#           'updated_by': {'write_only': True},      
#           }
#     def get_main_menu(self,obj):
#         if obj.get("menu__parent"):
#             parent_id=obj.get("menu__parent")
#             menu_per_map_obj=Menu.objects.filter(id=parent_id).all().values('id','title','redirect_url','icon',"menu_order")
#             return menu_per_map_obj[0]
#         else:
#             return None



#====================Article management===============================#
class ArticleMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model = ArticleMaster
        fields = ["id","name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }
class PriorityMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriorityMaster
        fields = ['id','name','code','description']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        }    
class ArticleRequestcollegeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArticleRequestCollegeList
        fields = ['article','priority','count','expected_date']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
class ArticleRequestCollegeSerializer(serializers.ModelSerializer):
    article_request=ArticleRequestcollegeListSerializer(many=True)
    class Meta:
        model = ArticleRequestCollege
        fields = ['id','article_request']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    def create(self,validated_data):
        request=self.context['request']
        staffObj=StaffBase.objects.filter(user=request.user).first()
        user=request.user.id
        staffid=staffObj.id
        collegeObj=CollegeStaff.objects.filter(staff_id=staffid).first()
        currentdate= datetime.now().strftime('%Y-%m-%d')
        if collegeObj.colleg:
            order_numbers=str(collegeObj.colleg.code) + "-" + currentdate
            articleRequestCollegeObj = ArticleRequestCollege.objects.create(college = collegeObj.colleg,department=None,order_number=order_numbers,created_by_id=user)
        elif collegeObj.department:
            order_numbers=str(collegeObj.department.code) + "-" + currentdate
            articleRequestCollegeObj = ArticleRequestCollege.objects.create(college =None,department=collegeObj.department,order_number=order_numbers,created_by_id=user)
        articleRequestCollegeObj.save()
        for item in validated_data['article_request']:
            ArticleRequestCollegeList.objects.create(**item,article_request=articleRequestCollegeObj,created_by_id=user)
        return articleRequestCollegeObj

#================================================================================#
#                        USER DASHBOARD SERIALIZER START                         #
#================================================================================#

class UserProfileViewSerializer(serializers.ModelSerializer):
       
        # user_addrs = UserAddressViewSerializer(many=True)
        date_of_birth = serializers.DateField(format="%d-%m-%Y")
        gender = serializers.SerializerMethodField()
        photo_url = serializers.SerializerMethodField()
        class Meta:
            model = UserProfiles
            fields=("id","full_name","mobile_number","full_name","photo_url","gender","date_of_birth")


            extra_kwargs ={
                'created_on': {'write_only': True},
                'updated_on': {'write_only': True},
                'created_by': {'write_only': True},
                'updated_by': {'write_only': True},
                
                }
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
        def get_photo_url(self,obj):
            try:
                bytess = base64.b64decode(obj.profile_pic)
                image_url = base64.b64encode(bytess).decode() 
                return image_url  
            except:
                return ""

class UserViewSerializer(serializers.ModelSerializer):
   
    student_image = UserProfileViewSerializer(many=True)
   
    designation = GroupSerializer(source='groups',many=True)
    class Meta:
        model = User
        fields = ['id','username','student_image','designation','email']
        
        
        
        






#================================================================================#
#                        USER DASHBOARD SERIALIZER END                           #
#================================================================================#
class Progmcoursesemserializer(serializers.ModelSerializer):
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_by = serializers.CharField(source='created_by.username')

    programme_semester=serializers.CharField(source="programme_semester.programme.title")
    course=serializers.CharField(source="course.name")

    class Meta:
        model=ProgrammeCourseSemester
        fields =["id","course","programme_semester","created_on","created_by"]
    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        
        }
class QuestionblueprintSerializer(serializers.ModelSerializer):
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_by = serializers.CharField(source='created_by.username')
    status = serializers.CharField(source='status.label')
    prg_course=Progmcoursesemserializer(source="course.prgm_course_sem_id",many=True)

    class Meta:
       
        model=QuestionPaperBluePrintMaster
        fields=["id","pattern_name","pattern_code","status","prg_course","created_on","created_by"]
    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        
        } 

######################  Semester registration  #######################
class SemesterRegistrationSerializer(serializers.ModelSerializer):
        class Meta:
            model = SemesterRegistration
            fields = ['id','admission_year','programme_semester','start_date','end_date']

class SemesterRegistrationListSerializer(serializers.ModelSerializer):
    programme_code=serializers.CharField(source='programme_semester.programme.code')
    programme_title=serializers.CharField(source='programme_semester.programme.title')
    semester_title=serializers.CharField(source='programme_semester.semester.title')
    status=serializers.CharField(source='status.label')
    start_date=serializers.DateTimeField(format="%d-%m-%Y")
    end_date=serializers.DateTimeField(format="%d-%m-%Y")
    created_by = serializers.SerializerMethodField()
    created_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    admission_year=serializers.CharField(source='admission_year.admission_year')
    class Meta:
        model = SemesterRegistration
        fields = ['id','admission_year','programme_semester','start_date','end_date','programme_code','programme_title','status','semester_title','created_by','created_on']
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()


class SemregistrationHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    class Meta:
       
        model =   HistoricalSemesterRegistration
        fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]       
    def get_updated_by(self,object):
        user=User.objects.filter(id=object.history_user.id).first()
        return user.get_full_name()
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()

       
       
       
       
class UserProfilesSerializer(serializers.ModelSerializer):
    designation = GroupSerializer(source='user.groups',many=True)
    user = serializers.CharField(source = "user.username")
    class Meta:
        model = UserProfiles
        fields = ['id','user','mobile_number','land_number','photo_url','designation']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        }
        
        
        
class RouteMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model = RouteMaster
        fields = ["id","name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }
        
        
class RouteScheduleSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = RouteSchedule
        
        fields = ['route']
        
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        }
        
class RouteCampSerializer(serializers.ModelSerializer):
    routename = serializers.CharField(source="route.name")
    subcampname = serializers.CharField(source="sub_camp.name",read_only=True)
    
    
    # staff_details = StaffBaseSerializer(many=True)
    class Meta:
        model = RouteCamp
        
        fields = ['routename','route_id','sub_camp_id','subcampname']
        
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        }

class SemAddProgrammeSerializers(serializers.ModelSerializer):
    status=serializers.CharField(source='status.label')
    class Meta:
        model=Programme
        fields=["id","code","title","short_description","description","programme_class","programme_type","programme_group","programme_duration","programme_duration_count","status"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
        
#===========================================================#
#       USER PROFILE SERIALIZER START                       #
#===========================================================#



class StaffSectionviewSerializer(serializers.ModelSerializer):
    section = serializers.CharField(source ='sub_section.name')
    class Meta:
        model = StaffSection
        fields = ["id","section"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }


class StaffBaseviewSerializer(serializers.ModelSerializer):
    
    staffsection = StaffSectionviewSerializer(many=True)
    join_year = serializers.DateField(source='date_of_appointment',format="%d-%m-%Y")
    relive_year = serializers.DateField(source='date_of_relieve',format="%d-%m-%Y")
    
    class Meta:
        model = StaffBase
        fields = ['id','employee_code','staffsection','join_year','relive_year']
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }

class UserAddressviewSerializer(serializers.ModelSerializer):
    address_type = serializers.CharField(source='address_type.title')
    country = serializers.CharField(source='country.title')
    district = serializers.CharField(source='district.title')
    province = serializers.CharField(source='province.title')
    class Meta:
        model=UserAddress
        fields=["id","address_type","address_line_1","address_line_2","address_line_3","zip_code","country","district","province","city_name","secondary_phone_number"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class UserQualificationsviewSerializer(serializers.ModelSerializer):
    user_qulif_subject=serializers.CharField(source='user_qulif_subject.name')
    stream=serializers.CharField(source='stream.name')
    result_clasif=serializers.CharField(source='result_clasif.name')
    class Meta:
        model = UserQualifications
        fields = ['id','user_qulif_subject','stream','result_clasif','percentage','grade','month_and_year','register_number']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


class UserProfileviewSerializer(serializers.ModelSerializer):
    gender = serializers.CharField(source='gender.name')
    date_of_birth = serializers.DateField(format="%d-%m-%Y")
    designation = GroupSerializer(source='user.groups',many=True)
    # qualification = UserQualificationsviewSerializer(many=True)
    class Meta:
        model = UserProfiles
        fields = ['id','full_name','date_of_birth','photo_url','gender','mobile_number','designation']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
#===========================================================#
#       USER PROFILE SERIALIZER END                         #
#===========================================================#

#===========================================================#
#       DECRYPTION FOR QRCODE BEGIN                   #
#===========================================================#


def txt_decrypt(encrypted_message):
    
    
    with open("private_key.pem", "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
            backend=default_backend()
        )
    msg_in_bytes = base64.b64decode(encrypted_message)
    try:
        decrypted_data = private_key.decrypt(msg_in_bytes,padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
        txt_in_str = decrypted_data.decode('utf-8')
        final_dictionary = json.loads(txt_in_str)
    
        return(final_dictionary)
    except Exception as e:
        logger.error(e,exc_info=True)


#===========================================================#
#       DECRYPTION FOR QRCODE END                 #
#===========================================================


class Paymentdetailsserializer(serializers.ModelSerializer):
    class Meta:  
        model= tbl_payment_details
        fields=["amount",]



#============================================================#
#                  EXAM APPROVAL                             #
#============================================================#
def do_approve(obj,next_status,approved_by):

    print(obj.river.status.approve(as_user=approved_by,next_state=next_status))
    obj.river.status.approve(as_user=approved_by,next_state=next_status)
    


class ExamApprovalSerializer(serializers.ModelSerializer):
    approval =serializers.SerializerMethodField()
   
    
    class Meta:
        model = Examination
        fields = ["id","approval"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
           
        }
    def get_approval(self,obj):
        # print("ok")
        exam_id = obj.id
        approved_by=self.context['approved_by']
       
        updated_on=self.context['updated_on']
        text=self.context['text']
        next_status=self.context['next_status']
        status_fetch=State.objects.filter(label=next_status).first()
        schedule=ExaminationSchedule.objects.filter(exam=exam_id).all()
       
        for j in schedule:
            j.comments=text
            j.updated_by=approved_by
            j.updated_on=updated_on
            j.status=status_fetch
            # j.river.status.approve(as_user=approved_by,next_state=next_status)
            # t1 = threading.Thread(target=do_approve, args=(j,next_status,approved_by,))
            # t1.start()
        bulk_update_with_history(schedule, ExaminationSchedule, ['comments','updated_by','updated_on','status'], batch_size=500)
            # j.river.status.approve(as_user=approved_by,next_state=next_status)
            
            
   
        dates=ExaminationDate.objects.filter(exam=exam_id).all()
        for i in dates:
            # t = threading.Thread(target=do_approve,args=(obj,next_status,approved_by),daemon=True)
            # t.start()
            # t1 = threading.Thread(target=do_approve, args=(i,next_status,approved_by,))
            # t1.start()
            # i.river.status.approve(as_user=approved_by,next_state=next_status)
            i.comments=text
            i.updated_by=approved_by
            i.updated_on=updated_on
            i.status=status_fetch
        bulk_update_with_history(dates, ExaminationDate, ['comments','updated_by','updated_on','status'],batch_size=500)
   
        admission_year=ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
        for n in admission_year:
            # t = threading.Thread(target=do_approve,args=(obj,next_status,approved_by),daemon=True)
            # t.start()
            # t1 = threading.Thread(target=do_approve, args=(n,next_status,approved_by,))
            # t1.start()
            # n.river.status.approve(as_user=approved_by,next_state=next_status)
            n.updated_by=approved_by
            n.comments=text
            n.updated_on=updated_on
            n.status=status_fetch
        bulk_update_with_history(admission_year, ExaminationAdmissionYear, ['comments','updated_by','updated_on','status'], batch_size=500)   
            
    
        prgm_Sem=ExamProgrammeSemesterMapping.objects.filter(exam=exam_id).all()
        for m in prgm_Sem:
            # t = threading.Thread(target=do_approve,args=(obj,next_status,approved_by),daemon=True)
            # t.start()
            # t1 = threading.Thread(target=do_approve, args=(m,next_status,approved_by,))
            # t1.start()
            # m.river.status.approve(as_user=approved_by,next_state=next_status)
            m.comments=text
            m.updated_by=approved_by
            m.updated_on=updated_on
            m.status=status_fetch
            
        bulk_update_with_history(prgm_Sem, ExamProgrammeSemesterMapping, ['comments','updated_by','updated_on','status'], batch_size=500)

#=============================================================#
#          EXAM CREATION SERILIZER                            #
#=============================================================#

class ExaminationCreateSerializer(serializers.ModelSerializer):
   
   
    class Meta:
        model = Examination
        fields = ["title","exam_type","question_paper_delivery_type","season","month","year"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
           
        }
    def create(self,validated_data):
        
        request=self.context['request']
       
        jsondata=request.data
        purpose_list=jsondata.get('purpose_list')
        schedule_list=jsondata.get('schedule_list')
        prgm_sem_data=jsondata.get('programme_semester')
        scheme_data =jsondata.get('scheme')
        admission_year_list=jsondata.get('admission_year_list')
        code = self.context['code']
        user = request.user.id
        status_fetch=State.objects.filter(label='PENDING').first()


        # exam = Examination(title=validated_data['title'],code=code,exam_type=validated_data['exam_type'],question_paper_delivery_type=validated_data['question_paper_delivery_type'],season=validated_data['season'],month=validated_data['month'],year=validated_data['year'],created_by_id=user,comments="Exam created")
        # exam.save()
        exam = [Examination(title=validated_data['title'],code=code,exam_type=validated_data['exam_type'],question_paper_delivery_type=validated_data['question_paper_delivery_type'],season=validated_data['season'],month=validated_data['month'],year=validated_data['year'],created_by_id=user,comments="Exam created",status=status_fetch)]
        objs = bulk_create_with_history(exam, Examination, batch_size=500)
        # exam_stat=exam.river.status.on_initial_state
        for exm in objs:
            exam_data = exm
        
        # exam_prgm_sem=ExamAddProgrammeSemesterMappingSerializer(data=request.data)
        # exam_prgm_sem.is_valid(raise_exception=True)
        # exam_prgm_sem.save(created_by_id=user,exam=objs)
        prgm_sem = [ExamProgrammeSemesterMapping(exam=exam_data,programme_semester_id=prgm_sem_data,scheme_id=scheme_data,created_by_id=user,comments="Exam programme sem created",status=status_fetch)for x in objs]
        objs = bulk_create_with_history(prgm_sem, ExamProgrammeSemesterMapping, batch_size=500)
        
        add_yr_list = []
       
        list(map(lambda x:add_yr_list.append(AdmissionYearMaster.objects.get(id=x)),admission_year_list))
        adm_yr = [ExaminationAdmissionYear(exam=exam_data,admission_year=x,created_by_id=user,comments="Exam AdmissionYear created",status=status_fetch)for x in add_yr_list]
        objs = bulk_create_with_history(adm_yr, ExaminationAdmissionYear, batch_size=500)
        
            
        purp_list=[]
        puspose_start_date = []
        purpose_end_list = []
        list(map(lambda y:purp_list.append(ExaminationPurposeMaster.objects.get(id=y.get('purpose_id'))),purpose_list))

        list(map(lambda strt_date:puspose_start_date.append(strt_date.get('start_date')),purpose_list))

        list(map(lambda end_date:purpose_end_list.append(end_date.get('end_date')),purpose_list))
       
        
        exam_date = [ExaminationDate(exam=exam_data,purpose=y,start_date=x,end_date=n,created_by_id=user,comments="Exam purpose Date created",status=status_fetch)for y,x,n in zip(purp_list,puspose_start_date,purpose_end_list)]
        objs = bulk_create_with_history(exam_date, ExaminationDate, batch_size=500)

        
        prgm_sem_cors_list = []
        exm_start_date =[]
        exm_end_date = []
        exm_start_time = []
        exm_end_time = []
        exm_typ_list = []

        list(map(lambda z:prgm_sem_cors_list.append(ProgrammeCourseSemester.objects.get(id=z.get('prgm_course_sem_id'))),schedule_list))

        list(map(lambda start_date:exm_start_date.append(start_date.get('start_date')),schedule_list))

        list(map(lambda end_date:exm_end_date.append(end_date.get('end_date')),schedule_list))

        list(map(lambda start_time:exm_start_time.append(start_time.get('start_time')),schedule_list))

        list(map(lambda end_time:exm_end_time.append(end_time.get('end_time')),schedule_list))

        list(map(lambda exm_typ:exm_typ_list.append(exm_typ.get('exam_type_id')),schedule_list))

       

        schedule_data = [ExaminationSchedule(exam=exam_data,programme_semester_course=a,start_date=b,end_date=c,start_time=d,end_time=e,exam_type_id=f,time_display_name=d+"-"+e,created_by_id=user,comments="Exam purpose Date created",status=status_fetch)for a,b,c,d,e,f in zip(prgm_sem_cors_list,exm_start_date,exm_end_date,exm_start_time,exm_end_time,exm_typ_list)]

        objs = bulk_create_with_history(schedule_data, ExaminationSchedule, batch_size=500)

        # objs = ExaminationSchedule.objects.bulk_create(schedule_data[1:])

        # for obj in objs:obj.comments = 'NA'
        # bulk_update_with_history(objs, ExaminationSchedule, ['comments'], batch_size=500)


        return exam




class ExamHallAllotmentStudentSerializerNew(serializers.ModelSerializer):
    studentname = serializers.SerializerMethodField()
    candidate_code=serializers.SerializerMethodField()
    dob=serializers.SerializerMethodField()
    digitalfalseno=serializers.SerializerMethodField()
    photo_url=serializers.SerializerMethodField()
    count=serializers.SerializerMethodField()
    class Meta:
        model = ExamHallAllotmentStudent
        fields = ["id","studentname","candidate_code","dob","digitalfalseno","photo_url","count"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }
    def get_studentname(self,object):
        user=User.objects.filter(id=object.student_details.student.user_id).first()
        return user.get_full_name()
    
    def get_candidate_code(self,object):
        student=StudentDetail.objects.filter(id=object.student_details_id).first()
        return student.candidate_code
    def get_photo_url(self,object):
        c_code=self.get_candidate_code(object)
        stud_details_id=StudentDetail.objects.get(candidate_code=c_code).id
        college_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id',flat=True).filter(student_details_id=stud_details_id).first()
        prgm_code= c_code[0:3]
        admisyr = int(c_code[3:5])
        adyr = AdmissionYearMaster.objects.values('admission_year')
        
        admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
        
        if admissionYear:
            admissionyear = admissionYear[0]
        # else:
        #     admissionyear=StudentDetail.objects.values_list('admission_year__admission_year',flat=True).filter(id=stud_details_id).first()
        col_code=AffiliatedCollege.objects.get(id=college_id).code
        
        try:
            image_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg' 
            return image_url  
        except:
                return ""
    def get_dob(self,object):
        userprofile=UserProfiles.objects.filter(user_id=object.student_details.student.user_id).first()
        return userprofile.date_of_birth.strftime("%d-%m-%Y")

    def get_count(self,object):
        count=self.context['count']
        return count


    def get_digitalfalseno(self,object):
        next_status=self.context['count']
        qp_code=self.context['qp_code']
        # print("qp_code",qp_code)
        studsem=StudentSemester.objects.filter(student_details=object.student_details)
        examreg=ExamRegistration.objects.filter(exam=object.exam_hal_alotmnt_cors_tchr.exam_hal_alotmnt_cors.exam_schedule.exam,student_semester__in=studsem).first()
        studcours=StudentSemesterCourse.objects.filter(prgm_sem_course=object.exam_hal_alotmnt_cors_tchr.exam_hal_alotmnt_cors.exam_schedule.programme_semester_course,student_semester__in=studsem).first()
        exam_registration_course=ExamRegistrationCourseMapper.objects.filter(exam_registration=examreg,student_semester_course=studcours).first()
        digital=DigitalFalseNumber.objects.filter(exam_registration_course__exam_registration=examreg,exam_registration_course__student_semester_course=studcours).first()
        exm_cour_obj = digital.exam_registration_course
        dfn_data = exm_cour_obj.id
        final_dfn = "|".join([str(dfn_data), str(qp_code)])
        # print(final_dfn)
        key = Fernet.generate_key()
        with open ("public_key.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        encrypted_message = f.encrypt(str(final_dfn).encode())
        # decrypted_message = f.decrypt(encrypted_message)
        return encrypted_message


class ExamHallAllotmentStudentSerializer(serializers.ModelSerializer):
    studentname = serializers.SerializerMethodField()
    candidate_code=serializers.SerializerMethodField()
    dob=serializers.SerializerMethodField()
    digitalfalseno=serializers.SerializerMethodField()
    photo_url=serializers.SerializerMethodField()
    class Meta:
        model = ExamHallAllotmentStudent
        fields = ["id","studentname","candidate_code","dob","digitalfalseno","photo_url"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }
    def get_studentname(self,object):
        user=User.objects.filter(id=object.student_details.student.user_id).first()
        return user.get_full_name()
    
    def get_candidate_code(self,object):
        student=StudentDetail.objects.filter(id=object.student_details_id).first()
        return student.candidate_code
    def get_photo_url(self,object):
        try:
            c_code=self.get_candidate_code(object)
            prgm_code=c_code[0:3]
            std=StudentDetail.objects.filter(candidate_code=c_code).first()
            std_id=std.id
            college_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id',flat=True).filter(student_details_id=std_id).first()
            col_code=AffiliatedCollege.objects.get(id=college_id).code
            admisyr = int(c_code[3:5])
            adyr = AdmissionYearMaster.objects.values('admission_year')
            
            admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
            
            if admissionYear:
                admissionyear = admissionYear[0]
            # else:
            #     admissionyear=StudentDetail.objects.values_list('admission_year__admission_year',flat=True).filter(id=std_id).first()

            image_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
             
            return image_url  
        except:
            return ""
    def get_dob(self,object):
        userprofile=UserProfiles.objects.filter(user_id=object.student_details.student.user_id).first()
        return userprofile.date_of_birth.strftime("%d-%m-%Y")
    def get_digitalfalseno(self,object):
        qp_code=self.context['qp_code']
        studsem=StudentSemester.objects.filter(student_details=object.student_details)
        examreg=ExamRegistration.objects.filter(exam=object.exam_hal_alotmnt_cors_tchr.exam_hal_alotmnt_cors.exam_schedule.exam,student_semester__in=studsem).first()
        studcours=StudentSemesterCourse.objects.filter(prgm_sem_course=object.exam_hal_alotmnt_cors_tchr.exam_hal_alotmnt_cors.exam_schedule.programme_semester_course,student_semester__in=studsem).first()
        exam_registration_course=ExamRegistrationCourseMapper.objects.filter(exam_registration=examreg,student_semester_course=studcours).first()
        digital=DigitalFalseNumber.objects.filter(exam_registration_course__exam_registration=examreg,exam_registration_course__student_semester_course=studcours).first()
        exm_cour_obj = digital.exam_registration_course
        dfn_data = exm_cour_obj.id
        final_dfn = "|".join([str(dfn_data), str(qp_code)])
        key = Fernet.generate_key()
        with open ("public_key.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        encrypted_message = f.encrypt(str(final_dfn).encode())
        # decrypted_message = f.decrypt(encrypted_message)
        return str(encrypted_message)

class ExamHallAllotmentCourseser(serializers.ModelSerializer):
    class Meta:
        model = ExamHallAllotmentCourse
        fields = ["id",]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }



class ExamHallAllotmentTeachser(serializers.ModelSerializer):    
    invigilator=serializers.SerializerMethodField()
    class Meta:
        model = ExamHallAllotmentCourseTeacher
        fields = ["id","invigilator"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }
    def get_invigilator(self,object):
        user=User.objects.filter(id=object.user_id).first()
        return user.get_full_name()
class ExamHallAllotmentserializer(serializers.ModelSerializer):
    hallname=serializers.CharField(source='exam_hall.name')
    hallid=serializers.CharField(source='exam_hall.id')
    collegename=serializers.CharField(source='exam_hall.exam_center.College.name')
    collegecode=serializers.CharField(source='exam_hall.exam_center.College.code')
    course=serializers.SerializerMethodField()
    teacher=serializers.SerializerMethodField()
    schedule=serializers.SerializerMethodField()
    students=serializers.SerializerMethodField()
    class Meta:
        model = ExamHallAllotment
        fields = ["id","course","teacher","schedule","students","hallname","hallid","collegename","collegecode"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }
    def get_course(self,object):
        exahallsall=ExamHallAllotment.objects.filter(id=object.id)
        examhallteach=ExamHallAllotmentCourse.objects.filter(exam_hal_alotmnt__in=exahallsall)
        ser=ExamHallAllotmentCourseser(examhallteach,many=True)
        return ser.data
    def get_teacher(self,object):
        exahallsall=ExamHallAllotment.objects.filter(id=object.id)
        examhalltcours=ExamHallAllotmentCourse.objects.filter(exam_hal_alotmnt__in=exahallsall)
        examhallteach=ExamHallAllotmentCourseTeacher.objects.filter(exam_hal_alotmnt_cors__in=examhalltcours)
        ser=ExamHallAllotmentTeachser(examhallteach,many=True)
        return ser.data
    def get_schedule(self,object):
        exahallsall=ExamHallAllotment.objects.filter(id=object.id)
        examhalltcours=ExamHallAllotmentCourse.objects.filter(exam_hal_alotmnt__in=exahallsall)
        schlist=[]
        for i in examhalltcours:
            schlist.append(i.exam_schedule.id)
        examsch=ExaminationSchedule.objects.filter(id__in=schlist).first()
        ser=ExaminationScheduleNewSerializer(examsch)
        return ser.data
    def get_students(self,object):
        qp_code=self.context['qp_code']
        exahallsall=ExamHallAllotment.objects.filter(id=object.id)
        examhalltcours=ExamHallAllotmentCourse.objects.filter(exam_hal_alotmnt__in=exahallsall)
        examhallteach=ExamHallAllotmentCourseTeacher.objects.filter(exam_hal_alotmnt_cors__in=examhalltcours)
        examhallstud=ExamHallAllotmentStudent.objects.filter(exam_hal_alotmnt_cors_tchr__in=examhallteach)
        ser=ExamHallAllotmentStudentSerializer(examhallstud,many=True,context={'qp_code':qp_code})
        return ser.data

class ExamHallAllotmentCourseserializer(serializers.ModelSerializer):
    hallname=serializers.CharField(source='exam_hall.name')
    hallid=serializers.CharField(source='exam_hall.id')

    class Meta:
        model = ExamHallAllotment
        fields = ["id","hallname","hallid"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }



#===========================Question paper approve===============================#

class QuestionApprove_status(serializers.ModelSerializer):
    
    created_on = serializers.DateTimeField(format="%Y-%m-%d ")
    created_by = serializers.CharField(source='created_by.username')
    status = serializers.CharField(source='status.label')
    cources= serializers.CharField(source='qp_pattern.course.title')
    qp_pattern= serializers.CharField(source="qp_pattern.course.name")
    Examname=serializers.SerializerMethodField()
    class Meta:
        model = QuestionPaperUpload
        fields =["id","question_paper_url","qp_pattern","created_on","status","created_by","cources","Examname"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status':{}
            
            } 

    def get_Examname(self,obj):

        collg=obj.qp_pattern
        questioncode=QuestionPaper.objects.filter(qp_pattern=collg).first()
        Examname=QuestionPaperExamMapper.objects.filter(qp=questioncode).first()
        
        return Examname.exam.title


class QuspaperuploadHistorySerializer(serializers.ModelSerializer):
   
    
    updated_on = serializers.DateTimeField(format="%Y-%m-%d ")
    created_by = serializers.CharField(source='created_by.username')
    updated_by_id=serializers.SerializerMethodField()
   
    
    class Meta:
        model =   HistoricalQuestionPaperUpload
        fields = ['id','updated_on','created_by','updated_by_id']
    extra_kwargs = {
    'created_on': {'write_only': True},
    'updated_on': {'write_only': True},
    'created_by': {'write_only': True},
    'updated_by': {'write_only': True},      
    }

    def get_updated_by_id(self,object):
        user=User.objects.filter(id=object.updated_by_id).first()
        if user == None:
            return "Na"
        else:
            return user.get_full_name()



class QuestPaperviewSerializer(serializers.ModelSerializer):


    created_on =  serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_by = serializers.CharField(source='created_by.username')
    status = serializers.CharField(source='status.label')
    courcename= serializers.CharField(source='qp_pattern.course.title')
    courcecode=serializers.CharField(source='qp_pattern.course.code')
    qp_pattern= serializers.CharField(source="qp_pattern.course.name")
    prgmname= serializers.CharField(source='syllabus.programme.name')
    Examname=serializers.SerializerMethodField()
    Examcode=serializers.SerializerMethodField()
    Qpcode=serializers.SerializerMethodField()
    class Meta:
        model = QuestionPaperUpload
        fields =["id","question_paper_url","qp_pattern","created_on","status","created_by","courcename","courcecode","prgmname","Qpcode","Examname","Examcode"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status':{}
            
            } 
    
    def get_Qpcode(self,obj):

        collg=obj.qp_pattern
        print(collg)

        questioncode=QuestionPaper.objects.filter(qp_pattern=collg).first()
        code = questioncode.qp_code
        print(code)
        return code

    def get_Examname(self,obj):

        collg=obj.qp_pattern
        questioncode=QuestionPaper.objects.filter(qp_pattern=collg).first()
        Examname=QuestionPaperExamMapper.objects.filter(qp=questioncode).first()
        
        return Examname.exam.title
    def get_Examcode(self,obj):

        collg=obj.qp_pattern
        questioncode=QuestionPaper.objects.filter(qp_pattern=collg).first()
        Examcode=QuestionPaperExamMapper.objects.filter(qp=questioncode).first()

        
        return Examcode.exam.code

class SMPStudentDetalisSerilaizernew(serializers.ModelSerializer):
    candidate_name=serializers.SerializerMethodField()
    candidate_code=serializers.SerializerMethodField()
    
    class Meta:

        model=StudentBase 
        fields=["candidate_name","candidate_code"]

   

    def get_candidate_name(self,obj):
        user = obj.user
        usr_data = UserProfiles.objects.filter(user =user).values("full_name").first()       
        if usr_data :
            return usr_data.get("full_name")  
        else:
            return ''

    def get_candidate_code(self,obj):

        usr_data = StudentDetail.objects.filter(student=obj).values("candidate_code").first()       
        if usr_data :
            return usr_data.get("candidate_code")  
        else:
            return ''         



#Bundle Master

class ExamScheduleSerialzer(serializers.ModelSerializer):
    exam_id = serializers.CharField(source='exam.id')
    exam_code = serializers.CharField(source='exam.code')   
    class Meta:
        model = ExaminationSchedule
        fields = ["start_date","exam_id","status","exam_code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }

class ExaminationCenterExamMappingSerialzer(serializers.ModelSerializer):
    # exam_id = serializers.CharField(source='exam.id')
    # exam_code = serializers.CharField(source='exam.code')
    # exam_center_id=serializers.CharField(source='exam_center.id')
    exam_center_code=serializers.CharField(source='exam_center.code')
    exam_center_name=serializers.CharField(source='exam_center.name')
    college_code=serializers.SerializerMethodField()
    # Qpcode = serializers.SerializerMethodField()
    total_no_of_bundle=serializers.SerializerMethodField()
    bundlelist=serializers.SerializerMethodField()
    class Meta:
        model = BundleMaster

        fields = ["exam_center","exam_center_code","qp_code","total_no_of_bundle","college_code","bundlelist","exam_center_name"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
           
            }
   
    def get_college_code(self,obj):
        examcenter_id=obj.exam_center.id
        examcenterobj=ExaminationCenter.objects.filter(id=examcenter_id).first()
        college=examcenterobj.College.code
        return college  
    # def get_Qpcode(self,obj):
    #     examobj=obj.exam.id
    #     question_code=QuestionPaperExamMapper.objects.filter(exam_id=examobj).first()
    #     qp_code = question_code.qp.qp_code
    #     return qp_code
    def get_total_no_of_bundle(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.id).first()
        qp=bundleobj.qp_code
        centerid=bundleobj.exam_center.id
        prgcoursesem=bundleobj.programme_course_semester.id
        bundle_list=[]
        bundleobjqp=BundleMaster.objects.filter(qp_code=qp,exam_center=centerid,programme_course_semester=prgcoursesem).all()
        for bundle in bundleobjqp:
            bundle_list.append(bundle)
           
        bundlecount= len(bundle_list)
        return bundlecount
    def get_bundlelist(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.id).first()
        qp=bundleobj.qp_code
        centerid=bundleobj.exam_center.id
        prgcoursesem=bundleobj.programme_course_semester.id
        bundle_list=[]
        bundleobjqp=BundleMaster.objects.filter(qp_code=qp,exam_center=centerid,programme_course_semester=prgcoursesem).all()
        for bundle in bundleobjqp:
            # bundle_list.append(bundle)
            bundle_list.append(bundle.id)      
        return bundle_list

class BundleViewSerialzer(serializers.ModelSerializer):
    exam_center_code=serializers.SerializerMethodField()
    statusname = serializers.CharField(source='status.label')
    packet_code=serializers.SerializerMethodField()
    class Meta:
        model = BundleMaster
        fields = ["id","exam_center_id","exam_center_code","qp_code","c_code_start_range","c_code_end_range","statusname","bundle_code","bundle_name","total_count","packet_code"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
           
            }   
    def get_exam_center_code(self,obj): 
        bundleobj=BundleMaster.objects.filter(id=obj.id).first()
        exam_center=bundleobj.exam_center.id
        ExaminationCenterobj=ExaminationCenter.objects.filter(id=exam_center).first()
        exam_centercode=ExaminationCenterobj.code 
        return exam_centercode
    
    def get_packet_code(Self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.id).first()
        bundleslipobj=BundleSlip.objects.filter(bundle_id=bundleobj.id).first()
        slipdata=bundleslipobj.slip_data
        slipdatanew=json.loads(slipdata)
        packetcode=slipdatanew.get("packet_code")
        return packetcode
        


   

class StudentSemesterCourseInternalMarkSerializer(serializers.ModelSerializer):
    course_name=serializers.CharField(source='student_semester_course.prgm_sem_course.course.name')
    prgm_sem_course_id=serializers.IntegerField(source='student_semester_course.prgm_sem_course.id')
    internal_mark=serializers.SerializerMethodField()
    class Meta:
        model = StudentSemesterCourseInternalMark
        fields = ["internal_mark","course_name","prgm_sem_course_id"]
    
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }   
    def get_internal_mark(self,obj):
        with open ("pvt_key_me.pem", "r") as privatefile:
            private_key = privatefile.read()
        lenth=len(obj.internal_mark) - 1
        myStr=obj.internal_mark[2:lenth]
        f = Fernet(private_key.encode())
        decrypted_message = f.decrypt((str(myStr).encode()))
        return decrypted_message.decode()

class CollegeWiseInternalMarkPublishSerializer(serializers.ModelSerializer):
    collegename = serializers.CharField(source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    collegecode = serializers.CharField(source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    status = serializers.CharField(source='status.label')

    class Meta:
        model = CollegewiseCourseInternalMarkPublish
        fields = ["id","collegename","collegecode","created_on","status"]
    
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            
            }   

class ProgrammeCourseSemesterInnternalmarkserializer(serializers.ModelSerializer):
    prgm_course_sem_id =serializers.IntegerField(source='id')
    course_id = serializers.CharField(source='course.id')
    course_name = serializers.SerializerMethodField()
    course_type_code = serializers.CharField(source='course.course_type.code')
    max_marks=serializers.SerializerMethodField()
    class Meta:    

        model=ProgrammeCourseSemester

        fields=["prgm_course_sem_id","course_id","course_name","course_type_code","max_marks"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }
    def get_course_name(self,obj):

        if obj.sub_course:
            return obj.course.name +" ("+ obj.sub_course.name +")"
        else:
            return obj.course.name
    def get_max_marks(self,obj):
        if obj.sub_course:

            coursparam=CourseParameters.objects.filter(code=MAX_CA_COURSE_PARAM_CODE).first()
            coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type=obj.programme_semester.programme.programme_type).first()
            coursparamval=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course=obj.course_id,sub_course=obj.sub_course).first()

            if(coursparamval):
                max_mark=coursparamval.course_parmas_value
                return max_mark
            else:
                
                return "NA"
        else:
            coursparam=CourseParameters.objects.filter(code=MAX_CA_COURSE_PARAM_CODE).first()
            coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type=obj.programme_semester.programme.programme_type).first()
            coursparamval=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course=obj.course_id).first()
            if(coursparamval):
                max_mark=coursparamval.course_parmas_value
                return max_mark
            else:                
                return "NA"
    
class InternalMarkStudentSerializer(serializers.ModelSerializer):
    candidate_name=serializers.SerializerMethodField()
    candidate_code=serializers.CharField(source='student_details.candidate_code')
    internal_marks=serializers.SerializerMethodField()
    class Meta:    
        model=StudentSemester
        fields=["id","candidate_code","candidate_name","internal_marks"]       
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
    def get_candidate_name(self,object):
        user=User.objects.filter(id=object.student_details.student.user_id).first()
        return user.get_full_name()
    def get_internal_marks(self,object):
        programme_semester=object.colg_batch_prgm_sem.prgm_semester
        #progm_cours_sem=StudentSemesterCourseInternalMark.objects.filter(student_semester_course__prgm_sem_course__programme_semester=programme_semester,student_semester_course__student_semester=object).values("internal_mark",course_name=F("student_semester_course__prgm_sem_course__course__name"),prgm_sem_course_id=F("student_semester_course__prgm_sem_course__id"),stud_id=F("id")).all()
        progm_cours_sem=ProgrammeCourseSemester.objects.filter(programme_semester=programme_semester).order_by('course_order')
        studcours=StudentSemesterCourse.objects.filter(student_semester=object,prgm_sem_course__in=progm_cours_sem)
        std_int_mark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course__in=studcours).all()
        std_int_mark_serializer=StudentSemesterCourseInternalMarkSerializer(std_int_mark,many=True)
        return std_int_mark_serializer.data

#     def get_internal_marks(self,object):
#         programme_semester=object.colg_batch_prgm_sem.prgm_semester
#         progm_cours_sem=ProgrammeCourseSemester.objects.filter(programme_semester=programme_semester).order_by('course_order')
#         internalmark_list=[]
#         for  k in progm_cours_sem:
#             studcours=StudentSemesterCourse.objects.filter(student_semester=object,prgm_sem_course=k).first()
#             if studcours:
#                 internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course=studcours).first()
#                 if internalmark:
#                     internal_mark_dict= {'internal_mark': internalmark.internal_mark}
#                     internalmark_list.append(internal_mark_dict)
#                 else:
#                     internal_mark_dict= {'internal_mark': 'NA'}
#                     internalmark_list.append(internal_mark_dict)
#             else:
#                 internal_mark_dict= {'internal_mark': 'NA'}
#                 internalmark_list.append(internal_mark_dict)
#         return internalmark_list
#=============================Subsection===================================#
class SubsectionMasterSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = SubsectionMaster
 
        fields = ["id","name","code","section"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }



class StaffBaseuserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField() 
    user_id=  serializers.CharField(source="user.id",read_only=True)
    # user_name=  serializers.CharField(source="user.username",read_only=True)
    class Meta:
        model = StaffBase
        fields = ['id','name','user_id']
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }
    def get_name(self,object):
        try:
            full_name = UserProfiles.objects.filter(user=object.user).first().full_name
            return  full_name
        except:    
         return object.user.username




class TeacherservicehistorySerializers(serializers.ModelSerializer):
    
    class Meta:
        model = TeacherServiceHistory
 
        fields = ["service_years"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }


class CampSubCampSerializers(serializers.ModelSerializer):
    # camp_name=serializers.CharField(source="camp.camp_name",read_only=True)
    # camp_id=serializers.IntegerField(source="camp.id",read_only=True)
    class Meta:
        model = SubCampMaster
        fields = ["name","id","display_name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }  
class CampSubCampFilterSerializers(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = SubCampMaster
        fields = ["name", "id", "display_name"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_name(self, obj):
        """
        Generates a dynamic name field based on the camp's closure status or related CampSchedule dates.
        """
        try:
            current_date = date.today()
            if obj.camp_closure == 'closed':
                return f'{obj.name} -- (Closed)'
            elif obj.camp_closure == 'reopen':
                print(f'reopen{obj.name} -- (Active){obj}')
                return f'{obj.name} -- (Active)'
            elif (obj.camp_closure is None and obj.campschedule_set.exists() and all(schedule.end_date >= current_date for schedule in obj.campschedule_set.all())):                
                return f'{obj.name} -- (Active)'
            elif obj.campschedule_set.exists() and all(schedule.end_date < current_date for schedule in obj.campschedule_set.all()):
                return f'{obj.name} -- (DateExpired)'
            elif not obj.campschedule_set.exists():
                return f'{obj.name} -- (No data in Camp Schedule)'
            
                
        except Exception as e:
            # Log or handle errors appropriately
            return f'{obj.name} -- (Error: {str(e)})'
   
        
#=====================================================================================================#
#                         Attendance_upolad Serializher Start
#======================================================================================================#




class AttendanceUploadProgrammeSerializer(serializers.ModelSerializer):
    prgm_title = serializers.SerializerMethodField()
    sem = serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    exam_start_date = serializers.DateField(format="%d-%m-%Y")
    attendance_upload_end_date = serializers.DateField(format="%d-%m-%Y")
    schema = serializers.SerializerMethodField()
    prg_id = serializers.SerializerMethodField()
    
    
    class Meta:
        model = ExaminationNotification
        fields = ["id","prgm_title","sem","prg_id","exam_start_date","attendance_upload_end_date","status","schema"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    def get_schema(self,obj):
        examprogmseObj = ExamProgrammeSemesterMapping.objects.filter(id=obj.exam_prgm_sem_id).first()
        schema=examprogmseObj.scheme.id
        
        return schema
    
    def get_prgm_title(self,obj):
        examprogmseObj = ExamProgrammeSemesterMapping.objects.filter(id=obj.exam_prgm_sem_id).first()
        prgtitile=examprogmseObj.programme_semester.programme.title
        return prgtitile
    
    def get_sem(self,obj):
        examprogmseObj = ExamProgrammeSemesterMapping.objects.filter(id=obj.exam_prgm_sem_id).first()
        semid=examprogmseObj.programme_semester.semester.id
        return semid

    def get_prg_id(self,obj):
        examprogmseObj = ExamProgrammeSemesterMapping.objects.filter(id=obj.exam_prgm_sem_id).first()
        prgid=examprogmseObj.programme_semester.programme.id
        return prgid

class ProgrammeListSerializer(serializers.ModelSerializer):
    prgm_title = serializers.SerializerMethodField()
    prg_id = serializers.SerializerMethodField()
    
    class Meta:
        model = ExaminationNotification
        fields = ["id","prgm_title","prg_id"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    
    
    def get_prgm_title(self,obj):
        examprogmseObj = ExamProgrammeSemesterMapping.objects.filter(id=obj.exam_prgm_sem_id).first()
        prgtitile=examprogmseObj.programme_semester.programme.title
        return prgtitile
    
    def get_prg_id(self,obj):
        examprogmseObj = ExamProgrammeSemesterMapping.objects.filter(id=obj.exam_prgm_sem_id).first()
        prg_id=examprogmseObj.programme_semester.programme.id
        return prg_id
    
#---------------------ca_mark_date_extend_Serializers start------------------------------------------#

class ExamProgrammeSemesterMappingSerializers(serializers.ModelSerializer):
    title = serializers.CharField(source='exam.title')
    code = serializers.CharField(source='exam.code')
    ca_mark_entry_last_date = serializers.SerializerMethodField()
    ExaminationNotification_id = serializers.SerializerMethodField()
    class Meta:
        model = ExamProgrammeSemesterMapping
 
        fields = ['id','title','programme_semester','scheme','code','ca_mark_entry_last_date','ExaminationNotification_id']
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
           
    def get_ca_mark_entry_last_date(self,obj):
        noti_Obj = ExaminationNotification.objects.filter(exam_prgm_sem_id=obj.id).first()
        ca_mark_entry_lastdate=noti_Obj.ca_mark_entry_last_date
        splitdate=ca_mark_entry_lastdate.strftime('%d-%m-%Y')
        return splitdate
    def get_ExaminationNotification_id(self,obj):
        noti_id = ExaminationNotification.objects.filter(exam_prgm_sem_id=obj.id).first()
        ExaminationNotification_id=noti_id.id
        return ExaminationNotification_id
        
        
class CampaddressSerializer(serializers.ModelSerializer):

      class Meta:
        model = CampMasterAddress
 
        fields = ['address_line_1','address_line_2','address_line_3','zip_code','city_name','lattitude','longitude','description']
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }


class SubCampMasterAddressSerializers(serializers.ModelSerializer):
    class Meta:
        model = SubCampMasterAddress
        fields = ["address_line_1","address_line_2","address_line_3","zip_code","city_name","lattitude","longitude","description"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }


class CampAddrSerializers(serializers.ModelSerializer):
    district_data = serializers.CharField(source='district.title')
    province_data = serializers.CharField(source='province.title')
    country_data = serializers.CharField(source='country.title')
    class Meta:
        model = CampMasterAddress
        fields = ["address_line_1","address_line_2","address_line_3","zip_code","city_name","lattitude","longitude","description","district_data","province_data","country_data"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }

class SubCampAddrSerializers(serializers.ModelSerializer):
    district_data = serializers.CharField(source='district.title')
    province_data = serializers.CharField(source='province.title')
    country_data = serializers.CharField(source='country.title')
    class Meta:
        model = SubCampMasterAddress
        fields = ["address_line_1","address_line_2","address_line_3","zip_code","city_name","lattitude","longitude","description","district_data","province_data","country_data"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }

class CampSchSerializers(serializers.ModelSerializer):
    
    class Meta:
        model = CampSchedule
 
        fields = ["id","sub_camp","start_date","end_date"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }


#=========================Course History serializer=======================================#
class CourseHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups', many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    
    class Meta:
        model = HistoricalCourseMaster
        fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"]
    
    def get_updated_by(self,object):
        user=User.objects.filter(id=object.history_user.id).first()
        return user.get_full_name()
    
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()


class CampFullListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CampMaster
        fields = ['id', 'camp_name', 'camp_district', 'camp_code']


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
        if obj.service_years and int(obj.service_years)  > 0:
            year =  obj.service_years + " years " 
      
        try:
            month_val = float(obj.service_month)
            if month_val > 0 and month_val.is_integer():
                month = f"{int(month_val)} months"
            else:
                month = ""
        except (ValueError, TypeError):
            month = ""
        return year + month


class CollegeTeacherCourseByExamSerializers(serializers.ModelSerializer):

    course = serializers.SerializerMethodField()
    course_code = serializers.SerializerMethodField()
    pgm_code = serializers.SerializerMethodField()
    teacher = serializers.SerializerMethodField()
    exam = serializers.SerializerMethodField()
    programme = serializers.SerializerMethodField()
    semester = serializers.SerializerMethodField()

    class Meta:
        model = ExaminationSchedule
        fields = ["course", "teacher", "exam", "programme", "semester", "course_code", "pgm_code"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
        }


    def get_course(self, obj):
        return obj.programme_semester_course.course.title

    def get_course_code(self, obj):
        return obj.programme_semester_course.course.code

    def get_exam(self, obj):
        return obj.exam.title + '(' + obj.exam.code + ')'

    def get_programme(self, obj):
        return obj.programme_semester_course.programme_semester.programme.programme_class.title + ". " +  \
            obj.programme_semester_course.programme_semester.programme.name 

    def get_pgm_code(self, obj):
        return obj.programme_semester_course.programme_semester.programme.code 

    def get_semester(self, obj):
        return obj.programme_semester_course.programme_semester.semester.title

    def get_teacher(self, obj):
        data = {}
        y = CollegeProgrammeCourse.objects.filter(
            prgm_cors_sem=obj.programme_semester_course,
            status_id=ACTIVE_STATE
        ).values_list('id')
        if y:
            z = CollegeProgrammeCourseTeacher.objects.filter(
                colg_batch_cors_id__in=y,
                status_id=ACTIVE_STATE
            ).distinct().values_list('teacher_prgm')
            if z:
                x = CollegeTeacher.objects.filter(
                    pk__in=z,
                    status_id=ACTIVE_STATE
                ).first()
                if x:
                    if x.teacher:
                        total = 0
                        data['teacher'] = TeacherBaseSerializer(x.teacher).data
                        camp = TeacherCampPreference.objects.filter(
                            college_teacher__teacher_id=x.id, 
                            status_id=ACTIVE_STATE
                        ).first()
                        if camp:
                            data['teacher']['camp'] = CampFullListSerializer(camp.camp).data
                        servce_ug = TeacherServiceHistory.objects.filter(
                            teacher_id = x.teacher_id, 
                            status_id = ACTIVE_STATE,
                            programme_group_id = UG_PGM
                        ).first()
                        if servce_ug:
                            data['teacher']['ug'] = TeacherServiceHistorySerializer(servce_ug).data
                        servce_pg = TeacherServiceHistory.objects.filter(
                            teacher_id = x.teacher_id, 
                            status_id = ACTIVE_STATE,
                            programme_group_id = PG_PGM
                        ).first()
                        if servce_pg:
                            data['teacher']['pg'] = TeacherServiceHistorySerializer(servce_pg).data
                    if x.college:
                        data['college'] = CollegeSerializer(x.college).data
                        exam_reg = ExamRegistration.objects.filter(
                            exam_id=obj.exam_id,
                            # student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college_id = x.college.id
                        ).distinct('student_semester_id')
                        exam_val = ExaminationSchedule.objects.filter(
                            exam_id=obj.exam_id
                        ).first().programme_semester_course_id
                        stu_course =  StudentSemesterCourse.objects.filter(
                            prgm_sem_course_id = exam_val
                        ).distinct().values_list('prgm_sem_course__course_id') 
                        total_exam_reg_count = ExamRegistrationCourseMapper.objects.filter(
                            exam_registration__in = exam_reg, 
                            student_semester_course__prgm_sem_course__course_id__in = stu_course
                        ).distinct().count()
                        if total_exam_reg_count:
                            data['reg_count'] = total_exam_reg_count
                        else:
                            data['reg_count'] = '0'
        return data

# class Profileuser(serializers.ModelSerializer):
#     class Meta:
#         model = UserProfiles
#         fields = ['id','full_name']
#         extra_kwargs = {
#         'created_on': {'write_only': True},
#         'updated_on': {'write_only': True},
#         'created_by': {'write_only': True},
#         'updated_by': {'write_only': True},
    
#         }
    
    
      
class TeacherCourseListByExamSerializers(serializers.ModelSerializer):
    teacher_name=serializers.CharField(source='teacher_prgm.college_teacher.teacher.user.first_name')
    course_name =serializers.SerializerMethodField()
    camp_teacher = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model=CollegeProgrammeCourseTeacher
        fields=['teacher_name','course_name','camp_teacher','full_name']

    def get_course_name(self, obj):
        return obj.colg_batch_cors.prgm_cors_sem.course.title + '(' + obj.colg_batch_cors.prgm_cors_sem.course.code + ')'
    
    def get_camp_teacher(self,obj):
        col_teacher = obj.teacher_prgm.college_teacher
        teacher_camp = TeacherCampPreference.objects.filter(college_teacher = col_teacher).last()
        return teacher_camp.camp.camp_disp_name

    def get_full_name(self,object):
        try:
            full_name = UserProfiles.objects.filter(user=object.teacher_prgm.college_teacher.teacher.user).first().full_name
            return  full_name.title()
        except:    
         return object.user.username.title()

class CourseListByExamSerializers(serializers.ModelSerializer):

    pgm_id=serializers.CharField(source='programme.id')
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')  
    course_list=CourseSerializer(many=True)  
    
    class Meta:
        model = ProgrammeSemester

        fields = ["pgm_id","sem_id","sem_title","course_list"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
class College_TeacherSerializer(serializers.ModelSerializer):      
    name=serializers.SerializerMethodField()
    user=serializers.SerializerMethodField()
    designation = GroupSerializer(source='teacher.user.groups',many=True)
    user_id= serializers.CharField(source='teacher.user_id')
    beneficiary_id = serializers.CharField(source='teacher.beneficiary_id')
    date_of_appointment=serializers.CharField(source='teacher.date_of_appointment')
    date_of_relieve=serializers.CharField(source='teacher.date_of_relieve')
    class Meta:
        model = CollegeTeacher
        fields = ["id","user_id","user","name","beneficiary_id","date_of_appointment","date_of_relieve","designation"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},      
            }
    def get_name(self,object):
        user=User.objects.filter(id=object.teacher.user.id).first()
        fullname = user.get_full_name()
        return fullname
    def get_user(self,object):
        user=User.objects.filter(id=object.teacher.user.id).first()
        if user.groups.filter(name='Principal').exists():                
            design="Principal"
        elif user.groups.filter(name='Head of the Department').exists():                
            design="Head of the Department"
        else:                
            design="Head of the Department"
        return design

class Teacher_BaseSerializer(serializers.ModelSerializer):
  teacher_name = College_TeacherSerializer(many =True)
  class Meta:
    model =TeacherBase

    fields = ["id","teacher_name"]

    extra_kwargs = {  
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }

class CourseByExaminerSerializers(serializers.ModelSerializer):

    course = serializers.CharField(source='programme_semester_course.course.name')
    teacher = serializers.SerializerMethodField()

    class Meta:
        model = ExaminationSchedule
        fields = ["course", "teacher"]
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
        }

    def get_teacher(self, obj):
        tchr_data = []
        y = CollegeProgrammeCourse.objects.filter(
            prgm_cors_sem=obj.programme_semester_course,
            status_id=ACTIVE_STATE
        ).values_list('id')
        if y:
            z = CollegeProgrammeCourseTeacher.objects.filter(
                colg_batch_cors_id__in=y,
                status_id=ACTIVE_STATE
            ).distinct().values_list('teacher_prgm')
            if z:
                pool_teachers = ExaminersPool.objects.filter(exam_schedule_id = obj.id).values_list('teacher_id')
                x = CollegeTeacher.objects.filter(
                    ~Q(teacher_id__in = pool_teachers),
                    pk__in=z,
                    status_id=ACTIVE_STATE
                ).all().distinct('teacher_id')
                if len(x) != 0:
                    for tchr in x:
                        data = {}
                        if tchr.teacher:
                            data['teacher'] = Teacher_BaseSerializer(tchr.teacher).data
                            servce_ug = TeacherServiceHistory.objects.filter(
                                teacher_id = tchr.teacher_id, 
                                status_id = ACTIVE_STATE,
                                programme_group_id = UG_PGM
                            ).first()
                            if servce_ug:
                                data['teacher']['ug'] = TeacherServiceHistorySerializer(servce_ug).data
                            servce_pg = TeacherServiceHistory.objects.filter(
                                teacher_id = tchr.teacher_id, 
                                status_id = ACTIVE_STATE,
                                programme_group_id = PG_PGM
                            ).first()
                            if servce_pg:
                                data['teacher']['pg'] = TeacherServiceHistorySerializer(servce_pg).data
                        if tchr.college:
                            data['college'] = CollegeSerializer(tchr.college).data
                        tchr_data.append(data)
        return tchr_data

class CourseByBeneficiaryIdSerializers(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    college =serializers.SerializerMethodField()
    user_group = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    service_history_ug = serializers.SerializerMethodField()
    service_history_pg = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    camp_role = serializers.SerializerMethodField()
    # user_group = serializers.CharField(source='user.groups.name')
    class Meta:
        model = TeacherBase
        fields = ['beneficiary_id','id','full_name','college','user_group','course', \
            'service_history_ug', 'service_history_pg', 'profile', 'user_id', 'camp_role']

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
            status_id = ACTIVE_STATE,
            programme_group_id = UG_PGM
        ).first()
        print("servce_ugservce_ugservce_ugservce_ugservce_ugservce_ugservce_ug",servce_ug)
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


class CourseExamIdSerializers(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    college =serializers.SerializerMethodField()
    college_code =serializers.SerializerMethodField()
    user_group = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    service_history_ug = serializers.SerializerMethodField()
    service_history_pg = serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')

    class Meta:
        model = ExaminersPool
        fields = ['exam_schedule','id','teacher','full_name','college','user_group','course', 'service_history_ug', 'service_history_pg','status','college_code']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

    }
    def get_full_name(self,obj):
        try:
            full_name = UserProfiles.objects.filter(user=obj.teacher.user).first().full_name
            return  full_name.title()
        except:    
         return object.user.username

    def get_college(self, obj):
        try:
            college = CollegeTeacher.objects.filter(
                teacher_id = obj.teacher.id,
                status_id=ACTIVE_STATE
            ).first()
            return college.college.name + '(' + college.college.code + ')'
        except Exception as e:
            return 'N.A'
    def get_college_code(self, obj):
        try:
            college = CollegeTeacher.objects.filter(
                teacher_id = obj.teacher.id,
                status_id=ACTIVE_STATE
            ).first()
            return college.college.code
        except Exception as e:
            return 'N.A'

    def get_user_group(self, obj):
        try:
            grp_name = Group.objects.filter(user=obj.teacher.user).distinct()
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
            course=obj.exam_schedule.programme_semester_course.course.name
            # course = CourseMaster.objects.filter(id=obj.exam_schedule.programme_semester_course.course.id).first()
            return course
        except Exception as e:
            return 'N.A'

    def get_service_history_ug(self, obj):
        servce_ug = TeacherServiceHistory.objects.filter(
            teacher_id = obj.teacher.id, 
            status_id = ACTIVE_STATE,
            programme_group_id = UG_PGM
        ).first()
        if servce_ug:
            return TeacherServiceHistorySerializer(servce_ug).data
        else:
            return 'N.A'

    def get_service_history_pg(self, obj):
        servce_pg = TeacherServiceHistory.objects.filter(
            teacher_id = obj.teacher.id, 
            status_id = ACTIVE_STATE,
            programme_group_id = PG_PGM
        ).first()
        if servce_pg:
            return TeacherServiceHistorySerializer(servce_pg).data
        else:
            return 'N.A'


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



class UserProfileForStudentSerializer(serializers.ModelSerializer):

    address = serializers.SerializerMethodField()
    date_of_birth = serializers.DateField(format="%d-%m-%Y")
    caste = serializers.CharField(default='NA', source='caste.name')
    sub_caste = serializers.CharField(default='NA', source='sub_caste.name')
    gender = serializers.CharField(default='NA', source='gender.name')

    class Meta:
        model = UserProfiles
        fields = ["id","full_name","mobile_number","gender","date_of_birth","sub_caste","caste", "address"]

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_address(self, obj):
        addrss = UserAddress.objects.filter(user_profile_id=obj.id).first()
        return UserAddressviewSerializer(addrss).data


class StudentExamViewSerializer(serializers.ModelSerializer):
    community = serializers.CharField(default='NA', source='community.name')
    email = serializers.CharField(default='NA', source='user.email')
    stud_profile = serializers.SerializerMethodField()

    class Meta:
        model=StudentBase
        fields=["id","user","pin_number","guardian_name","guardian_relation", "stud_profile",\
            "guardian_mobile_number","blood_group","fee_concession_status","community", "email",]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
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
        
    def get_stud_profile(self, obj):
        prfle = UserProfiles.objects.get(user=obj.user)
        return UserProfileForStudentSerializer(prfle).data

class StudentExamResultSerializer(serializers.ModelSerializer):
    student_details_id = serializers.CharField(source ='student_details.id')
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student = StudentExamViewSerializer(read_only=True, source='student_details.student')
    student_full_name = serializers.SerializerMethodField()
    student_image = serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
    semester = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.semester.name')
    programme = serializers.SerializerMethodField()
    programme_id = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.programme.id')
    # exam_details = examregistrationSerializer(many=True)
    mark_details = serializers.SerializerMethodField()
    exam_status = serializers.SerializerMethodField()
    college_name = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    college_code = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')

    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student','student_full_name','student_details_id','candidate_code','student_image',\
            'semester','programme','programme_id', 'mark_details', 'exam_status', 'college_name', 'college_code']
        
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_student_image(self,obj):
        try:
            profle = base64.b64decode(UserProfiles.objects.get(user_id=obj.student_details.student.user.id).profile_pic)
            image_url = base64.b64encode(profle).decode() 
            return image_url
        except Exception as e:
            return ''
        
    def get_student_full_name(self,obj):
        return UserProfiles.objects.get(user_id=obj.student_details.student.user).full_name
        
    def get_programme(self, object):
        programme=Programme.objects.filter(id=object.colg_batch_prgm_sem.prgm_semester.programme_id).first()
        prg_class=programme.programme_class.title
        prg_name=programme.name
        prg_code=programme.code
        return (prg_class +" "+prg_name+" "+"("+prg_code+")")

    def get_exam_status(self, obj):
        dig_status = DigitalFalseNumber.objects.filter(exam_registration_course__student_semester_course__student_semester_id=obj.id).values_list('id')
        gradecard = GradeCard.objects.filter(digital_false_no__in=dig_status)
        pass_state = State.objects.filter(label=PASS_STATE).first().id
        status_li = []
        if gradecard:
            for x in gradecard:
                status_li.append(x.status.label)
            if 'FAIL' in status_li:
                return 'Fail'
            elif 'ABSENT' in status_li:
                return 'Absent'
            else:
                return 'Pass'
        else:
            return 'Fail'

    def get_mark_details(self, obj):
        examreg = ExamRegistration.objects.filter(student_semester_id=obj.id).first()
        examregcousr= ExamRegistrationCourseMapper.objects.filter(exam_registration=examreg, student_semester_course__student_semester_id=obj.id).order_by('student_semester_course__prgm_sem_course__course__code')
        digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr)
        
        #internal mark
        internalmark_list=[]
        internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course__student_semester_id=obj.id).all().order_by('student_semester_course__prgm_sem_course__course__code')
        # print(internalmark)
        for intern in internalmark:

            cours_name = intern.student_semester_course.prgm_sem_course.course.title
            cours_code = intern.student_semester_course.prgm_sem_course.course.code

            if intern:
                
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                
                f = Fernet(private_key.encode())
                
                lenth=len(intern.internal_mark) - 1
                myStr=intern.internal_mark[2:lenth]
                
                decrypted_message = f.decrypt((str(myStr).encode()))
                internal_mark_dict= {'internal_mark': decrypted_message.decode()}
                
                intrr_value =internal_mark_dict['internal_mark'] 
                inter = float(intrr_value)
                internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})
                
                
            else:
                intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                internalmark_list.append(internal_mark_dict)

        #External mark
        externalmark_list=[]
        studmodertatmark =[]
        stdgracemark = []
        
        falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum).order_by(
            'digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__code'
        )
        # print(falsenumark)
        
        for mark in falsenumark:
            # falsemark.append(mark)
            finalmark_list = 0
            digi_mark = mark.digital_false_no
            # print(digi_mark)
            cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
            cors_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            #==================False NumberMark Decryption=====================#
            if mark:
                
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                
                f = Fernet(private_key.encode())
                
                lenth=len(mark.mark) - 1
                mymark=mark.mark[2:lenth]
                
                decrypted_message = f.decrypt((str(mymark).encode()))
                external_mark_dict= {'external_mark': decrypted_message.decode()}
                exnl_value = external_mark_dict['external_mark'] 
                
                finalmark_list=float(exnl_value)
                # print(finalmark_list,"finalmark_list")
            else:
                external_mark_dict= {'external_mark': 'NA'}
            

            #==================Student Moderation Mark Decryptions=========================================#
            studmodemarks = StudentModerationMark.objects.filter(digital_false_no=digi_mark).all()
            
            if not studmodemarks:
                
                studmodemarks="NA"

            else:
                stud_value=0
                for studmodemark in studmodemarks:
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(studmodemark.mark) - 1
                    mystudmark=studmodemark.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(mystudmark).encode()))
                    studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}
                    
                    stud_value =studmoder_mark_dict['studexternal_mark'] 
                    # print(stud_value,"stud_value")

                finalmark_list = float(finalmark_list) + float(stud_value)
                # print(finalmark_list,"finalmark_list_data")
                
            #=====================Student Grace Mark Decryptions =========================#
            studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_mark).first()
            

            if not studgracemark:
                studgracemark = 'NA'

            else:
                stud_grc_value=0
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                
                f = Fernet(private_key.encode())
                
                lenth=len(studgracemark.mark) - 1
                mystudgrace=studgracemark.mark[2:lenth]
                
                decrypted_message = f.decrypt((str(mystudgrace).encode()))
                studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                
                stud_grc_value =studgrace_mark_dict['studgrace_mark']
                # print(stud_grc_value,"stud_grc_value")

                # print(finalmark_list,"finalmark_list")
                finalmark_list = float(finalmark_list) + float(stud_grc_value)
                # print(finalmark_list,"apppend grace mark")
                studgracemark = decrypted_message.decode()

            finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code,'dfm':mark.digital_false_no.id, 'studgrace_mark': studgracemark}

            d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
            
            wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=d_f_no.digital_false_no,status_id=ACTIVE_STATE)

            if wth_hld:
                finalmark_dict['externalstatus'] = "Withheld"
            else:
                finalmark_dict['externalstatus'] = True

            mod_mark = StudentModerationMark.objects.filter(digital_false_no=d_f_no.digital_false_no).first()
            # print('mod_mark', mod_mark)
            if mod_mark:
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                
                f = Fernet(private_key.encode())
                
                lenth=len(mod_mark.mark) - 1
                mystudgrace=mod_mark.mark[2:lenth]
                
                decrypted_message = f.decrypt((str(mystudgrace).encode()))
                finalmark_dict= {'mod_mark': decrypted_message.decode()}
            else:
                finalmark_dict['mod_mark'] = 0

            externalmark_list.append(finalmark_dict)

        plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum,student_semester_course__student_semester_id=obj.id)
        
        gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
        
        sgpa = SGPA.objects.filter(student_semester_id=obj.id)

        #examprgmsem mapping to get semester

        exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=examreg.exam)
        current_semester=exmprgmsemeter.programme_semester.semester.title
        prgm_id = exmprgmsemeter.programme_semester.programme.id
        prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
        final_sem=prgmsem.semester.title

        #condition checking current semester equal to final semester
        if current_semester==final_sem:
            cgpa_status=True
        
        else:
            cgpa_status=False

        return {"internal_data":internalmark_list,"external_data":externalmark_list}
    
class ProgrammeTypeProgrammeSerializers(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    class Meta:
        model=Programme
        fields=["id","code","title","short_description","description","programme_class","programme_type","programme_group","programme_duration","programme_duration_count"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
        
        
    def get_title(self,obj):
        return obj.title +" ("+ obj.code +")"

class TeacherSerialiser(serializers.ModelSerializer):
    teacher_id= serializers.CharField(source='user.id')
    teacher_mail=serializers.CharField(source='user.email')
    teacher_name=serializers.SerializerMethodField()
    class Meta:
        model=TeacherBase
        fields=['teacher_id','teacher_name','teacher_mail']
        
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


    def get_teacher_name(self, obj):
        return obj.user.first_name + " " + obj.user.last_name
    
    
       
class InternalMarkStudentprintSerializer(serializers.ModelSerializer):
    candidate_name=serializers.SerializerMethodField()
    candidate_code=serializers.CharField(source='student_details.candidate_code')
    internal_marks=serializers.SerializerMethodField()
    class Meta:    
        model=StudentSemester
        fields=["id","candidate_code","candidate_name","internal_marks"]       
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
    def get_candidate_name(self,object):
        user=User.objects.filter(id=object.student_details.student.user_id).first()
        UserProfilesobj=UserProfiles.objects.filter(user=user).first()
        fullname=UserProfilesobj.full_name
        return fullname
    def get_internal_marks(self,object):
        programme_semester=object.colg_batch_prgm_sem.prgm_semester
        progm_cours_sem=ProgrammeCourseSemester.objects.filter(programme_semester=programme_semester).order_by('course_order')
        internalmark_list=[]
        for  k in progm_cours_sem:
            studcours=StudentSemesterCourse.objects.filter(student_semester=object,prgm_sem_course=k).first()
          
           
            if studcours:
              
                internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course=studcours).first()
               
                if internalmark:
                    
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                  
                    f = Fernet(private_key.encode())
                    
                    lenth=len(internalmark.internal_mark) - 1
                    myStr=internalmark.internal_mark[2:lenth]
                   
                    decrypted_message = f.decrypt((str(myStr).encode()))
                    internal_mark_dict= {'internal_mark': decrypted_message.decode()}
                    
                    internalmark_list.append(internal_mark_dict)
                   
                  
                else:
                  
                    internal_mark_dict= {'internal_mark': 'NA'}
                    internalmark_list.append(internal_mark_dict)
            else:
               
                internal_mark_dict= {'internal_mark': 'NA'}
                internalmark_list.append(internal_mark_dict)
      
        return internalmark_list



class ExamRegistrationProgrammeCourseMappingSerializer(serializers.ModelSerializer):
    
    name=serializers.CharField(source='student_semester_course.prgm_sem_course.course.name')
    code=serializers.CharField(source='student_semester_course.prgm_sem_course.course.code')
    coursenumber=serializers.CharField(source='student_semester_course.prgm_sem_course.course_num')

    class Meta:

        model=ExamRegistrationCourseMapper
        fields=['name','code','coursenumber']

    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        
        } 

class PrgramCourseSerializers(serializers.ModelSerializer):

    course_name=serializers.SerializerMethodField()
    course_code=serializers.SerializerMethodField()

    course_id=serializers.IntegerField(source="course.id",read_only=True)
    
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
        if obj.sub_course:
            return obj.course.name +" ("+ obj.sub_course.name +")"
        else:
            return obj.course.name
    def get_course_code(self,obj):
        if obj.sub_course:
            return obj.course.code +" ("+ obj.sub_course.code +")"
        else:
            return obj.course.code




class ExaminationCenterListSerializer(serializers.ModelSerializer): 
    name = serializers.CharField(source='College.name')
    clcode=serializers.CharField(source='College.code')
    class Meta :
      model = ExaminationCenter
      fields = ["id","name","code","clcode"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }



class CampRoleSerializers(serializers.ModelSerializer):
    user_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    user_name_last=serializers.CharField(source="camp_user.last_name",read_only=True)
    user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    course_name=serializers.CharField(source="camp_course.course.name",read_only=True)
    course_id=serializers.IntegerField(source="camp_course.id",read_only=True)
    course_code = serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.course.code")
    corsid = serializers.IntegerField(source="camp_course.exam_schedule.programme_semester_course.course.id",read_only=True)
    designation=serializers.CharField(source="camp_group.group.name",read_only=True)
    camp_name=serializers.CharField(source="camp_schedule.sub_camp.name",read_only=True)
    start_date=serializers.DateField(source="camp_schedule.start_date",format="%d-%m-%Y",read_only=True)
    # startdate=serializers.DateField(source="camp_schedule.start_date",format="%d-%m-%Y")
    end_date=serializers.DateField(source="camp_schedule.end_date",format="%d-%m-%Y",read_only=True)
    camp_code=serializers.CharField(source="camp_schedule.sub_camp.code",read_only=True)
    district=serializers.CharField(source="camp_schedule.sub_camp.district.title",read_only=True)
    teacher_details=serializers.SerializerMethodField()

    class Meta:
        model = CampRoleAllocation

        fields = ["id","user_name","user_name_last","user_id","course_name","course_id","camp_name",\
            "start_date","end_date","camp_code","status","district","designation", "teacher_details","course_code","corsid"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_teacher_details(self, obj):
        tchr = TeacherBase.objects.filter(user_id=obj.camp_user_id).first()
        return CourseByBeneficiaryIdSerializers(tchr).data


class AnswerSheetHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M %p")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M %p")
    ans_type = serializers.SerializerMethodField()
    
    class Meta:
        model = AnswerSheetGeneration
        fields = ["id", "start", "end", "ans_type", "total_count", "created_by", "created_on", "updated_by", "updated_on", "order_id"]
    
    def get_updated_by(self, obj):
        try:
            user=User.objects.filter(id=obj.updated_by_id).first()
            return user.get_full_name()
        except:
            return ''
    
    def get_created_by(self, obj):
        user=User.objects.filter(id=obj.created_by_id).first()
        return user.get_full_name()

    def get_ans_type(self, obj):
        try:
            return obj.answer_sheet_type.title
        except:
            return ''


class AnswerSheetBundleSerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M %p")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M %p")
    user = serializers.SerializerMethodField()
    order_id = serializers.SerializerMethodField()
    user_image = serializers.SerializerMethodField()
    
    class Meta:
        model = AnswerSheetBundleVerification
        fields = ["id", "order_id", "start", "end", "endorsement_number", "total_number", "created_by", "created_on", "updated_by", "updated_on", "user", "user_image"]
    
    def get_updated_by(self, obj):
        try:
            user=User.objects.filter(id=obj.updated_by_id).first()
            return user.get_full_name()
        except:
            return ''
    
    def get_created_by(self, obj):
        try:
            user=User.objects.filter(id=obj.created_by_id).first()
            return user.get_full_name()
        except:
            return ''

    def get_user(self, obj):
        try:
            return User.objects.get(id=obj.comments).get_full_name()
        except:
            return ''

    def get_user_image(self, obj):
        try:
            bytess = base64.b64decode(UserProfiles.objects.get(user_id=obj.comments).profile_pic)
            image_url = base64.b64encode(bytess).decode()
            return image_url
        except Exception as e:
            return ''

    def get_order_id(self, obj):
        try:
            return AnswerSheetGeneration.objects.get(id=obj.as_gen_id).order_id
        except:
            return ''


class StudentExamResultDummySerializer(serializers.ModelSerializer):
    student_details_id = serializers.CharField(source ='student_details.id')
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student = StudentExamViewSerializer(read_only=True, source='student_details.student')
    student_full_name = serializers.SerializerMethodField()
    student_image = serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
    semester = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.semester.name')
    programme = serializers.SerializerMethodField()
    programme_id = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.programme.id')
    # exam_details = examregistrationSerializer(many=True)
    mark_details = serializers.SerializerMethodField()
    exam_status = serializers.SerializerMethodField()
    # exam_details = serializers.SerializerMethodField()
    college_name = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    college_code = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')

    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student','student_full_name','student_details_id','candidate_code','student_image',\
            'semester','programme','programme_id', 'mark_details', 'exam_status', 'college_name', 'college_code']

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_student_image(self,obj):
        studdetails=StudentDetail.objects.filter(id=obj.student_details_id).first()
        college_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id',flat=True).filter(student_details_id=obj.student_details_id).first()
        c_code=studdetails.candidate_code
        prgm_code= c_code[0:3]
        admisyr = int(c_code[3:5])
        adyr = AdmissionYearMaster.objects.values('admission_year')
        
        admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
        
        if admissionYear:
            admissionyear = admissionYear[0]
        # else:
        #     admissionyear=studdetails.admission_year.admission_year
        col_code=AffiliatedCollege.objects.get(id=college_id).code
        try:
            image_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
            # profle = base64.b64decode(UserProfiles.objects.get(user_id=obj.student_details.student.user.id).profile_pic)
            # image_url = base64.b64encode(profle).decode()
            return image_url
        except Exception as e:
            return ''

    def get_student_full_name(self,obj):
        return UserProfiles.objects.get(user_id=obj.student_details.student.user).full_name

    def get_programme(self, object):
        programme=Programme.objects.filter(id=object.colg_batch_prgm_sem.prgm_semester.programme_id).first()
        prg_class=programme.programme_class.title
        prg_name=programme.name
        prg_code=programme.code
        return (prg_class +" "+prg_name+" "+"("+prg_code+")")

    def get_exam_status(self, obj):
        examreg = ExamRegistration.objects.filter(student_semester_id=obj.id).first()
        dig_status = DigitalFalseNumber.objects.filter(exam_registration_course__student_semester_course__student_semester_id=obj.id,exam_registration_course__exam_registration = examreg).values_list('id')
        gradecard = GradeCard.objects.filter(digital_false_no__in=dig_status)
        pass_state = State.objects.filter(label=PASS_STATE).first().id
        status_li = []
        if gradecard:
            for x in gradecard:
                status_li.append(x.status.label)
            if 'FAIL' in status_li:
                return 'Fail'
            elif 'ABSENT' in status_li:
                return 'Absent'
            else:
                return 'Pass'
        else:
            return 'Fail'

    # def exam_details(self, obj):
    #     try:
    #         examreg = ExamRegistration.objects.filter(student_semester_id=obj.id).first().exam
    #         return ExamSerializer(examreg).data
    #     except:
    #         return {}

    def get_mark_details(self, obj):
        examreg = ExamRegistration.objects.filter(student_semester_id=obj.id).first()
        examregcousr= ExamRegistrationCourseMapper.objects.filter(exam_registration=examreg, student_semester_course__student_semester_id=obj.id).order_by('student_semester_course__prgm_sem_course__course__code')
        digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr)

        #internal mark
        internalmark_list=[]
        internalmark=StudentSemesterCourseInternalMark.objects.filter(student_semester_course__student_semester_id=obj.id).all().order_by('student_semester_course__prgm_sem_course__course__code')
        for intern in internalmark:

            cours_name = intern.student_semester_course.prgm_sem_course.course.title
            cours_code = intern.student_semester_course.prgm_sem_course.course.code

            if intern:

                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f = Fernet(private_key.encode())

                lenth=len(intern.internal_mark) - 1
                myStr=intern.internal_mark[2:lenth]

                decrypted_message = f.decrypt((str(myStr).encode()))
                internal_mark_dict= {'internal_mark': decrypted_message.decode()}

                intrr_value =internal_mark_dict['internal_mark']
                inter = float(intrr_value)
                internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'internstatus':'True'})


            else:
                intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                internalmark_list.append(internal_mark_dict)

        #External mark
        externalmark_list=[]
        studmodertatmark =[]
        stdgracemark = []

        falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum).order_by(
            'digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__code'
        )

        for mark in falsenumark:
            # falsemark.append(mark)
            finalmark_list = 0
            digi_mark = mark.digital_false_no
            cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title
            cors_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            #==================False NumberMark Decryption=====================#
            if mark:

                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f = Fernet(private_key.encode())

                lenth=len(mark.mark) - 1
                mymark=mark.mark[2:lenth]

                decrypted_message = f.decrypt((str(mymark).encode()))
                external_mark_dict= {'external_mark': decrypted_message.decode()}
                exnl_value = external_mark_dict['external_mark']

                finalmark_list=float(exnl_value)
            else:
                external_mark_dict= {'external_mark': 'NA'}


            #==================Student Moderation Mark Decryptions=========================================#
            studmodemarks = StudentModerationMark.objects.filter(digital_false_no=digi_mark).all()

            if not studmodemarks:

                studmodemarks="NA"

            else:
                stud_value=0
                for studmodemark in studmodemarks :
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()

                    f = Fernet(private_key.encode())

                    lenth=len(studmodemark.mark) - 1
                    mystudmark=studmodemark.mark[2:lenth]

                    decrypted_message = f.decrypt((str(mystudmark).encode()))
                    studmoder_mark_dict= {'studexternal_mark': decrypted_message.decode()}

                    stud_value =studmoder_mark_dict['studexternal_mark']

                    finalmark_list = float(finalmark_list) + float(stud_value)

            #=====================Student Grace Mark Decryptions =========================#
            studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_mark).first()


            if not studgracemark:
                studgracemark = 'NA'

            else:
                stud_grc_value=0
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f = Fernet(private_key.encode())

                lenth=len(studgracemark.mark) - 1
                mystudgrace=studgracemark.mark[2:lenth]

                decrypted_message = f.decrypt((str(mystudgrace).encode()))
                studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}

                stud_grc_value =studgrace_mark_dict['studgrace_mark']

                finalmark_list = float(finalmark_list) + float(stud_grc_value)

            finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code}

            d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()

            wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=d_f_no.digital_false_no, status_id=ACTIVE_STATE)

            if wth_hld:
                finalmark_dict['externalstatus'] = "Withheld" 
            else:
                finalmark_dict['externalstatus'] = True

            externalmark_list.append(finalmark_dict)


        plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum,student_semester_course__student_semester_id=obj.id)
        for plvf in plvfmarkentry:
            plvffinalmark_list = 0
            digi_false = plvf.digital_false_no
            #=====================PLVF Student Grace Mark Decryptions =========================#
            studgracemark = StudentGraceMark.objects.filter(digital_false_no=digi_false).first()
            if not studgracemark:
                studgracemark = 'NA'

            else:
                stud_grc_value=0
                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()
                
                f = Fernet(private_key.encode())
                
                lenth=len(studgracemark.mark) - 1
                mystudgrace=studgracemark.mark[2:lenth]
                
                decrypted_message = f.decrypt((str(mystudgrace).encode()))
                studgrace_mark_dict= {'studgrace_mark': decrypted_message.decode()}
                
                stud_grc_value =studgrace_mark_dict['studgrace_mark']
                plvffinalmark_list = float(plvffinalmark_list) + float(stud_grc_value)
    #------------------------------PLVF Mark Decryptions--------------------------#
            cours_name = plvf.student_semester_course.prgm_sem_course.course.title
            cours_code = plvf.student_semester_course.prgm_sem_course.course.code
            plvf_value=0
            with open ("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()
            
            f = Fernet(private_key.encode())
            
            lenth=len(plvf.mark) - 1
            plvfmark=plvf.mark[2:lenth]
            
            decrypted_message = f.decrypt((str(plvfmark).encode()))
            plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
            
            plvf_value =plvf_mark_dict['plvf_mark']
            plvffinalmark_list = float(plvffinalmark_list) + float(plvf_value)

            plvffinalmark_dict={'final':plvffinalmark_list,'course_name':cours_name,'course_code':cours_code}
            wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=plvf.digital_false_no, status_id=ACTIVE_STATE)
            if wth_hld:
                plvffinalmark_dict['externalstatus'] = "Withheld"
            else:
                plvffinalmark_dict['externalstatus'] = True

            externalmark_list.append(plvffinalmark_dict)

        if len(externalmark_list) < 1:
            for inte in internalmark_list:
                externalmark_list.append({"externalstatus":'ABSENT', "course_name":inte['course_name'],"total":'-',"intern":inte['inern'],"final":'-',"coure":inte['course_code']})


        gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)

        sgpa = SGPA.objects.filter(student_semester_id=obj.id)

        #examprgmsem mapping to get semester

        exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=examreg.exam)
        current_semester=exmprgmsemeter.programme_semester.semester.title
        prgm_id = exmprgmsemeter.programme_semester.programme.id
        prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
        final_sem=prgmsem.semester.title

        #condition checking current semester equal to final semester
        if current_semester==final_sem:
            cgpa_status=True

        else:
            cgpa_status=False

        return {"internal_data":internalmark_list,"external_data":externalmark_list}


class GradeCardSerializer(serializers.ModelSerializer):

    # course_code=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code')
    course_code = serializers.SerializerMethodField()
    course_type=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id')
    status=serializers.CharField(source = 'status.label')
    class Meta:
        model=GradeCard
        fields=['grade','gpa','grade_point','status','course_code', 'course_type', 'description']
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
    
    def get_course_code(self,obj):
        try:
            prgm_sem_course = obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course
            if prgm_sem_course.sub_course:
                crs_code = f"{prgm_sem_course.course.code} {prgm_sem_course.sub_course.title}"
            else:
                crs_code = prgm_sem_course.course.code
            
            return crs_code

        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"



class SGPASerializer(serializers.ModelSerializer):

    total = serializers.SerializerMethodField()

    class Meta:
        model=SGPA
        fields=['sgpa','grade','status','total']
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_total(self, obj):
        try:
            with open ("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            lenth=len(obj.description) - 1
            plvfmark=obj.description[2:lenth]
            decrypted_message = f.decrypt((str(plvfmark).encode()))
            return decrypted_message.decode()
        except Exception as e:
            return ''


# -----------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------

class InformationSerializers(serializers.ModelSerializer):
    class Meta:
        model=InformationTypeMaster

        fields=["id","title","name"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
class AttendanceStuViewSerilazer(serializers.ModelSerializer):
    studentname = serializers.SerializerMethodField()
    
    status = serializers.CharField(source='status.label')
    candidatecode = serializers.SerializerMethodField()
    
    class Meta:
        model = AttendanceStudents
        fields = ['id','stud_att_grade','status','studentname','candidatecode']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    def get_candidatecode(self,obj):
        try:
            code = StudentDetail.objects.filter(student = obj.student).values("candidate_code").first()
            print(f"\n{code=}")
            if code :
                return code.get("candidate_code")
            else:
                return ''
        except Exception as e:
            logger.error(e,exc_info=True)
            return 'NA'
        
    def get_studentname(self,obj):
        try:
            firstname=obj.student.user.first_name
            lasttname=obj.student.user.last_name
            fullname=f"{firstname} {lasttname}"
            return fullname
        except Exception as e:
            logger.error(e,exc_info=True)
            return 'NA'
    

class AttendanceUploadHistorySerializer(serializers.ModelSerializer):
     updated_by = serializers.SerializerMethodField()
     created_by = serializers.SerializerMethodField()
     designation = GroupSerializer(source='history_user.groups',many=True)
     updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
     created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    #  course= serializers.CharField(source='programme_semester_course.course.name')
     class Meta:
       model =  HistoricalAttendanceUpload
       fields = ["id","comments","created_by","created_on","designation","updated_by","updated_on"]
     def get_updated_by(self,object):
         user=User.objects.filter(id=object.history_user.id).first()
         return user.get_full_name()
     def get_created_by(self,object):
         user=User.objects.filter(id=object.created_by.id).first()
         return user.get_full_name()
#=============================================
class AffiliatedCollegeSerializer(serializers.ModelSerializer):
    type = serializers.ReadOnlyField(default='college')
    class Meta:
        model = AffiliatedCollege
        fields = ['id','name','type']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
#--------------------------------------------------------------------------------------------
class UserSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()

    name = serializers.SerializerMethodField()

    class Meta:
        model =User
        fields = ['id','name']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
    def get_id(self,obj):
        id = obj.id
        return id
    def get_name(self,obj):
        first_name =obj.first_name
        last_name = obj.last_name
        fullname = f"{first_name} {last_name}"
        return fullname


class SectionResultSerializer(serializers.ModelSerializer):
    student_details_id = serializers.CharField(source ='student_details.id')
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student = StudentExamViewSerializer(read_only=True, source='student_details.student')
    student_full_name = serializers.SerializerMethodField()
    student_image = serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
    semester = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.semester.name')
    programme = serializers.SerializerMethodField()
    programme_id = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.programme.id')
    # exam_details = examregistrationSerializer(many=True)
    # mark_details = serializers.SerializerMethodField()
    # exam_status = serializers.SerializerMethodField()
    # exam_details = serializers.SerializerMethodField()
    college_name = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    college_code = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')

    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student','student_full_name','student_details_id','candidate_code','student_image',
            'semester','programme','programme_id','college_name', 'college_code']

        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_student_image(self,obj):
        studdetails=StudentDetail.objects.filter(id=obj.student_details_id).first()
        college_id=StudentSemester.objects.values_list('colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__id',flat=True).filter(student_details_id=obj.student_details_id).first()
        c_code=studdetails.candidate_code
        prgm_code= c_code[0:3]
        admisyr = int(c_code[3:5])
        adyr = AdmissionYearMaster.objects.values('admission_year')
        
        admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
        
        if admissionYear:
            admissionyear = admissionYear[0]
        # else:
        #     admissionyear=studdetails.admission_year.admission_year
        col_code=AffiliatedCollege.objects.get(id=college_id).code
        try:
            image_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
            # profle = base64.b64decode(UserProfiles.objects.get(user_id=obj.student_details.student.user.id).profile_pic)
            # image_url = base64.b64encode(profle).decode()
            return image_url
        except Exception as e:
            return ''

    def get_student_full_name(self,obj):
        return UserProfiles.objects.get(user_id=obj.student_details.student.user).full_name

    def get_programme(self, object):
        programme=Programme.objects.filter(id=object.colg_batch_prgm_sem.prgm_semester.programme_id).first()
        prg_class=programme.programme_class.title
        prg_name=programme.name
        prg_code=programme.code
        return (prg_class +" "+prg_name+" "+"("+prg_code+")")
class CoursecodeSerializers(serializers.ModelSerializer):
    class Meta:
        model=CourseMaster

        fields=["id","title","code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class TeacherProgramCourseListSerializers(serializers.ModelSerializer):
        # course_name=serializers.SerializerMethodField()
    subcourse=serializers.SerializerMethodField()
    course_name=serializers.SerializerMethodField()
    
    course_id=serializers.CharField(source='course.id')
    maximum_mark=serializers.SerializerMethodField()
    class Meta:
        model = ProgrammeCourseSemester
        fields = ["id","course_name","course_id","subcourse","programme_semester_id","maximum_mark"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    def get_subcourse(self,obj):
        programcoursesem=ProgrammeCourseSemester.objects.filter(id=obj.id).first()
       
        if  not programcoursesem.sub_course:
            return ''
        else:
            return programcoursesem.sub_course.id

    def get_course_name(self,obj):
        programcoursesem=ProgrammeCourseSemester.objects.filter(id=obj.id).first()

        if  not programcoursesem.sub_course:
            return programcoursesem.course.name + '(' + programcoursesem.course.code +')'
        else:
            return programcoursesem.course.name + '(' + programcoursesem.course.code +')' +  '(' + programcoursesem.sub_course.name +')'

    def get_maximum_mark(self,obj):

        programcoursesem=ProgrammeCourseSemester.objects.filter(id=obj.id).first()
    
        courseid=programcoursesem.course.id

        

        CourseParametersobj=CourseParameters.objects.filter(code=MAX_CA_COURSE_PARAM_CODE).first()
        
        courseparameterid=CourseParametersobj.id


        ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=obj.programme_semester.id).first()
        
        programid=ProgrammeSemesterobj.programme.id

        programtypeobj=Programme.objects.filter(id=programid).first()
        
        CourseParametersProgrammeTypeobj=CourseParametersProgrammeType.objects.filter(course_parms_id=courseparameterid,programme_type_id=programtypeobj.programme_type.id).first()
        
        course_parampgmtyp_id=CourseParametersProgrammeTypeobj.id
        # TODO:Do not check courseparam value for courses that do not need it.
        ### CA mark not needed for Viva courses ###
        try:
            CourseParamsValueobj=CourseParamsValue.objects.filter(course_parms_programme_type=CourseParametersProgrammeTypeobj,course_id=courseid).first()
            course_parmas_value=CourseParamsValueobj.course_parmas_value
        except:
            print(f"\n### Course Param Value Not Found- Course:{courseid} ###")
            course_parmas_value = None

        return course_parmas_value
    

##================================================================= Course Term ==========================================================================##

class CourseTermCodeSerializer(serializers.ModelSerializer):

    title = serializers.SerializerMethodField()

    class Meta:
        model = CourseTermMaster
        fields = ["id","title","code"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }

    def get_title(self,object):
        crstrm_id = object.id
        course_term = CourseTermMaster.objects.filter(id = crstrm_id).first()
        return course_term.title + " ("+ course_term.code + ")"

class TeacherSemRegDateSerializer(serializers.ModelSerializer):

    programme_title = serializers.SerializerMethodField()
    term_title = serializers.SerializerMethodField()
    academic_year = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    created_on=serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    class Meta:
        model = TeacherSemesterRegistrationLastDate
        fields = ["id","term_id","programme_id","start_date","end_date","academic_year_id","status","programme_title","term_title","academic_year","created_by","created_on"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
    def get_programme_title(self,object):
        try:
            prog_id = object.programme_id
            prog = Programme.objects.filter(id = prog_id).first()
            prog_title = prog.title

            return prog_title+" ("+prog.code+")"
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_term_title(self,object):
        try:
            trm_id = object.term_id
            term = CourseTermMaster.objects.filter(id = trm_id).first()

            return term.code
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_academic_year(self,object):
        try:
            acad_year = object.academic_year_id
            academic = AdmissionYearMaster.objects.filter(id = acad_year).first()

            academic_year = academic.academic_year
            return academic_year
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()

class TeacherCourseDateHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")
    class Meta:
        model = HistoricalTeacherSemesterRegistrationLastDate
        fields = ["id","comments","created_by","created_on","designation","history_user","updated_by","updated_on"] 

    def get_updated_by(self,object):
        user=User.objects.filter(id=object.history_user.id).first()
        return user.get_full_name()
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()

class ControllerApprovedTeacherListSerializer(serializers.ModelSerializer):
    college_name = serializers.SerializerMethodField()
    college_code = serializers.SerializerMethodField()
    programme_title = serializers.SerializerMethodField()
    teacher_name = serializers.SerializerMethodField()
    teacher_department = serializers.SerializerMethodField()
    teacher_designation = serializers.SerializerMethodField()
    teacher_subcat = serializers.SerializerMethodField()
    teacher_ug = serializers.SerializerMethodField()
    teacher_pg = serializers.SerializerMethodField()
    teacher_oth = serializers.SerializerMethodField()
    teacher_email = serializers.SerializerMethodField()
    teacher_mobile = serializers.SerializerMethodField()
    teacher_camp = serializers.SerializerMethodField()
    course_name = serializers.SerializerMethodField()
    course_code = serializers.SerializerMethodField()
    teacher_joindate = serializers.SerializerMethodField()
    teacher_relievedate = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    cs_status = serializers.SerializerMethodField()
    p_status = serializers.SerializerMethodField()
    
    class Meta:
        model = ControllerApprovedTeacherList
        fields = ["id","teacher_id","programme_id","course_allocated_id","college_name","college_code","programme_title","teacher_name","teacher_department","teacher_designation","teacher_subcat","teacher_ug","teacher_pg","teacher_pg","teacher_oth","teacher_email","teacher_mobile","teacher_camp","course_name","course_code","status","teacher_joindate","teacher_relievedate","student_count","cs_status","p_status","semester"]

    def get_college_name(self,obj):
        try:
            college_teacher = CollegeTeacher.objects.filter(teacher_id = obj.teacher_id).first()
            college_name = college_teacher.college.name
            return college_name
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_college_code(self,obj):
        try:
            college_teacher = CollegeTeacher.objects.filter(teacher_id = obj.teacher_id).first()
            college_code = college_teacher.college.code
            return college_code
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_programme_title(self,obj):
        try:
            programme = Programme.objects.filter(id = obj.programme_id).first()
            prog_name = programme.name
            prog_code = programme.code

            return prog_name+" ("+prog_code+")"
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_name(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id= obj.teacher_id).first()
            userprofile = UserProfiles.objects.get(user_id=teacher.user.id)

            teacher_name = userprofile.full_name

            return teacher_name
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_department(self,obj):
        try:
            college_teacher = CollegeTeacher.objects.filter(teacher_id = obj.teacher_id).first()
            teacher_dept = college_teacher.department.title

            return teacher_dept
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_designation(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id = obj.teacher_id).first()
            tchr_desig = teacher.rank.name

            return tchr_desig
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_subcat(self,obj):
        try:
            tchr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            sub_cat = tchr_index.subject_category.name

            return sub_cat
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_joindate(self,obj):
        try:
            tchr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            join_date = tchr_index.date_of_join
            date = join_date.strftime('%d/%m/%Y')

            return date
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_relievedate(self,obj):
        try:
            tchr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            relieve_date = tchr_index.date_of_relieve
            date = relieve_date.strftime('%d/%m/%Y')

            return date
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_ug(self,obj):
        try:
            teacher_service = TeacherServiceHistory.objects.filter(teacher_id = obj.teacher_id, programme_group_id = UG_PGM).first()
            teacher_years = teacher_service.service_years
            teacher_months = teacher_service.service_month
            tcr_months = int(teacher_months)
            if tcr_months<10:
                tcr_ug_exp = teacher_years+".0"+teacher_months+"yrs"
            else:
                tcr_ug_exp = teacher_years+"."+teacher_months+"yrs"
                
            return tcr_ug_exp
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_pg(self,obj):
        try:
            teacher_service = TeacherServiceHistory.objects.filter(teacher_id = obj.teacher_id, programme_group_id = PG_PGM).first()
            teacher_years = teacher_service.service_years
            teacher_months = teacher_service.service_month
            tcr_months = int(teacher_months)
            if tcr_months<10:
                tcr_pg_exp = teacher_years+".0"+teacher_months+"yrs"
            else:
                tcr_pg_exp = teacher_years+"."+teacher_months+"yrs"

            return tcr_pg_exp
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_oth(self,obj):
        try:
            teacher_service = TeacherServiceHistory.objects.filter(teacher_id = obj.teacher_id, programme_group_id = OTHER).first()
            teacher_years = teacher_service.service_years
            teacher_months = teacher_service.service_month
            tcr_months = int(teacher_months)
            if tcr_months<10:
                tcr_oth_exp = teacher_years+".0"+teacher_months+"yrs"
            else:
                tcr_oth_exp = teacher_years+"."+teacher_months+"yrs"

            return tcr_oth_exp
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_email(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id= obj.teacher_id).first()
            teacher_email = teacher.user.email

            return teacher_email
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_mobile(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id= obj.teacher_id).first()
            userprofile = UserProfiles.objects.get(user_id=teacher.user.id)

            teacher_mob = userprofile.mobile_number

            return teacher_mob
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_camp(self,obj):
        try:
            tchr_camp = TeacherCampPreference.objects.filter(college_teacher__teacher_id = obj.teacher_id).first()
            camp = tchr_camp.camp.camp_name

            return camp
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_course_name(self,obj):
        try:
            crs = obj.course_allocated_id
            if crs !=None:
                course = CourseMaster.objects.filter(id = crs).first()
                course_name = course.name

                return course_name
            else:
                return "Not Allocated"
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_course_code(self,obj):
        try:
            crs = obj.course_allocated_id
            if crs !=None:
                course = CourseMaster.objects.filter(id = crs).first()
                course_code = course.code

                return course_code
            else:
                return "NA"
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_student_count(self,obj):
        try:
            crs = obj.course_allocated_id
            yrid = obj.academic_year_id
            tchr = obj.teacher
            sem = obj.semester.id
            colgtcr_prgcrs = CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm__college_teacher__teacher = tchr, teacher_prgm__college_programm__programme = obj.programme, academic_year__id = yrid, colg_batch_cors__prgm_cors_sem__course__id = crs).first()
            stud_count = None
            prg_type = colgtcr_prgcrs.teacher_prgm.college_programm.programme.programme_type.id
            clg = colgtcr_prgcrs.teacher_prgm.college_programm.college_department.college
            clg_prgm = colgtcr_prgcrs.teacher_prgm.college_programm
            if colgtcr_prgcrs:
                if prg_type == FYUGP:
                   colg_btch_sem = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__college_programm__college_department__college = clg, prgm_semester__semester__id = sem).only('id')
                else:
                    colg_btch_sem = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__college_programm = clg_prgm, prgm_semester__semester__id = sem).only('id')
                stud_sems = StudentSemester.objects.filter(colg_batch_prgm_sem__in = colg_btch_sem, status_id__in = [ACTIVE_STATE, PASSED, FAIL]).all()
                stud_sem_crs = StudentSemesterCourse.objects.filter(student_semester__in = stud_sems, prgm_sem_course__course__id = crs).all()

                stud_count = stud_sem_crs.count()
            else:
                stud_count = "NA"

            return stud_count
        
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_cs_status(self,obj):
        try:
            user = User.objects.filter(id = obj.teacher.user.id).first()
            stat = 'No'
            if user.groups.filter(name__in = ['Chief Superintendent']).exists():
                stat = 'Yes'
            else:
                stat = 'No'

            return stat
        
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"
    def get_p_status(self,obj):
        try:
            user = User.objects.filter(id = obj.teacher.user.id).first()
            stat = 'No'
            if user.groups.filter(name__in = ['Principal']).exists():
                stat = 'Yes'
            else:
                stat = 'No'

            return stat
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"
        
class TeacherUpdateDateSerializer(serializers.ModelSerializer):
    academic_year = serializers.SerializerMethodField()
    term_name = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    end_date = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    created_on = serializers.DateTimeField(format="%d-%m-%Y %I:%M:%S %p")

    class Meta:
        model = TeacherProfileUpdatePeriod
        fields = ["id","academic_year_id","academic_year","term_id","term_name","start_date","end_date","status_id","created_by","created_on"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }

    def get_academic_year(self,obj):
        try:
            acad_year = AdmissionYearMaster.objects.filter(id = obj.academic_year_id).first()
            acad = acad_year.academic_year+" ("+str(acad_year.admission_year)+")"

            return acad
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_term_name(self,obj):
        try:
            trm = CourseTermMaster.objects.filter(id = obj.term_id).first()
            term = trm.name+" ("+trm.code+")"

            return term
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_start_date(self,obj):
        try:
            strt_date = obj.start_date
            start_date = dt.strftime(strt_date, '%d/%m/%Y')

            return start_date

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_end_date(self,obj):
        try:
            e_date = obj.end_date
            end_date = dt.strftime(e_date, '%d/%m/%Y')

            return end_date
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_created_by(self,object):
        user=User.objects.filter(id=object.created_by.id).first()
        return user.get_full_name()

class YearlyTransferSerializer(serializers.ModelSerializer):
    year = serializers.SerializerMethodField()
    college_from = serializers.SerializerMethodField()
    college_to = serializers.SerializerMethodField()
    transfer_date = serializers.SerializerMethodField()
    teacher = serializers.SerializerMethodField()

    class Meta:
        model = TeacherTransferRequest
        fields = ["id","year","par_clg_id","tr_clg_id","college_from","college_to","created_on","status_id","transfer_date","teacher_id","teacher"]


    def get_year(self,obj):
        try:
            yr = TeacherTransferRequest.objects.filter(id=obj.id).first()
            yr_date = yr.created_on
            yr_year = yr_date.year

            return yr_year
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_college_from(self,obj):
        try:
            clg = AffiliatedCollege.objects.filter(id = obj.par_clg_id).first()
            if clg != None:
                college_name = clg.name
                college_code = clg.code
            else:
                college_name = "NA"
                college_code = "NA"

            return college_name +" ("+college_code+")"
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_college_to(self,obj):
        try:
            clg = AffiliatedCollege.objects.filter(id = obj.tr_clg_id).first()
            if clg != None:
                college_name = clg.name
                college_code = clg.code
            else:
                college_name = "NA"
                college_code = "NA"

            return college_name +" ("+college_code+")"
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_transfer_date(self,obj):
        try:
            tr_date = obj.created_on
            dat = tr_date.date()
            transfer_date = dt.strftime(dat, '%d/%m/%Y')

            return transfer_date

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_teacher(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id=obj.teacher_id).first()
            user_id = teacher.user_id
            user=User.objects.filter(id=user_id).first()
            return user.get_full_name()
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"

class TeacherIndexSerializer(serializers.ModelSerializer):
    last_update = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    department = serializers.SerializerMethodField()
    college = serializers.SerializerMethodField()
    last_update_status = serializers.SerializerMethodField()

    class Meta:
        model = CollegeTeacher
        fields = ["id","created_on", "created_by", "updated_on", "last_update", "teacher_id","department","college","last_update_status","status_id"]

    def get_last_update(self,obj):
        try:
            tcr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            if tcr_index is not None:
                update_on = tcr_index.updated_on
                if update_on != None:
                    update_date = update_on.date()
                else:
                    update_date = tcr_index.created_on.date()

            else:
                update_on = obj.updated_on
                if update_on is not None:
                    update_date = update_on.date()
                else:
                    update_date = obj.created_on.date()

            last_update = dt.strftime(update_date, '%d/%m/%Y')
                
            return last_update
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_created_by(self,obj):
        user=User.objects.filter(id=obj.teacher.user.id).first()
        return user.get_full_name()
    
    def get_department(self,obj):
        try:
            department = obj.department
            if department is not None:
                return department.title
            else:
                return "NA"
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_college(self,obj):
        try:
            college_name = obj.college.name
            college_code = obj.college.code

            return college_name+" ("+college_code+")"

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_last_update_status(self, obj):
        try:
            update_period = self.context.get('update_period')  # Get the update period from context
            if not update_period:
                return "NA"
            
            tcr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            if tcr_index is not None:
                update_on = tcr_index.updated_on
                if update_on is not None:
                    update_date = update_on.date()
                else:
                    update_date = tcr_index.created_on.date()
                if update_period.start_date <= update_date <= update_period.end_date and tcr_index.status_id == ACTIVE_STATE:
                    return "N1"
                elif update_period.start_date <= update_date <= update_period.end_date and tcr_index.status_id == PENDING_STATE:
                    return "N2"
                elif update_period.start_date >update_date:
                    return "N3"
                else:
                    return "NA"
            else:
                update_on = obj.updated_on
                if update_on is not None:
                    update_date = update_on.date()
                else:
                    update_date = obj.created_on.date() #hhh
                if update_period.start_date >update_date:
                    return "N3"
                else:
                    return "NA"

        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"

class StudentExamRegistrationSerializer(serializers.ModelSerializer):
    candidate_code = serializers.SerializerMethodField()
    semester = serializers.SerializerMethodField()
    candidate_name = serializers.SerializerMethodField()
    exam = serializers.SerializerMethodField()
    exam_courses = serializers.SerializerMethodField()
    pass_status = serializers.SerializerMethodField()
    programme = serializers.SerializerMethodField()
    stud_college = serializers.SerializerMethodField()
    university = serializers.SerializerMethodField()
    gender = serializers.SerializerMethodField()
    DOB = serializers.SerializerMethodField()
    programme_code = serializers.SerializerMethodField()
    programme_class = serializers.SerializerMethodField()
    admission_year = serializers.SerializerMethodField()
    exam_total = serializers.SerializerMethodField()
    abc_id = serializers.SerializerMethodField()

    class Meta:
        model = ExamRegistration
        fields = ["candidate_code", "semester", "candidate_name", "exam", "exam_courses", "pass_status","programme","stud_college","university","gender","DOB","programme_code","programme_class", "admission_year", "exam_total","abc_id"]

    def get_candidate_code(self, obj):
        try:
            stud_sem = StudentSemester.objects.filter(id = obj.student_semester.id).first()
            candidate_code = stud_sem.student_details.candidate_code

            return candidate_code
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_semester(self,obj):
        try:
            stud_sem = StudentSemester.objects.filter(id = obj.student_semester.id).first()
            semester = stud_sem.colg_batch_prgm_sem.prgm_semester.semester.title

            return semester
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_candidate_name(self,obj):
        exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
        user_id = exam_reg.created_by.id

        user = User.objects.filter(id = user_id).first()

        return user.get_full_name()
    
    def get_exam(self,obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            semester = exam_reg.student_semester.colg_batch_prgm_sem.prgm_semester.semester.pk
            inv = ""
            def int_to_roman(num):
                # Define a mapping of integers to Roman numerals
                val = [
                    1000, 900, 500, 400, 
                    100, 90, 50, 40, 
                    10, 9, 5, 4, 
                    1
                ]
                syms = [
                    "M", "CM", "D", "CD",
                    "C", "XC", "L", "XL",
                    "X", "IX", "V", "IV",
                    "I"
                ]
                roman_numeral = ''
                i = 0
                while num > 0:
                    for _ in range(num // val[i]):
                        roman_numeral += syms[i]
                        num -= val[i]
                    i += 1
                return roman_numeral
            
            sem = int_to_roman(semester)
            
            exam = [{"exam_year":exam_reg.exam.year, "session":exam_reg.exam.year, "exam_month":exam_reg.exam.month, "semester":sem, "division":inv}]
            

            return exam
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_exam_courses(self,obj):
        try:
            program_type = self.context["programme_type_id"]
            type_id = ProgrammeTypeMaster.objects.filter(id = program_type).first()
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            exam_reg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg).all().order_by("student_semester_course__prgm_sem_course__course_num")
            student_crs = [crs.student_semester_course for crs in exam_reg_crs]
            stud_sem = student_crs[0].student_semester
            student_sem_crs = StudentSemesterCourse.objects.filter(student_semester = stud_sem).all().order_by("prgm_sem_course__course_num")
            stud_crs = [crs.id for crs in student_sem_crs]
            prog_cls = exam_reg.student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_class.id
            

            def mark_decryption(encryp_mark):
                """
                Returns decrypted mark
                """

                with open ("pvt_key_me.pem", "r") as privatefile:
                    private_key = privatefile.read()

                f = Fernet(private_key.encode())
                lenth=len(encryp_mark) - 1
                mymark=encryp_mark[2:lenth]
                decrypted_message = f.decrypt((str(mymark).encode()))
                decry_mark = decrypted_message.decode()

                return decry_mark

            course_id = [crs.prgm_sem_course.course.id for crs in student_sem_crs]
            esa_max = CourseParametersProgrammeType.objects.filter(course_parms__id = EXTERNAL_MAX, programme_type = type_id).first()
            ca_max = CourseParametersProgrammeType.objects.filter(course_parms__id = INTERNAL_MAX,programme_type = type_id).first()
            credits = CourseParametersProgrammeType.objects.filter(course_parms__id = CREDITS,programme_type = type_id).first()

            cors_params = []
            if prog_cls == B_TECH:
                for i in course_id:
                    cors = CourseMaster.objects.filter(id = i).first()
                    cors_name = cors.name
                    cors_code = cors.code
                    cors_type = cors.course_type 

                    cors_ca_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                    cors_credits = CourseParamsValue.objects.filter(course_parms_programme_type = credits, course= cors).first()
                    practical_cors_type = CourseTypeMaster.objects.filter(id__in = PRACTICAL_CRS_TYPES).all()
                    stud_sem_cors = StudentSemesterCourse.objects.filter(prgm_sem_course__course_id = i, id__in = stud_crs).first()
                    exam_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg, student_semester_course = stud_sem_cors).first()
                    crs_dfm = DigitalFalseNumber.objects.filter(exam_registration_course = exam_crs).first()
                    
                    dfm_mrk = None
                    prc_mrk = None
                    pr_maximum = None
                    esa_maximum = None
                    cors_esa_max = None
                    pr_esa_max = None
                    pr_marks = None
                    esa_marks = None
                    c_mrks = None
                    c_max = None
                    creds = None
                    if cors_credits:
                        creds = cors_credits.course_parmas_value
                    if cors_type in practical_cors_type:
                        pr_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = esa_max, course= cors).first()
                        if pr_esa_max:
                            pr_maximum = pr_esa_max.course_parmas_value
                        else:
                            pr_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                            if crs_dfm:
                                dfm_mrk = FalseNumberMark.objects.filter(digital_false_no = crs_dfm).first()
                                pr_maximum = pr_esa_max.course_parmas_value
                                if not dfm_mrk:
                                    prc_mrk = PLVFMarkEntry.objects.filter(digital_false_no = crs_dfm).first()
                                    pr_maximum = pr_esa_max.course_parmas_value
                                    if not prc_mrk:
                                        pr_maximum = None
                                        c_max = pr_esa_max.course_parmas_value
                                
                            
                        prc_mrk = FalseNumberMark.objects.filter(digital_false_no = crs_dfm).first()
                        if not prc_mrk:
                            prc_mrk = PLVFMarkEntry.objects.filter(digital_false_no = crs_dfm).first()
                    else:
                        cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = esa_max, course= cors).first()
                        if cors_esa_max:
                            esa_maximum = cors_esa_max.course_parmas_value
                            c_max = cors_ca_max.course_parmas_value
                        else:
                            cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                            if crs_dfm:
                                esa_maximum = cors_esa_max.course_parmas_value
                            else:
                                c_max = cors_esa_max.course_parmas_value
                        dfm_mrk = FalseNumberMark.objects.filter(digital_false_no = crs_dfm).first()
                        
                    int_mrk = StudentSemesterCourseInternalMark.objects.filter(student_semester_course = stud_sem_cors).first()

                    if dfm_mrk:
                        ex_mrks = dfm_mrk.mark
                        esa_marks = mark_decryption(ex_mrks)
                    if int_mrk:
                        c_mrks = int_mrk.internal_mark
                    if prc_mrk:
                        pr_mrks = prc_mrk.mark
                        pr_marks = mark_decryption(pr_mrks)

                    ca_marks = mark_decryption(c_mrks)

                    grade = GradeCard.objects.filter(digital_false_no = crs_dfm).first()
                    if grade:
                        tot_marks=mark_decryption(grade.description)
                        sub_grade = grade.grade
                        grade_points = grade.grade_point
                        credit_points = grade.credit_point
                        if not credit_points:
                            if creds:
                                credit_points = grade_points * int(creds)
                    else:
                        tot_marks = ca_marks
                        sub_grade = None
                        grade_points = None
                        credit_points = None

                    tot_mrks = float(tot_marks)
                    integer_part = int(tot_mrks)
                    fractional_part = str(tot_marks).split('.')[1] if '.' in str(tot_marks) else '0'
                    frct_part = int(fractional_part) 

                    integer_words = num2words(integer_part).capitalize()
                    fractional_words = " ".join([num2words(int(digit)) for digit in fractional_part])

                    if frct_part > 0:
                        tot_marks_in_words = f"{integer_words} point {fractional_words}"
                    else:
                        tot_marks_in_words = integer_words

                    inv = ""

                    cors_params.append({"course_name":cors_name, "course_code":cors_code, "esa_max":inv, "pr_esa_max": inv, "ca_max":inv, "credits":creds, "esa_marks":inv, "pr_marks":inv,"ca_marks":inv, "tot_mrks":inv, "tot_mrks_words":inv, "remarks":inv, "credibility":inv, "sub_grade":sub_grade, "grade_points":grade_points, "credit_points":credit_points})

            else:
                for i in course_id:
                    cors = CourseMaster.objects.filter(id = i).first()
                    cors_name = cors.name
                    cors_code = cors.code
                    cors_type = cors.course_type
                    
                    cors_ca_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                    cors_credits = CourseParamsValue.objects.filter(course_parms_programme_type = credits, course= cors).first()
                    practical_cors_type = CourseTypeMaster.objects.filter(id__in = PRACTICAL_CRS_TYPES).all()
                    stud_sem_cors = StudentSemesterCourse.objects.filter(prgm_sem_course__course_id = i, id__in = stud_crs).first()
                    exam_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg, student_semester_course = stud_sem_cors).first()
                    crs_dfm = DigitalFalseNumber.objects.filter(exam_registration_course = exam_crs).first()
                    dfm_mrk = None
                    prc_mrk = None
                    pr_maximum = None
                    esa_maximum = None
                    cors_esa_max = None
                    pr_esa_max = None
                    pr_marks = None
                    esa_marks = None
                    c_mrks = None
                    creds = None
                    if cors_credits:
                        creds = cors_credits.course_parmas_value
                    if cors_type in practical_cors_type:
                        pr_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = esa_max, course= cors).first()
                        pr_maximum = pr_esa_max.course_parmas_value
                        prc_mrk = FalseNumberMark.objects.filter(digital_false_no = crs_dfm).first()
                        if not prc_mrk:
                            prc_mrk = PLVFMarkEntry.objects.filter(digital_false_no = crs_dfm).first()
                    else:
                        cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = esa_max, course= cors).first()
                        esa_maximum = cors_esa_max.course_parmas_value
                        dfm_mrk = FalseNumberMark.objects.filter(digital_false_no = crs_dfm).first()
                    int_mrk = StudentSemesterCourseInternalMark.objects.filter(student_semester_course = stud_sem_cors).first()

                    if dfm_mrk:
                        ex_mrks = dfm_mrk.mark
                        esa_marks = mark_decryption(ex_mrks)
                    if int_mrk:
                        c_mrks = int_mrk.internal_mark
                        ca_marks = mark_decryption(c_mrks)
                    if prc_mrk:
                        pr_mrks = prc_mrk.mark
                        pr_marks = mark_decryption(pr_mrks)
                    
                    grade = GradeCard.objects.filter(digital_false_no = crs_dfm).first()
                    tot_marks=mark_decryption(grade.description)
                    tot_mrks = float(tot_marks)
                    integer_part = int(tot_mrks)
                    fractional_part = str(tot_marks).split('.')[1]
                    frct_part = int(fractional_part) 
                    sub_grade = grade.grade
                    grade_points = grade.grade_point
                    credit_points = grade.credit_point

                    if not credit_points:
                        credit_points = grade_points * int(cors_credits.course_parmas_value)

                    # Convert each part to words
                    integer_words = num2words(integer_part).capitalize()
                    fractional_words = " ".join([num2words(int(digit)) for digit in fractional_part])

                    # Combine integer and fractional parts
                    if frct_part > 0:
                        tot_marks_in_words = f"{integer_words} point {fractional_words}"
                    else:
                        tot_marks_in_words = integer_words

                    inv = ""
                    
                    cors_params.append({"course_name":cors_name, "course_code":cors_code, "esa_max":inv, "pr_esa_max": inv, "ca_max":inv, "credits":creds, "esa_marks":inv, "pr_marks":inv,"ca_marks":inv, "tot_mrks":tot_marks, "tot_mrks_words":tot_marks_in_words, "remarks":inv, "credibility":inv, "sub_grade":sub_grade, "grade_points":grade_points, "credit_points":credit_points})
            

            courses = unique_everseen(cors_params)

            return courses
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_pass_status(self, obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            stud_sem_status = exam_reg.student_semester.status.id
            status = "FAIL"

            if stud_sem_status == PASSED:
                status = "PASS"
            elif stud_sem_status == FAIL:
                status = "FAIL"
            else:
                status = "UNKNOWN"
            
            return status
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_programme(self, obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            program = exam_reg.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme

            inv = ""

            programme = [{"programme":program.title, "stream_l":inv}]
            
            return programme
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_stud_college(self, obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            colg = exam_reg.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college

            college = colg.name+" ("+colg.code+")"

            return college
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_university(self, obj):
        try:
            univ = UniversityMaster.objects.filter(status_id = ACTIVE_STATE).first()
            org = ""
            university = [{"university":univ.name, "org_name":org}]
            

            return university
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_gender(self, obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            user_id = exam_reg.created_by_id

            user_prof = UserProfiles.objects.filter(user_id=user_id).first()
            gend = user_prof.gender.id

            if gend == 1:
                gender = "M"
            elif gend == 2:
                gender = "F"
            else:
                gender = "T"

            inv = ""
            gen = [{"gender":gender, "f_name":inv, "m_name":inv, "photo":inv, "aadhaar_name":inv}]

            return gen
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_DOB(self,obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            user_id = exam_reg.created_by_id

            user_prof = UserProfiles.objects.filter(user_id=user_id).first()
            dob = user_prof.date_of_birth

            date_of_birth = dt.strftime(dob, '%d-%m-%Y')

            return date_of_birth
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_programme_code(self,obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            program = exam_reg.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme

            programme = program.code
            
            return programme
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"

    def get_programme_class(self,obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            program = exam_reg.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme

            prog_cls = program.programme_class.code
            title = None
            if prog_cls == "106":
                title = "Master of Social Work"
            elif prog_cls == "107":
                title = "Master of Arts"
            elif prog_cls == "108":
                title = "Master of Commerce"
            elif prog_cls == "109":
                title = "Master of Science"
            elif prog_cls == "201":
                title = "Bachelor of Technology"
            elif prog_cls == "202":
                title = "Bachelor of Arts"
            elif prog_cls == "203":
                title = "Bachelor of Commerce"
            elif prog_cls == "204":
                title = "Bachelor of Science"
            elif prog_cls == "205":
                title = "Master of Business Administration"
            elif prog_cls == "306":
                title = "Master of Computer Applications"
            elif prog_cls == "310":
                title = "Master of Technology"
            elif prog_cls == "313":
                title = "Master of Communication and Journalism"
            elif prog_cls == "315":
                title = "Master of Library Science"
            elif prog_cls == "312":
                title = "Master of Library and Information Science"
            elif prog_cls == "305":
                title = "Bachelor of Education"
            elif prog_cls == "309":
                title = "Master of Education"
            elif prog_cls == "311":
                title = "Master of Laws"
            else:
                title = None
            inv= ""

            programme = [{"prg_class":title, "batch":inv, "crs_name_l":inv}]
            
            return programme
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"

    def get_admission_year(self, obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            user = User.objects.filter(id = exam_reg.created_by_id).first()

            candidate_code = StudentDetail.objects.filter(candidate_code = user.username).first()
            admission_year = candidate_code.admission_year.admission_year

            return admission_year
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_exam_total(self, obj):
        try:
            program_type = self.context["programme_type_id"]
            type_id = ProgrammeTypeMaster.objects.filter(id = program_type).first()
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            exam_reg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg).all().order_by("student_semester_course__prgm_sem_course__course_num")
            course_id = [crs.student_semester_course.prgm_sem_course.course.id for crs in exam_reg_crs]
            credits = CourseParametersProgrammeType.objects.filter(course_parms__id = CREDITS,programme_type = type_id).first()
            esa_max = CourseParametersProgrammeType.objects.filter(course_parms__id = EXTERNAL_MAX, programme_type = type_id).first()
            ca_max = CourseParametersProgrammeType.objects.filter(course_parms__id = INTERNAL_MAX,programme_type = type_id).first()
            student_crs = [crs.student_semester_course.id for crs in exam_reg_crs]
            exam = Examination.objects.filter(id = exam_reg.exam_id).first()
            exam_name = exam.title
            exam_code = exam.code

            prog_cls = exam_reg.student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_class.id

            sgpa = SGPA.objects.filter(exam_reg = exam_reg).first()
            tot_grade = sgpa.grade
            final_cgpa = sgpa.sgpa

            total_credits = 0
            tot_marks = 0
            tot_credit_points = 0
            tot_grade_points = 0

            exam_total = []

            if prog_cls == B_TECH:
                for i in course_id:
                    cors = CourseMaster.objects.filter(id = i).first()
                    cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = esa_max, course= cors).first()
                    cors_ca_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                    cors_credits = CourseParamsValue.objects.filter(course_parms_programme_type = credits,course= cors).first()
                    stud_sem_cors = StudentSemesterCourse.objects.filter(prgm_sem_course__course_id = i, id__in = student_crs).first()
                    exam_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg, student_semester_course = stud_sem_cors).first()
                    es_max = None
                    c_max = None
                    creds = None
                    if cors_esa_max:
                        es_max = cors_esa_max.course_parmas_value
                        if cors_ca_max:
                            c_max = cors_ca_max.course_parmas_value
                        else:
                            c_max = 0
                    else:
                        cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                        es_max = cors_esa_max.course_parmas_value
                        c_max = 0

                    if cors_credits:
                        creds = cors_credits.course_parmas_value
                    else:
                        creds = 0

                    sub_total = int(es_max) + int(c_max)

                    course_credit_value = int(creds)
                    total_credits += course_credit_value
                    tot_marks = None
                    crs_dfm = DigitalFalseNumber.objects.filter(exam_registration_course = exam_crs).first()
                    grade = GradeCard.objects.filter(digital_false_no = crs_dfm).first()

                    grade_points = grade.grade_point
                    credit_points = grade.credit_point

                    if not credit_points:
                        credit_points = grade_points * int(creds)

                    tot_credit_points += float(credit_points)
                    tot_grade_points += float(grade_points)

                    mrk_rec_status = "O"
                    inv = ""
            else:
                for i in course_id:
                    cors = CourseMaster.objects.filter(id = i).first()
                    cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = esa_max, course= cors).first()
                    cors_ca_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                    cors_credits = CourseParamsValue.objects.filter(course_parms_programme_type = credits,course= cors).first()
                    stud_sem_cors = StudentSemesterCourse.objects.filter(prgm_sem_course__course_id = i, id__in = student_crs).first()
                    exam_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = exam_reg, student_semester_course = stud_sem_cors).first()

                    es_max = None
                    c_max = None
                    creds = None
                    if cors_esa_max:
                        es_max = cors_esa_max.course_parmas_value
                        if cors_ca_max:
                            c_max = cors_ca_max.course_parmas_value
                        else:
                            c_max = 0
                    else:
                        cors_esa_max = CourseParamsValue.objects.filter(course_parms_programme_type = ca_max, course= cors).first()
                        es_max = cors_esa_max.course_parmas_value
                        c_max = 0

                    sub_total = int(es_max) + int(c_max)

                    if cors_credits:
                        creds = cors_credits.course_parmas_value
                    else:
                        creds = 0

                    course_credit_value = int(creds)

                    total_credits += course_credit_value
                    tot_marks += sub_total
                    crs_dfm = DigitalFalseNumber.objects.filter(exam_registration_course = exam_crs).first()
                    grade = GradeCard.objects.filter(digital_false_no = crs_dfm).first()

                    grade_points = grade.grade_point
                    credit_points = grade.credit_point

                    if not credit_points:
                        credit_points = grade_points * int(cors_credits.course_parmas_value)

                    tot_credit_points += float(credit_points)
                    tot_grade_points += float(grade_points)

                    mrk_rec_status = "O"
                    inv = ""


            exam_total.append({"tot_marks":tot_marks, "total_credits":total_credits,"tot_grade":tot_grade, "percent":inv, "doi":inv, "exam_type":inv,"tot_mks":inv, "term_type":inv, "totl_grade":inv, "tot_credit_points":tot_credit_points,"tot_grade_points":tot_grade_points, "sgpa":final_cgpa, "mrk_rec_status":mrk_rec_status, "exam_name":exam_name, "exam_code":exam_code, "cgpa":inv})
            
            return exam_total
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_abc_id(self,obj):
        try:
            exam_reg = ExamRegistration.objects.filter(id = obj.id).first()
            stud_det = exam_reg.student_semester.student_details

            abc_id = stud_det.abc_portal_id

            return abc_id
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"

class CollegeDepartmentTeacherListSerializer(serializers.ModelSerializer):
    college_name = serializers.SerializerMethodField()
    college_code = serializers.SerializerMethodField()
    programme_title = serializers.SerializerMethodField()
    teacher_name = serializers.SerializerMethodField()
    teacher_department = serializers.SerializerMethodField()
    teacher_designation = serializers.SerializerMethodField()
    teacher_subcat = serializers.SerializerMethodField()
    teacher_ug = serializers.SerializerMethodField()
    teacher_pg = serializers.SerializerMethodField()
    teacher_oth = serializers.SerializerMethodField()
    teacher_email = serializers.SerializerMethodField()
    teacher_mobile = serializers.SerializerMethodField()
    teacher_camp = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    teacher_joindate = serializers.SerializerMethodField()
    teacher_relievedate = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    cs_status = serializers.SerializerMethodField()
    p_status = serializers.SerializerMethodField()
    
    class Meta:
        model = CollegeTeacher
        fields = ["id","teacher_id","college_name","college_code","programme_title","teacher_name","teacher_department","teacher_designation","teacher_subcat","teacher_ug","teacher_pg","teacher_pg","teacher_oth","teacher_email","teacher_mobile","teacher_camp","course","status","teacher_joindate","teacher_relievedate","cs_status","p_status"]

    def get_college_name(self,obj):
        try:
            college_name = obj.college.name
            return college_name
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_college_code(self,obj):
        try:
            college_code = obj.college.code
            return college_code
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_programme_title(self,obj):
        try:
            prog = []
            prog_name = "NA"
            prog_code = "NA"
            if CollegeTeacherProgramme.objects.filter(college_teacher = obj).exists():
                clgtcr_prg = CollegeTeacherProgramme.objects.filter(college_teacher = obj).all()
                for i in clgtcr_prg:
                    programme = i.college_programm.programme
                    prog_name = programme.name
                    prog_code = programme.code
                    prog.append(prog_code+" - "+prog_name)

            else:
                prog = "NA"
            
            return prog
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_name(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id= obj.teacher_id).first()
            userprofile = UserProfiles.objects.get(user_id=teacher.user.id)

            teacher_name = userprofile.full_name

            return teacher_name
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_department(self,obj):
        try:
            teacher_dept = obj.department.title

            return teacher_dept
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_designation(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id = obj.teacher_id).first()
            tchr_desig = teacher.rank.name

            return tchr_desig
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_subcat(self,obj):
        try:
            tchr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            sub_cat = None
            if tchr_index:
                sub_cat = tchr_index.subject_category.name
            else:
                sub_cat = "NA"

            return sub_cat
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_joindate(self,obj):
        try:
            tchr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            join_date = None
            date = None
            if tchr_index:
                join_date = tchr_index.date_of_join
                date = join_date.strftime('%d/%m/%Y')
            else:
                date = "NA"

            return date
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_relievedate(self,obj):
        try:
            tchr_index = TeacherIndexCardStatus.objects.filter(teacher_id = obj.teacher_id).first()
            relieve_date = None
            date = None
            if tchr_index:
                relieve_date = tchr_index.date_of_relieve
                date = relieve_date.strftime('%d/%m/%Y')
            else:
                date = "NA"

            return date
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"

    def _format_service_experience(self, service_record):
        try:
            years = service_record.service_years if service_record and service_record.service_years else "0"
            months = service_record.service_month if service_record and service_record.service_month else "0"

            # Handle edge cases like empty string or non-digit values
            if not str(months).isdigit():
                months = "0"
            if not str(years).isdigit():
                years = "0"

            months = int(months)
            years = int(years)

            if months < 10:
                return f"{years}.0{months}yrs"
            else:
                return f"{years}.{months}yrs"

        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"
        
    def get_teacher_ug(self, obj):
        service = TeacherServiceHistory.objects.filter(
            teacher_id=obj.teacher_id, programme_group_id=UG_PGM
        ).first()
        return self._format_service_experience(service)

    def get_teacher_pg(self, obj):
        service = TeacherServiceHistory.objects.filter(
            teacher_id=obj.teacher_id, programme_group_id=PG_PGM
        ).first()
        return self._format_service_experience(service)

    def get_teacher_oth(self, obj):
        service = TeacherServiceHistory.objects.filter(
            teacher_id=obj.teacher_id, programme_group_id=OTHER
        ).first()
        return self._format_service_experience(service)
    def get_teacher_email(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id= obj.teacher_id).first()
            teacher_email = teacher.user.email

            return teacher_email
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_mobile(self,obj):
        try:
            teacher = TeacherBase.objects.filter(id= obj.teacher_id).first()
            userprofile = UserProfiles.objects.get(user_id=teacher.user.id)

            teacher_mob = userprofile.mobile_number

            return teacher_mob
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_teacher_camp(self,obj):
        try:
            tchr_camp = TeacherCampPreference.objects.filter(college_teacher__teacher_id = obj.teacher_id).first()
            camp = "NA"
            if tchr_camp:
                camp = tchr_camp.camp.camp_name

            return camp
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"
    def get_course(self,obj):
        try:
            clgtcr_prg = CollegeTeacherProgramme.objects.filter(college_teacher = obj).all()
            acad_yr = self.context.get("academic_year")
            cors = []
            if CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm__in = clgtcr_prg).exists():
                tcr_crs = CollegeProgrammeCourseTeacher.objects.filter(teacher_prgm__in = clgtcr_prg, academic_year = acad_yr).all()
                
                for crs in tcr_crs:
                    cors.append("S"+str(crs.colg_batch_cors.prgm_cors_sem.programme_semester.semester.id)+" - "+crs.colg_batch_cors.prgm_cors_sem.course.code)

                return cors
            else:
                return "Not Allocated"
            
        except Exception as e:
            logger.error(e,exc_info = True)
            return "NA"

    def get_status(self, obj):
        try:
            tcr_id = obj.teacher
            tcr_index = TeacherIndexCardStatus.objects.filter(teacher = tcr_id).first()
            status = "NA"
            if tcr_index:
                if tcr_index.status_id == 1:
                    status = "INDEX COMPLETE"
                else:
                    status = "NOT APPROVED"
            else:
                if obj.status_id == 1:
                    status = "INCOMPLETE"
                else:
                    status = "INACTIVE"
            return status
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"
    
    
    def get_cs_status(self,obj):
        try:
            user = User.objects.filter(id = obj.teacher.user.id).first()
            stat = 'No'
            if user.groups.filter(name__in = ['Chief Superintendent']).exists():
                stat = 'Yes'
            else:
                stat = 'No'

            return stat
        
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"
    def get_p_status(self,obj):
        try:
            user = User.objects.filter(id = obj.teacher.user.id).first()
            stat = 'No'
            if user.groups.filter(name__in = ['Principal']).exists():
                stat = 'Yes'
            else:
                stat = 'No'

            return stat
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"

class OnlineCourseProgrammeTypeSerializer(serializers.ModelSerializer):
 
    id = serializers.IntegerField(
        source="programme.programme_type.id", default=0
    )
    title = serializers.CharField(
        source="programme.programme_type.title", default="NA"
    )
 
    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title")
 
 
class OnlineCourseProgramGroupSerializer(serializers.ModelSerializer):
 
    id = serializers.IntegerField(
        source="programme.programme_group.id", default=0
    )
    title = serializers.CharField(
        source="programme.programme_group.title", default="NA"
    )
 
    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title")
 
class OnlineCourseProgramSerializer(serializers.ModelSerializer):
 
    id = serializers.IntegerField(source="programme.id", default=0)
    title = serializers.CharField(source="programme.title", default="NA")
    code = serializers.CharField(source="programme.code", default="NA")
 
    class Meta:
        model = SubsectionProgramme
        fields = ("id", "title","code")
 
 
class OnlineCourseProgrammeClassSerializer(serializers.ModelSerializer):
 
    class Meta:
        model = ProgrammeClassMaster
        fields = ("id", "title","code")
 
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
 
class OnlineCourseAdmissionYearSerializer(serializers.ModelSerializer):
    admission_year_id = serializers.IntegerField(source="admission_year.id")
    admission_year = serializers.IntegerField(source="admission_year.admission_year")
    academic_year = serializers.CharField(source="admission_year.academic_year")
 
    class Meta:
        model = SchemeSyllabusYear
        fields = ("admission_year_id", "admission_year", "academic_year")
 
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
 
class OnlineCourseListSerializer(serializers.ModelSerializer):
    course_id = serializers.IntegerField(source="id")
    course_name = serializers.CharField(source="name")
    course_code = serializers.CharField(source="code")
    course_title = serializers.CharField(source="title")
    course_type_id = serializers.IntegerField(source="course_type.id")
    course_type_title = serializers.CharField(source="course_type.title")
 
    class Meta:
        model = CourseMaster
        fields = ("course_id", "course_name", "course_code", "course_title", "course_type_id", "course_type_title")
 
        extra_kwargs = {
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
 
class CourseOnlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseOnline
        fields = ("id", "course", "programme", "mark", "credit")
 
        # extra_kwargs = {
        #     'created_on': {'write_only': True},
        #     'updated_on': {'write_only': True},
        #     'created_by': {'write_only': True},
        #     'updated_by': {'write_only': True},
        # }

            

        



        