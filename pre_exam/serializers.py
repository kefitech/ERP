from rest_framework import serializers
from util.models import *
from util.constants import *
from.models import * # importing modeles we created
import datetime
from datetime import datetime as dt
from util.constants import * 
import base64
import json
from django.db.models import Count,Q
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

import threading
from cryptography.fernet import Fernet

from simple_history.utils import bulk_create_with_history,bulk_update_with_history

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

class ExaminationDateSerializer(serializers.ModelSerializer):
    purpose = serializers.CharField(source="purpose.name",read_only=True)
    end_date = serializers.DateField(format="%d/%m/%Y")
    
    class Meta:
        model = ExaminationDate
 
        fields = ["purpose","start_date","end_date"]

class AbsenteeReportListSerializer(serializers.ModelSerializer):
    details = serializers.SerializerMethodField()
    class Meta:
        model = AbsenteeStatementReport
        fields = ["id","details"]
        extra_kwargs = {
          'created_on': {'write_only': True},
          'updated_on': {'write_only': True},
          'created_by': {'write_only': True},
          'updated_by': {'write_only': True},      
          }
        
    def get_details(self,obj):
        exam_reg = ExamRegistration.objects.filter(exam=obj.exam)
        exam_sch=ExaminationSchedule.objects.filter(exam=obj.exam,programme_semester_course=obj.programme_course_semester,status_id=ACTIVE_STATE).first()
        exam_date=exam_sch.start_date.strftime("%d-%m-%Y")
        exam_cener = ExamRegistrationCentreMapper.objects.filter(exam_registration__in=exam_reg,exam_center_id=obj.exam_center.id)
        exam_reg_lsit=[i.exam_registration.id for i in exam_cener]
        abs_details=ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_lsit,student_semester_course__prgm_sem_course = obj.programme_course_semester.id).exclude(student_semester_course__exam_reg_typ_id=NOTATIONAL_REGISTRATION).aggregate(registered= Count('pk', filter=Q(exam_registration__status_id=HALLTICKET_PUBLISH_STATE)),absent = Count('pk', filter=Q(status_id=ABSENT_STATE)),present = Count('pk', filter=Q(status_id=PRESENT_STATE)),smp=Count('pk', filter=Q(status_id=SMP_STATE)))
        examqp=QuestionPaperExamMapper.objects.filter(exam=obj.exam).values_list('qp_id')
        qp=QuestionPaper.objects.filter(qp_pattern__course=obj.programme_course_semester.course,qp_pattern__sub_course=obj.programme_course_semester.sub_course,id__in=examqp).first()
        student_details= ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_reg_lsit,student_semester_course__prgm_sem_course = obj.programme_course_semester.id,exam_registration__status_id=HALLTICKET_PUBLISH_STATE).exclude(student_semester_course__exam_reg_typ_id=NOTATIONAL_REGISTRATION).values_list('student_semester_course__student_semester__student_details_id',flat=True)
        examhall_students=ExamHallAllotmentStudent.objects.filter(student_details__in=student_details,exam_hal_alotmnt_cors_tchr__exam_hal_alotmnt_cors__exam_schedule__exam=obj.exam,exam_hal_alotmnt_cors_tchr__exam_hal_alotmnt_cors__exam_schedule__programme_semester_course=obj.programme_course_semester,status_id=ACTIVE_STATE).count()
        noofbundle=BundleMaster.objects.filter(programme_course_semester=obj.programme_course_semester,qp_code=qp.qp_code,exam_center=obj.exam_center).count()
        noofbundled=BundleCandidateMapper.objects.filter(bundle__programme_course_semester=obj.programme_course_semester,bundle__qp_code=qp.qp_code,bundle__exam_center=obj.exam_center).count()
        return {'college_code':obj.exam_center.College.code,'qpcode':qp.qp_code,'course':obj.programme_course_semester.course.name,'registered':abs_details['registered'],'smp':abs_details['smp'],'absent':abs_details['absent'],'present':abs_details['present'],'hall_alloted':examhall_students,'noofbundle':noofbundle,'bundled':noofbundled,"exam_date":exam_date}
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
class ExamRegistrationReportSerializer(serializers.ModelSerializer):
    details=serializers.SerializerMethodField()

    class Meta:
        model = ExaminationCenterExamMapping
        fields = ['id','details']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
    def get_details(self,obj):
        exam_adm=ExaminationAdmissionYear.objects.filter(exam_id=obj.exam_id).values_list('admission_year_id',flat=True)
        examcode=obj.exam.code
        exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(exam_id=obj.exam_id).first()
        enrolled=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__prgm_semester=exam_prg_sem.programme_semester,student_semester__colg_batch_prgm_sem__college_batch_prgm__batch_id__in=exam_adm,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College).count()
        reg_initiated=ExamRegistration.objects.filter(exam_id=obj.exam_id,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College).count()
        fee_concession=ExamRegistrationPaymentType.objects.filter(exam_registration__exam_id=obj.exam_id,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id=SUCCESS_STATE,payment_type__code=103).count()
        fee_paid=ExamRegistrationPaymentType.objects.filter(exam_registration__exam_id=obj.exam_id,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id=SUCCESS_STATE).exclude(payment_type__code=103).count()
        fee_paid_ids=ExamRegistrationPaymentType.objects.filter(exam_registration__exam_id=obj.exam_id,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id=SUCCESS_STATE).exclude(payment_type__code=103).values_list('exam_registration_id',flat=True)
        fee_pending=ExamRegistrationPaymentType.objects.filter(exam_registration__exam_id=obj.exam_id,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id=PENDING_STATE).exclude(payment_type__code=103,exam_registration_id__in=fee_paid_ids).distinct('exam_registration__student_semester').count()
        reg_completed=ExamRegistrationPaymentType.objects.filter(exam_registration__exam_id=obj.exam_id,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id=SUCCESS_STATE).count()
        return{'examcode':examcode,'enrolled':enrolled,'reg_initiated':reg_initiated,'fee_concession':fee_concession,'fee_paid':fee_paid,'fee_pending':fee_pending,"reg_completed":reg_completed}


