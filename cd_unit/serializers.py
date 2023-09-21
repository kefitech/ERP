from rest_framework import serializers
from util.models import *
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
import datetime
from datetime import datetime
from util.constants import *
from cryptography.fernet import Fernet
import base64
import json


class ExamPrgmSemSerializer(serializers.ModelSerializer):
    prg_title = serializers.CharField(source="programme_semester.programme.title")
    prg_id = serializers.CharField(source="programme_semester.programme.id")
    class Meta:
        model = ExamProgrammeSemesterMapping

        fields = ["prg_id","prg_title"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
           
        }
        
        
        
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
    exam_center_code=serializers.CharField(source='exam_center.code')
    exam_center_name=serializers.CharField(source='exam_center.name')
    college_code=serializers.SerializerMethodField()
    total_no_of_bundle=serializers.SerializerMethodField()
    bundlelist=serializers.SerializerMethodField()
    district=serializers.SerializerMethodField()
    
    class Meta:
        model = BundleMaster
        fields = ["exam_center","exam_center_code","qp_code","total_no_of_bundle","college_code","bundlelist","exam_center_name","district"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            }
    
    def get_district(self,obj):
        try:
            examcenter=ExaminationCenter.objects.filter(id=obj.exam_center_id).first()
            college=AffiliatedCollege.objects.filter(id=examcenter.College_id).first()
            districtname=college.district.title
            return districtname
        except:
            return("NA")
    def get_college_code(self,obj):
        examcenter_id=obj.exam_center.id
        examcenterobj=ExaminationCenter.objects.filter(id=examcenter_id).first()
        college=examcenterobj.College.code
        return college 
    def get_total_no_of_bundle(self,obj):
        qp=obj.qp_code
        centerid=obj.exam_center.id
        prgcoursesem=obj.programme_course_semester.id
        bundle_list=[]
        bundleobjqp=BundleMaster.objects.filter(qp_code=qp,exam_center_id=centerid,programme_course_semester_id=prgcoursesem).all()
        for bundle in bundleobjqp:
            bundle_list.append(bundle)
        bundlecount= len(bundle_list)
        return bundlecount
    def get_bundlelist(self,obj):
        qp=obj.qp_code
        centerid=obj.exam_center.id
        prgcoursesem=obj.programme_course_semester.id
        bundle_list=[]
        bundleobjqp=BundleMaster.objects.filter(qp_code=qp,exam_center_id=centerid,programme_course_semester_id=prgcoursesem).all()
        for bundle in bundleobjqp:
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
        if obj.exam_center: 
            exam_center=obj.exam_center.id
            ExaminationCenterobj=ExaminationCenter.objects.filter(id=exam_center).first()
            exam_centercode=ExaminationCenterobj.code 
            return exam_centercode
        return "NA"
    def get_packet_code(Self,obj):
        bundleslipobj=BundleSlip.objects.filter(bundle_id=obj.id).first()
        slipdata=bundleslipobj.slip_data
        slipdatanew=json.loads(slipdata)
        packetcode=slipdatanew.get("packet_code")
        return packetcode

class BundleWiseViewSerialzer(serializers.ModelSerializer):
    exam_center_code=serializers.SerializerMethodField()
    exam_center_name=serializers.CharField(source='exam_center.name',default="NA")
    programme_name=serializers.CharField(source='programme_course_semester.programme_semester.programme.name',default="NA")
    statusname = serializers.CharField(source='status.label')
    packet_code=serializers.SerializerMethodField()
    course_name=serializers.CharField(source='programme_course_semester.course.name',default='NA')
    class Meta:
        model = BundleMaster
        fields = ["id","exam_center_id","exam_center_code","qp_code","c_code_start_range","c_code_end_range","statusname","bundle_code","bundle_name","total_count","packet_code","course_name","exam_center_name","programme_name"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            }   
    def get_exam_center_code(self,obj):
        if obj.exam_center: 
            exam_center=obj.exam_center.id
            ExaminationCenterobj=ExaminationCenter.objects.filter(id=exam_center).first()
            exam_centercode=ExaminationCenterobj.code 
            return exam_centercode
        return "NA"
    def get_packet_code(Self,obj):
        bundleslipobj=BundleSlip.objects.filter(bundle_id=obj.id).first()
        slipdata=bundleslipobj.slip_data
        slipdatanew=json.loads(slipdata)
        packetcode=slipdatanew.get("packet_code")
        return packetcode




