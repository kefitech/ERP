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
from django.db.models import F,Q
from functools import reduce
from rest_framework.authtoken.models import Token

import collections

import threading
from cryptography.fernet import Fernet

from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.loggings import logging


logger=logging.getLogger(__name__)

class CampExmPrgmSemSerializer(serializers.ModelSerializer):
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


class ExaminationScheduleCourseSerializer(serializers.ModelSerializer):
    # course_id not the actual id Error:
    # course_new_id gives actual course id 
    course_id=serializers.CharField(source='programme_semester_course.id',default='NA')
    course_new_id=serializers.CharField(source='programme_semester_course.course.id',default='NA')
    course_name=serializers.SerializerMethodField()
    course_code=serializers.CharField(source='programme_semester_course.course.code',default='NA')
    course_num = serializers.CharField(source='programme_semester_course.course_num')

    class Meta:
        model = ExaminationSchedule

        fields = ["id","course_id","course_name","course_code","course_new_id","course_num"]
        order_by = ['programme_semester_course.course_num']                                                                                                                            

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    def get_course_name(self,obj):
        if obj.programme_semester_course.sub_course:
            return obj.programme_semester_course.course.name +" ("+ obj.programme_semester_course.sub_course.name +")"
        else:
            return obj.programme_semester_course.course.name