class ExaminationSerializers(serializers.ModelSerializer):
    
    

    class Meta:
        model = Examination
 
        fields = ["id","title","code"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
class ExaminationDistrictSerializer(serializers.ModelSerializer):
    district=serializers.CharField(source='exam_center.College.district.title')
    district_id=serializers.CharField(source='exam_center.College.district.id')
    colg_id=serializers.CharField(source='exam_center.College.id')
    colg_name=serializers.CharField(source='exam_center.College.name')
    colg_code=serializers.CharField(source='exam_center.College.code')
    class Meta:
        model = ExaminationCenterExamMapping
        fields = ["district","district_id","colg_id","colg_name","colg_code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }



#---------------------------College wise Exam Registration Approval Count Serilizer start------------------#




class DistrictSerializers(serializers.ModelSerializer):
    
    

    class Meta:
        model = District
 
        fields = ["id","title"]



class AffiliatedCollegeSerializer(serializers.ModelSerializer):
    
    class Meta:
        model= AffiliatedCollege
        fields=["id","name","code"]




class ExamRegistrationApprovalReportSerializer(serializers.ModelSerializer):
    details=serializers.SerializerMethodField()

    class Meta:
        model = ExaminationCenterExamMapping
        fields = ['id','details']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }

    def get_details(self,obj):
        exam_adm=ExaminationAdmissionYear.objects.filter(exam_id=obj.exam_id).values_list('admission_year_id',flat=True)
        examcode=obj.exam.code
        exam_prg_sem=ExamProgrammeSemesterMapping.objects.filter(exam_id=obj.exam_id).first()
        enrolled=SemesterRegistrationStatus.objects.filter(student_semester__colg_batch_prgm_sem__prgm_semester=exam_prg_sem.programme_semester,student_semester__colg_batch_prgm_sem__college_batch_prgm__batch_id__in=exam_adm,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College).count()
        reg_initiated=ExamRegistration.objects.filter(exam_id=obj.exam_id,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College).count()

        lecture_apvd=ExamRegistration.objects.filter(exam_id=obj.exam_id,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id__in=(LECTURE_APPROVED,HOD_APPROVED,PRINCIPAL_APPROVED,ACTIVE_STATE,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE)).count()

        hod_apvd=ExamRegistration.objects.filter(exam_id=obj.exam_id,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id__in=(HOD_APPROVED,PRINCIPAL_APPROVED,ACTIVE_STATE,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE)).count()

        principal_apvd=ExamRegistration.objects.filter(exam_id=obj.exam_id,student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id__in=(ACTIVE_STATE,PRINCIPAL_APPROVED,EXAM_CENTRE_ALLOCATED_STATE,HALLTICKET_GENERATE_STATE,HALLTICKET_PUBLISH_STATE)).count()

        reg_completed=ExamRegistrationPaymentType.objects.filter(exam_registration__exam_id=obj.exam_id,exam_registration__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college=obj.exam_center.College,status_id=SUCCESS_STATE).count()
        return{'examcode':examcode,'enrolled':enrolled,'reg_initiated':reg_initiated,'lecture_apvd':lecture_apvd,'hod_apvd':hod_apvd,'principal_apvd':principal_apvd,'reg_completed':principal_apvd}







#-----------------------College wise Exam Registration Approval Count Serilizer END-----------------------------#

#plvf mark     

class TeacherExamListSerializer(serializers.ModelSerializer):
    class Meta :
        model = Examination
        fields = ["id","title"]
        extra_kwargs = {
          'created_on': {'write_only': True},

          'updated_on': {'write_only': True},

          'created_by': {'write_only': True},

          'updated_by': {'write_only': True},      

          }
        
        
     
class TeacherCourseListSerializers(serializers.ModelSerializer):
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
            return programcoursesem.course.name + '(' + programcoursesem.sub_course.name +')' + '(' + programcoursesem.course.code +')'   
           
    def get_maximum_mark(self,obj):
        try:
            programcoursesem=ProgrammeCourseSemester.objects.filter(id=obj.id).first()
            courseid=programcoursesem.course.id
        
        
            CourseParametersobj=CourseParameters.objects.filter(code=MAX_ESA_COURSE_PARAM_CODE).first()
        
            courseparameterid=CourseParametersobj.id   
        
        
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=obj.programme_semester.id).first()
            programid=ProgrammeSemesterobj.programme.id
        
            programtypeobj=Programme.objects.filter(id=programid).first()
        
        
        
            CourseParametersProgrammeTypeobj=CourseParametersProgrammeType.objects.filter(course_parms_id=courseparameterid,programme_type_id=programtypeobj.programme_type.id).first()
            
            course_parampgmtyp_id=CourseParametersProgrammeTypeobj.id
            CourseParamsValueobj=CourseParamsValue.objects.filter(course_parms_programme_type_id=CourseParametersProgrammeTypeobj.id,course_id=courseid).first()
            course_parmas_value=CourseParamsValueobj.course_parmas_value
        
        
            return course_parmas_value
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return '-'




    
class StudentListSerializer(serializers.ModelSerializer):
    digital_false_number=serializers.SerializerMethodField()
    student_details_name=serializers.SerializerMethodField()
    student=serializers.SerializerMethodField()
    candidate_code=serializers.SerializerMethodField()
    
    class Meta:
        model = ExamRegistrationCourseMapper
        fields = ['id','digital_false_number','student_details_name','student','candidate_code','student_semester_course']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
        
    
    def get_digital_false_number(self,obj):
        
        DigitalFalseNumberobj=DigitalFalseNumber.objects.filter(exam_registration_course_id=obj.id).first()
        false_number=DigitalFalseNumberobj.id
        
        return false_number
       
    def get_student_details_name(self,obj):
        StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(id=obj.student_semester_course.id).first()
        studentsemid=StudentSemesterCourseobj.student_semester.id
        StudentSemesterobj=StudentSemester.objects.filter(id=studentsemid).first()
        student_detailsid=StudentSemesterobj.student_details.id
        StudentDetailobj=StudentDetail.objects.filter(id=student_detailsid).first()
        studentid=StudentDetailobj.student.id
        StudentBaseobj=StudentBase.objects.filter(id=studentid).first()
        userid=StudentBaseobj.user.id
        UserProfilesobj=UserProfiles.objects.filter(user_id=userid).first()
        full_name=UserProfilesobj.full_name
        return full_name
    
    def get_student(self,obj):
        StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(id=obj.student_semester_course.id).first()
        studentsemid=StudentSemesterCourseobj.student_semester.id
        StudentSemesterobj=StudentSemester.objects.filter(id=studentsemid).first()
        student_detailsid=StudentSemesterobj.student_details.id
        StudentDetailobj=StudentDetail.objects.filter(id=student_detailsid).first()
        studentid=StudentDetailobj.student.id
        return studentid
    def get_candidate_code(self,obj):
        StudentSemesterCourseobj=StudentSemesterCourse.objects.filter(id=obj.student_semester_course.id).first()
        studentsemid=StudentSemesterCourseobj.student_semester.id
        StudentSemesterobj=StudentSemester.objects.filter(id=studentsemid).first()
        student_detailsid=StudentSemesterobj.student_details.id
        StudentDetailobj=StudentDetail.objects.filter(id=student_detailsid).first()
        candidate_code=StudentDetailobj.candidate_code
        
        return candidate_code
    
    
    
    
    
class PLVFMarkEntryStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = PLVFMarkEntryStatus
        fields = ['id']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
        
        
        
        
        

class PlvfMarkStudentSerializer(serializers.ModelSerializer):
    candidate_name=serializers.SerializerMethodField()
    candidate_code=serializers.CharField(source='student_details.candidate_code')
    PLVF_marks=serializers.SerializerMethodField()
    class Meta:    
        model=StudentSemester
        fields=["id","candidate_code","candidate_name","PLVF_marks"]       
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
    
    def get_PLVF_marks(self,object):
        programme_semester=object.colg_batch_prgm_sem.prgm_semester
        progm_cours_sem=ProgrammeCourseSemester.objects.filter(
            programme_semester=programme_semester,
            course__course_type__code__in=[206,207,208,218,221]
        ).order_by('course_order')

        PLVFmark_list=[]
        for  k in progm_cours_sem:
            studcours=StudentSemesterCourse.objects.filter(student_semester=object,prgm_sem_course=k).first()
            if studcours:
                PLVFmark=PLVFMarkEntry.objects.filter(
                    student_semester_course=studcours,
                    digital_false_no__exam_registration_course__exam_registration__exam = self.context.get('exam_id')
                ).first()

                # print(f"[SER]{PLVFmark=}")
                if PLVFmark:
                    plvf_type = PLVFAddtioanMarkType.objects.get(code=PLVF_ADDITNL_TYPE_CODE_PROJECT_VIVA)
                    plvf_addtnl = PLVFAdditionalMarkEntry.objects.filter(plvf_dfm_mrk=PLVFmark).exclude(Q(plvf_addtnl_type=plvf_type)).first()

                    plvf_mrk = mark_decryption(PLVFmark.mark)
                    if plvf_addtnl:
                        addtnl_mrk = mark_decryption(plvf_addtnl.mark)
                        plvf_mrk = str(float(plvf_mrk) + float(addtnl_mrk))

                    # lenth=len(PLVFmark.mark) - 1
                    # myStr=PLVFmark.mark[2:lenth]
                   
                    # decrypted_message = f.decrypt((str(myStr).encode()))
                    # PLVFmark_dict= {'PLVFmark_mark': decrypted_message.decode()}
                    # PLVFmark_list.append(PLVFmark_dict)

                    PLVFmark_dict= {'PLVFmark_mark': plvf_mrk}
                    PLVFmark_list.append(PLVFmark_dict)
                  
                else:
                    PLVFmark_dict= {'PLVFmark_mark': 'NA'}
                    PLVFmark_list.append(PLVFmark_dict)
            else:
                PLVFmark_dict= {'internal_mark': 'NA'}
                PLVFmark_list.append(PLVFmark_dict)
        return PLVFmark_list
    
    
    