class CampListSerialzer(serializers.ModelSerializer):

    class Meta:
        model = CampMaster
        fields = ["id","camp_name","camp_code"]

    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    } 
            
class QPBundleListSerialzer(serializers.ModelSerializer):
    date_of_exam=serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    course_name=serializers.SerializerMethodField()
    exam_name=serializers.SerializerMethodField()
    exam_code=serializers.SerializerMethodField()
    course=serializers.SerializerMethodField()
    course_code=serializers.SerializerMethodField()
    camp=serializers.SerializerMethodField()
    district=serializers.SerializerMethodField()    
    
    class Meta:
        model = BundleMaster
        fields = ["id","total_count","bundle_code","course_name","date_of_exam","camp","status","exam_name","exam_code","course","course_code","district"]
    
    extra_kwargs ={
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    } 
    
    def get_date_of_exam(self,obj):
        programme_course_semester=obj.programme_course_semester.id
        ExaminationScheduleobj=ExaminationSchedule.objects.filter(programme_semester_course_id=programme_course_semester).first()
        examdate=ExaminationScheduleobj.start_date
        splitdate=examdate.strftime('%d-%m-%Y')
        return splitdate

    def get_exam_name(self,obj):
        exam_center=obj.exam_center.id
        Exam=ExaminationCenterExamMapping.objects.filter(exam_center_id=exam_center).first()
        return Exam.exam.title

    def get_exam_code(self,obj):
        exam_center=obj.exam_center.id
        Exam=ExaminationCenterExamMapping.objects.filter(exam_center_id=exam_center).first()
        return Exam.exam.code
    
    def get_course_name(self,obj):
        ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=obj.programme_course_semester.id).first()
        if ProgrammeCourseSemesterobj.sub_course:
            return ProgrammeCourseSemesterobj.course.name +" ("+ ProgrammeCourseSemesterobj.sub_course.name +")"
        else:
            return ProgrammeCourseSemesterobj.course.name

    def get_course(self,obj):
        ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=obj.programme_course_semester.id).first()
        return ProgrammeCourseSemesterobj.course.title 

    def get_course_code(self,obj):
        ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=obj.programme_course_semester.id).first()
        return ProgrammeCourseSemesterobj.course.code
    
    def get_camp(self,obj):
        bundlecampobj=BundleCamp.objects.filter(bundle_id=obj.id).first()
        if not bundlecampobj:
            return "NA"
        else:
            return bundlecampobj.camp.camp_name
    
    def get_district(self,obj):
        try:
            dist =obj.exam_center.College.district.title
            return dist
        except:
            return "NA"
        
        
        
        
class CampQuestionPaperSerialzer(serializers.ModelSerializer):
   
    class Meta:
        model = QuestionPaper
 
        fields = ["qp_code"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }
class CampSerialzer(serializers.ModelSerializer):
       
    class Meta:
        model = CampMaster
 
        fields = ["id","camp_name","camp_code"]
       
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
    
        }
        
        
class CampBundleListSerialzer(serializers.ModelSerializer):
    date_of_exam=serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    course_name=serializers.SerializerMethodField()
    
    class Meta:
        model = BundleMaster
        fields = ["id","qp_code","total_count","bundle_code","course_name","date_of_exam","status"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            } 
    def get_date_of_exam(self,obj):
        programme_course_semester=obj.programme_course_semester.id
        ExaminationScheduleobj=ExaminationSchedule.objects.filter(programme_semester_course_id=programme_course_semester).first()
        examdate=ExaminationScheduleobj.start_date
        splitdate=examdate.strftime('%d-%m-%Y')
        return splitdate
    def get_course_name(self,obj):
        ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=obj.programme_course_semester.id).first()
        if ProgrammeCourseSemesterobj.sub_course:
            return ProgrammeCourseSemesterobj.course.name +" ("+ ProgrammeCourseSemesterobj.sub_course.name +")"
        else:
            return ProgrammeCourseSemesterobj.course.name
        
class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields =['name']
             
class BundlerecordHistorySerializer(serializers.ModelSerializer):
    updated_by = serializers.SerializerMethodField()
    designation = GroupSerializer(source='history_user.groups',many=True)
    updated_on = serializers.DateTimeField(format="%d-%m-%Y")
    created_on = serializers.DateTimeField(format="%d-%m-%Y")
    
    class Meta:
        model = HistoricalBundleMaster
        fields = ["id","comments","created_on","history_user","updated_by","designation","updated_on"]
    def get_updated_by(self,object):
        user=User.objects.filter(id=object.history_user.id).first()
        return user.get_full_name()
    
    
    
