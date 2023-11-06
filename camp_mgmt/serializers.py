from rest_framework import serializers #importing restfrmaework
from util.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import * 
import base64
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import smart_str, force_str, smart_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.http import JsonResponse
from django.db.models import F
from functools import reduce
from rest_framework.authtoken.models import Token
from cryptography.fernet import Fernet
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.serializers import *


class CamplogindetailSerializer(serializers.ModelSerializer):
    token = serializers.SerializerMethodField()
    isFirstLogin = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    mobile = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    roleid = serializers.SerializerMethodField()
    userid =  serializers.CharField(source='id')

    class Meta:
        model = User
 
        fields = ["userid","username","token","isFirstLogin","image","mobile","email","role","roleid"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }

    def get_role(self,obj):
        try:
            desig_name = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user=obj).last().camp_group.group.name
            return desig_name
        except: 
            return "NA"   

    def get_roleid(self,obj):
        try:
            desig_id = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user=obj).last().camp_group.group.id
            return desig_id
        except: 
            return "NA"  

    def get_token(self,obj):
        user = request=self.context['user']
        token,created = Token.objects.get_or_create(user=user)
        return str(token)


    def get_isFirstLogin (self,obj):
        user = request=self.context['user']
        if user.last_login == None:
            return True
        else :
            return False    

    def get_image(self,obj):
        try:
            user = request=self.context['user']
            image = base64.b64encode(UserProfiles.objects.filter(user =user).first().profile_pic ).decode() 
            return image
        except:
            return 'NA'    

    def get_mobile(self,obj):
        try:
            user = request=self.context['user']
            mobile_number = UserProfiles.objects.filter(user =user).first().mobile_number
            return mobile_number
        except:
            return 'NA'         
   

class CampmobiledetailsSerializer(serializers.ModelSerializer):
    Name = serializers.SerializerMethodField()
    beneficiaryId = serializers.SerializerMethodField()
    designation = serializers.SerializerMethodField()
    designationId = serializers.SerializerMethodField()
    imgUrl = serializers.SerializerMethodField()
    class Meta:
        model = User
 

        fields = ["Name","beneficiaryId","designation","designationId","imgUrl",]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }

    def get_beneficiaryId(self,obj):
        usr_data = TeacherBase.objects.filter(user = obj).values("beneficiary_id").last()

        if usr_data :
            return usr_data.get("beneficiary_id")  
        else:
            return 'NA'


    def get_designation (self,obj):
        try:
            return CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user =obj).first().camp_group.group.name
        except:
            return 'NA'      
 

    def get_designationId (self,obj):
        try:
            return CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user =obj).first().camp_group.id
        except:
            return 'NA'  

    def get_imgUrl(self,obj):
        try:
            image = base64.b64encode(UserProfiles.objects.filter(user =obj).first().profile_pic ).decode() 
            return image
        except:
            return 'NA'    

    def get_Name(self,obj):
        try:
            full_name = UserProfiles.objects.filter(user=obj).first().full_name
            return full_name
        except:
            return 'NA'  