class ProgrammeSemesterlistSerializer(serializers.ModelSerializer):
    prgm_name=serializers.SerializerMethodField()
    prgm_code=serializers.SerializerMethodField()
    prgm_id=serializers.CharField(source='programme.id')
    semester_name=serializers.SerializerMethodField()
    semester_id=serializers.CharField(source='semester.id')
    class Meta:
        model = ProgrammeSemester
        fields = ['prgm_name','prgm_id','prgm_code','semester_name','semester_id']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
        }
        
    def get_prgm_name(self,obj):
        Programmeobj=Programme.objects.filter(id=obj.programme.id).first()
        
        a=Programmeobj.name
        
        return Programmeobj.title
    def get_prgm_code(self,obj):
        Programmeobj=Programme.objects.filter(id=obj.programme.id).first()
        
        a=Programmeobj.name
        
        return Programmeobj.code
    
    def get_semester_name(self,obj):
        SemesterMasterobj=SemesterMaster.objects.filter(id=obj.semester.id).first()
        
        return SemesterMasterobj.title
    
    
    
class AdmissionYearSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = AdmissionYearMaster
        fields = ['id','admission_year','academic_year']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
        
        
        
   
class ProgrammeCourseSemesterInnternalmarkserializer(serializers.ModelSerializer):
    prgm_course_sem_id =serializers.CharField(source='id')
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
           
            
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=obj.programme_semester.id).first()
            programid=ProgrammeSemesterobj.programme.id
    
            programtypeobj=Programme.objects.filter(id=programid).first()
            
            programtype=programtypeobj.programme_type.id
           
            coursparam=CourseParameters.objects.filter(code=MAX_CA_COURSE_PARAM_CODE).first()
            coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=programtype).first()
            coursparamval=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course=obj.course_id,sub_course=obj.sub_course).first()
            if(coursparamval):
                max_mark=coursparamval.course_parmas_value
                return max_mark
            else:
                return "NA"
        else:
            
            ProgrammeSemesterobj=ProgrammeSemester.objects.filter(id=obj.programme_semester.id).first()
            programid=ProgrammeSemesterobj.programme.id
    
            programtypeobj=Programme.objects.filter(id=programid).first()
            
            programtype=programtypeobj.programme_type.id
           
            coursparam=CourseParameters.objects.filter(code=MAX_CA_COURSE_PARAM_CODE).first()
            
            coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=programtype).first()
           
            coursparamvalu=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course_id=obj.course_id).first()
            
            if(coursparamvalu):
                max_mark=coursparamvalu.course_parmas_value
              
                return max_mark
            else:                
                return "NA"    