class ExaminationScheduleCampSerializer(serializers.ModelSerializer):
    subcamp_id=serializers.CharField(source='camp_schedule.sub_camp.id')
    subcamp_name=serializers.CharField(source='camp_schedule.sub_camp.display_name')
    class Meta:
        model = CampScheduleCourse

        fields = ["subcamp_id","subcamp_name"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

class ScruitinyMemoDetailsSerializer(serializers.ModelSerializer):
    candidate_code=serializers.CharField(source='revaluation_application.exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()
    # std_email = serializers.CharField(source="revaluation_application.exam_registration.student_semester.student_details.student.user.email")
    exam_title = serializers.CharField(source='revaluation_application.exam_registration.exam.title')
    exam_code = serializers.CharField(source='revaluation_application.exam_registration.exam.code')
    course_code = serializers.CharField(source = 'digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code')
    course_name = serializers.CharField(source = 'digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name')
    ##Get course ..
    class Meta:
        model = RevaluationCourse

        fields = ["candidate_code","candidate_name","exam_title","exam_code","course_name","course_code"]
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    def get_candidate_name(self,obj):
        user_name=obj.revaluation_application.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name
        
    

# PRINT Serializer 1
class ScrutinyApplicationPrintSerializer(serializers.ModelSerializer):
    candidate_code=serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()

    # digitalfalseno=serializers.SerializerMethodField()

    course_data = serializers.SerializerMethodField()
    
    class Meta:
        model = RevaluationApplication

        fields = ["candidate_code","candidate_name","course_data",] #"digitalfalseno"
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

    def get_candidate_name(self,obj):
        user_name=obj.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name
    
    def get_course_data(self,obj):
        try:
            rev_crs = RevaluationCourse.objects.filter(revaluation_application = obj)
            rev_crs_det = ScruitinyCourseDataSerializer(rev_crs,many=True).data
            eval_det = ScrutinyEvaluationDetailsSerializer(rev_crs, many=True).data

            ### Merge both serializer datas ###
            ser_len = len(rev_crs_det)
            for indx in range(ser_len):
                rev_crs_det[indx].update(eval_det[indx])
            return rev_crs_det
        except Exception as e:
            logger.error(e, exc_info=True)


# print serializer 2
class ScrutinyApplicationPrintMinSerializer(serializers.ModelSerializer):

    candidate_code=serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()

    # digitalfalseno=serializers.SerializerMethodField()

    course_data = serializers.SerializerMethodField()

    class Meta:
        model = RevaluationApplication
        fields = ["candidate_code","candidate_name","course_data",] 
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    def get_candidate_name(self,obj):
        user_name=obj.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name
    
    def get_course_data(self,obj):
        try:
            rev_crs = RevaluationCourse.objects.filter(revaluation_application = obj)
            eval_det = ScrutinyEvaluationDetailsSerializer(rev_crs, many=True).data ###
            dfm_id = ScrutinyDFMSerializer(rev_crs, many=True).data ###

             ### Merge both serializer datas ###
            ser_len = len(eval_det)
            for indx in range(ser_len):
                eval_det[indx].update(dfm_id[indx])

            return eval_det
        except Exception as e:
            logger.error(e, exc_info=True)

        

class ScrutinyDFMSerializer(serializers.ModelSerializer):
    digitalfalseno = serializers.SerializerMethodField()
    course_id = serializers.CharField(source="digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id")

    class Meta:
        model = RevaluationCourse
        fields = ["digitalfalseno","course_id"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    
    def get_digitalfalseno(self,obj):
        try:

            dfm_id = obj.digital_false_no
            bund_cand = BundleCandidateMapper.objects.filter(digital_false_no = dfm_id).exclude(Q(status_id = DELIVERED_TO_CAMP)).first()
            qp_code = bund_cand.bundle.qp_code


            exm_cour_obj = dfm_id.exam_registration_course
            dfn_data = exm_cour_obj.id
            final_dfn = "|".join([str(dfn_data), str(qp_code)])

            with open ("public_key.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            encrypted_message = f.encrypt(str(final_dfn).encode())
            # decrypted_message = f.decrypt(encrypted_message)

            return encrypted_message
        
        except Exception as e:
            logger.error(e,exc_info=True)
    



class ScruitinyCourseDataSerializer(serializers.ModelSerializer):
    """
    Takes RevaluationCourse obj as input
    Returns revaluation course data
    """
    rev_course_id = serializers.IntegerField(source = "id")
    course_id = serializers.CharField(source = "digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id")
    course_name = serializers.CharField(source = "digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name")
    course_code = serializers.CharField(source = "digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code")
    course_num = serializers.CharField(source = "digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course_num")
    rev_status = serializers.CharField(source = "status.label")
    camp_id = serializers.SerializerMethodField()

    # actual_mark = serializers.SerializerMethodField()
    final_mark  = serializers.SerializerMethodField()
    

    class Meta:
        model = RevaluationCourse
        fields = ["rev_course_id","course_id","course_name","course_code","course_num","rev_status","final_mark","camp_id"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
        
    def get_final_mark(self,obj):

        decrypted_mark = mark_decryption(obj.actual_mark)
        return decrypted_mark

    def get_camp_id(self,obj):
        try:
            # revaluationcourse__digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in
            # bnd_cnd_mpper = BundleCandidateMapper.objects.filter(digital_false_no= obj.digital_false_no,status_id = DELIVERED_TO_CAMP).last()
            bnd_cnd_mpper = BundleCandidateMapper.objects.filter(digital_false_no= obj.digital_false_no,status_id__in = [ACTIVE_STATE,DELIVERED_TO_CAMP]).last()

            bndl = bnd_cnd_mpper.bundle
            bund_cmp = BundleCamp.objects.filter(bundle=bndl).last()
            return str(bund_cmp.sub_camp.id)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"

class ScrutinyEvaluationDetailsSerializer(serializers.ModelSerializer):
    """
    Takes RevaluationCourse obj as input
    Returns data of all three evaluations of each course
    """

    bundle_code_list = serializers.SerializerMethodField()
    sequece_number_list = serializers.SerializerMethodField()
    examiner_details_list = serializers.SerializerMethodField()
    marks_list = serializers.SerializerMethodField()
    camp_name = serializers.SerializerMethodField()

    class Meta:
        model = RevaluationCourse
        fields = ["bundle_code_list","sequece_number_list","examiner_details_list","marks_list","camp_name"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

    def get_bundle_code_list(self,obj):
        try:
            bundle_code = {"eval1":"-",
                          "eval2":"-",
                          "eval3":"-"
                          }
            dfm_id = obj.digital_false_no
            bund_cand = BundleCandidateMapper.objects.filter(digital_false_no = dfm_id, status_id__in = (ACTIVE_STATE, BUNDLE_HOLD)).order_by('bundle_id')
            bund_list = [x.bundle.bundle_code for x in bund_cand if x.bundle.exam_center is None]


            ### In case of PG 3rd evaluation multiple bundle codes are possible ###
            bundle_code["eval1"] = bundle_code["eval2"] = bund_list[0]

            if len(bund_list) > 1:
                bundle_code['eval3'] = bund_list[1]

            return bundle_code
        
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"
    

    def get_sequece_number_list(self,obj):
        try:

            Sequence_number = {"eval1":"-",
                          "eval2":"-",
                          "eval3":"-"
                          }
            
            dfm_id = obj.digital_false_no
            bund_cand = BundleCandidateMapper.objects.filter(digital_false_no = dfm_id, status_id__in = (ACTIVE_STATE, BUNDLE_HOLD)).order_by('bundle_id')
            seq_list = [x.sequence_no for x in bund_cand if x.bundle.exam_center is None]
            
            ### In case of PG 3rd evaluation multiple sequence number are possible ###
            Sequence_number["eval1"]= Sequence_number["eval2"] = seq_list[0]

            if len(seq_list) > 1:
                Sequence_number['eval3'] = seq_list[1]

            return Sequence_number
        
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"

    
    def get_examiner_details_list(self,obj):
        try:
            dfm_id = obj.digital_false_no
            exmnr_fn = ExaminerFalseNumber.objects.filter(digital_false_no = dfm_id)
            ### The number of entry in {exmnr_fn} depends on the number of evaluations undergone 1 2 3 ###

            detail = {"eval1":{"name":"-", "contact":"-"},
                      "eval2":{"name":"-", "contact":"-"},
                      "eval3":{"name":"-", "contact":"-"}}


            for obj in exmnr_fn:
                try:

                    if obj.evaluation_type.id == 1: # 1st eval
                        examiner_name, examiner_contact = examiner_details_get(obj)
                        detail["eval1"]["name"] = examiner_name
                        detail["eval1"]["contact"] = examiner_contact

                    elif obj.evaluation_type.id == 2:
                        examiner_name, examiner_contact = examiner_details_get(obj)
                        detail["eval2"]["name"] = examiner_name
                        detail["eval2"]["contact"] = examiner_contact

                    elif  obj.evaluation_type.id == 3:
                        examiner_name, examiner_contact = examiner_details_get(obj)
                        detail["eval3"]["name"] = examiner_name
                        detail["eval3"]["contact"] = examiner_contact

                except:
                    pass

            return detail
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"


    
    def get_marks_list(self,obj):
        try:
            
            mark = {"eval1":"-",
                      "eval2":"-",
                      "eval3":"-"}

            dfm_id = obj.digital_false_no
            exmnr_fn = ExaminerFalseNumber.objects.filter(digital_false_no = dfm_id)
            ### The number of entry in {exmnr_fn} depends on the number of evaluations undergone 1 2 3 ###

            for obj in exmnr_fn:
                try:
                    if obj.evaluation_type.id == 1:
                        decrypted_mark = decrypted_mark_get(obj)
                        mark["eval1"]= decrypted_mark

                    elif obj.evaluation_type.id == 2:
                        decrypted_mark = decrypted_mark_get(obj)
                        mark["eval2"] = decrypted_mark

                    elif  obj.evaluation_type.id == 3:
                        decrypted_mark = decrypted_mark_get(obj)
                        mark["eval3"] = decrypted_mark

                except:
                    pass
            return mark
        except Exception as e:
            logger.error(e, exc_info=True)
            return "NA"

    def get_camp_name(self,obj):
        try:
            # revaluationcourse__digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in
            bnd_cnd_mpper = BundleCandidateMapper.objects.filter(digital_false_no= obj.digital_false_no).last()

            bndl = bnd_cnd_mpper.bundle
            bund_cmp = BundleCamp.objects.filter(bundle=bndl).last()
            return str(bund_cmp.sub_camp.name)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"
#=========================================================================#
#       Additional Functions for ScruitinyCourseDataSerializer            #
#=========================================================================#

def examiner_details_get(examnr_fNo):
    """
    Returns the examiner_name, examiner_contact of given input of ExaminerFalseNumber__object
    """
    camp_role_alloc = CampRoleAllocation.objects.filter(id = examnr_fNo.camp_rol_allo.id)
    examiner = camp_role_alloc[0].camp_user
    user_profile = UserProfiles.objects.filter(user = examiner)

    name = user_profile[0].full_name
    contact = user_profile[0].mobile_number

    return name, contact

def decrypted_mark_get(examnr_fNo):
    exmr_fn_mrk = ExaminerFalseNumberMark.objects.filter(examiner_false_number = examnr_fNo)
    ### decryptionProcess  ###
    if exmr_fn_mrk:
            encryp_mark = exmr_fn_mrk[0].mark
            decry_mark = mark_decryption(encryp_mark)
    else:
        decry_mark = NO_MARK_ENTRY #No mark
    return decry_mark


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

#=========================================================================#
#                                   END                                   #
#=========================================================================#


class CollegewiseScrutinyCourseSerializer(serializers.ModelSerializer):
    candidate_code=serializers.CharField(source='revaluation_application.exam_registration.student_semester.student_details.candidate_code')
    #college_code=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')
    candidate_name=serializers.SerializerMethodField()
    course_num=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course_num')
    #college_name=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')
    status_id=serializers.CharField(source='revaluation_application.status_id')
    digital=serializers.CharField(source='digital_false_no')
    revid=serializers.CharField(source='revaluation_application.id')
    class Meta:
        model = RevaluationApplication

        fields = ["course_num","candidate_code","candidate_name","status_id","digital","revid"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    def get_candidate_name(self,obj):
        user_name=obj.revaluation_application.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name
    # def get_course_no(self,obj):
    #     user_name=obj.select_related('psc__course_num').filter()all()
    #     return user_name




class CourseNumberSerializer(serializers.ModelSerializer):
    course_num=serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course_num')
    class Meta:
        model = RevaluationCourse

        fields = ["course_num"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

class ProgramCourseListSerializersNew(serializers.ModelSerializer):

    course_name=serializers.SerializerMethodField()
    course_id=serializers.IntegerField(source="course.id",read_only=True)
    course_code=serializers.CharField(source="course.code",read_only=True)

    class Meta:
        model = ProgrammeCourseSemester

        fields = ["id","course_name","course_id","course_code","course_num"]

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

class PaymentStatusSerializerNew(serializers.ModelSerializer):
    #cand_code = serializers.CharField(source="exam_registration.student_semester.student_details.candidate_code")
    #exam_details = serializers.CharField(source="exam_registration.exam.title")
    #tblid=serializers.SerializerMethodField()

    #txn_date =  serializers.DateTimeField(default='NA',format="%d-%m-%Y")
    class Meta:
        model = tbl_payment_details
        fields = ["bank_ref_no","system_unique_id","receipt_no","txn_id","amount","status","status_desc","refund_status","response_input","txn_date"]
    extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
    def get_tblid(self,obj):

        try:

            objid=obj.id

            return objid
        except:
            return "NA"

#UI application list serializer
class ScrutinyApplicationSerializer(serializers.ModelSerializer):
    
    candidate_code=serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    course_num=serializers.SerializerMethodField()
    candidate_name=serializers.SerializerMethodField()
    # dfm_list = serializers.SerializerMethodField()

    course_data = serializers.SerializerMethodField()
    
    class Meta:
        model = RevaluationApplication

        fields = ["candidate_code","candidate_name","course_num","course_data"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    def get_candidate_name(self,obj):
        user_name=obj.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name

    
    def get_course_num(self,obj):
        try:
            rev_course_objs = RevaluationCourse.objects.filter(revaluation_application = obj)

            prg_crs_id_list = [x.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.id for x in rev_course_objs]
            prg_crs_sem_obj = ProgrammeCourseSemester.objects.filter(id__in =prg_crs_id_list).order_by("course_num")

            course_num_list = [x.course_num for x in prg_crs_sem_obj]
            
            return course_num_list
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_course_data(self,obj):
            
        rev_course_obj = RevaluationCourse.objects.filter(revaluation_application= obj.id)
        course_data = ScruitinyCourseDataSerializer(rev_course_obj,many=True).data
        return course_data

class CollegewiseScrutinyApplicationSerializer(serializers.ModelSerializer):

    candidate_code=serializers.CharField(source='exam_registration.student_semester.student_details.candidate_code')
    college_code=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')
    candidate_name=serializers.SerializerMethodField()
    college_name=serializers.CharField(source='exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name')

    class Meta:
        model = RevaluationApplication

        fields = ["college_code","college_name","candidate_code","candidate_name","status_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    def get_candidate_name(self,obj):
        user_name=obj.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name

class EmailOTPSerializer(serializers.Serializer):
    email = serializers.EmailField(min_length=2)

    class Meta:
        fields = ['email']

class ExamScheduleNewSerializer(serializers.ModelSerializer):

    examiner=serializers.SerializerMethodField()
    course=serializers.CharField(source='exam_schedule.programme_semester_course.course.name')
    prgm = serializers.CharField(source='exam_schedule.programme_semester_course.programme_semester.programme.title')

    class Meta:
        model = CampScheduleCourse

        fields = ["id","prgm","course","examiner"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }


    def get_examiner(self,obj):
        userids=obj.camp_schedule.camproleallocation_set.all().select_related('camp_user').values_list('camp_user')

        namesandclg=CollegeTeacher.objects.filter(teacher__user_id__in=userids).select_related('teacher','teacher__user').prefetch_related('teacher__user__student_image').values(teacher_name=F('teacher__user__student_image__full_name'),college_name=F('college__name')).all()
        return namesandclg
        #return None

class PaymentStatusSerializer(serializers.ModelSerializer):
    cand_code = serializers.CharField(source="exam_registration.student_semester.student_details.candidate_code")
    exam_details = serializers.CharField(source="exam_registration.exam.title")
    tblid=serializers.SerializerMethodField()

    txn_date =  serializers.DateTimeField(default='NA',format="%d-%m-%Y")
    class Meta:
        model = tbl_payment_details
        fields = ["bank_ref_no","system_unique_id","receipt_no","txn_id","amount","status","status_desc","refund_status","response_input","cand_code","exam_details","txn_date","tblid"]
    extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }
    def get_tblid(self,obj):

        try:

            objid=obj.id

            return objid
        except:
            return "NA"

class StuedSectionSerializer(serializers.ModelSerializer):
    student_id = serializers.CharField(source ='student_details.student.user.id')
    student_name = serializers.CharField(source ='student_details.student.user.username')
    community=serializers.CharField(source="student_details.student.community.name",read_only=True)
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
    collegecode=serializers.SerializerMethodField()
    email=serializers.SerializerMethodField()
    phone=serializers.SerializerMethodField()
    religion=serializers.SerializerMethodField()
    programme_code = serializers.CharField(source="colg_batch_prgm_sem.prgm_semester.programme.code",read_only=True)
    semester = serializers.CharField(source="colg_batch_prgm_sem.prgm_semester.semester.title",read_only=True)
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
    class Meta:
        model = StudentSemester
        fields = ['id','student_id','student_name','candidate_code','programme','gender','caste','dateofbirth','photo_url','address','subcaste','community','college','fee','student_full_name','phone','semester','programme_code','religion','email','collegecode']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

    def get_student_full_name(self,obj):
        user=obj.student_details.student.user
        name= UserProfiles.objects.filter(user=user).first().full_name


        return  name

    def get_college(self,obj):
        try:
            community=obj.student_details
            studsem=StudentSemester.objects.filter(student_details=community.id).last()
            college=studsem.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.name
            return college
        except:
            return "NA"
    def get_collegecode(self,obj):

        try:
            community=obj.student_details
            studsem=StudentSemester.objects.filter(student_details_id=community.id).last()
            collegecode=studsem.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code
            return collegecode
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
    def get_phone(self,obj):

        user=obj.student_details.student.user
        num= UserProfiles.objects.filter(user=user).first().mobile_number

        return  num
    def get_email(self,obj):

        user=obj.student_details.student.user
        email= UserProfiles.objects.filter(user=user).first().user.email

        return email
    def get_caste(self,obj):

        try:

            user=obj.student_details.student.user
            caste = UserProfiles.objects.filter(user=user).first().caste.name

            return  caste
        except:
            return "NA"
    def get_religion(self,obj):

        try:

            user=obj.student_details.student.user
            religion = UserProfiles.objects.filter(user=user).first().caste.religion.name

            return  religion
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
        dob = UserProfiles.objects.filter(user=user).first().date_of_birth.strftime("%d-%m-%Y")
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

class QpCodeSerializer(serializers.ModelSerializer):
    qpcode=serializers.CharField(source='qp.qp_code')

    class Meta:
        model = QuestionPaperExamMapper

        fields = ["qpcode"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

class ExaminerallocationDataobjectSerializers(serializers.ModelSerializer):
    first_name=serializers.CharField(source="camp_user.first_name",read_only=True)
    last_name=serializers.CharField(source="camp_user.last_name",read_only=True)
    # user_id=serializers.IntegerField(source="camp_user.id",read_only=True)
    class Meta:
        model = CampRoleAllocation
        fields = ["first_name","last_name"]
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True}
        }



class ProgramtypemasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeTypeMaster

        fields=["id","code","title","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

class ProgramGroupMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeGroupMaster

        fields=["id","title","code","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

class ProgramClassMasterSerializers(serializers.ModelSerializer):
    class Meta:
        model=ProgrammeClassMaster

        fields=["id","title","code","description"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

class ProgramSerializers(serializers.ModelSerializer):
    programme_id=serializers.CharField(source="id")
    class Meta:

        model=Programme
        fields=["programme_id","title","code"]

        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

class ProgramSemesterSerializer(serializers.ModelSerializer):
    sem_id=serializers.CharField(source='semester.id')
    sem_title=serializers.CharField(source='semester.title')
    sem_code=serializers.CharField(source='semester.code')

    class Meta:
        model = ProgrammeSemester

        fields = ["id","sem_id","sem_title","sem_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},

            }

class CampExamProgramSemSerializer(serializers.ModelSerializer):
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

class PgmCourseSer(serializers.ModelSerializer):
    id=serializers.SerializerMethodField()
    title=serializers.SerializerMethodField()
    code=serializers.SerializerMethodField()
    subcourse = serializers.SerializerMethodField()
    pgmcosid=serializers.SerializerMethodField()
    pgmsemid=serializers.SerializerMethodField()
    class Meta:
        model=ExaminationSchedule
        fields = ['id','title','code','subcourse','pgmcosid','pgmsemid']
    def get_title(self,o):
        try:
            id=CourseMaster.objects.get(id=o.course_id).title
            return id
        except:
            return "NA"
    def get_code(self,o):
        try:
            code=CourseMaster.objects.get(id=o.course_id).code
            return code
        except:
            return "NA"
    def get_subcourse(self,o):
        try:
            id=o.subcourse
            return id
        except:
            return "NA"
    def get_pgmcosid(self,o):
        try:
            id=o.id
            return id
        except:
            return "NA"
    def get_pgmsemid(self,o):
        try:
            id=o.programme_semester_id
            return id
        except:
            return "NA"
    def get_id(self,o):
        try:
            id=o.course_id
            return id
        except:
            return "NA"

class CollegeScrutinyCourseSerializer(serializers.ModelSerializer):
    college_code=serializers.CharField(source='revaluation_application.exam_registration.student_semester.colg_batch_prgm_sem.college_batch_prgm.college_programm.college_department.college.code')
    candidate_code=serializers.CharField(source='revaluation_application.exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()

    status_id=serializers.CharField(source='revaluation_application.status_id')
    class Meta:
        model = RevaluationApplication

        fields = ["college_code","candidate_code","candidate_name","status_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }



    def get_candidate_name(self,obj):
        user_name=obj.revaluation_application.exam_registration.student_semester.student_details.student.user.get_full_name()
        return user_name


class StudentSectionSerializer(serializers.ModelSerializer):
    candidate_code = serializers.CharField(source ='student_details.candidate_code')
    student_full_name=serializers.SerializerMethodField()
    photo_url = serializers.SerializerMethodField()
    class Meta:
        model = StudentSemester
        fields = ['candidate_code','student_full_name','photo_url']
        extra_kwargs = {
        'created_on': {'write_only': True},
        'updated_on': {'write_only': True},
        'created_by': {'write_only': True},
        'updated_by': {'write_only': True},

        }

    def get_student_full_name(self,obj):
        user=obj.student_details.student.user
        name= UserProfiles.objects.filter(user=user).first().full_name
        return  name

    def get_photo_url(self,obj):

        user=obj.student_details.student.user
        prfile=UserProfiles.objects.filter(user=user).first().profile_pic
        bytess = base64.b64decode(prfile)
        image_url = base64.b64encode(bytess).decode()
        return image_url

class StudentMarkDecryptSerializer(serializers.ModelSerializer):
    pass