class CampmobileapiSerializer(serializers.ModelSerializer):
    mainCampName = serializers.CharField(source='camp_name')
    campName = serializers.SerializerMethodField()
    courseName = serializers.SerializerMethodField()
    campId = serializers.CharField(source='id')
    address = serializers.SerializerMethodField()
    campOfficer = serializers.SerializerMethodField()
    campOfficerMobileNumber = serializers.SerializerMethodField()
    chairmanMobileNumber = serializers.SerializerMethodField()
    chairman = serializers.SerializerMethodField()
    class Meta:
        model = CampMaster
 
        fields = ["campId","campName","courseName","mainCampName","address","campOfficer","campOfficerMobileNumber","chairman","chairmanMobileNumber"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
    def get_chairmanMobileNumber (self,obj):
        try:
            user = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_schedule__sub_camp__camp=obj,camp_group__group__name=CHAIRMAN).last().camp_user
            mobile_number = UserProfiles.objects.filter(user=user).first().mobile_number
            return mobile_number
        except:
            return 'NA'   


    def get_chairman (self,obj):
        try:

            user = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_schedule__sub_camp__camp=obj,camp_group__group__name=CHAIRMAN).last().camp_user
            full_name = UserProfiles.objects.filter(user=user).first().full_name
            return full_name
        except:
            return 'NA'   
    def get_campOfficerMobileNumber (self,obj):
        try:
            user = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_schedule__sub_camp__camp=obj,camp_group__group__name="Camp Officer").last().camp_user
            mobile_number = UserProfiles.objects.filter(user=user).first().mobile_number
            return mobile_number
        except:
            return 'NA'   


    def get_campOfficer (self,obj):
        try:
            user = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_schedule__sub_camp__camp=obj,camp_group__group__name="Camp Officer").last().camp_user
            full_name = UserProfiles.objects.filter(user=user).first().full_name
            return full_name
        except:
            return 'NA'   


    def get_address (self,obj):
        try:
            return obj.camp_name+" "+obj.camp_landmark
        except:
            return 'NA'   

            
    def get_campName (self,obj):
        try:
            user = request=self.context['user']     
            camp_obj = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user=user).last().camp_schedule.sub_camp.name

            return camp_obj
        except:
            return 'NA'   

    def get_courseName (self,obj):
        try:
            user = request=self.context['user']     
            camp_obj = CampRoleAllocation.objects.filter(status_id=ACTIVE_STATE,camp_user=user).last().camp_course.exam_schedule.programme_semester_course.programme_semester
            crss = ProgrammeCourseSemester.objects.filter(status_id=ACTIVE_STATE,programme_semester=camp_obj).order_by("course_order").values_list("course__title")
            return list(map(lambda course: course[0], crss))
            

        except:
            return 'NA' 

            

   
class CampmobilsheetSerializer(serializers.ModelSerializer):


    totalAllocated = serializers.SerializerMethodField()
    totalrecieved = serializers.SerializerMethodField()
    totalEvaluated = serializers.SerializerMethodField()

    class Meta:
        model = CampMaster
 
        fields = ["totalAllocated","totalrecieved","totalEvaluated"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        
    
        }
    def get_totalAllocated (self,obj):
        try:
            bun_exam = BundleCamp.objects.filter(status__pk__in=[RECEIVED,ALLOCATED,EVALUATED],camp=obj).values("bundle__id").distinct("bundle__id")
            bundlmap_distbtd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=DISTRIBUTED).count()#now filtered with active state , in future status may change 
            bundlmap_rcvd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=RECEIVED).count()#now filtered with active state , in future status may change 
            bundlmap_evaluatd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=EVALUATED).count()#now filtered with active state , in future status may change 
            total_allocted = bundlmap_distbtd + bundlmap_rcvd + bundlmap_evaluatd 
            return total_allocted
        except:
            return 'NA'   


    def get_totalrecieved (self,obj):
        try:
            bun_exam = BundleCamp.objects.filter(status__pk__in=[RECEIVED,ALLOCATED,EVALUATED],camp=obj).values("bundle__id").distinct("bundle__id")
            bundlmap_rcvd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=RECEIVED).count()#now filtered with active state , in future status may change 
            bundlmap_evaluatd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=EVALUATED).count()#now filtered with active state , in future status may change 
            received_count = bundlmap_rcvd + bundlmap_evaluatd 
            return received_count
        except:
            return 'NA'   
    def get_totalEvaluated (self,obj):
        try:
            evaluated_count = ExaminerFalseNumber.objects.filter(camp_rol_allo__camp_schedule__sub_camp__camp=obj,status_id=EVALUATED).count()
            return evaluated_count
        except:
            return 'NA'   