class ProgrammeClassSerializers(serializers.ModelSerializer):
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
class CondonationlistviewSerializer(serializers.ModelSerializer):
    
    candidatecode=serializers.SerializerMethodField()
    candidatename = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()
    collegecode = serializers.CharField(source='student_attendance.attendance_colg_working_day.attendance.colg_batch_prgm.college_programm.college_department.college.code')

    
    class Meta:
        model = CondonationApplication
        fields = ["id","candidatecode","candidatename","collegecode","att_shortage","status","status_label","student_attendance"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
        }
    def get_status_label(self,obj):
        status=obj.status.label
        return status
    def get_candidatecode(self,obj):
        cand=StudentDetail.objects.filter(student=obj.student_attendance.student).first()
        code=cand.candidate_code
        return code

    def get_candidatename(self,obj):
        stdet_obj = StudentDetail.objects.get(student=obj.student_attendance.student)
        usr_obj = UserProfiles.objects.get(user=obj.student_attendance.student.user)
        full_name = str(usr_obj.full_name)
        return full_name


class CondonationDocSerializer(serializers.ModelSerializer):
   
    class Meta:
        model=CondonationApplicationRequestDocument
        fields=["id","document_url","document_pic"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
   
        }       
        
class ProjectProgrammeCourseSemesterInnternalmarkserializer(serializers.ModelSerializer):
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

            coursparam=CourseParameters.objects.filter(code=MAX_ESA_COURSE_PARAM_CODE).first()
          
            CourseParametersProgrammeTypeobj=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type=obj.programme_semester.programme.programme_type).first()
           
            coursparamval=CourseParamsValue.objects.filter(course_parms_programme_type=CourseParametersProgrammeTypeobj,course=obj.course_id,sub_course=obj.sub_course).first()
           

            if(coursparamval):
                max_mark=coursparamval.course_parmas_value
                return max_mark
            else:
                
                return "NA"
        else:
            coursparam=CourseParameters.objects.filter(code=MAX_ESA_COURSE_PARAM_CODE).first()
            CourseParametersProgrammeTypeobj=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type=obj.programme_semester.programme.programme_type).first()
            
            coursparamval=CourseParamsValue.objects.filter(course_parms_programme_type=CourseParametersProgrammeTypeobj,course=obj.course_id,sub_course=obj.sub_course).first()
           
            if(coursparamval):
                max_mark=coursparamval.course_parmas_value
                return max_mark
            else:                
                return "NA"
            
