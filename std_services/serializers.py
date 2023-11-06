from rest_framework import serializers #importing restfrmaework
from.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import *
import base64
import json
from rest_framework import serializers #importing restfrmaework
from util.models import * # importing modeles we created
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

from simple_history.utils import bulk_create_with_history,bulk_update_with_history

#----------------------------------------------------------------------------------------------------------------------------------------#    
#                                                    STUDENT GRIEVANCE SERIALIZER - START                                                #  
#----------------------------------------------------------------------------------------------------------------------------------------#    

class StudentGrievanceMasterSerializer(serializers.ModelSerializer):
    created_on = serializers.DateTimeField(format="%d-%m-%Y %H:%M:%S %P")
    category = serializers.CharField(source="grievance_category.name", default="NA")
    status = serializers.CharField(source="status.label", default="NA")
    studname = serializers.SerializerMethodField()
    candidatecode = serializers.SerializerMethodField()
    college = serializers.SerializerMethodField()
    program = serializers.SerializerMethodField()
    year_of_admsn = serializers.SerializerMethodField()
    mob_no = serializers.SerializerMethodField()
    attachment = serializers.SerializerMethodField()

    class Meta:
        model = StudentGrievanceMaster
        fields = ["id","created_on","title","grievance_category","description","token","category","status","studname","candidatecode","college","program","year_of_admsn","mob_no","attachment"]
        extra_kwargs = {
            "updated_on": {"write_only": True},
            "created_by": {"write_only": True},
            "updated_by": {"write_only": True},
        }

    def get_studname(self, obj):
        try:
            return obj.created_by.first_name.upper() + " " + obj.created_by.last_name.upper()
            
        except:
            return "NA"
    
    def get_candidatecode(self, obj):
        try:
            StudentBaseObj = StudentBase.objects.filter(user=obj.created_by).first()
            StudentDetailObj = StudentDetail.objects.filter(student=StudentBaseObj).first()

            return StudentDetailObj.candidate_code
            
        except:
            return "NA"


    def get_college(self, obj):
        try:
            StudentBaseObj = StudentBase.objects.filter(user=obj.created_by).first()
            StudentDetailObj = StudentDetail.objects.filter(student=StudentBaseObj).first()
            StudentSemesterObj = StudentSemester.objects.filter(student_details=StudentDetailObj).first()
            collegeObj = StudentSemesterObj.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college

            return collegeObj.name + "(" + collegeObj.code + ")"
            
        except:
            return "NA"
            

    def get_program(self, obj):
        try:
            StudentBaseObj = StudentBase.objects.filter(user=obj.created_by).first()
            StudentDetailObj = StudentDetail.objects.filter(student=StudentBaseObj).first()
            StudentSemesterObj = StudentSemester.objects.filter(student_details=StudentDetailObj).first()
            prgmObj = StudentSemesterObj.colg_batch_prgm_sem.college_batch_prgm.college_programm.programme 
            return prgmObj.name + "(" + prgmObj.code + ")"
            
        except:
            return "NA"
            
    def get_year_of_admsn(self, obj):
        try:
            StudentBaseObj = StudentBase.objects.filter(user=obj.created_by).first()
            StudentDetailObj = StudentDetail.objects.filter(student=StudentBaseObj).first()
            return StudentDetailObj.admission_year.admission_year
            
            
        except:
            return "NA"
            

    def get_mob_no(self, obj):
        try:
            UserProfilesObj = UserProfiles.objects.filter(user=obj.created_by).first()
            return UserProfilesObj.mobile_number
            
        except:
            return "NA"
    
    def get_attachment(self, obj):
        try:
            GrievanceFileAttchmentMasterObj=GrievanceFileAttchmentMaster.objects.filter(student_grievance=obj).first()
            file_url="https://slcm.keralauniversity.ac.in/media/testing/" + GrievanceFileAttchmentMasterObj.attchment
            print("file_url : ",file_url)
            return file_url
            
        except:
            return "NA"


#----------------------------------------------------------------------------------------------------------------------------------------#    
#                                                    STUDENT GRIEVANCE SERIALIZER - END                                                  #  
#----------------------------------------------------------------------------------------------------------------------------------------#    

            