class CampmobilebundleSerialzer(serializers.ModelSerializer):

    asCount = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    qpCode = serializers.SerializerMethodField()
    bundleCode = serializers.SerializerMethodField()
    bundleId = serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    date =  serializers.DateTimeField(source='created_on',format="%d-%m-%Y")
    class Meta:
        model = BundleExaminer


        fields = ["bundleId","bundleCode","qpCode","course","asCount","status","date"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
           
            }
   
    def get_bundleId(self,obj):
        try:
            bundleId = obj.bundle_camp.bundle.id
            return bundleId  
        except:
            return "NA"    


    def get_bundleCode(self,obj):
        try:
            bundleCode = obj.bundle_camp.bundle.bundle_code
            return bundleCode
        except:
            return "NA"   


    def get_qpCode(self,obj):
        try:
            qpCode = obj.bundle_camp.bundle.qp_code
            return qpCode
        except:
            return "NA"   


    def get_course(self,obj):
        try:
            course = obj.bundle_camp.bundle.programme_course_semester.course.title
            return course
        except:
            return "NA" 


    def get_asCount(self,obj):
        try:
            asCount = obj.bundle_camp.bundle.total_count
            return asCount
        except:
            return "NA" 
        
############################################CAMP MOBILE & BUNDLE  details#################################################    

#=================================================qp as distribution starts==============================================================

class CampmobileExaminerFalseNumberSerialzer(serializers.ModelSerializer):


    qpcode = serializers.SerializerMethodField()
    maxMark = serializers.SerializerMethodField()
    statusId = serializers.CharField(source='status.id')
    status = serializers.CharField(source='status.label')
    dfm =  serializers.CharField(source='digital_false_no.false_number')
    dfmId =  serializers.CharField(source='digital_false_no.id')
    class Meta:
        model = ExaminerFalseNumber


        fields = ["dfmId","dfm","status","statusId","maxMark","qpcode"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
           
            }
   
    def get_qpcode(self,obj):
        try:
            qp_code = BundleCandidateMapper.objects.filter(digital_false_no=obj.digital_false_no,status_id=ACTIVE_STATE).last().bundle.qp_code
            return qp_code  
        except:
            return "NA"    


    def get_maxMark(self,obj):
        try:
            course = BundleExaminer.objects.filter(camp_rol_allo__id=obj.camp_rol_allo.id).last().bundle_camp.bundle.programme_course_semester.course
            maxMark = CourseParamsValue.objects.filter(status_id =ACTIVE_STATE,course=course,course_parms_programme_type__course_parms__code=MAX_ESA_COURSE_PARAM_CODE).last().course_parmas_value
            return maxMark
        except:
            return "NA"   

#=================================================qp as distribution ends==============================================================

  
#=================================================qp code fetch camp  starts===========================================================


class CampmobileQuestionPaperSerialzer(serializers.ModelSerializer):
    qpCode =  serializers.CharField(source='qp_code')
    qpCodeId =  serializers.CharField(source='id')

    class Meta:
        model = QuestionPaper
 
        fields = ["qpCode","qpCodeId"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }

#=================================================qp code fetch camp ends===========================================================


#=================================================examiner fetch camp starts=========================================================
class CampmobileexaminerfetchSerialzer(serializers.ModelSerializer):


    beneficiaryId = serializers.SerializerMethodField()
    examinerName = serializers.SerializerMethodField()
    examinerId = serializers.CharField(source='camp_rol_allo.id')
    class Meta:
        model = BundleExaminer


        fields = ["examinerName","examinerId","beneficiaryId"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
           
            }
   
    def get_examinerName(self,obj):
        try:
            usr_data = UserProfiles.objects.filter(user = obj.camp_rol_allo.camp_user).last().full_name  
            return usr_data  
        except:
            return "NA"   
        
    def get_beneficiaryId(self,obj):
        try:
            usr_data = TeacherBase.objects.filter(user = obj.camp_rol_allo.camp_user).last().beneficiary_id
            return usr_data
        except:
            return "NA"   