class QpcodeListSerializer(serializers.ModelSerializer):
    class Meta:    
        model=BundleMaster
        fields=["qp_code"]      
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

class ExaminationCenterSerializerDistrictWise(serializers.ModelSerializer): 
    collegeid=serializers.CharField(source='College.id',read_only=True)
    collegename=serializers.CharField(source='College.name',read_only=True)
    district=serializers.IntegerField(source='College.district.id',read_only=True)

    class Meta :
      model = ExaminationCenter
      fields = ["id","name","code","collegeid","collegename","district"]

      extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }


class ExamSerializerforBundleReport(serializers.ModelSerializer):
    
    class Meta:
        model = Examination

        fields = ["id","title"]
        
class ExamCenterWiseBundleViewSerialzer(serializers.ModelSerializer):
    collegeid=serializers.CharField(source='College.id',read_only=True)
    collegename=serializers.CharField(source='College.name',read_only=True)
    class Meta:
        model=ExaminationCenter
        fields = ["collegeid","collegename"]

class ExamWiseBundleDetails(serializers.ModelSerializer):
    college_name=serializers.CharField(source='exam_center.College.name',read_only=True)
    college_code=serializers.CharField(source='exam_center.College.code',read_only=True)
    generated_count=serializers.SerializerMethodField()
    collected_count=serializers.SerializerMethodField()
    pending_count=serializers.SerializerMethodField()

    # qp_code=serializers.CharField(source='exam_center.bundlemaster_set.qp_code')

    class Meta:
        model=BundleMaster
        fields = ["college_name","qp_code","generated_count","collected_count","pending_count","college_code"]
    def get_generated_count(self,obj):
        bund_count=BundleMaster.objects.filter(exam_center_id=obj.exam_center.id,qp_code=obj.qp_code).count()
        return bund_count

    def get_collected_count(self,obj):
        bund_count=BundleMaster.objects.filter(exam_center_id=obj.exam_center.id,qp_code=obj.qp_code).exclude(status__label=GENERATED).count()
        return bund_count

    def get_pending_count(self,obj):
        bund_count=BundleMaster.objects.filter(exam_center_id=obj.exam_center.id,status__label=GENERATED,qp_code=obj.qp_code).count()
        return bund_count
    
    
    
           
class QPRevaluationBundleListSerialzer(serializers.ModelSerializer):
    date_of_exam=serializers.SerializerMethodField()
    status = serializers.CharField(source='status.label')
    course_name=serializers.SerializerMethodField()
    camp=serializers.SerializerMethodField()
    total_count=serializers.SerializerMethodField()
    bundle_code=serializers.SerializerMethodField()
    bundle_id=serializers.SerializerMethodField()
    class Meta:
        model = RevaluationBundle
        fields = ["bundle_id","total_count","bundle_code","course_name","date_of_exam","camp","status"]
    extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            } 
    
    def get_bundle_id(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.bundle.id).first()
      
        return bundleobj.id
    def get_total_count(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.bundle.id).first()
      
        total_count=bundleobj.total_count
      
        return total_count
    def get_bundle_code(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.bundle.id).first()
        bundle_code=bundleobj.bundle_code
        return bundle_code
    
        
    
    def get_date_of_exam(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.bundle.id).first()
        programme_course_semester=bundleobj.programme_course_semester.id
        ExaminationScheduleobj=ExaminationSchedule.objects.filter(programme_semester_course_id=programme_course_semester).first()
        examdate=ExaminationScheduleobj.start_date
        splitdate=examdate.strftime('%d-%m-%Y')
        return splitdate
    def get_course_name(self,obj):
        bundleobj=BundleMaster.objects.filter(id=obj.bundle.id).first()
        ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=bundleobj.programme_course_semester.id).first()
        if ProgrammeCourseSemesterobj.sub_course:
            return ProgrammeCourseSemesterobj.course.name +" ("+ ProgrammeCourseSemesterobj.sub_course.name +")"
        else:
            return ProgrammeCourseSemesterobj.course.name
    def get_camp(self,obj):
        bundlecampobj=BundleCamp.objects.filter(bundle_id=obj.bundle.id).first()
        if not bundlecampobj:
            return "NA"
        else:
            return bundlecampobj.camp.camp_name
        