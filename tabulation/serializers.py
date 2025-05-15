from rest_framework import serializers #importing restfrmaework
from util.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import *  
import base64
import json
import datetime
from datetime import datetime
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
from django.db.models import Q


class ProgrammeClassSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeClassMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
class ProgrammeGroupSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeGroupMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }
class ProgrammeTypeMasterSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeTypeMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

class ProgrammeMasterSerializer(serializers.ModelSerializer):
    programme_class=serializers.CharField(source='programme_class.title')
    programme_type=serializers.CharField(source='programme_type.title')
    programme_group=serializers.CharField(source='programme_group.title')
    status=serializers.CharField(source='status.label')

    class Meta:
        model = Programme
        fields = ['id','title','code','programme_class','programme_type','programme_group','status']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }



class UniversityRegulationSchemeProgrammeSerializer(serializers.ModelSerializer):
    scheme_name=serializers.CharField(source='scheme.title')
    scheme_id=serializers.CharField(source='scheme.id')

    class Meta:
        model = UniversityRegulationSchemeProgramme
        fields = ['id','scheme_name','scheme_id']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

class EvaluationTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = EvaluationType
        fields = ['id','name','code']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
class CourseTypeMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseTypeMaster
        fields = ['id','title','code']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
class ExaminationScheduleTabulationSerailizer(serializers.ModelSerializer):
    exam_name=serializers.SerializerMethodField()
    exam_code=serializers.CharField(source='exam.code')
    course=serializers.SerializerMethodField()
    course_id=serializers.SerializerMethodField()
    class Meta:
        model = ExaminationSchedule
        fields = ['id','course','exam_name','exam_code','course_id']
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

    def get_course(self,obj):
        try:
            course = CourseMaster.objects.filter(id=obj.programme_semester_course.course.id).first()
            return course.title
        except:
            return "NA"
    def get_course_id(self,obj):
        try:
            course = CourseMaster.objects.filter(id=obj.programme_semester_course.course.id).first()
            return course.id
        except:
            return "NA"

class ModerationExamAdmissionYearSerializer(serializers.ModelSerializer):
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


class ModerationExamProgrammeSemesterSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source="programme_semester.programme.name")
    programme_code=serializers.CharField(source="programme_semester.programme.code")
    programme_class=serializers.CharField(source="programme_semester.programme.programme_class.title")
    programme_class_code=serializers.CharField(source="programme_semester.programme.programme_class.code")
    programme_id=serializers.CharField(source="programme_semester.programme.id")
    semester=serializers.CharField(source="programme_semester.semester.title")
    semester_id=serializers.CharField(source="programme_semester.semester.id")
    programme_sem_id=serializers.CharField(source="programme_semester.id")
    scheme_title=serializers.CharField(source="scheme.title")
    exam_title=serializers.CharField(source="exam.title")
    exam_type = serializers.CharField(source="exam.exam_type.name")
    admission_yr=serializers.SerializerMethodField()
    month=serializers.SerializerMethodField()
    year=serializers.SerializerMethodField()
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields = ["scheme","exam_type","scheme_title","exam_title","semester","semester_id","programme","programme_id","id","programme_sem_id","admission_yr","month","year","programme_code","programme_class","programme_class_code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_admission_yr(self,object):
        exm_admi_yr=ExaminationAdmissionYear.objects.filter(exam=object.exam_id)
        exm_purpo_serial=ModerationExamAdmissionYearSerializer(exm_admi_yr,many=True)
        return exm_purpo_serial.data
    def get_month(self,object):
        return object.exam.month

    def get_year(self,object):
        return object.exam.year

class ModerationProgrammeCourseSemester(serializers.ModelSerializer):
    prgm_course_sem_id =serializers.CharField(source='id')
    course_id = serializers.CharField(source='course.id')
    course_name = serializers.SerializerMethodField()
    course_type_code = serializers.CharField(source='course.course_type.code')
    class Meta:
        model=ProgrammeCourseSemester

        fields=["prgm_course_sem_id","course_id","course_name","course_type_code"]
        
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
    

class ModerationSemesterwiseCourseSerializer(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')
    prgm_id = serializers.CharField(source='programme.id')
    # sem_code=serializers.CharField(source='semester.code')
    # prgm_cours=ProgrammeCourseSemesterNew(many=True)
    # course_list=CourseSerializer(many=True)
    prgm_course_order = serializers.SerializerMethodField()  
    
    class Meta:
        model = ProgrammeSemester

        fields = ["id","sem_id","prgm_id","sem_title","prgm_course_order"]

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
        prgm_course_order_serl = ModerationProgrammeCourseSemester(prgm_sem_cour_final,many=True)

        return prgm_course_order_serl.data

class ModerationEffectExamProgrammeSemesterSerializer(serializers.ModelSerializer):
    exam_id=serializers.CharField(source="exam.id")
    exam_title=serializers.CharField(source="exam.title")  
    exam_code=serializers.CharField(source="exam.code")    
    programme=serializers.CharField(source="programme_semester.programme.name")
    programme_id=serializers.CharField(source="programme_semester.programme.id")
    semester=serializers.CharField(source="programme_semester.semester.title")
    semester_id=serializers.CharField(source="programme_semester.semester.id") 
    scheme_id=serializers.CharField(source="scheme.id")   
    scheme_title=serializers.CharField(source="scheme.title")
    
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields = ["exam_id","exam_title","scheme_id","scheme_title","semester","semester_id","programme","programme_id","exam_code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    
class ModerationDefinitionSerializer(serializers.ModelSerializer):
    moderation_id= serializers.CharField(source="id")
    moderation_status=serializers.SerializerMethodField()
    exam_details = serializers.SerializerMethodField()
    
    class Meta:
        model = ModerationDefinition
        fields = ["moderation_id","moderation_status","exam_details"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_exam_details(self,object):
        scheme=ExamProgrammeSemesterMapping.objects.filter(exam=object.exam_id)
        scheme_seri=ModerationEffectExamProgrammeSemesterSerializer(scheme,many=True)
        return scheme_seri.data
    def get_moderation_status(self,obj):
        moderation_status=ModerationStatus.objects.filter(moderation_definition=obj).first()
        if moderation_status!=None:
            return moderation_status.status.label
        else:
            return obj.status.label


class ModerationEffectExamSerializer(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')
    prgm_id = serializers.CharField(source='programme.id')
    prgm_name = serializers.CharField(source='programme.title')
    moderation_details = serializers.SerializerMethodField()
    
    class Meta:
        model = ProgrammeSemester

        fields = ["id","sem_id","sem_title","prgm_id","prgm_name","moderation_details"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_moderation_details(self,object):
        exam_ids=[]
        exam_prgm_sem =ExamProgrammeSemesterMapping.objects.filter(programme_semester=object.id)
        for exams in exam_prgm_sem:
            exam_id= exams.exam.id
            exam_ids.append(exam_id)
        exams = ModerationDefinition.objects.filter(exam__in=exam_ids,status__label="GRANTED")
        exam_seri=ModerationDefinitionSerializer(exams,many=True)
        return exam_seri.data
    

    ###############Moderatin list Serializer ###################


def mark_decrypt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key=privatefile.read()
    f=Fernet(private_key.encode())
    decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()
    return decrypted_mark

class MooderationCourserializer(serializers.ModelSerializer):


    programme=serializers.CharField(source='programme_course_semester.programme_semester.programme.name')
    exmcode=serializers.SerializerMethodField()
    ide=serializers.SerializerMethodField()
    moderation_name=serializers.SerializerMethodField()
    statuslist = serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    semester=serializers.CharField(source='programme_course_semester.programme_semester.semester.title')
    class Meta:
        model=ModerationCourseMapper

        fields =['ide','programme','exmcode','moderation_name','semester','status','statuslist']
    
        extra_kwargs ={
                'created_on': {'write_only': True},
                'updated_on': {'write_only': True},
                'created_by': {'write_only': True},
                'updated_by': {'write_only': True},

            }
    
    def get_statuslist(self,obj):

        core=obj.moderation_definition
        
        next_status =State.objects.get(id=core.status_id)  
        # exm_prgm_scheme = ExamProgrammeSemesterMapping.objects.get(exam = obj.moderation_definition.exam).scheme.title
        return next_status.label
    def get_ide(self,obj):
        cours_code=obj.moderation_definition
        
        return cours_code.id
    def get_exmcode(self,obj):
        cours_code=obj.moderation_definition.exam
      
        
        return cours_code.code
    def get_moderation_name(self,obj):
        cours_code=obj.moderation_definition
      
        
        return cours_code.name
    
class MooderationViewserializer(serializers.ModelSerializer):


    programme=serializers.CharField(source='programme_course_semester.programme_semester.programme.name')
    exmcode=serializers.SerializerMethodField()
    exam=serializers.SerializerMethodField()
    moderation_name=serializers.SerializerMethodField()
    
    ide=serializers.SerializerMethodField()
    scheme=serializers.SerializerMethodField()
    academic_year=serializers.SerializerMethodField()
    monthandyear=serializers.SerializerMethodField()
    
    
    status = serializers.SerializerMethodField()
    semester=serializers.CharField(source='programme_course_semester.programme_semester.semester.title')
    class Meta:
        model=ModerationCourseMapper

        # fields =['id','programme','exmcode','moderation_name','semester','status','exam','moderation_code','scheme','academic_year']
        fields =['ide','programme','exmcode','moderation_name','semester','status','exam','scheme','academic_year','monthandyear']
    
        extra_kwargs ={
                'created_on': {'write_only': True},
                'updated_on': {'write_only': True},
                'created_by': {'write_only': True},
                'updated_by': {'write_only': True},

            }

    def get_status(self,obj):

        core=obj.moderation_definition
      
        
        next_status =State.objects.get(id=core.status_id) 
       
        
        # exm_prgm_scheme = ExamProgrammeSemesterMapping.objects.get(exam = obj.moderation_definition.exam).scheme.title
        return next_status.label
    def get_ide(self,obj):
        cours_code=obj.moderation_definition
        
        return cours_code.id
    
    def get_scheme(self,obj):
        
        
        exm_prgm_scheme = ExamProgrammeSemesterMapping.objects.get(exam = obj.moderation_definition.exam).scheme.title
        return  exm_prgm_scheme

    def get_monthandyear(self,obj):
        month=obj.moderation_definition.exam.month
        year="-"+str(obj.moderation_definition.exam.year)
        stre=str(month)+year
      
        
        return stre
    def get_exmcode(self,obj):
        cours_code=obj.moderation_definition.exam
      
        
        return cours_code.code
    def get_exam(self,obj):
        cours_code=obj.moderation_definition.exam
      
        
        return cours_code.title
    def get_academic_year(self,obj):

        try:
            cours_code=obj.moderation_definition.exam.id
            year=ExaminationAdmissionYear.objects.get(exam_id=int(cours_code))
            
            return  year.admission_year.admission_year


        except:
            return "--"
    def get_moderation_name(self,obj):
        cours_code=obj.moderation_definition
      
        
        return cours_code.name
   


class MooderationCoureLevelserializer(serializers.ModelSerializer):


    course=serializers.CharField(source='programme_course_semester.course.name')
    subjectmark=serializers.SerializerMethodField()
    commonmark=serializers.SerializerMethodField()
    boolianboth=serializers.SerializerMethodField()
    booliancommon=serializers.SerializerMethodField()
    class Meta:
        model=ModerationCourseMapper

        fields =['id','subjectmark','commonmark','boolianboth','booliancommon','course']
    
        extra_kwargs ={
                'created_on': {'write_only': True},
                'updated_on': {'write_only': True},
                'created_by': {'write_only': True},
                'updated_by': {'write_only': True},

            }

    def get_boolianboth(self,obj):
      
        try:
          
            cours_code=obj.id
            typee=ModerationCourseMarkRule.objects.filter(moderation_course_id=int(cours_code))
            both=typee.first()
            return both.is_both_applicable
        except:
            return "--"
    def get_booliancommon(self,obj):
       
        try:
            cours_code=obj.id
            typee=ModerationCourseMarkRule.objects.filter(moderation_course_id=int(cours_code))
            comon=typee.first()
            return comon.is_common
        except:
            return "--"

    def get_subjectmark(self,obj):
  
        try:
            cours_code=obj.id
            typee=ModerationTypeMaster.objects.get(name=SUBJECT_MODERATION)
           
        
            
            mdcorusemark=ModerationCourseMark.objects.filter(moderation_course_id=int(obj.id),moderation_type_id=int(typee.id)).first()
           
       

            mark=mark_decrypt(mdcorusemark.max_mark )
            return mark
        except:
            return "--"
    

    def get_commonmark(self,obj):
        
        try:
            cours_code=obj.id
         
            typee=ModerationTypeMaster.objects.get(name=COMMON_MODERATION)
           

        
            
            mdcorusemark=ModerationCourseMark.objects.filter(moderation_course_id=int(obj.id),moderation_type_id=int(typee.id)).first()
 
            mark=mark_decrypt(mdcorusemark.max_mark)
            return mark    
        except:
            return "--"



class ModeationDefenitonstautsSerializer(serializers.ModelSerializer):

    status=serializers.CharField(source = 'status.label')


      
    class Meta:
        model =  ModerationDefinition
        fields = ['id','status']
        
        

class ModeationDefenitonHistorySerializer(serializers.ModelSerializer):
   
    
    updated_on = serializers.DateTimeField(format="%Y-%m-%d ")
    created_by = serializers.CharField(source='created_by.username')
    updated_by_id=serializers.SerializerMethodField()
   
    
    class Meta:
        model =   HistoricalModerationDefinition
        fields = ['id','updated_on','created_by','updated_by_id',"comments"]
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

class ModerationStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = ModerationStatus

        
        fields = ["id","code","status"]


        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }


class ModerationCourseMapperserializer(serializers.ModelSerializer):
    course = serializers.CharField(source='programme_course_semester.course.code')
    prgmcode = serializers.CharField(source='programme_course_semester.programme_semester.programme.code')
    prgmname = serializers.CharField(source='programme_course_semester.programme_semester.programme.name')
    prgmsem = serializers.CharField(source='programme_course_semester.programme_semester.semester.title')


    class Meta:
        model = ModerationCourseMapper

        fields = ["prgmcode","course","prgmname","prgmsem"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }



class Moddefinitionserialzier(serializers.ModelSerializer):
    exam_code = serializers.CharField(source='exam.code')
    course_mapper = ModerationCourseMapperserializer(many=True)
    moderation_status = ModerationStatusSerializer(many=True)
    exam_scheme = serializers.SerializerMethodField()


    class Meta:
        model = ModerationDefinition

        fields = ["id","name","exam_code","exam","course_mapper","moderation_status","exam_scheme"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_exam_scheme(self,object):
            exam_prgm_sem =ExamProgrammeSemesterMapping.objects.filter(exam=object.exam)
            for schemes in exam_prgm_sem:
                schem_id= schemes.scheme.name
            return schem_id

class ProgmTypeSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeTypeMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

class ProgmGrupSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeGroupMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }


class ProgmClassSerializer(serializers.ModelSerializer):
    class Meta :
    
        model = ProgrammeClassMaster

        fields = ["id","title","code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }


class ProgmMasterSerializer(serializers.ModelSerializer):
    programme_class=serializers.CharField(source='programme_class.title')
    programme_type=serializers.CharField(source='programme_type.title')
    programme_group=serializers.CharField(source='programme_group.title')
    status=serializers.CharField(source='status.label')

    class Meta:
        model = Programme
        fields = ['id','title','code','programme_class','programme_type','programme_group','status']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


class DefinitionSerialzier(serializers.ModelSerializer):
    exam_code = serializers.CharField(source='exam.code')
    course_mapper = ModerationCourseMapperserializer(many=True)
    exam_scheme = serializers.SerializerMethodField()


    class Meta:
        model = ModerationDefinition

        fields = ["id","name","exam_code","exam","course_mapper","exam_scheme"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_exam_scheme(self,object):
            exam_prgm_sem =ExamProgrammeSemesterMapping.objects.filter(exam=object.exam)
            for schemes in exam_prgm_sem:
                schem_id= schemes.scheme.name
            return schem_id


class ExaminationResultGenerationSerializer(serializers.ModelSerializer):
    programme=serializers.SerializerMethodField()
    scheme=serializers.SerializerMethodField()
    semester=serializers.SerializerMethodField()
    mod_status_id=serializers.SerializerMethodField()
    status=serializers.SerializerMethodField()

    class Meta:
        model = Examination

        fields = ["id","code","title","programme","scheme","semester","mod_status_id","status"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_programme(self,obj):
        exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(exam=obj).first()
        return exam_prg_sem.programme_semester.programme.title
    def get_scheme(self,obj):
        exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(exam=obj).first()
        return exam_prg_sem.scheme.title
    def get_semester(self,obj):
        exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(exam=obj).first()
        return exam_prg_sem.programme_semester.semester.title
    def get_mod_status_id(self,obj):
        mod_status=ModerationDefinition.objects.filter(exam=obj).first()
        moderationstatus=ModerationStatus.objects.filter(moderation_definition=mod_status).first()
        if moderationstatus:
            return moderationstatus.id
        else:
            return "NA"
    def get_status(self,obj):
        mod_def=ModerationDefinition.objects.filter(exam=obj).first()
        result_generation=ResultGenerationStatus.objects.filter(exam=obj,status__label="RESULT GENERATED").exists()
        result_generation_inprogess=ResultGenerationStatus.objects.filter(exam=obj,status__label="IN PROGRESS").exists()

        mod_status=ModerationStatus.objects.filter(moderation_definition=mod_def).first()
        if result_generation_inprogess:
            status_label="IN PROGRESS"
        elif result_generation:
            status_label="RESULT GENERATED"
        elif mod_status==None:
            status_label="READY TO GENERATE"
        elif(mod_status.status.label=="MODERATION COMPLETED"):
            status_label="READY TO GENERATE"
        elif(mod_status.status.label=="PENDING"):
            status_label="NOT READY TO GENERATE"
        else:
            status_label="NA"
        return status_label   

#======================= Moderation Status ===================================#

class ModeratonViewserializer(serializers.ModelSerializer):

    programme=serializers.CharField(source='programme_course_semester.programme_semester.programme.name')
    exmcode=serializers.SerializerMethodField()
    exam=serializers.SerializerMethodField()
    moderation_name=serializers.SerializerMethodField()
    
    ide=serializers.SerializerMethodField()
    scheme=serializers.SerializerMethodField()
    academic_year=serializers.SerializerMethodField()
    monthandyear=serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    semester=serializers.CharField(source='programme_course_semester.programme_semester.semester.title')
    class Meta:
        model=ModerationCourseMapper

        # fields =['id','programme','exmcode','moderation_name','semester','status','exam','moderation_code','scheme','academic_year']
        fields =['ide','programme','exmcode','moderation_name','semester','status','exam','scheme','academic_year','monthandyear']
    
        extra_kwargs ={
                'created_on': {'write_only': True},
                'updated_on': {'write_only': True},
                'created_by': {'write_only': True},
                'updated_by': {'write_only': True},

            }

    def get_status(self,obj):

        core=obj.moderation_definition
        next_status =State.objects.get(id=core.status_id) 
        # exm_prgm_scheme = ExamProgrammeSemesterMapping.objects.get(exam = obj.moderation_definition.exam).scheme.title
        return next_status.label
    def get_ide(self,obj):
        cours_code=obj.moderation_definition
        
        return cours_code.id
    
    def get_scheme(self,obj):
        exm_prgm_scheme = ExamProgrammeSemesterMapping.objects.get(exam = obj.moderation_definition.exam).scheme.title
        return  exm_prgm_scheme

    def get_monthandyear(self,obj):
        month=obj.moderation_definition.exam.month
        year="-"+str(obj.moderation_definition.exam.year)
        stre=str(month)+year
        return stre
    def get_exmcode(self,obj):
        cours_code=obj.moderation_definition.exam
      
        
        return cours_code.code
    def get_exam(self,obj):
        cours_code=obj.moderation_definition.exam
      
        
        return cours_code.title
    def get_academic_year(self,obj):

        try:
            cours_code=obj.moderation_definition.exam.id
            year=ExaminationAdmissionYear.objects.get(exam_id=int(cours_code))
            
            return  year.admission_year.admission_year
        except:
            return "--"
    def get_moderation_name(self,obj):
        cours_code=obj.moderation_definition
      
        
        return cours_code.name
   

class ModerationCursLvlserializer(serializers.ModelSerializer):


    course=serializers.CharField(source='programme_course_semester.course.name')
    subjectmark=serializers.SerializerMethodField()
    commonmark=serializers.SerializerMethodField()
    boolianboth=serializers.SerializerMethodField()
    booliancommon=serializers.SerializerMethodField()
    class Meta:
        model=ModerationCourseMapper

        fields =['id','subjectmark','commonmark','boolianboth','booliancommon','course']
    
        extra_kwargs ={
                'created_on': {'write_only': True},
                'updated_on': {'write_only': True},
                'created_by': {'write_only': True},
                'updated_by': {'write_only': True},

            }

    def get_boolianboth(self,obj):
      
        try:
          
            cours_code=obj.id
            typee=ModerationCourseMarkRule.objects.filter(moderation_course_id=int(cours_code))
            both=typee.first()
            return both.is_both_applicable
        except:
            return "--"
    def get_booliancommon(self,obj):
       
        try:
            cours_code=obj.id
            typee=ModerationCourseMarkRule.objects.filter(moderation_course_id=int(cours_code))
            comon=typee.first()
            return comon.is_common
        except:
            return "--"

    def get_subjectmark(self,obj):
  
        try:
            cours_code=obj.id
            typee=ModerationTypeMaster.objects.get(name=SUBJECT_MODERATION)
            mdcorusemark=ModerationCourseMark.objects.filter(moderation_course_id=int(obj.id),moderation_type_id=int(typee.id)).first()
            mark=mark_decrypt(mdcorusemark.max_mark )
            return mark
        except:
            return "--"
    
    def get_commonmark(self,obj):
        
        try:
            cours_code=obj.id
            typee=ModerationTypeMaster.objects.get(name=COMMON_MODERATION)
            mdcorusemark=ModerationCourseMark.objects.filter(moderation_course_id=int(obj.id),moderation_type_id=int(typee.id)).first()
 
            mark=mark_decrypt(mdcorusemark.max_mark)
            return mark    
        except:
            return "--"



class ModeationDefinHistySerializer(serializers.ModelSerializer):
   
    
    updated_on = serializers.DateTimeField(format="%Y-%m-%d ")
    created_by = serializers.CharField(source='created_by.username')
    updated_by_id=serializers.SerializerMethodField()
   
    
    class Meta:
        model =   HistoricalModerationDefinition
        fields = ['id','updated_on','created_by','updated_by_id',"comments"]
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







class ProgrammeFetchSerializer(serializers.ModelSerializer):


    ide=serializers.SerializerMethodField()
    prgm_typ = serializers.CharField(source='programme_type.title')
    prgm_typ_id = serializers.CharField(source='programme_type.id')
    prgm_grp = serializers.CharField(source='programme_group.title')
    prgm_cls = serializers.CharField(source='programme_class.title')
    prgm_code = serializers.CharField(source='code')
      
    class Meta:
        model = Programme


        fields = ["ide","prgm_typ","prgm_grp","prgm_cls","name","prgm_code","prgm_typ_id"]


    def get_ide(self,obj):
        
    
        cours_code=obj.id
        
        return cours_code
















class ExamWitheldFetchSerializer(serializers.ModelSerializer):

    ide=serializers.SerializerMethodField()
    monthandyear=serializers.SerializerMethodField()


    class Meta:
        model=Examination

        fields =['ide','monthandyear']
    
    def get_ide(self,obj):

     
        cours_code=obj.id
        
        return cours_code

    def get_monthandyear(self,obj):

   
        month=obj.month
       
        year="-"+str(obj.year)
        stre=str(month)+year
          
        return stre





class ExamCenterFetchSerializer(serializers.ModelSerializer):

   
    examcenter = serializers.SerializerMethodField()
    ide = serializers.SerializerMethodField()


    class Meta:
        model=ExaminationCenterExamMapping

        fields =['examcenter','ide']

    
    def get_examcenter(self,obj):#
        try:
            examcenter=obj.exam_center.name      
         
            return examcenter
        except:
            return "NA"   
    def get_ide(self,obj):#

        id=obj.id
        return id


class StuedSerializer(serializers.ModelSerializer):
    
    
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student_name = serializers.CharField(source ='student_details.student.user.username')
    student_full_name=serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
   

   
   
    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student_name','candidate_code','student_full_name']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
            
    def get_student_full_name(self,obj):
        return obj.student_details.student.user.student_image.first().full_name

    

class StuedSerializer(serializers.ModelSerializer):
    
    
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student_name = serializers.CharField(source ='student_details.student.user.username')
    student_full_name=serializers.SerializerMethodField()
    mark=serializers.SerializerMethodField()
    status=serializers.CharField(source='status.label')
    exam_reg_id=serializers.SerializerMethodField()
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
   

   
   
    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student_name','candidate_code','student_full_name','mark','status','exam_reg_id']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
            
    def get_student_full_name(self,obj):
        return obj.student_details.student.user.student_image.first().full_name

    def get_mark(self,obj):

        try:


            marks=SGPA.objects.filter(student_semester_id=obj.id).last()
            
            markmark=marks.total_mark

            mark=mark_decrypt(markmark)

        
            return  mark
        except:
            return "NA"
    def get_exam_reg_id(self,obj):
        exam_id = self.context.get('exam_id')

        exam_reg_list = []
        exam_reg_id = ExamRegistration.objects.filter(student_semester_id = obj.id,exam__id=exam_id)  
        for i in exam_reg_id:
            exam_reg_list.append(i.id)
        return exam_reg_list




class StuedSectionSerializer(serializers.ModelSerializer):
    
    
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student_name = serializers.CharField(source ='student_details.student.user.username')
    community=serializers.SerializerMethodField()
    fee=serializers.CharField(source ='student_details.student.fee_concession_status')
    student_full_name=serializers.SerializerMethodField()
    programme = serializers.SerializerMethodField()
    caste = serializers.SerializerMethodField()
    subcaste = serializers.SerializerMethodField()
    gender = serializers.SerializerMethodField()
    dateofbirth=serializers.SerializerMethodField()
    photo_url = serializers.SerializerMethodField()
    address=serializers.SerializerMethodField()
    college=serializers.SerializerMethodField()
 


    candidate_code = serializers.CharField(source ='student_details.candidate_code')
   

   
   
    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student_name','candidate_code','student_full_name','programme','gender','caste','dateofbirth','photo_url','address','subcaste','community','college','fee']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
            
    def get_student_full_name(self,obj):
        return obj.student_details.student.user.student_image.first().full_name
    def get_community(self,obj):

        try:
            community=obj.student_details.student.community.name 


            return  community
        except:
            return "NA"
    
    def get_college(self,obj):

        try:
            community=obj.student_details
            studsem=StudentSemester.objects.get(student_details_id=community.id)
            college=studsem.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name

            return college
        except:
            return "NA"

        
    def get_programme(self,object):
        programme=Programme.objects.filter(id=object.colg_batch_prgm_sem.prgm_semester.programme_id).first()
        prg_class=programme.programme_class.title
        prg_name=programme.name
        prg_code=programme.code
        return (prg_class +" "+prg_name+" "+"("+prg_code+")")
    def get_gender(self,obj):

        user=obj.student_details.student.user
        gender= UserProfiles.objects.filter(user=user).first().gender.name
     
        return  gender
    def get_caste(self,obj):

        try:

            user=obj.student_details.student.user
            caste = UserProfiles.objects.filter(user=user).first().caste.religion.name
           
            return  caste
        except:
            return "NA"
    
    def get_subcaste(self,obj):

        try:

            user=obj.student_details.student.user
            caste = UserProfiles.objects.filter(user=user).first().sub_caste.name
           
            return  caste
        except:
            return "NA"


    def get_dateofbirth(self,obj):

        user=obj.student_details.student.user
        dob = UserProfiles.objects.filter(user=user).first().date_of_birth
        #print(dob,"Case")
        return  dob

    def get_photo_url(self,obj):
       
        user=obj.student_details.student.user
        prfile=UserProfiles.objects.filter(user=user).first().profile_pic
        bytess = base64.b64decode(prfile)
        image_url = base64.b64encode(bytess).decode() 
        return image_url  
    
    def get_address(self,obj):

        user=obj.student_details.student.user
        dob = UserProfiles.objects.filter(user=user).first()
        adder1=UserAddress.objects.get(user_profile_id=dob.id).address_line_1
        adder2=UserAddress.objects.get(user_profile_id=dob.id).address_line_2
        add=adder1+adder2
        return add

class ExamProgrammeSemMappingSerializer(serializers.ModelSerializer):
    exam_id =serializers.CharField(source='exam.id')
    exam_title=serializers.CharField(source='exam.title')
    exam_code=serializers.CharField(source='exam.code')
    examination_id=serializers.CharField(source='exam.id')

    class Meta :
    
        model =ExamProgrammeSemesterMapping

        fields = ["id","exam_id", "exam_title","exam_code","examination_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }


class ResultPublishExamListSerializer(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='programme_semester.semester.id')
    prgm_id = serializers.CharField(source='programme_semester.programme.id')
    prgm_name = serializers.CharField(source='programme_semester.programme.title')
    exam_code = serializers.CharField(source='exam.code')
    scheme_title=serializers.CharField(source='scheme.title')
    sem_title = serializers.CharField(source='programme_semester.semester.title')

    
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["id","prgm_id","prgm_name","exam_id","sem_id","exam_code","scheme_title","sem_title","status"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }
    def get_status(self,object):
        result_publish=ResultPublish.objects.filter(exam_id=object.exam_id).first()
        result_generate=ResultGenerationStatus.objects.filter(exam_id=object.exam_id).first()
        if result_publish:
            return result_publish.status.label
        else:
            return result_generate.status.label

class StudentRankSerializer(serializers.ModelSerializer):
    student_full_name = serializers.SerializerMethodField()
    student_address = serializers.SerializerMethodField()
    student_image = serializers.SerializerMethodField()
    candidate_code = serializers.SerializerMethodField()
    programme = serializers.SerializerMethodField()
    programme_id = serializers.CharField(source ='colg_batch_prgm_sem.prgm_semester.programme.id')
    mark_details = serializers.SerializerMethodField()
    college_name = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    college_code = serializers.CharField(default='NA', source='colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')

    class Meta:
        model = StudentSemester
        fields = ['id','student_full_name','student_image','student_address','candidate_code','programme','programme_id', 'college_name', 'college_code', 'mark_details']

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

    def get_student_address(self, obj):
        try:
            profile=UserProfiles.objects.get(user_id=obj.student_details.student.user).id
            document = UserAddress.objects.filter(user_profile=profile).last()
            return AddressSerializers(document).data
        except:
            return "N.A"
    
    def get_programme(self, object):
        programme=Programme.objects.filter(id=object.colg_batch_prgm_sem.prgm_semester.programme_id).first()
        prg_class=programme.programme_class.title
        prg_name=programme.name
        prg_code=programme.code
        return (prg_class +" "+prg_name+" "+"("+prg_code+")")
    
    def get_candidate_code(self,obj):
        StudentSemesterobj=StudentSemester.objects.filter(id=obj.id).first()
        student_detailsid=StudentSemesterobj.student_details.id
        StudentDetailobj=StudentDetail.objects.filter(id=student_detailsid).first()
        candidate_code=StudentDetailobj.candidate_code
        return candidate_code
    
    def get_mark_details(self, obj):
        try:
            StudentSemesterobj=StudentSemester.objects.filter(student_details=obj.student_details,status_id=PASSED).order_by('student_details__candidate_code')
            stud_sem_list=[i.id for i in StudentSemesterobj]        
            
            sgpa_exam_reg=SGPA.objects.filter(
                student_semester__in=stud_sem_list
                ).values_list('exam_reg_id',flat=True)
            
            #Taking grace marks to subtract from total marks
            stud_grc_mrk = StudentGraceMark.objects.filter(
                digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details=obj.student_details,
                status_id = 1)
            total_grc_mark = sum(float(mark_decrypt(i.mark)) for i in stud_grc_mrk) 
            
            exam_reg_list = ExamRegistrationCourseMapper.objects.filter(
                exam_registration_id__in=sgpa_exam_reg,
                exam_type__code=EXAM_TYPE_REGULAR
            ).values_list('exam_registration',flat=True)

            student_sgpa=SGPA.objects.filter(student_semester__in=stud_sem_list,exam_reg_id__in=exam_reg_list)
            sgpa_list=[]
            total_mark=0.0
            for y in student_sgpa:
                sgpa_serializer=ResultSGPASerializer(y).data
                if sgpa_serializer['status']==48:
                    tot_mark=float(total_mark)+float(sgpa_serializer['totalmarks']) - float(total_grc_mark)
                    total_mark = round(float(tot_mark), 2)

                else:
                    total_mark=0.0
                    break

            return total_mark
        except Exception as e:
            logger.error(e,exc_info=True)
   

class ResultSGPASerializer(serializers.ModelSerializer):

    totalmarks = serializers.SerializerMethodField()

    class Meta:
        model=SGPA
        fields=['sgpa','grade','status','totalmarks',]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_totalmarks(self, obj):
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

class AddressSerializers(serializers.ModelSerializer):
    district = serializers.CharField(source="district.title")
    province = serializers.CharField(source="province.title")
    country = serializers.CharField(source="country.title")

    class Meta:
        model = UserAddress
        fields = [
            "address_type",
            "address_line_1",
            "address_line_2",
            "address_line_3",
            "zip_code",
            "district",
            "province",
            "country",
        ]

        extra_kwargs = {
            "created_on": {"write_only": True},
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }


# ===========================================================GRACE MARK SERIALIZER= START ============================================================== #

class SemExamMappingSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="exam.id")
    exam = serializers.CharField(source="exam.title")

    class Meta:
        model=ExamRegistration

        fields=["id","exam"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
    


class studSemExamMappingSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="colg_batch_prgm_sem.prgm_semester.semester.id")
    semester = serializers.CharField(source="colg_batch_prgm_sem.prgm_semester.semester.code")
    exam_list = serializers.SerializerMethodField()

    class Meta:
        model=StudentSemester

        fields=["id","semester","exam_list"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_exam_list(self, obj):
        try:
            ExamRegistrationObj=ExamRegistration.objects.filter(student_semester=obj.id).all().order_by("created_on")[0:2]
            SemExamData=SemExamMappingSerializer(ExamRegistrationObj,many=True).data
            
            return SemExamData
        except:
            return "NA"


class GraceTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model=GraceTypeMaster

        fields=["id","name","code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }


class GraceMarkListSerializer(serializers.ModelSerializer):
    candidatecode = serializers.CharField(source="student.user.username")
    candidate = serializers.SerializerMethodField()
    semester = serializers.CharField(source="exam_registration.student_semester.colg_batch_prgm_sem.prgm_semester.semester.code")
    exam_id = serializers.CharField(source="exam_registration.exam.id")
    exam = serializers.SerializerMethodField()
    status = serializers.CharField(source="status.label")


    class Meta:
        model=StudentExamMapper

        fields=["id","candidatecode","candidate","semester","exam_id","exam","status"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_candidate(self, obj):
        try:
            return obj.student.user.first_name + " " + obj.student.user.last_name
        except:
            return "NA"

    def get_exam(self, obj):
        try:
            return obj.exam_registration.exam.title + "(" + obj.exam_registration.exam.code + ")"
        except:
            return "NA"


# ===========================================================GRACE MARK SERIALIZER = END ============================================================== #

class StudRegenerateSerializer(serializers.ModelSerializer):
    
    
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student_name = serializers.CharField(source ='student_details.student.user.username')
    student_full_name=serializers.SerializerMethodField()
    mark=serializers.SerializerMethodField()
    status=serializers.SerializerMethodField()
    # status=serializers.CharField(source='status.label')
    exam_reg_id=serializers.SerializerMethodField()


    candidate_code = serializers.CharField(source ='student_details.candidate_code')
   
    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student_name','candidate_code','student_full_name','mark','status','exam_reg_id']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
            
    def get_student_full_name(self,obj):
        return obj.student_details.student.user.student_image.first().full_name
    
    def get_status(self,obj):
        statusobj = obj.status.id
        statusobjlabel = obj.status.label
        sgpa_status = SGPA.objects.filter(student_semester_id=obj.id).last()
        
        if sgpa_status :
            status_of_sgpa = sgpa_status.status.id
            if statusobj == 48 and status_of_sgpa == 48:
                status = sgpa_status.status.label
            else:
                status = "FAIL"
            return status        
            
        else:
            status = statusobjlabel
            return status
        

    def get_mark(self,obj):

        try:


            marks=SGPA.objects.filter(student_semester_id=obj.id).last()
            
            markmark=marks.total_mark

            mark=mark_decrypt(markmark)

        
            return  mark
        except:
            return "NA"
    def get_exam_reg_id(self,obj):
        exam_reg_list = []
        exam_reg_id = ExamRegistration.objects.filter(student_semester_id = obj.id,status_id = HALLTICKET_PUBLISH_STATE)
        for i in exam_reg_id:
            exam_reg_list.append(i.id)
        return exam_reg_list

    
    
    