#=================================================examiner fetch camp ends===========================================================


#=================================================camp evaluation report  starts===========================================================
class CampmobevaluationreportSerialzer(serializers.ModelSerializer):


    beneficiaryId = serializers.SerializerMethodField()
    examinerName = serializers.SerializerMethodField()
    examinerId = serializers.CharField(source='camp_rol_allo.id')
    courseName = serializers.CharField(source='bundle_camp.bundle.programme_course_semester.course.title')
    qpCode = serializers.CharField(source='bundle_camp.bundle.qp_code')
    allocatedAnswerSheets = serializers.SerializerMethodField()
    evaluatedAnswersheets = serializers.SerializerMethodField()
    returedAnswersheets = serializers.SerializerMethodField()
    class Meta:
        model = BundleExaminer


        fields = ["examinerName","examinerId","beneficiaryId","courseName","qpCode","allocatedAnswerSheets","evaluatedAnswersheets","returedAnswersheets"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
           
            }
   
    def get_examinerName(self,obj):
        try:
            usr_data = UserProfiles.objects.filter(user = obj.camp_rol_allo.camp_user).last().full_name  
            return usr_data  
        except:
            return "NA"   
        
    def get_beneficiaryId(self,obj):
        try:
            usr_data = TeacherBase.objects.filter(user = obj.camp_rol_allo.camp_user).last().beneficiary_id
            return usr_data
        except:
            return "NA"   

    def get_allocatedAnswerSheets(self,obj):
        try:
            qp_code = self.context['qp_code']
            bun_exam = BundleExaminer.objects.filter(id=obj.id,bundle_camp__bundle__qp_code=qp_code,status__id__in=[ALLOCATED,RECEIVED,EVALUATED]).values("bundle_camp__bundle__id").distinct("bundle_camp__bundle__id")
            bundlmap_distbtd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=DISTRIBUTED).count()#now filtered with active state , in future status may change 
            bundlmap_rcvd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=RECEIVED).count()#now filtered with active state , in future status may change 
            bundlmap_evaluatd  = BundleCandidateMapper.objects.filter(bundle__pk__in=bun_exam,status_id=ACTIVE_STATE,bundle__status_id=EVALUATED).count()#now filtered with active state , in future status may change 

            total_allocted = bundlmap_distbtd + bundlmap_rcvd + bundlmap_evaluatd 

            return total_allocted
        except:
            return "NA"     

    def get_evaluatedAnswersheets(self,obj):
        try:
            received_count = ExaminerFalseNumber.objects.filter(status__pk__in=[EVALUATED],camp_rol_allo=obj.camp_rol_allo).count()
            return received_count
        except:
            return "NA"       

    def get_returedAnswersheets(self,obj):
        try:
            retured_count = BundleReturnStatement.objects.filter(status__pk__in=[EVALUATED],bundle_examiner=obj).last().no_of_as_return
            return retured_count
        except:
            return "NA"                     


#=================================================camp evaluation report  ends===========================================================


class  ProgrammeSemesterExamSerializers(serializers.ModelSerializer):

    exam_title =serializers.CharField(source='exam.title')
    exam_id =serializers.CharField(source='exam.id')
    
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields=["exam_id","exam_title",]

    extra_kwargs = {
    'created_on': {'write_only': True},
    'updated_on': {'write_only': True},
    'created_by': {'write_only': True},
    'updated_by': {'write_only': True},

    }

class  ProgrammeSemesterExamCenterSerializers(serializers.ModelSerializer):

    exam_id =serializers.CharField(source='exam.id')
    college_name =serializers.CharField(source='exam_center.College.name')
    college_code =serializers.CharField(source='exam_center.College.code')
    college_id =serializers.CharField(source='exam_center.id')
    clg_id =serializers.CharField(source='exam_center.College.id')
    class Meta:
        model = ExaminationCenterExamMapping
        fields=["exam_id","college_name","college_id","college_code","clg_id"]

    extra_kwargs = {
    'created_on': {'write_only': True},
    'updated_on': {'write_only': True},
    'created_by': {'write_only': True},
    'updated_by': {'write_only': True},

    }

