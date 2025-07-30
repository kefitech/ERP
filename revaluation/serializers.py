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

import threading
from cryptography.fernet import Fernet

from simple_history.utils import bulk_create_with_history,bulk_update_with_history

from util.loggings import logging

logger=logging.getLogger(__name__)


def mark_decrypt(data):
    with open("pvt_key_me.pem", "r") as privatefile:
        private_key=privatefile.read()
    f=Fernet(private_key.encode())
    decrypted_mark = f.decrypt((str(data[2:len(data)-1]).encode())).decode()
    return decrypted_mark

def round_to_nearest_integer(number):
    if number - int(number) < 0.5:
        return int(number)
    else:
        return int(number) + 1

class RevaluationCourseApplicationSerializer(serializers.ModelSerializer):
    
    candidate_code=serializers.CharField(source='digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()
    bundle_code=serializers.SerializerMethodField()
    sequence_number=serializers.SerializerMethodField()
    subjectmark=serializers.SerializerMethodField()
    actual_mark=serializers.SerializerMethodField()
    lvl1_mark = serializers.SerializerMethodField()
    lvl2_mark = serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    total_mark = serializers.SerializerMethodField()
    course_id = serializers.CharField(source = "digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id")
    encrypted_dfm = serializers.SerializerMethodField()
    qp_code = serializers.SerializerMethodField()
    camp_name = serializers.SerializerMethodField()
    dfm_id = serializers.IntegerField(source = "digital_false_no.id")

    class Meta:
        model = RevaluationCourse

        fields = ["candidate_code","candidate_name","bundle_code","sequence_number","actual_mark","subjectmark","course","lvl1_mark","lvl2_mark","course_id","total_mark","encrypted_dfm","qp_code","camp_name","dfm_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

    def get_candidate_name(self,obj):
        user_name=obj.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.student_image.first().full_name
        return user_name

    def get_bundle_code(self,obj):
        try:
            # bundle_code=obj.revaluation_application.revaluationcourse_set.first().digital_false_no.bundlecandidatemapper_set.first().bundle.bundle_code
            buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            bundle_code = buncandidate.bundle.bundle_code
            return bundle_code
            
        except Exception as e:
            return "NA"
    def get_sequence_number(self,obj):
        try:
            buncandidate =BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            number=buncandidate.sequence_no
            return number
        except Exception as e:
            return "NA"
    def get_subjectmark(self,obj):
        try:
            falsemark = FalseNumberMark.objects.filter(digital_false_no = obj.digital_false_no).last()
            mark=mark_decrypt(falsemark.mark)
            return mark
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"
        
    def get_course(self,obj):
        if obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course:
            return obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name +" ("+ obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.name +")"
        else:
            return obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name

    def get_lvl1_mark(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            return "NV" 
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
        
    def get_lvl2_mark(self,obj):
        try:
            # lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            lvl2_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl2_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            else:
                nxt_lvl_chck = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no=obj.digital_false_no,evaluation_type = lvl2_id).exists()
                if nxt_lvl_chck:
                    return "NV"
                else:
                    return "NA"
                    # return "70"
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
    def get_actual_mark(self,obj):
        try:
            normal_evln_mrk=FalseNumberMark.objects.filter(digital_false_no=obj.digital_false_no).first().mark
            mark = mark_decrypt(normal_evln_mrk)
            return mark
        except Exception as e:
            return "Act mrk"

    def get_total_mark(self,obj):
        try:
            bundle=BundleCandidateMapper.objects.filter(status_id=ACTIVE_STATE, digital_false_no=obj.digital_false_no).last().bundle
            course=bundle.programme_course_semester.course
            prg_type=bundle.programme_course_semester.programme_semester.programme.programme_type
            maxMark=CourseParamsValue.objects.filter(course_parms_programme_type__programme_type=prg_type, status_id=ACTIVE_STATE,course=course, course_parms_programme_type__course_parms__code=MAX_ESA_COURSE_PARAM_CODE).last().course_parmas_value

            return maxMark
        except Exception as e:
            return "--"
    
    def get_encrypted_dfm(self,obj):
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

    def get_qp_code(self,obj):
        try:
            buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            bundle_code = buncandidate.bundle.qp_code
            return bundle_code
        except Exception as e:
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
        
class RevaluationApplicationPrintSerializer(serializers.ModelSerializer):
    candidate_code=serializers.CharField(source='revaluation_application.exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()
    bundle_code=serializers.SerializerMethodField()
    sequence_number=serializers.SerializerMethodField()
    digitalfalseno=serializers.SerializerMethodField()
    subjectmark=serializers.SerializerMethodField()
    course = serializers.SerializerMethodField()
    qp_code = serializers.SerializerMethodField()
    class Meta:
        model = RevaluationCourse

        fields = ["candidate_code","candidate_name","bundle_code","sequence_number","digitalfalseno","subjectmark","course","qp_code"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

    def get_candidate_name(self,obj):
        user_name=obj.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.student_image.first().full_name
        return user_name

    def get_bundle_code(self,obj):
        try:
            buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            bundle_code = buncandidate.bundle.bundle_code
            return bundle_code
        except Exception as e:
            return "NA"

    def get_sequence_number(self,obj):
        try:
            buncandidate =BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            number=buncandidate.sequence_no
            return number
        except Exception as e:
            return "NA"
    def get_digitalfalseno(self,obj):
        # qp_code=bundle_code=obj.revaluation_application.revaluationcourse_set.first().digital_false_no.bundlecandidatemapper_set.first().bundle.qp_code
        buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
        qp_code = buncandidate.bundle.qp_code
        
        studsem=StudentSemester.objects.filter(student_details=obj.revaluation_application.exam_registration.student_semester.student_details)
        examreg=ExamRegistration.objects.filter(exam=obj.revaluation_application.exam_registration.exam,student_semester__in=studsem).first()
        studcours=StudentSemesterCourse.objects.filter(prgm_sem_course=obj.revaluation_application.revaluationcourse_set.first().digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course
        ,student_semester__in=studsem).first()
        exam_registration_course=ExamRegistrationCourseMapper.objects.filter(exam_registration=obj.revaluation_application.exam_registration,student_semester_course=studcours).first()
        digital=DigitalFalseNumber.objects.filter(exam_registration_course__exam_registration=obj.revaluation_application.exam_registration,exam_registration_course__student_semester_course=studcours).first()
        exm_cour_obj = digital.exam_registration_course
        dfn_data = exm_cour_obj.id
        final_dfn = "|".join([str(dfn_data), str(qp_code)])
        key = Fernet.generate_key()
        with open ("public_key.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        encrypted_message = f.encrypt(str(final_dfn).encode())
        # decrypted_message = f.decrypt(encrypted_message)
        return encrypted_message
    def get_subjectmark(self,obj):
        try:
            falsemark = FalseNumberMark.objects.filter(digital_false_no = obj.digital_false_no).last()
            mark=mark_decrypt(falsemark.mark)
            return mark
        except:
            return "--"
    def get_course(self,obj):
        if obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course:
            return obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name +" ("+ obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.name +")"
        else:
            return obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
    def get_qp_code(self,obj):
        try:
            buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            bundle_code = buncandidate.bundle.qp_code
            return bundle_code
        except Exception as e:
            return "NA"




class RevCampmarkfetchserializer(serializers.ModelSerializer):
    dfm_id = serializers.CharField(source='digital_false_no.id')   
    qr_code = serializers.SerializerMethodField()
    chief_first = serializers.SerializerMethodField()
    addnlexnr_first = serializers.SerializerMethodField()
    chief_second = serializers.SerializerMethodField()
    addnlexnr_second = serializers.SerializerMethodField()
    orginal_mark = serializers.SerializerMethodField()
    total_mark = serializers.SerializerMethodField()
    final_mark = serializers.SerializerMethodField()
    


    class Meta :

        model = RevaluationFalseNumberMark

        fields = ["id","dfm_id","qr_code","chief_first","addnlexnr_first","chief_second","addnlexnr_second","total_mark","final_mark","result_status","orginal_mark"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True},
        }

    def get_chief_first(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            total = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__camp_rol_allo__camp_group__group__name=CHIEF_EXAMINER,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if total != None:
                return mark_decrypt(total.mark)
            return "--" 
        except:
            return "NA"     


    def get_addnlexnr_first(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            total = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__camp_rol_allo__camp_group__group__name=ADDITIONAL_EXAMINER,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if total != None:
                return mark_decrypt(total.mark)
            return "--"  
        except:
            return "NA" 



    def get_chief_second(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            total = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__camp_rol_allo__camp_group__group__name=CHIEF_EXAMINER,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if total != None:
                return mark_decrypt(total.mark)
            return "--" 
        except:
            return "NA"     


    def get_addnlexnr_second(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            total = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__camp_rol_allo__camp_group__group__name=ADDITIONAL_EXAMINER,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if total != None:
                return mark_decrypt(total.mark)
            return "--"  
        except:
            return "NA"  

    def get_orginal_mark(self,obj):
        try:
            fnm = FalseNumberMark.objects.filter(digital_false_no = obj.digital_false_no).last()
            mark  = mark_decrypt(fnm.mark)
            return mark    
        except:
            return "NA"   
        

    def get_total_mark(self,obj):
        try:
            bundle=BundleCandidateMapper.objects.filter(status_id=ACTIVE_STATE, digital_false_no=obj.digital_false_no).last().bundle
            course=bundle.programme_course_semester.course
            prg_type=bundle.programme_course_semester.programme_semester.programme.programme_type
            maxMark=CourseParamsValue.objects.filter(course_parms_programme_type__programme_type=prg_type, status_id=ACTIVE_STATE,course=course, course_parms_programme_type__course_parms__code=MAX_ESA_COURSE_PARAM_CODE).last().course_parmas_value
            return maxMark
        except:
            return "NA"     




    def get_final_mark(self,obj):
        try:
            mark  = mark_decrypt(obj.mark)
            return mark    
        except:
            return "NA"   



    def get_qr_code(self,obj):
        try:     

            qp_code = BundleCandidateMapper.objects.filter(digital_false_no=obj.digital_false_no).last().bundle.qp_code
            digital=DigitalFalseNumber.objects.filter(id=obj.digital_false_no.id).first()
            exm_cour_obj = digital.exam_registration_course
            dfn_data = exm_cour_obj.id
            final_dfn = "|".join([str(dfn_data), str(qp_code)])
            key = Fernet.generate_key()
            with open ("public_key_nominal.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            encrypted_message = f.encrypt(str(final_dfn).encode())
    


            return str(encrypted_message)
        except: 
            return "NA"        
        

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
            
        rev_crs = RevaluationCourse.objects.filter(revaluation_application= obj.id)
        course_data = ScruitinyCourseDataSerializer(rev_crs,many=True).data

        eval_det = ScrutinyEvaluationDetailsSerializer(rev_crs, many=True).data

            ### Merge both serializer datas ###
        ser_len = len(course_data)
        for indx in range(ser_len):
            course_data[indx].update(eval_det[indx])
        
        return course_data
        # return course_data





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
    # actual_mark = serializers.SerializerMethodField()
    final_mark  = serializers.SerializerMethodField()
    

    class Meta:
        model = RevaluationCourse
        fields = ["rev_course_id","course_id","course_name","course_code","course_num","rev_status","final_mark",]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
        
    def get_final_mark(self,obj):
        normal_evln_mrk=FalseNumberMark.objects.filter(digital_false_no=obj.digital_false_no).first().mark
        mark = mark_decrypt(normal_evln_mrk)
        return mark



class ScrutinyEvaluationDetailsSerializer(serializers.ModelSerializer):
    """
    Takes RevaluationCourse obj as input
    Returns data of all three evaluations of each course
    """

    bundle_code_list = serializers.SerializerMethodField()
    sequece_number_list = serializers.SerializerMethodField()
    examiner_details_list = serializers.SerializerMethodField()
    marks_list = serializers.SerializerMethodField()
    
    class Meta:
        model = RevaluationCourse
        fields = ["bundle_code_list","sequece_number_list","examiner_details_list","marks_list"]
        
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
            bund_cand = BundleCandidateMapper.objects.filter(digital_false_no = dfm_id, status_id__in = (ACTIVE_STATE, BUNDLE_HOLD))
            bund_list = [x.bundle.bundle_code for x in bund_cand]

            ### In case of PG 3rd evaluation multiple bundle codes are possible ###
            bundle_code["eval1"]= bundle_code["eval2"] = bund_list[0]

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
            bund_cand = BundleCandidateMapper.objects.filter(digital_false_no = dfm_id, status_id__in = (ACTIVE_STATE, BUNDLE_HOLD))
            seq_list = [x.sequence_no for x in bund_cand]
            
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





class RevaluationStatusReportSerializer(serializers.ModelSerializer):
    """
    Takes RevaluationCourse obj as input
    Returns evaluation level details.
    """
    cnd_code = serializers.CharField(source='revaluation_application.exam_registration.student_semester.student_details.candidate_code')
    cnd_id = serializers.CharField(source='revaluation_application.exam_registration.student_semester.student_details.student.user.id')
    cnd_name = serializers.SerializerMethodField()
    course_num = serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course_num')
    course_id = serializers.CharField(source='digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id')
    course_name = serializers.CharField(source = 'digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name')
    course_code = serializers.CharField(source = 'digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code')
    org_mrk = serializers.SerializerMethodField()
    new_mrk = serializers.SerializerMethodField()
    lvl1_mrk = serializers.SerializerMethodField()
    lvl2_mrk = serializers.SerializerMethodField()
    lvl3_mrk = serializers.SerializerMethodField()
    rev_crs_id = serializers.CharField(source="id")
    rev_status = serializers.CharField(source="status.label")
    camp_id = serializers.SerializerMethodField()
    

    class Meta:
        model = RevaluationCourse
        fields = ["course_id","rev_crs_id","rev_status","cnd_code","cnd_id","cnd_name","course_num","org_mrk","lvl1_mrk","lvl2_mrk","lvl3_mrk","course_name","course_code","camp_id","new_mrk"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

    def get_cnd_name(self,obj):
        try:
            user_name=obj.revaluation_application.exam_registration.student_semester.student_details.student.user.get_full_name()
            return user_name
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
        
    def get_org_mrk(self,obj):
        try:
            
            normal_evln_mrk=FalseNumberMark.objects.filter(digital_false_no=obj.digital_false_no).first().mark
            normal_mark = mark_decrypt(normal_evln_mrk)
            scrutiny_obj = RevaluationCourse.objects.filter(digital_false_no=obj.digital_false_no,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY).first()
            if scrutiny_obj and scrutiny_obj.new_mark != 0 and scrutiny_obj.new_mark !="NA" and scrutiny_obj.new_mark is not None :
                scrutiny_mark = mark_decrypt(scrutiny_obj.new_mark)
                if scrutiny_mark >= normal_mark:
                    mark = scrutiny_mark
                else:
                    mark = normal_mark
 
            else:
                mark = normal_mark
            return mark
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
        
    def get_new_mrk(self,obj):
        try:
            scrutiny_obj = RevaluationCourse.objects.filter(digital_false_no=obj.digital_false_no,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY).first()
            
            if obj.status.id in [COMPLETED_STATE,RESULT_GENERATED,RESULT_HOLD,INACTIVE_STATE]:
                if obj.new_mark != "NA":
                    mark = round_to_nearest_integer(float(mark_decrypt(obj.new_mark)))
                    if scrutiny_obj:
                        if scrutiny_obj.new_mark is not None and scrutiny_obj.new_mark != "NA":
                            decrypted_value=mark_decrypt(scrutiny_obj.new_mark)
                            if decrypted_value is not  None:
                                scrutiny_mark = round_to_nearest_integer(float(decrypted_value))
                            if scrutiny_mark >= mark:
                                mark = mark_decrypt(scrutiny_obj.new_mark)
                else:
                    mark = "No Change"
            
            else:
                mark = "-"
            return mark
                
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"

    def get_lvl1_mrk(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            return "NV" 
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"

    def get_lvl2_mrk(self,obj):
        try:
            # lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            lvl2_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl2_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            else:
                nxt_lvl_chck = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no=obj.digital_false_no,evaluation_type = lvl2_id).exists()
                if nxt_lvl_chck:
                    return "NV"
                else:
                    return "NA"
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"

    def get_lvl3_mrk(self,obj):
        try:
            
            # lvl2_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            lvl3_id = EvaluationType.objects.filter(name="Level 3",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl3_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            else:
                nxt_lvl_chck = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no=obj.digital_false_no,evaluation_type = lvl3_id).exists()
                if nxt_lvl_chck:
                    return "NV"
                else:
                    return "NA"
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
    
    def get_camp_id(self,obj):
        try:
            # revaluationcourse__digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in
            bnd_cnd_mpper = BundleCandidateMapper.objects.filter(digital_false_no= obj.digital_false_no).last()

            bndl = bnd_cnd_mpper.bundle
            bund_cmp = BundleCamp.objects.filter(bundle=bndl).last()
            return str(bund_cmp.sub_camp.id)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"

class RevaluationStatusReportPrintSerializer(serializers.ModelSerializer):
    """
    Takes RevaluationCourse obj as input
    Returns evaluation level details to print.
    """

    initial_det = serializers.SerializerMethodField()
    lvl1_det = serializers.SerializerMethodField()
    lvl2_det = serializers.SerializerMethodField()
    lvl3_det = serializers.SerializerMethodField()

    class Meta:
        model = RevaluationCourse
        fields = ["initial_det","lvl1_det","lvl2_det","lvl3_det"]
        
        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }
    
    def get_initial_det(self,obj):
        try:
            init_data = RevaluationStatusReportSerializer(obj).data
            return init_data

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_lvl1_det(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            rev_examr_dfm = RevaluationExaminerFalseNumber.objects.filter(digital_false_no = obj.digital_false_no,evaluation_type__id = lvl1_id).first()
            bnd_exmr = BundleExaminer.objects.filter(pk = rev_examr_dfm.bundle_examiner.id).first()
            bnd_cmp = BundleCamp.objects.filter(pk = bnd_exmr.bundle_camp.id).first()
            bnd_cnd_mp = BundleCandidateMapper.objects.filter(bundle=bnd_cmp.bundle,digital_false_no=obj.digital_false_no).first() #Seq
            bnd_mstr = BundleMaster.objects.filter(pk=bnd_cnd_mp.bundle.id).first()

            bndle_code = bnd_mstr.bundle_code
            seq_no = bnd_cnd_mp.sequence_no

            det = {"bundlecode":bndle_code,
                   "seq_no":seq_no}

            return det
        except Exception as e:
            logger.error(e,exc_info=True)
            det = {"bundlecode":"--", "seq_no":"--"}
            return det
        
    def get_lvl2_det(self,obj):
        try:
            lvl2_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            rev_examr_dfm = RevaluationExaminerFalseNumber.objects.filter(digital_false_no = obj.digital_false_no,evaluation_type__id = lvl2_id).first()
            bnd_exmr = BundleExaminer.objects.filter(pk = rev_examr_dfm.bundle_examiner.id).first()
            bnd_cmp = BundleCamp.objects.filter(pk = bnd_exmr.bundle_camp.id).first()
            bnd_cnd_mp = BundleCandidateMapper.objects.filter(bundle=bnd_cmp.bundle,digital_false_no=obj.digital_false_no).first() #Seq
            bnd_mstr = BundleMaster.objects.filter(pk=bnd_cnd_mp.bundle.id).first()

            bndle_code = bnd_mstr.bundle_code
            seq_no = bnd_cnd_mp.sequence_no

            det = {"bundlecode":bndle_code,
                   "seq_no":seq_no}

            return det
        except Exception as e:
            logger.error(e,exc_info=True)
            det = {"bundlecode":"--", "seq_no":"--"}
            return det
    
    def get_lvl3_det(self,obj):
        try:
            lvl3_id = EvaluationType.objects.filter(name="Level 3",status_id=ACTIVE_STATE).last().id
            rev_examr_dfm = RevaluationExaminerFalseNumber.objects.filter(digital_false_no = obj.digital_false_no,evaluation_type__id = lvl3_id).first()
            bnd_exmr = BundleExaminer.objects.filter(pk = rev_examr_dfm.bundle_examiner.id).first()
            bnd_cmp = BundleCamp.objects.filter(pk = bnd_exmr.bundle_camp.id).first()
            bnd_cnd_mp = BundleCandidateMapper.objects.filter(bundle=bnd_cmp.bundle,digital_false_no=obj.digital_false_no).first() #Seq
            bnd_mstr = BundleMaster.objects.filter(pk=bnd_cnd_mp.bundle.id).first()

            bndle_code = bnd_mstr.bundle_code
            seq_no = bnd_cnd_mp.sequence_no

            det = {"bundlecode":bndle_code,
                   "seq_no":seq_no}

            return det
        except Exception as e:
            logger.error(e,exc_info=True)
            det = {"bundlecode":"--", "seq_no":"--"}
            return det
        

class RevaluationScrutinyListSerializer(serializers.ModelSerializer):

    candidate_code=serializers.CharField(source='digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.candidate_code')
    candidate_name=serializers.SerializerMethodField()
    bundle_code=serializers.SerializerMethodField()
    sequence_number=serializers.SerializerMethodField()
    subjectmark=serializers.SerializerMethodField()
    actual_mark=serializers.SerializerMethodField()
    lvl1_mark = serializers.SerializerMethodField()
    lvl2_mark = serializers.SerializerMethodField()
    total_mark = serializers.SerializerMethodField()
    course_id = serializers.CharField(source = "digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.id")
    course = serializers.SerializerMethodField()
    encrypted_dfm = serializers.SerializerMethodField()
    qp_code = serializers.SerializerMethodField()
    revaluation = serializers.SerializerMethodField()
    scrutiny = serializers.SerializerMethodField()
    camp_id = serializers.SerializerMethodField()

    class Meta:
        model = RevaluationCourse

        fields = ["candidate_code","candidate_name","bundle_code","sequence_number","actual_mark","subjectmark","course","lvl1_mark","lvl2_mark","course_id","total_mark","encrypted_dfm","qp_code","revaluation","scrutiny","camp_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}

            }

    def get_candidate_name(self,obj):
        user_name=obj.digital_false_no.exam_registration_course.exam_registration.student_semester.student_details.student.user.student_image.first().full_name
        return user_name

    def get_bundle_code(self,obj):
        try:
            # bundle_code=obj.revaluation_application.revaluationcourse_set.first().digital_false_no.bundlecandidatemapper_set.first().bundle.bundle_code
            buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            bundle_code = buncandidate.bundle.bundle_code
            return bundle_code
            
        except Exception as e:
            return "NA"
    def get_sequence_number(self,obj):
        try:
            buncandidate =BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            number=buncandidate.sequence_no
            return number
        except Exception as e:
            return "NA"
    def get_subjectmark(self,obj):
        try:
            falsemark = FalseNumberMark.objects.filter(digital_false_no = obj.digital_false_no).last()
            mark=mark_decrypt(falsemark.mark)
            return mark
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"
        
    def get_course(self,obj):
        if obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course:
            return obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name +" ("+ obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.name +")"
        else:
            return obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name

    def get_lvl1_mark(self,obj):
        try:
            lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl1_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            return "NV" 
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
        
    def get_lvl2_mark(self,obj):
        try:
            # lvl1_id = EvaluationType.objects.filter(name="Level 1",status_id=ACTIVE_STATE).last().id
            lvl2_id = EvaluationType.objects.filter(name="Level 2",status_id=ACTIVE_STATE).last().id
            rev_exr_mark = RevaluationExaminerFalseNumberMark.objects.filter(examiner_false_number__digital_false_no=obj.digital_false_no,examiner_false_number__evaluation_type__id=lvl2_id,status_id=ACTIVE_STATE).last()
            if rev_exr_mark != None:
                return mark_decrypt(rev_exr_mark.mark)
            else:
                nxt_lvl_chck = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no=obj.digital_false_no,evaluation_type = lvl2_id).exists()
                if nxt_lvl_chck:
                    return "NV"
                else:
                    return "NA"
                    # return "70"
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "Err"
    def get_actual_mark(self,obj):
        try:
            normal_evln_mrk=FalseNumberMark.objects.filter(digital_false_no=obj.digital_false_no).first().mark
            mark = mark_decrypt(normal_evln_mrk)
            return mark
        except Exception as e:
            return "Act mrk"

    def get_total_mark(self,obj):
        try:
            bundle=BundleCandidateMapper.objects.filter(status_id=ACTIVE_STATE, digital_false_no=obj.digital_false_no).last().bundle
            course=bundle.programme_course_semester.course
            prg_type=bundle.programme_course_semester.programme_semester.programme.programme_type
            maxMark=CourseParamsValue.objects.filter(course_parms_programme_type__programme_type=prg_type, status_id=ACTIVE_STATE,course=course, course_parms_programme_type__course_parms__code=MAX_ESA_COURSE_PARAM_CODE).last().course_parmas_value

            return maxMark
        except Exception as e:
            return "--"
    
    def get_encrypted_dfm(self,obj):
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

    def get_qp_code(self,obj):
        try:
            buncandidate = BundleCandidateMapper.objects.filter(digital_false_no = obj.digital_false_no).last()
            bundle_code = buncandidate.bundle.qp_code
            return bundle_code
        except Exception as e:
            return "NA"
        
    def get_revaluation(self,obj):
        try:
            reval_status = RevaluationCourse.objects.filter(digital_false_no = obj.digital_false_no,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_REVALUATION).exists()
            return reval_status
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"

    def get_scrutiny(self,obj):
        try:
            scr_status = RevaluationCourse.objects.filter(digital_false_no = obj.digital_false_no,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY,revaluation_application__status_id=ACTIVE_STATE).exists()
            return scr_status
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"

    def get_camp_id(self,obj):
        try:
            # revaluationcourse__digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in
            bnd_cnd_mpper = BundleCandidateMapper.objects.filter(digital_false_no= obj.digital_false_no).last()

            bndl = bnd_cnd_mpper.bundle
            bund_cmp = BundleCamp.objects.filter(bundle=bndl).last()
            return str(bund_cmp.sub_camp.id)
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "--"
            
class OfflineRevaluationScrutinyExamSerializer(serializers.ModelSerializer):

    candidate_code = serializers.SerializerMethodField()
    candidate_name = serializers.SerializerMethodField()
    exam_code = serializers.SerializerMethodField()
    reg_type = serializers.SerializerMethodField()
    result_date = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    rev_id = serializers.SerializerMethodField()


    class Meta:
        model = ExamRegistration

        fields = ["candidate_code","candidate_name","exam_code","reg_type","result_date","status","rev_id","exam_id"]

        extra_kwargs ={
            'created_on': {'write_only': True},
            'updated_on': {'write_only': True},
            'created_by': {'write_only': True},
            'updated_by': {'write_only': True}
            }
        
    def get_candidate_code(self, obj):
        try:
            cand_code = obj.student_semester.student_details.candidate_code

            return cand_code
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_candidate_name(self, obj):
        try:
            user_id = obj.created_by_id
            usr_profile = UserProfiles.objects.filter(user_id = user_id).first()
            cand_name = usr_profile.full_name

            return cand_name
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_exam_code(self, obj):
        try:
            exam_id = obj.exam_id
            exam = Examination.objects.filter(id = exam_id).first()
            exam_code = exam.code

            return exam_code
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_reg_type(self,obj):
        try:
            sup_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = obj, exam_type__code__in = [EXAM_TYPE_SUPPLEMENTARY]).exists()
            imp_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = obj, exam_type__code__in = [EXAM_TYPE_IMPROVEMENT]).exists()
            not_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration = obj, exam_type__code__in = [EXAM_TYPE_NOTIONAL]).exists()
            reg_type = "NA"
            if sup_crs == True and imp_crs == True:
                reg_type = "Improvement/Supplementary"
            elif imp_crs == True:
                reg_type = "Improvement"
            elif sup_crs == True:
                reg_type = "Supplementary"
            elif not_crs == True:
                reg_type = "Notional"
            else:
                reg_type = "Regular"

            return reg_type

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_result_date(self,obj):
        try:
            res_pub = ResultPublish.objects.filter(exam_id = obj.exam_id).first()
            result_date = res_pub.date.strftime("%d/%m/%Y")

            return result_date

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_status(self,obj):
        try:
            type_id = self.context.get("reval")
            rev_stat = "NA"
            if RevaluationApplication.objects.filter(exam_registration = obj, revaluation_application_type_id = type_id).exists():
                rev_appln = RevaluationApplication.objects.filter(exam_registration = obj, revaluation_application_type_id = type_id).first()
                if rev_appln.status_id == PENDING_STATE:
                    rev_stat = "PENDING"
                else:
                    rev_stat = "APPLIED"
            else:
                rev_stat = "NOT APPLIED"

            return rev_stat

        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    def get_rev_id(self,obj):
        try:
            type_id = self.context.get("reval")
            rev = RevaluationApplication.objects.filter(exam_registration = obj, revaluation_application_type_id = type_id).first()
            appln_id = None
            if rev:
                appln_id = rev.id
            
            return appln_id
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return "NA"
        
    