class ExamcodeSerializer(serializers.ModelSerializer):
    class Meta:
        model=Examination
        fields=['id','code']
        
        
class CourseList(serializers.ModelSerializer):
    id=serializers.SerializerMethodField()
    title=serializers.SerializerMethodField()
    class Meta:
        model=CourseMaster
        fields=['id','title']
        
class PrintLogListSlzr(serializers.ModelSerializer):
        code=serializers.SerializerMethodField()
        cname=serializers.SerializerMethodField()
        lprint=serializers.SerializerMethodField()
        printedby=serializers.SerializerMethodField()   
        
        class Meta:
            model=NominalRolePrintStatus
            fields=['code','cname','lprint','printedby']
            
        def get_printedby(self,obj):
            try:
                printedby=UserProfiles.objects.filter(user_id=obj.updated_by_id).first().full_name
                print(obj.updated_by_id)
                return printedby
            except:
                return "NA"
        
        def get_lprint(self,obj):
            try:
                lprint=obj.updated_on
                # x=obj.updated_on
                # lprint=conv_dt(x)
                return lprint
            except:
                return "NA"
        
            
        def get_cname(self,obj):
            try:
                cname=AffiliatedCollege.objects.filter(id=obj.exam_center.College.id).first().name  
                return cname
            except:
                return "NA"
        
        def get_code(self,obj):
            try:
                code=AffiliatedCollege.objects.filter(id=obj.exam_center.College.id).first().code
                return code
            except:
                return "NA"
        
        


def conv_dt(timerec):
    dt = datetime.fromtimestamp(timerec).strftime('%d-%m-%y')
    #dt.replace(tzinfo=pytz.utc)
    
    return dt


class ExamRegistrationCentreMapperSerializer_examreglist(serializers.ModelSerializer):
    
    studentName=serializers.SerializerMethodField()
    gender = serializers.SerializerMethodField()
    courseCode=serializers.SerializerMethodField()
    exam_type = serializers.CharField(source='exam_registration.exam.exam_type.name')
    student_code = serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    student_examreg_status=serializers.CharField(source='exam_registration.status_id')

    class Meta:
        model = ExamRegistrationCentreMapper
        fields = ['studentName','gender','exam_type','courseCode','student_code','student_examreg_status']

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},
    
    }

    def get_gender(self,obj):
        try:
            gender_data = UserProfiles.objects.filter(user=obj.exam_registration.student_semester.student_details.student.user).first() 
            gen=gender_data.gender.name
            return {'gen':gen}
        except:
            return "N.A"


            
    def get_studentName(self,object):
        user=User.objects.filter(id=object.exam_registration.student_semester.student_details.student.user.id).first()
        stud_name= user.get_full_name() 
        return {'stud_name':stud_name}
    def get_courseCode(self,object):
        datanew=[]
        exam_id = self.context['exam_id']
        exmreg = ExamRegistrationCourseMapper.objects.filter(exam_registration__exam__id = exam_id,created_by_id = object.exam_registration.student_semester.student_details.student.user.id)
        # pcs=ProgrammeCourseSemester.objects.filter(programme_semester=object.exam_registration.student_semester.colg_batch_prgm_sem.prgm_semester).distinct('course_num','course__code').order_by('course_num')
        # ssc=StudentSemesterCourse.objects.filter(student_semester__student_details__student__user__id= object.exam_registration.student_semester.student_details.student.user.id).distinct('prgm_sem_course__course_num','prgm_sem_course__course__code').order_by('prgm_sem_course__course_num')
        # for pc in pcs:
            # for p in ssc:
            #   if pc.programme_semester == p.prgm_sem_course.programme_semester:
                    # datanew.append(p.prgm_sem_course.course_num)
            # return {'cs_code':datanew}

        for er in exmreg:
            datanew.append(er.student_semester_course.prgm_sem_course.course_num)
            datanew.sort()
        return {'cs_code':datanew} 

class AttProgrammeTypeProgrammeSerializers(serializers.ModelSerializer):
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
        return obj.programme_class.title + " "+ obj.title +" ("+ obj.code +")"   
    
#=====================================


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