class CollegeTeacherExaminer(serializers.ModelSerializer):
    teacher_id= serializers.CharField(source='teacher.user.id')
    full_name_data=serializers.SerializerMethodField()
    class Meta:
        model=CollegeTeacher
        fields=['teacher_id','full_name_data']

    def get_full_name_data(self, obj):
        return obj.teacher.user.first_name + " " + obj.teacher.user.last_name

class CourseTypeSerializer(serializers.ModelSerializer):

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
class ExaminationScheduleCourseSerializerNew(serializers.ModelSerializer):
    course_id=serializers.CharField(source='programme_semester_course.course.id',default='NA')
    course_name=serializers.CharField(source='programme_semester_course.course.name',default='NA')
    course_code=serializers.CharField(source='programme_semester_course.course.code',default='NA')
    prgm_id = serializers.CharField(source='programme_semester_course.programme_semester.programme.id',default='NA')
    prgm_name = serializers.CharField(source='programme_semester_course.programme_semester.programme.name',default='NA')
    prgm_code = serializers.CharField(source='programme_semester_course.programme_semester.programme.code',default='NA')
    cors_type = serializers.CharField(source='programme_semester_course.course.course_type.title',default='NA')
    exm_code = serializers.CharField(source='exam.code',default='NA')

    class Meta:
        model = ExaminationSchedule

        fields = ["id","course_id","course_name","course_code","prgm_id","prgm_name","prgm_code","cors_type","exm_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
class CampScheduleCourseSerializerNew(serializers.ModelSerializer):
    course_id=serializers.CharField(source='exam_schedule.programme_semester_course.course.id',default='NA')
    course_name=serializers.CharField(source='exam_schedule.programme_semester_course.course.name',default='NA')
    course_code=serializers.CharField(source='exam_schedule.programme_semester_course.course.code',default='NA')
    prgm_id = serializers.CharField(source='exam_schedule.programme_semester_course.programme_semester.programme.id',default='NA')
    prgm_name = serializers.CharField(source='exam_schedule.programme_semester_course.programme_semester.programme.name',default='NA')
    prgm_code = serializers.CharField(source='exam_schedule.programme_semester_course.programme_semester.programme.code',default='NA')
    cors_type = serializers.CharField(source='exam_schedule.programme_semester_course.course.course_type.title',default='NA')
    exm_code = serializers.CharField(source='exam_schedule.exam.code',default='NA')
    
    class Meta:
        model = CampScheduleCourse

        fields = ["id","status","course_id","course_name","course_code","prgm_id","prgm_name","prgm_code","cors_type","exm_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    
class SemesterSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = SemesterMaster

        fields = ["id","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

class ProgrameCourseSemesterSerializer(serializers.ModelSerializer):
    
    course_name=serializers.CharField(source="course.name")
    course_id=serializers.CharField(source="course.id") 
    course_code=serializers.CharField(source="course.code")
    course_type=serializers.CharField(source="course.course_type.title")
    course_type_id=serializers.CharField(source="course.course_type.id")
    class Meta:
        model = ProgrammeCourseSemester
 
      
        fields = ["course_name","course_code","course_type","course_type_id","course_id"]
 
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
   }
class ExamProgrammeSemesterSerializer(serializers.ModelSerializer):
    programme_id=serializers.CharField(source="programme_semester.programme.id")
    programme=serializers.CharField(source="programme_semester.programme.title")
    programme_code=serializers.CharField(source="programme_semester.programme.code")
    exam_code=serializers.CharField(source="exam.code")
    # course_name=serializers.CharField(source="programme_semester.course_list.name")
    # course_code=serializers.CharField(source="programme_semester.course_list.code")
    # course_type=serializers.CharField(source="programme_semester.course_list.course_type.title")
    course_name=serializers.SerializerMethodField()
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["programme","programme_id","programme_code","exam_code","course_name"]        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_course_name(self, obj):
        camp_schdl_id=self.context['camp_schdl_id']
        prgm_sem_cors=ProgrammeCourseSemester.objects.filter(programme_semester_id = obj.programme_semester).all()
        # cors_id=[]
        # for i in prgm_sem_cors:

        #     cors_id.append(i.course.id)
        # cmp_course=CampScheduleCourse.objects.filter(~Q(exam_schedule__programme_semester_course__course_id__in=cors_id),camp_schedule_id=camp_schdl_id)
        # cmp_courseid=[]
        # for i in cmp_course:
        #     cmp_courseid.append(i.exam_schedule.programme_semester_course.course_id)
        # if cmp_course:
        #     prgm_sem_cors=ProgrammeCourseSemester.objects.filter(course_id__in=cmp_courseid).all()

        course = ProgrameCourseSemesterSerializer(prgm_sem_cors,many=True).data

        return course
            # return i.course.name+"("+i.course.name+")"


class CampRoleAllocationChairmanSerializer(serializers.ModelSerializer):
    camp_user=serializers.CharField(source="camp_user.user.id")
    username=serializers.CharField(source="camp_user.user.first_name")
    camp_schedule=serializers.CharField(source="camp_schedule.camp_display_name")
    programmename=serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.programme_semester.programme.name")
    programmecode=serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.programme_semester.programme.code")
    coursename=serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.course.title")
    coursecode=serializers.CharField(source="camp_course.exam_schedule.programme_semester_course.course.code")
    class Meta:
        model = CampRoleAllocation
 
        fields = ["id","camp_user","username","camp_schedule","programmename","programmecode","coursename","coursecode","status"]
       
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }
class CollegeDeprtmantSerializer(serializers.ModelSerializer):
    college_id=serializers.CharField(source="college.id")   
    department_id=serializers.CharField(source="department.id") 
    department_title=serializers.CharField(source="department.title")
    department_code=serializers.CharField(source="department.code")
    class Meta:
        model=CollegeDepartment
        fields=["id","college_id","department_id","department_title","department_code"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 
class CollegeDeprtmantAllSerializer(serializers.ModelSerializer):
    department_id=serializers.CharField(source="id") 
    department_title=serializers.CharField(source="title")
    department_code=serializers.CharField(source="code")
    class Meta:
        model=UniversityDepartmentMaster
        fields=["department_id","department_title","department_code"]   

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 
class CollegeDeprtmantTeacherSerializer(serializers.ModelSerializer):
      
    full_name = serializers.SerializerMethodField()
    college =serializers.SerializerMethodField()
    mobile =serializers.SerializerMethodField()
    email =serializers.SerializerMethodField()
    user_id=serializers.CharField(source="user.id")
    class Meta:
        model = TeacherBase
        fields = ['id','full_name','college','mobile','email','user_id']

    extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

    }

    def get_full_name(self, obj):
        try:
            # print(obj)
            full_name = UserProfiles.objects.filter(user=obj.user_id).first().user.first_name
            return  full_name
        except Exception as e:
            return obj.user.username

    def get_mobile(self, obj):
        mobile = UserProfiles.objects.filter(user=obj.user_id).first().mobile_number
        return  mobile
    def get_email(self, obj):
        email = UserProfiles.objects.filter(user=obj.user_id).first().user.email
        return  email
    def get_college(self, obj):
        try:
            college = CollegeTeacher.objects.filter(
                teacher_id = obj.id,
                status_id=ACTIVE_STATE
            ).first()
            
            return college.college.name + '(' + college.college.code + ')'
        except Exception as e:
            return 'N.A'