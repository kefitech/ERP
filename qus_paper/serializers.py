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
from rest_framework import serializers #importing restfrmaework
from util.models import * # importing modeles we created
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import smart_str, force_str, smart_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.http import JsonResponse
from django.db.models import F
from functools import reduce
import threading
from django.db.models import Q
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from base64 import b64decode
import os

class ExamProgrammeSemesterMappingFetchSerializer(serializers.ModelSerializer):
    programme=serializers.CharField(source="programme_semester.programme.name")
    programme_code=serializers.CharField(source="programme_semester.programme.code")
    programme_class=serializers.CharField(source="programme_semester.programme.programme_class.title")
    programme_id=serializers.CharField(source="programme_semester.programme.id")
    semester=serializers.CharField(source="programme_semester.semester.title")
    semester_id=serializers.CharField(source="programme_semester.semester.id")
    programme_sem_id=serializers.CharField(source="programme_semester.id")
    scheme_title=serializers.CharField(source="scheme.title")
    scheme_id=serializers.CharField(source="scheme.id")
    exam_title=serializers.CharField(source="exam.title")
    exam_type = serializers.CharField(source="exam.exam_type.name")
    class Meta:
        model = ExamProgrammeSemesterMapping
        fields = ["scheme_id","scheme","exam_type","scheme_title","exam_title","semester","semester_id","programme","programme_id","id","programme_sem_id","programme_code","programme_class"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            }

class ProgrammeCourseSemesterNew(serializers.ModelSerializer):

    course_code = serializers.CharField(source='course.code')
    course_name = serializers.CharField(source='course.name')
    course_id = serializers.CharField(source='course.id')

    class Meta:
        model=ProgrammeCourseSemester

        fields=["course_code","course_name","course_id"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

        }

class SemesterwiseCourse(serializers.ModelSerializer):
    prgm_course_order = serializers.SerializerMethodField()
    class Meta:
        model = ProgrammeSemester
        fields = ["prgm_course_order"]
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
        need_list = [1,2,3,4,5,6,10,11,12,14,15,16,17,18]
        scheme_id = self.context.get('scheme_name')
        schm_obj=SchemeMaster.objects.filter(name=scheme_id).first()
        prgm_course_order = ProgrammeCourseSemester.objects.filter(programme_semester=obj,scheme=schm_obj).order_by("course_order")        
        for prg_cour in prgm_course_order:
            cour_id = prg_cour.course.id
            course_data_id.append(cour_id)
        course_data = CourseMaster.objects.filter(id__in =course_data_id,course_type_id__in=need_list).filter(~Q(course_type__in=course_type_id))
        prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(programme_semester=obj,course__in=course_data,status_id=ACTIVE_STATE).order_by("course_order")
        prgm_course_order_serl = ProgrammeCourseSemesterNew(prgm_sem_cour_final,many=True)
        return prgm_course_order_serl.data    

class QuestionpapernewSerializer(serializers.ModelSerializer):
      
    status = serializers.CharField(source='status.label')
    coursename=serializers.SerializerMethodField()
    coursecode=serializers.SerializerMethodField()
    class Meta:
        model =  QuestionPaper
        fields =['qp_code','status','coursecode','coursename']
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            'status':{}
            
            } 


    def get_coursecode(self,obj):
        cours_code=obj.qp_pattern.course
        x=cours_code.code
        
        return x

    def get_coursename(self,obj):

        cours_name=obj.qp_pattern.course   
        x=cours_name.name 
        return x


class ExamCenterMappingQpcodeSerializer(serializers.ModelSerializer):
    schedule = serializers.SerializerMethodField()
    college_name= serializers.CharField(source='exam_center.College.name')
    ccode= serializers.CharField(source='exam_center.College.code')
    class Meta:
        model=ExaminationCenterExamMapping
        fields=['schedule','college_name','ccode']    

    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            
            } 
    def get_schedule(self,obj):
        examsch=ExaminationSchedule.objects.filter(exam=obj.exam)
        exam_schedule_ser =ExamCenterScheduleMappingSerializer(examsch,many=True)
        return exam_schedule_ser.data


class ExamCenterScheduleMappingSerializer(serializers.ModelSerializer):
    coursename = serializers.CharField(source='programme_semester_course.course.name')
    regular_count = serializers.SerializerMethodField()
    improvement_supply_count = serializers.SerializerMethodField()
    class Meta:
        model=ExaminationSchedule
        fields=["coursename","regular_count","improvement_supply_count"]   
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            } 
    def get_regular_count(self,obj):
        exam_reg = ExamRegistrationCourseMapper.objects.filter(exam_registration__exam=obj.exam,student_semester_course__prgm_sem_course=obj.programme_semester_course,exam_type=1).count()
        return exam_reg

    def get_improvement_supply_count(self,obj):
        exam_reg = ExamRegistrationCourseMapper.objects.filter(exam_registration__exam=obj.exam,student_semester_course__prgm_sem_course=obj.programme_semester_course,exam_type__in=(2,3)).count()
        return exam_reg
    
   
class ExamwiseCourse(serializers.ModelSerializer):
    prgm_course_order = serializers.SerializerMethodField()
    class Meta:
        model = Examination
        fields = ["prgm_course_order"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
            }
        
    def get_prgm_course_order(self,obj):
        need_list = [1,2,3,4,5,6,10,11,12,14,15,16,17,18]
        exm = ExamRegistrationCourseMapper.objects.filter(exam_registration__exam_id = obj.id).distinct('student_semester_course__prgm_sem_course')
        courses = [i.student_semester_course.prgm_sem_course.id for i in exm ]
        prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(id__in=courses,course__course_type_id__in=need_list).order_by("course_order")
        prgm_course_order_serl = ProgrammeCourseSemesterNew(prgm_sem_cour_final,many=True)
        return prgm_course_order_serl.data  
    
    # def get_prgm_course_order(self,obj):
    #     exm = ExaminationSchedule.objects.filter(exam_id = obj.id,status_id = ACTIVE_STATE)
    #     print(obj.id)
    #     print(exm)
    #     courses = [i.programme_semester_course.id for i in exm ]
    #     prgm_sem_cour_final = ProgrammeCourseSemester.objects.filter(id__in=courses).order_by("course_order")
    #     prgm_course_order_serl = ProgrammeCourseSemesterNew(prgm_sem_cour_final,many=True)
    #     return prgm_course_order_serl.data  