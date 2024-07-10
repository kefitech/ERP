from rest_framework.serializers import Serializer
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView

from util.constants import *
from util.serializers import *
from util.models import  *

from scrutiny.serializers import  *
from .serializers import *
from iteration_utilities import unique_everseen
from django.core.mail import EmailMessage
from django.db.models import F,Q

import psycopg2
from psycopg2.extras import Json
from tabulation.moderation import config_uat2
import datetime
from django.utils import timezone
import pytz

# from util.loggings import logging
# logger=logging.getLogger(__name__)

# logger=logging.getLogger(__name__)
class EmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)
    def run(self):
        self.email.send()

class Util:
    @staticmethod
    def send_email(data):
        email = EmailMessage(
            subject=data['email_subject'], body=data['email_body'], to=[data['to_email']])
        EmailThread(email).start()


def sort_final_data(data_set,order_bundle):
    try:
        if order_bundle == 'true':
            data_set.sort(key=lambda x:str(x.get("bundle_code")))
        else:
            data_set.sort(key=lambda x:str(x.get("candidate_code")))
        return data_set
    except Exception as e:
        logger.error(e,exc_info=True)
        return None

def rev_rslt_publishable(rev_crs):
    """
    Returns only the rev_crs of students whose whole application is completed.
    """
    print("Enter Function")
    rev_app_id_lst = tuple(unique_everseen([x.revaluation_application_id for x in rev_crs if x.status_id == COMPLETED_STATE]))
    rev_id_tmp = list(rev_app_id_lst)
    for rev_app_id in rev_app_id_lst:
        if RevaluationCourse.objects.filter(revaluation_application__id = rev_app_id).exclude(Q(status_id = COMPLETED_STATE)).exists():
            rev_id_tmp.remove(rev_app_id)

    return[x for x in rev_crs if x.revaluation_application.id in rev_id_tmp]



def course_camp_list_gen(course,camp_id,programme_id,semester_id):
            """
            Takes course,camp,programme,semester and returns --> courselist and camplist
            """
            progrm_sem_crs = ProgrammeCourseSemester.objects.filter(programme_semester__programme_id = programme_id,programme_semester__semester_id=semester_id)

            coursecodelist = []
            if course == 'All':
                for i in progrm_sem_crs:
                    coursecodelist.append(str(i.course.id))
            else:
                coursecodelist.append(course)

            camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            ).distinct('camp_schedule__sub_camp__id')

            ### Fetch all camp codes if 'All' is selected in camp ###
            camplist = []

            ## Camp selection all by default ##
            # if camp_id == 'All':
            if True:
                camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            else:
                camplist.append(camp_id)
            return coursecodelist,camplist


def revaluation_application_filter(data_set,rev_type_list):
    """
    Returns the filtered RevaluationApplication objects.
    Arguments required: data_set={
                            "programme_id": <type 'int'>,
                            "semester_id": <type 'int'>,
                           "exam_id": <type 'int'>,
                           "course_list": <type 'list'>,
                           "camp_list": <type 'list'>
                           },
                           revaluation_type: <type 'list'>.
                        
    """
    try:
        exam=Examination.objects.filter(id=data_set["exam_id"]).first()

        ex_rg = ExamRegistration.objects.filter(
            exam=exam,
            student_semester__colg_batch_prgm_sem__prgm_semester__programme__id = data_set["programme_id"],
            student_semester__colg_batch_prgm_sem__prgm_semester__semester__id = data_set["semester_id"]
        )
        ex_rg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = ex_rg)
        dfm_tab = DigitalFalseNumber.objects.filter(exam_registration_course__in = ex_rg_crs )
        
        rev_appln = RevaluationApplication.objects.filter(
            exam_registration__in=ex_rg
        )

        ## This section of code is required for fixing an issue at the time being ###
        revalupayed_lst = []
        set_date_reval = datetime.datetime.strptime('2024-05-13 00:00:00', '%Y-%m-%d %H:%M:%S').replace(tzinfo=pytz.UTC)
        for rev in rev_appln:
            if rev.created_on >= set_date_reval:
                revalupayed=RevaluationPaymentStatus.objects.filter(
                    revaluation_application_id=rev,
                    status__label="SUCCESS"
                ).first()
                if revalupayed:
                    revalupayed_lst.append(revalupayed.revaluation_application.id)
            else:
                revalupayed_lst.append(rev.id)
        rev_crs = RevaluationCourse.objects.filter(
            revaluation_application_id__in = list(unique_everseen(revalupayed_lst)),
            revaluation_application__revaluation_application_type__code__in=rev_type_list,
            digital_false_no__in = dfm_tab,
            digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=data_set["course_list"],
            digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in=data_set["camp_list"]
        ).distinct("digital_false_no")
        
        return rev_crs
    
    except Exception as e:
        logger.error(e,exc_info=True)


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

def mark_encrpt(data):
  with open("pvt_key_me.pem", "r") as privatefile:
    private_key = privatefile.read()
  f = Fernet(private_key.encode())
  encrypted_mark = f.encrypt(data.encode())
  return encrypted_mark

def sec_eligibility_check(org,first,total,flag):
    if  (abs(org-first)/total)*100 > flag:
        return True
    return False  
def third_eligibility_check(first,second,total,flag):
    if  (abs(first-second)/total)*100 > flag:
        return True
    return False


class CampWiseRevaluationApplication(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data

            data={
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_list_camp_wise.html'
            )
        except Exception as e:
            # logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_list_camp_wise.html')


class CampWiseRevaluationApplicationBundles(ListAPIView):
    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            course=request.data.get('course')
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')

            exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")

            ###
            # progrm_sem_crs = ProgrammeCourseSemester.objects.filter(programme_semester__programme_id = programme_id,programme_semester__semester_id=semester_id)


            # coursecodelist = []
            # if course == 'All':
            #     for i in progrm_sem_crs:
            #         coursecodelist.append(str(i.course.id))
            # else:
            #     coursecodelist.append(course)

            # ### Fetch all course codes if 'All' is selected in course ###
            # # coursecodelist = []
            # # if course == 'All':
            # #     for i in examination_schedule_obj:
            # #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # # else:
            # #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)

            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])
            rev_crs = list(unique_everseen(rev_application))
            
            rev_applications_list = RevaluationCourseApplicationSerializer(rev_crs,many=True).data
            
            # # TEST
            # print(f"\n{camplist=}")
            # qp = []

            rev_data = []
            for rev in rev_applications_list:
                # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                    rev_data.append({

                                        "candidate_code":rev["candidate_code"],
                                        "candidate_name":rev["candidate_name"],
                                        "course":rev["course"],
                                        "bundle_code":rev["bundle_code"],
                                        "sequence_number":rev["sequence_number"],
                                        "subjectmark":rev["subjectmark"],
                                        "lvl1_mark":rev["lvl1_mark"],
                                        "total_mark":rev["total_mark"]
                                        
                                    })
            #     # TEST
            #     else:
            #         qp.append(rev['bundle_code'])

            #         sub_camp = SubCampMaster.objects.filter(id = rev['camp_id']).first()
            #         print(f"\nCurrentWrong: {sub_camp.name} ::: {sub_camp.id}")
            #         chnge_cmp = SubCampMaster.objects.filter(id__in = camplist, camp=sub_camp.camp)
            #         lst = [(x.name,x.id) for x in chnge_cmp]
            #         print(f"ChangeTo: {lst}")

            # new_qp =list(unique_everseen(qp))
            # print(f"\n{new_qp=}")

            

            sorted_data = sort_final_data(rev_data,request.data.get('order_bundle'))
            
            data={
                "scrutiny_applications":sorted_data
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_list_camp_wise.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='scrutiny_application_list_camp_wise.html')



class CampWiseRevaluationApplicationBundlesPrint(ListAPIView):
    def post(self,request):
        try:
            
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            semester=request.data.get('semester')
            course_name=request.data.get('course')         
            camp_name=request.data.get('camp')
            scheme=request.data.get('scheme')
            semester_id=request.data.get('sem_id')
            course=request.data.get('cou_id')           
            cls=request.data.get('cls')
            group_id=request.data.get('group_id')
            type_id=request.data.get('type_id')
            class_id=request.data.get('class_id')
            programme_id=request.data.get('programme_id')


            programme=Programme.objects.filter(id=programme_id).first()

            exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")


            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            
            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)

            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data
            # print('\naodata')
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])

            # ex_rg = ExamRegistration.objects.filter(exam=exam,student_semester__colg_batch_prgm_sem__prgm_semester__programme__id =programme_id, student_semester__colg_batch_prgm_sem__prgm_semester__semester__id = semester_id )
            # ex_rg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = ex_rg)
            # dfm_tab = DigitalFalseNumber.objects.filter(exam_registration_course__in = ex_rg_crs )
            
            # rev_crs_lst = RevaluationCourse.objects.filter(revaluation_application__revaluation_application_type__code='02', digital_false_no__in = dfm_tab,digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=coursecodelist,digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in=camplist)

            rev_crs = list(unique_everseen(rev_application))

            # rev_appln_obj=RevaluationApplication.objects.select_related('exam_registration','exam_registration__exam').prefetch_related('exam_registration__exam',
            # 'revaluationcourse_set','revaluationcourse_set__digital_false_no','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle__bundlecamp_set','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle__bundlecamp_set__camp').filter(exam_registration__exam=exam,revaluationcourse__digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in=camplist, status_id=1,revaluation_application_type__code='02',revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=coursecodelist).order_by('revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code').distinct('revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')

            # rev_crs = RevaluationCourse.objects.filter(revaluation_application__in = rev_appln_obj)


            
            rev_applications = RevaluationCourseApplicationSerializer(rev_crs,many=True).data

            rev_data = []
            for rev in rev_applications:
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        rev_data.append({

                                            "candidate_code":rev["candidate_code"],
                                            "candidate_name":rev["candidate_name"],
                                            "course":rev["course"],
                                            "bundle_code":rev["bundle_code"],
                                            "sequence_number":rev["sequence_number"],
                                            "subjectmark":rev["subjectmark"],
                                            "lvl1_mark":rev["lvl1_mark"],
                                            "total_mark":rev["total_mark"],
                                            "qp_code":rev["qp_code"],
                                            "digitalfalseno":rev["encrypted_dfm"],
                                            "camp_name":rev["camp_name"]
                                            
                                        })
                    # else:
                    #     if rev["course_id"] == course :
                    #         # markcompare function here
                    #         rev_data.append({

                    #                             "candidate_code":rev["candidate_code"],
                    #                             "candidate_name":rev["candidate_name"],
                    #                             "course":rev["course"],
                    #                             "bundle_code":rev["bundle_code"],
                    #                             "sequence_number":rev["sequence_number"],
                    #                             "subjectmark":rev["subjectmark"],
                    #                             "lvl1_mark":rev["lvl1_mark"],
                    #                             "total_mark":rev["total_mark"],
                    #                             "qp_code":rev["qp_code"],
                    #                             "digitalfalseno":rev["encrypted_dfm"]

                    #                             })

            sorted_data = sort_final_data(rev_data,request.data.get('order_bundle'))               

            
            data={
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.title} ({programme.code})" if programme else "",
                "scrutiny_applications":sorted_data,
                "semester": semester,
                "course": course_name,
                "camp":camp_name,
                "ao":ao,
                "cls":cls,
                "scheme":scheme,
                "group_id":group_id,
                "type_id":type_id,
                "class_id":class_id,
                "camp_name":camp_name,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_list_camp_wise_print.html'
            # template_name='test_print.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_list_camp_wise_print.html')

class RevaluationSecondLevelEligibleList(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data

            data={
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_lvl_two_eligible_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_lvl_two_eligible_list.html')

    def post(self, request):
      
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            course=request.data.get('course')
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')

            # exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")

            # ### Get all courses of program for displaying in the COURSE INDEX ###
            # # courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data


            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])

            rev_crs = list(unique_everseen(rev_application))
            
            rev_applications_list = RevaluationCourseApplicationSerializer(rev_crs,many=True).data

            rev_data = []
            
            for rev in rev_applications_list:

                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        if RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id= rev["dfm_id"],evaluation_type=SECOND_LEVEL).exists():
                        # if True:
                            rev_data.append({

                                                "candidate_code":rev["candidate_code"],
                                                "candidate_name":rev["candidate_name"],
                                                "course":rev["course"],
                                                "bundle_code":rev["bundle_code"],
                                                "sequence_number":rev["sequence_number"],
                                                "subjectmark":rev["subjectmark"],
                                                "lvl1_mark":rev["lvl1_mark"],
                                                "total_mark":rev["total_mark"],
                                                # "digital_false_no":rev["dfm_id"]
                                                
                                            })
            
            # finalized_rev_data = []
            # for rev in rev_data:
            #     rev_nxt_lvl_evln_elgblty_chk = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id= rev["digital_false_no"],evaluation_type=SECOND_LEVEL).exists()
                
            #     if(rev_nxt_lvl_evln_elgblty_chk==True):
            #         finalized_rev_data.append(rev)
                    
                    
                            
            # finalized_rev_data = []
            # exm_prm_sem_map = ExamProgrammeSemesterMapping.objects.filter(exam=exam_id).first()
            # regulation_schm_id=UniversityRegulationSchemeProgramme.objects.filter(scheme=exm_prm_sem_map.scheme.id,programme=programme_id,status_id=ACTIVE_STATE).last()
            # reg_scheme_param=UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm=regulation_schm_id,status_id=ACTIVE_STATE,parameter__code=REV_MARK_COMPARE_FIRST_LVL).last()
            # if reg_scheme_param==None:
            #     return format_response(False, REV_MRK_CMP_FIRST,data = {}, status_code=status.HTTP_201_CREATED, template_name=None)
            
            # cmp_param_value=reg_scheme_param.parameter_value

            # for rev in rev_data:
            #     total_mark = rev["total_mark"]
            #     subj_mark = rev["subjectmark"]
            #     lvl1_mark = rev["lvl1_mark"]
            #     print(f"\n{lvl1_mark=}, {type(lvl1_mark)=}")
            #     if lvl1_mark.isnumeric():
            #         print("Mark Numeric")
            #         try:
            #             eligibility_status = sec_eligibility_check(float(subj_mark),float(lvl1_mark),float(total_mark),float(cmp_param_value))

            #             if eligibility_status:
            #                 rev_nxt_lvl_evln_elgblty_chk = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id= rev["digital_false_no"],evaluation_type=SECOND_LEVEL).exists()
            #                 if(rev_nxt_lvl_evln_elgblty_chk==True):
            #                     finalized_rev_data.append(rev)
            #         except Exception as e:
            #             logger.error(e,exc_info=True)
            #             print("\nEligiblity Check Error!...........")

            sorted_data = sort_final_data(rev_data,request.data.get('order_bundle'))
            data={
                "scrutiny_applications":sorted_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_lvl_two_eligible_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_lvl_two_eligible_list.html')
        
class RevaluationSecondLevelEligibleListPrint(ListAPIView):
    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            semester=request.data.get('semester')
            course_name=request.data.get('course')         
            camp_name=request.data.get('camp')
            scheme=request.data.get('scheme')
            semester_id=request.data.get('sem_id')
            course=request.data.get('cou_id')           
            cls=request.data.get('cls')
            group_id=request.data.get('group_id')
            type_id=request.data.get('type_id')
            class_id=request.data.get('class_id')
            programme_id=request.data.get('programme_id')


            programme=Programme.objects.filter(id=programme_id).first()

            exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")


            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
        
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data
            
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])

            # ex_rg = ExamRegistration.objects.filter(exam=exam,
            # student_semester__colg_batch_prgm_sem__prgm_semester__programme__id =programme_id, student_semester__colg_batch_prgm_sem__prgm_semester__semester__id = semester_id )
            # ex_rg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = ex_rg)
            # dfm_tab = DigitalFalseNumber.objects.filter(exam_registration_course__in = ex_rg_crs )
            
            # rev_crs_lst = RevaluationCourse.objects.filter(revaluation_application__revaluation_application_type__code='02', digital_false_no__in = dfm_tab,digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=coursecodelist,digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in=camplist)

            rev_crs = list(unique_everseen(rev_application))

            # rev_appln_obj=RevaluationApplication.objects.select_related('exam_registration','exam_registration__exam').prefetch_related('exam_registration__exam',
            # 'revaluationcourse_set','revaluationcourse_set__digital_false_no','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle__bundlecamp_set','revaluationcourse_set__digital_false_no__bundlecandidatemapper_set__bundle__bundlecamp_set__camp').filter(exam_registration__exam=exam,revaluationcourse__digital_false_no__bundlecandidatemapper__bundle__bundlecamp__sub_camp__id__in=camplist, status_id=1,revaluation_application_type__code='02',revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__id__in=coursecodelist).order_by('revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code').distinct('revaluationcourse__digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')

            # rev_crs = RevaluationCourse.objects.filter(revaluation_application__in = rev_appln_obj)

            rev_applications_list = RevaluationCourseApplicationSerializer(rev_crs,many=True).data

            ### Camp filter ###
            # rev_applications = []
            # for appln in rev_applications_list:
            #     if camp_id == "All":
            #         rev_applications.append(appln)
            #     else:
            #         if appln["camp_id"] == camp_id:
            #             rev_applications.append(appln)

            rev_data = []
            for rev in rev_applications_list:
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        if RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id= rev["dfm_id"],evaluation_type=SECOND_LEVEL).exists():
                            rev_data.append({

                                                "candidate_code":rev["candidate_code"],
                                                "candidate_name":rev["candidate_name"],
                                                "course":rev["course"],
                                                "bundle_code":rev["bundle_code"],
                                                "sequence_number":rev["sequence_number"],
                                                "subjectmark":rev["subjectmark"],
                                                "lvl1_mark":rev["lvl1_mark"],
                                                "lvl2_mark":rev["lvl2_mark"],
                                                "total_mark":rev["total_mark"],
                                                "qp_code":rev["qp_code"],
                                                "digitalfalseno":rev["encrypted_dfm"],
                                                "camp_name":rev["camp_name"]
                                                
                                            })
            # finalized_rev_data = []
            # for rev in rev_data:
            #     rev_nxt_lvl_evln_elgblty_chk = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id= rev["digital_false_no"],evaluation_type=SECOND_LEVEL).exists()
                
            #     if(rev_nxt_lvl_evln_elgblty_chk==True):
            #         finalized_rev_data.append(rev)

            # finalized_rev_data = []
            # scheme_id = ExamProgrammeSemesterMapping.objects.filter(exam=exam_id).first()
            # regulation_schm_id=UniversityRegulationSchemeProgramme.objects.filter(scheme=scheme_id.scheme.id,programme=programme_id,status_id=ACTIVE_STATE).last()
            # reg_scheme_param=UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm=regulation_schm_id,status_id=ACTIVE_STATE,parameter__code=REV_MARK_COMPARE_FIRST_LVL).last()
            
            # if reg_scheme_param==None:
            #     return format_response(False, REV_MRK_CMP_FIRST,data = {}, status_code=status.HTTP_201_CREATED, template_name=None)
            
            
            # cmp_param_value=reg_scheme_param.parameter_value

            # for scr in rev_data:
            #     total_mark = scr["total_mark"]
            #     subj_mark = scr["subjectmark"]
            #     lvl1_mark = scr["lvl1_mark"]

                
            #     try:
            #         eligibility_status = sec_eligibility_check(float(subj_mark),float(lvl1_mark),float(total_mark),float(cmp_param_value))

            #         if eligibility_status:
            #             rev_nxt_lvl_evln_elgblty_chk = RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id= rev["digital_false_no"],evaluation_type=SECOND_LEVEL).exists()
            #             if(rev_nxt_lvl_evln_elgblty_chk==True):
            #                 finalized_rev_data.append(rev)
            #     except:
            #         print("\nEligiblity Check Error!...........")

            sorted_data = sort_final_data(rev_data,request.data.get('order_bundle'))

            data={
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.title} ({programme.code})" if programme else "",
                "scrutiny_applications":sorted_data,
                "semester": semester,
                "course": course_name,
                "camp":camp_name,
                "ao":ao,
                "cls":cls,
                "scheme":scheme,
                "group_id":group_id,
                "type_id":type_id,
                "class_id":class_id,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_lvl_two_print.html'
            # template_name='test_print.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_lvl_two_print.html')

class RevaluationThirdLevelEligibleList(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data

            data={
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_lvl_three_eligible_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_lvl_three_eligible_list.html')

    def post(self, request):
      
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            course=request.data.get('course')
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')

            exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")

            # ### Get all courses of program for displaying in the COURSE INDEX ###
            # # courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data


            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])

            rev_crs = list(unique_everseen(rev_application))
            
            rev_applications_list = RevaluationCourseApplicationSerializer(rev_crs,many=True).data

            rev_data = []
            for rev in rev_applications_list:
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        if RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id = rev["dfm_id"],evaluation_type=THIRD_LEVEL).exists():
                            rev_data.append({

                                                "candidate_code":rev["candidate_code"],
                                                "candidate_name":rev["candidate_name"],
                                                "course":rev["course"],
                                                "bundle_code":rev["bundle_code"],
                                                "sequence_number":rev["sequence_number"],
                                                "subjectmark":rev["subjectmark"],
                                                "lvl1_mark":rev["lvl1_mark"],
                                                "lvl2_mark":rev["lvl2_mark"],
                                                "total_mark":rev["total_mark"],
                                                "digital_false_no":rev["dfm_id"]
                                                
                                            })

            sorted_data = sort_final_data(rev_data,request.data.get('order_bundle'))

            data={
                "scrutiny_applications":sorted_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_lvl_three_eligible_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_lvl_three_eligible_list.html')
        



class RevaluationThirdLevelEligibleListPrint(ListAPIView):

    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            semester=request.data.get('semester')
            course_name=request.data.get('course')         
            camp_name=request.data.get('camp')
            scheme=request.data.get('scheme')
            semester_id=request.data.get('sem_id')
            course=request.data.get('cou_id')           
            cls=request.data.get('cls')
            group_id=request.data.get('group_id')
            type_id=request.data.get('type_id')
            class_id=request.data.get('class_id')
            programme_id=request.data.get('programme_id')


            programme=Programme.objects.filter(id=programme_id).first()

            exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")


            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
        
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data
            
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])
            rev_crs = list(unique_everseen(rev_application))
            
            rev_applications_list = RevaluationCourseApplicationSerializer(rev_crs,many=True).data

            rev_data = []
            for rev in rev_applications_list:
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        if RevaluationNextLevelEvaluationEligibleFalseNumber.objects.filter(digital_false_no_id = rev["dfm_id"],evaluation_type=THIRD_LEVEL).exists():
                            rev_data.append({

                                                "candidate_code":rev["candidate_code"],
                                                "candidate_name":rev["candidate_name"],
                                                "course":rev["course"],
                                                "bundle_code":rev["bundle_code"],
                                                "sequence_number":rev["sequence_number"],
                                                "subjectmark":rev["subjectmark"],
                                                "lvl1_mark":rev["lvl1_mark"],
                                                "lvl2_mark":rev["lvl2_mark"],
                                                "total_mark":rev["total_mark"],
                                                "qp_code":rev["qp_code"],
                                                "digitalfalseno":rev["encrypted_dfm"],
                                                "camp_name":rev["camp_name"]
                                                
                                            })
            
            sorted_data = sort_final_data(rev_data,request.data.get('order_bundle'))

            data={
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.title} ({programme.code})" if programme else "",
                "scrutiny_applications":sorted_data,
                "semester": semester,
                "course": course_name,
                "camp":camp_name,
                "ao":ao,
                "cls":cls,
                "scheme":scheme,
                "group_id":group_id,
                "type_id":type_id,
                "class_id":class_id,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='revaluation_application_lvl_three_print.html'
            # template_name='test_print.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='revaluation_application_lvl_three_print.html')


class RevaluationStatusReport(ListAPIView):
    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()
            staffsection=StaffSection.objects.filter(staff=staffbase)

            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)

            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data

            data={
                "pgm_types":program_type_data,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')


    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            course=request.data.get('course')
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')
            exam=Examination.objects.filter(id=exam_id).first()

            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")
            ### Get all courses of program for displaying in the COURSE INDEX ###
            courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data
            
            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')
            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])
            rev_crs = list(unique_everseen(rev_application))
            
            ### Only list Result publishable students ###
            if request.data.get("result_pub") == 'true':
                rev_crs[:] = rev_rslt_publishable(rev_crs)

            

            rev_applications_list= RevaluationStatusReportSerializer(rev_crs, many=True).data
            
            reval_report = []
            for rev in rev_applications_list:
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        reval_report.append({

                                            "cnd_code":rev["cnd_code"],
                                            "cnd_id":rev["cnd_id"],
                                            "cnd_name":rev["cnd_name"],
                                            "course_num":rev["course_num"],
                                            "org_mrk":rev["org_mrk"],
                                            "lvl1_mrk":rev["lvl1_mrk"],
                                            "lvl2_mrk":rev["lvl2_mrk"],
                                            "lvl3_mrk":rev["lvl3_mrk"],
                                            "rev_crs_id":rev["rev_crs_id"],
                                            "fin_mark":rev["new_mrk"],
                                            "rev_status":rev["rev_status"]
                                            
                                        })

            reval_report.sort(key=lambda x:str(x.get("cnd_code")))

            data = {
                "revaluation_report": reval_report,
                "courses":courses,
                "usr":request.user.username   #  STATUS CHANGE - 1/2 
            }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')
      



class RevaluationStatusReportPrint(ListAPIView):
    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            semester=request.data.get('semester')
            course_name=request.data.get('course')         
            camp_name=request.data.get('camp')
            scheme=request.data.get('scheme')
            semester_id=request.data.get('sem_id')
            course=request.data.get('cou_id')           
            cls=request.data.get('cls')
            group_id=request.data.get('group_id')
            type_id=request.data.get('type_id')
            class_id=request.data.get('class_id')
            programme_id=request.data.get('programme_id')


            programme=Programme.objects.filter(id=programme_id).first()

            exam=Examination.objects.filter(id=exam_id).first()

            examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")
            courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data

            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
        
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data
            
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,[REV_APPLN_TYPE_REVALUATION])

            rev_crs = list(unique_everseen(rev_application))
            
            ### Only list Result publishable students ###
            if request.data.get("result_pub") == 'true':
                rev_crs[:] = rev_rslt_publishable(rev_crs)


            rev_applications_list = RevaluationStatusReportPrintSerializer(rev_crs,many=True).data

            reval_report = []
            for rev in rev_applications_list:
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        reval_report.append({

                                           
                                            "cnd_code":rev["initial_det"]["cnd_code"],
                                            "cnd_name":rev["initial_det"]["cnd_name"],
                                            "course_code":rev["initial_det"]["course_code"],
                                            "org_mrk":rev["initial_det"]["org_mrk"],

                                            "lvl1_bnd_cd":rev["lvl1_det"]["bundlecode"],
                                            "lvl1_seq":rev["lvl1_det"]["seq_no"],
                                            "lvl1_mrk":rev["initial_det"]["lvl1_mrk"],

                                            "lvl2_bnd_cd":rev["lvl2_det"]["bundlecode"],
                                            "lvl2_seq":rev["lvl2_det"]["seq_no"],
                                            "lvl2_mrk":rev["initial_det"]["lvl2_mrk"],

                                            "lvl3_bnd_cd":rev["lvl3_det"]["bundlecode"],
                                            "lvl3_seq":rev["lvl3_det"]["seq_no"],
                                            "lvl3_mrk":rev["initial_det"]["lvl3_mrk"],
                                            "fin_mark":rev["initial_det"]["new_mrk"],

                                            "rev_crs_id":rev["initial_det"]["rev_crs_id"],
                                            "rev_status":rev["initial_det"]["rev_status"]

                                            
                                        })
            

            reval_report.sort(key=lambda x:str(x.get("cnd_code")))

            data={
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.title} ({programme.code})" if programme else "",
                "reval_applications":reval_report,
                "semester": semester,
                "course": course_name,
                "camp":camp_name,
                "ao":ao,
                "cls":cls,
                "scheme":scheme,
                "group_id":group_id,
                "type_id":type_id,
                "class_id":class_id,
                "course_index":courses
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_print.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_print.html')
      

class RevaluationScrutinyList(ListAPIView):
     
    def get(self,request):
       try:
           staffbase=StaffBase.objects.filter(user=request.user).first()
           staffsection=StaffSection.objects.filter(staff=staffbase)
           subsection=[]
           for  subsect in staffsection:
               subsection.append(subsect.sub_section)
           subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection).order_by('-programme__title')
           prgm_type=[]
           for subsectprg in subsectionprg:
               if subsectprg.programme.programme_type not in prgm_type:
                   prgm_type.append(subsectprg.programme.programme_type)
           program_type_data =  ProgrammeTypeMasterSerializers(prgm_type,many=True).data
           data={
               "pgm_types":program_type_data,
           }
           return format_response(
           True,
           FETCH_SUCCESS_MSG,
           data =data,
           status_code=status.HTTP_200_OK,
           template_name='reval_and_scrtiny_list.html'
           )
       except Exception as e:
           logger.error(e,exc_info=True)
           return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='reval_and_scrtiny_list.html')

    def post(self,request):
        try:
            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            course=request.data.get('course')
            programme_id = request.data.get('programme_id')
            semester_id = request.data.get('semester_id')
            rev_type = request.data.get('rev_type')


            rev_type_list = []
            # All
            if rev_type == "1":
                rev_type_list = [REV_APPLN_TYPE_REVALUATION,REV_APPLN_TYPE_SCRUTINY]
            # Revaluation(All) or Revaluation(only)
            elif rev_type == "2" or rev_type == "3":
                rev_type_list = [REV_APPLN_TYPE_REVALUATION]
            # Scruinty(All) or Scruinty(only) or Scrutiny and Revaluation
            elif rev_type == "4" or rev_type == "5" or rev_type == "6":
                rev_type_list = [REV_APPLN_TYPE_SCRUTINY]


            exam=Examination.objects.filter(id=exam_id).first()

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")

            # ### Get all courses of program for displaying in the COURSE INDEX ###
            # # courses=ExaminationScheduleCourseSerializer(examination_schedule_obj,many=True).data


            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)
            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,rev_type_list)
            rev_crs = list(unique_everseen(rev_application))

            rev_applications_list = RevaluationScrutinyListSerializer(rev_crs,many=True).data

            rev_data = []
            for rev in rev_applications_list:
                    # print("\nCrs: ",rev["course_id"] ,"camp: ",rev["camp_id"])
                    # if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        rev_data.append({

                                            "candidate_code":rev["candidate_code"],
                                            "candidate_name":rev["candidate_name"],
                                            "course":rev["course"],
                                            "bundle_code":rev["bundle_code"],
                                            "sequence_number":rev["sequence_number"],
                                            "subjectmark":rev["subjectmark"],
                                            "revaluation":rev["revaluation"],
                                            "scrutiny":rev["scrutiny"],
                                            "total_mark":rev["total_mark"]
                                            
                                        })
            finalized_data = []

            for rev in rev_data:
                # Revaluation(only)
                if rev_type == "3":
                    if rev["scrutiny"] == False:
                        finalized_data.append(rev)
                # Scrutiny(only)
                elif rev_type == "5":
                    if rev["revaluation"] == False:
                        finalized_data.append(rev)
                # Applied for both Revaluation and Scruinty
                elif rev_type == "6":
                    if rev["scrutiny"] == True and rev["revaluation"] == True:
                        finalized_data.append(rev)
                else:
                    finalized_data.append(rev)

            sorted_data = sort_final_data(finalized_data,request.data.get('order_bundle'))

            data={
                "scrutiny_applications":sorted_data
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_list.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')


class RevaluationScrutinyListPrint(ListAPIView):
    def post(self,request):
        try:

            camp_id=request.data.get('camp_schedule_id')
            exam_id=request.data.get('examid')
            programme_id=request.data.get('programme_id')
            semester=request.data.get('semester')
            course_name=request.data.get('course')         
            camp_name=request.data.get('camp')
            scheme=request.data.get('scheme')
            semester_id=request.data.get('sem_id')
            course=request.data.get('cou_id')           
            cls=request.data.get('cls')
            group_id=request.data.get('group_id')
            type_id=request.data.get('type_id')
            class_id=request.data.get('class_id')
            rev_type = request.data.get('rev_type')

            programme=Programme.objects.filter(id=programme_id).first()

            exam=Examination.objects.filter(id=exam_id).first()
            
            rev_type_list = []
            # All
            if rev_type == "1":
                rev_type_list = [REV_APPLN_TYPE_REVALUATION,REV_APPLN_TYPE_SCRUTINY]
            # Revaluation(All) or Revaluation(only)
            elif rev_type == "2" or rev_type == "3":
                rev_type_list = [REV_APPLN_TYPE_REVALUATION]
            # Scruinty(All) or Scruinty(only) or Scrutiny and Revaluation
            elif rev_type == "4" or rev_type == "5" or rev_type == "6":
                rev_type_list = [REV_APPLN_TYPE_SCRUTINY]

            # examination_schedule_obj=ExaminationSchedule.objects.filter(exam_id=exam_id,programme_semester_course__programme_semester__programme_id=programme_id,programme_semester_course__programme_semester__semester_id=semester_id).distinct("programme_semester_course__course__id")

            

            # ### Fetch all course codes if 'All' is selected in course ###
            # coursecodelist = []
            # if course == 'All':
            #     for i in examination_schedule_obj:
            #         coursecodelist.append(str(i.programme_semester_course.course.id))
            # else:
            #     coursecodelist.append(course)
            
            # camp_schedule_obj=CampScheduleCourse.objects.filter(exam_schedule__programme_semester_course__course__in=coursecodelist,exam_schedule__programme_semester_course__programme_semester__semester__id=semester_id
            # ).distinct('camp_schedule__sub_camp__id')

            # ### Fetch all camp codes if 'All' is selected in camp ###
            # camplist = []
            # if camp_id == 'All':
            #     camplist = [str(camp_s.camp_schedule.sub_camp.id) for camp_s in camp_schedule_obj]
            # else:
            #     camplist.append(camp_id)

            coursecodelist,camplist = course_camp_list_gen(course,camp_id,programme_id,semester_id)

            aodata=CampRoleAllocation.objects.filter(camp_schedule__sub_camp__id__in=camplist,camp_group__group=22).distinct('camp_user')
            ao=ExaminerallocationDataobjectSerializers(aodata,many=True).data

            data_set={
                    "programme_id": programme_id,
                    "semester_id": semester_id,
                    "exam_id": exam_id,
                    "course_list": coursecodelist,
                    "camp_list":camplist
                    }
            
            rev_application = revaluation_application_filter(data_set,rev_type_list)
            rev_crs = list(unique_everseen(rev_application))
            
            rev_applications_list = RevaluationScrutinyListSerializer(rev_crs,many=True).data

            ### Course Filter ###
            rev_data = []
            for rev in rev_applications_list:
                    r_type = ""
                    if rev["revaluation"] and rev["scrutiny"]:
                        r_type = "R & S"
                    elif rev["revaluation"] == True:
                        r_type = "R"
                    elif rev["scrutiny"] == True:
                        r_type = "S"
                    
                    if rev["course_id"] in coursecodelist and rev["camp_id"] in camplist:
                        rev_data.append({

                                            "candidate_code":rev["candidate_code"],
                                            "candidate_name":rev["candidate_name"],
                                            "course":rev["course"],
                                            "bundle_code":rev["bundle_code"],
                                            "sequence_number":rev["sequence_number"],
                                            "subjectmark":rev["subjectmark"],
                                            "lvl1_mark":rev["lvl1_mark"],
                                            "total_mark":rev["total_mark"],
                                            "qp_code":rev["qp_code"],
                                            "digitalfalseno":rev["encrypted_dfm"],
                                            "revaluation":rev["revaluation"],
                                            "scrutiny":rev["scrutiny"],
                                            "rev_type":r_type
                                            
                                        })

            ### Revaluation Type Filter ###           
            finalized_data = []
            for rev in rev_data:
                
                # Revaluation(only)
                if rev_type == "3":
                    if rev["scrutiny"] == False:
                        finalized_data.append(rev)
                # Scrutiny(only)
                elif rev_type == "5":
                    if rev["revaluation"] == False:
                        finalized_data.append(rev)
                # Applied for both Revaluation and Scruinty
                elif rev_type == "6":
                    if rev["scrutiny"] == True and rev["revaluation"] == True:
                        finalized_data.append(rev)
                else:
                    finalized_data.append(rev)
        
            sorted_data = sort_final_data(finalized_data,request.data.get('order_bundle'))

            data={
                "test_data":"This is the item",
                "examination":f"{exam.title} ({exam.code})" if exam else "",
                "programme":f"{programme.title} ({programme.code})" if programme else "",
                "scrutiny_applications":sorted_data,
                "semester": semester,
                "course": course_name,
                "camp":camp_name,
                "ao":ao,
                "cls":cls,
                "scheme":scheme,
                "group_id":group_id,
                "type_id":type_id,
                "class_id":class_id,
            }

            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='reval_and_scrtiny_list_print.html'
            # template_name='test_print.html'
        )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='reval_and_scrtiny_list_print.html')


class RevalMemoDetails(ListAPIView):
    def post(self,request):
        try:

            rev_crs_id = request.data.get("rev_crs_id")
            prog_id = request.data.get("programme_id")

            rev_crs_obj = RevaluationCourse.objects.filter(id=rev_crs_id,revaluation_application__revaluation_application_type=REV_APPLN_TYPE_REVALUATION).first()

            stud_details = ScruitinyMemoDetailsSerializer(rev_crs_obj).data

            user = request.user
            staff_base = StaffBase.objects.filter(user=user).first()
            staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data

            sub_sect_list = [x.sub_section for x in staff_section]
   
            sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
            sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()


            current_date = datetime.date.today().strftime("%d-%m-%Y")
            year = datetime.date.today().strftime("%Y")
            # rev_wth_hld_fn_status=rev_with_hld_fn(rev_crs_id,request.user) #WITH_HELD 1/9 -Start
            # print("REV_WITH_HLD_FN_STATUS  :  ",rev_wth_hld_fn_status) #WITH_HELD
            
            mark_status = "not changed"
            # rev_rslt_hld_dtls = f"  "   #WITH_HELD
            scrutiny_obj = RevaluationCourse.objects.filter(digital_false_no=rev_crs_obj.digital_false_no,revaluation_application__revaluation_application_type__code = REV_APPLN_TYPE_SCRUTINY).first()

            if rev_crs_obj.new_mark != "NA":
                org_mark = mark_decryption(rev_crs_obj.actual_mark)
                
                new_mark = round_to_nearest_integer(float(mark_decryption(rev_crs_obj.new_mark)))
                if scrutiny_obj:
                        if scrutiny_obj.new_mark >= rev_crs_obj.new_mark:
                            new_mark = mark_decrypt(scrutiny_obj.new_mark)
                # mark_status = f"changed"
                mark_status = f"changed from {org_mark} to {new_mark}" 
                
                # if rev_wth_hld_fn_status=="NO_RSLT_HOLD_DTLS_FOUND":   
                #     mark_status = f"changed from {org_mark} to {new_mark}" 
                #     rev_rslt_hld_dtls = f"  " #WITH_HELD
                # if rev_wth_hld_fn_status=="HOLD_SUPPLEMENTARY": #WITH_HELD
                #     mark_status = f"changed from {org_mark} to {new_mark}" #WITH_HELD
                #     rev_rslt_hld_dtls = f"The upcoming supplementary result will be holded and the candidate may contact the tabulation section once the result is published for releasing the result." #WITH_HELD
                # if rev_wth_hld_fn_status=="HOLD_REGULAR_REVLN_RSLT": #WITH_HELD
                #     mark_status = f"changed" #WITH_HELD
                #     rev_rslt_hld_dtls = f"The revaluation result has been holded due to the registration of supplementary exam. The candidate may contact the tabulation section for releasing the result." #WITH_HELD 1


            data={
                "stud_details":stud_details,
                "staff_section":f"{sub_sect.name}/ {year}",
                "curnt_date":current_date,
                "qr":"Student Memo ID Here.",
                "mark_status":mark_status,
                # "rev_rslt_hld_dtls":rev_rslt_hld_dtls #WITH_HELD 1/9- end
                }
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_list.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

# def resultWithHeld(Exam_reg_id,usr):        #WITH_HELD 2/9-Start
#     ExamRegistrationObj=ExamRegistration.objects.filter(id=Exam_reg_id).first()
#     WithHeldStudentsObj=WithHeldStudents.objects.filter(exam_registration=ExamRegistrationObj).first()
#     if WithHeldStudentsObj:
#         if WithHeldStudentsObj.status_id == ACTIVE_STATE:
#             WithHeldStudentsObj.description = WithHeldStudentsObj.description + "& change in revaluation result"
#             WithHeldStudentsObj.updated_on=timezone.now()
#             WithHeldStudentsObj.updated_by=usr
#             WithHeldStudentsObj.save()
#         if WithHeldStudentsObj.status_id == PENDING_STATE:
#             WithHeldStudentsObj.description = "change in revaluation result"
#             WithHeldStudentsObj.status_id=ACTIVE_STATE
#             WithHeldStudentsObj.updated_on=timezone.now()
#             WithHeldStudentsObj.updated_by=usr
#             WithHeldStudentsObj.save()
#     else:
#         WithHeldStudents(
#             status_id=ACTIVE_STATE,
#             created_by=usr,
#             created_on=timezone.now(),
#             description = "change in revaluation result",
#             exam_registration = ExamRegistrationObj
#         ).save()

#     ExamRegistrationCourseMapperObj=ExamRegistrationCourseMapper.objects.filter(exam_registration=ExamRegistrationObj).all()
#     WithHeldStudentsObj=WithHeldStudents.objects.filter(exam_registration=ExamRegistrationObj).first()
#     for obj in ExamRegistrationCourseMapperObj:
#         DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#         WithHeldStudentsCourseObj=WithHeldStudentsCourse.objects.filter(digital_false_no=DigitalFalseNumberObj).first()
#         if WithHeldStudentsCourseObj:
#             if WithHeldStudentsCourseObj.status_id == ACTIVE_STATE:
#                 WithHeldStudentsCourseObj.description = WithHeldStudentsObj.description + "& change in revaluation result"
#                 WithHeldStudentsCourseObj.updated_on=timezone.now()
#                 WithHeldStudentsCourseObj.updated_by=usr
#                 WithHeldStudentsCourseObj.save()
#             if WithHeldStudentsCourseObj.status_id == PENDING_STATE:
#                 WithHeldStudentsCourseObj.description = "change in revaluation result"
#                 WithHeldStudentsCourseObj.status_id=ACTIVE_STATE
#                 WithHeldStudentsCourseObj.updated_on=timezone.now()
#                 WithHeldStudentsCourseObj.updated_by=usr
#                 WithHeldStudentsCourseObj.save()
#         else:
#             WithHeldStudentsCourse(
#                 status_id=ACTIVE_STATE,
#                 created_by=usr,
#                 created_on=timezone.now(),
#                 description = "change in revaluation result",
#                 with_held=WithHeldStudentsObj,
#                 digital_false_no=DigitalFalseNumberObj
#             ).save()


# def rev_with_hld_fn(rev_crs_id,usr):
#     rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
#     DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
#     student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
#     ExamRegistrationObj=ExamRegistration.objects.filter(student_semester_id=student_semester_id).all()
#     rev_res_hld_status="TRUE"

#     '''
#     # exam_type_list = [(ExamRegistrationCourseMapper.objects.filter(exam_registration=x.id).first().exam_type.code) for x in ExamRegistrationObj]
#     '''
    
#     if (ExamRegistrationObj.count()>1): #Supplymentary Applied case
        
#         #------------supply exam result published list - start-----------
#         res_pub_sply_lst = [
#             mapper.exam_registration.id
#             for ExamRegistration in ExamRegistrationObj
#             if (mapper := ExamRegistrationCourseMapper.objects.filter(exam_registration=ExamRegistration.id).first()) and 
#             (ExamRegistrationObj.count()>1) and mapper.exam_type.code == EXAM_TYPE_SUPPLEMENTARY and
#             (ResultPublish.objects.filter(exam_id=ExamRegistration.exam.id).first()) is not None
#         ]
#         #------------supply exam result published list - end--------------
       
#         rev_new_mrk_lst=[]
        
#         if not res_pub_sply_lst:
#             ExamRegistrationCourseMapperObj=ExamRegistrationCourseMapper.objects.filter(exam_registration=rev_crs_obj.revaluation_application.exam_registration.id).all()
            
#             for obj in ExamRegistrationCourseMapperObj:
#                 if obj.exam_type.code == EXAM_TYPE_REGULAR:
#                     DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#                     if DigitalFalseNumberObj:
#                         DfmRevCrsExstObj = RevaluationCourse.objects.filter(digital_false_no = DigitalFalseNumberObj,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION).first()
#                         if DfmRevCrsExstObj:
#                             if DfmRevCrsExstObj.new_mark != "NA":
#                                 rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)
#                             else:
#                                 rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)
            
#             if any(element != "NA" for element in rev_new_mrk_lst):
#                 # for i in res_pub_sply_lst:
#                     # resultWithHeld(i,request.user)
#                 rev_res_hld_status="HOLD_SUPPLEMENTARY"

#                 # return format_response(False,"Sorry!The revaluation result is under hold due to supplementary result of the selected examination has already been published",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')
                
#             else:
#                 rev_res_hld_status="NO_RSLT_HOLD_DTLS_FOUND"
            
#             # Write code for withheld - All supplymentary for specific student
#         else:
#             # Write code for withheld - All Revaluation for specific student
#             ExamRegistrationCourseMapperObj=ExamRegistrationCourseMapper.objects.filter(exam_registration=rev_crs_obj.revaluation_application.exam_registration.id).all()
#             for obj in ExamRegistrationCourseMapperObj:
#                 DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#                 if DigitalFalseNumberObj:
#                     DfmRevCrsExstObj = RevaluationCourse.objects.filter(digital_false_no = DigitalFalseNumberObj,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION).first()
#                     if DfmRevCrsExstObj:
#                         if DfmRevCrsExstObj.new_mark != "NA":
#                             rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)
#                         else:
#                             rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)

#             if any(element != "NA" for element in rev_new_mrk_lst):
#                 for obj in ExamRegistrationCourseMapperObj:
#                     DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#                     if DigitalFalseNumberObj:
#                         DfmRevCrsExstObj = RevaluationCourse.objects.filter(digital_false_no = DigitalFalseNumberObj,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION).first()
#                         if DfmRevCrsExstObj:
#                             if ExamRegistrationCourseMapperObj.first().exam_type.code == EXAM_TYPE_REGULAR:
#                                 # resultWithHeld(ExamRegistrationCourseMapperObj.first().exam_registration.id,request.user)
#                                 # DfmRevCrsExstObj.status_id=RESULT_HOLD
#                                 # DfmRevCrsExstObj.save()
#                                 rev_res_hld_status="HOLD_REGULAR_REVLN_RSLT"

#                 # return format_response(False,"Sorry!The revaluation result is under hold due to supplementary result of the selected examination has already been published",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

#             else:
#                 rev_res_hld_status="NO_RSLT_HOLD_DTLS_FOUND"
#     else:
#         rev_res_hld_status="NO_RSLT_HOLD_DTLS_FOUND"


#     return rev_res_hld_status


# def rev_with_hld_fn_apply(rev_crs_id,usr):
#     rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
#     DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
#     student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
#     ExamRegistrationObj=ExamRegistration.objects.filter(student_semester_id=student_semester_id).all()

#     rev_res_hld_status="TRUE"

#     '''
#     # exam_type_list = [(ExamRegistrationCourseMapper.objects.filter(exam_registration=x.id).first().exam_type.code) for x in ExamRegistrationObj]
#     '''
    
#     if (ExamRegistrationObj.count()>1): #Supplymentary Applied case
#         #------------supply exam result published list - start-----------
#         res_pub_sply_lst = [
#             mapper.exam_registration.id
#             for ExamRegistration in ExamRegistrationObj
#             if (mapper := ExamRegistrationCourseMapper.objects.filter(exam_registration=ExamRegistration.id).first()) and 
#             (ExamRegistrationObj.count()>1) and mapper.exam_type.code == EXAM_TYPE_SUPPLEMENTARY and
#             (ResultPublish.objects.filter(exam_id=ExamRegistration.exam.id).first()) is not None
#         ]

#         res_not_pub_sply_lst = [
#             mapper.exam_registration.id
#             for ExamRegistration in ExamRegistrationObj
#             if (mapper := ExamRegistrationCourseMapper.objects.filter(exam_registration=ExamRegistration.id).first()) and 
#             (ExamRegistrationObj.count()>1) and mapper.exam_type.code == EXAM_TYPE_SUPPLEMENTARY and
#             (ResultPublish.objects.filter(exam_id=ExamRegistration.exam.id).first()) is None
#         ]
#         #------------supply exam result published list - end--------------
        
#         rev_new_mrk_lst=[]
#         print("RESULT PUBLISH SUPPLY LIST : ",res_pub_sply_lst)
#         print("RESULT NOT PUBLISH SUPPLY LIST : ",res_not_pub_sply_lst)
#         if not res_pub_sply_lst:
#             ExamRegistrationCourseMapperObj=ExamRegistrationCourseMapper.objects.filter(exam_registration=rev_crs_obj.revaluation_application.exam_registration.id).all()
            
#             for obj in ExamRegistrationCourseMapperObj:
#                 if obj.exam_type.code == EXAM_TYPE_REGULAR:
#                     DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#                     if DigitalFalseNumberObj:
#                         DfmRevCrsExstObj = RevaluationCourse.objects.filter(digital_false_no = DigitalFalseNumberObj,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION).first()
#                         if DfmRevCrsExstObj:
#                             if DfmRevCrsExstObj.new_mark != "NA":
#                                 rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)
#                             else:
#                                 rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)
                    
#             if any(element != "NA" for element in rev_new_mrk_lst):
#                 for i in res_not_pub_sply_lst:
#                     resultWithHeld(i,usr)

#                 rev_res_hld_status="SUCESS_HOLD_SUPPLEMENTARY"

#                 # return format_response(False,"Sorry!The revaluation result is under hold due to supplementary result of the selected examination has already been published",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')
                
#             else:
#                 rev_res_hld_status="SUCESS_NO_RSLT_HOLD_DTLS_FOUND"
            
#             # Write code for withheld - All supplymentary for specific student
#         else:
#             # Write code for withheld - All Revaluation for specific student
#             ExamRegistrationCourseMapperObj=ExamRegistrationCourseMapper.objects.filter(exam_registration=rev_crs_obj.revaluation_application.exam_registration.id).all()
#             for obj in ExamRegistrationCourseMapperObj:
#                 DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#                 if DigitalFalseNumberObj:
#                     DfmRevCrsExstObj = RevaluationCourse.objects.filter(digital_false_no = DigitalFalseNumberObj,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION).first()
#                     if DfmRevCrsExstObj:
#                         if DfmRevCrsExstObj.new_mark != "NA":
#                             rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)
#                         else:
#                             rev_new_mrk_lst.append(DfmRevCrsExstObj.new_mark)

#             if any(element != "NA" for element in rev_new_mrk_lst):
#                 for obj in ExamRegistrationCourseMapperObj:
#                     DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(exam_registration_course=obj).first()
#                     if DigitalFalseNumberObj:
#                         DfmRevCrsExstObj = RevaluationCourse.objects.filter(digital_false_no = DigitalFalseNumberObj,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION).first()
#                         if DfmRevCrsExstObj:
#                             if ExamRegistrationCourseMapperObj.first().exam_type.code == EXAM_TYPE_REGULAR:
#                                 resultWithHeld(ExamRegistrationCourseMapperObj.first().exam_registration.id,usr)
#                                 DfmRevCrsExstObj.status_id=RESULT_HOLD
#                                 DfmRevCrsExstObj.save()
#                                 rev_res_hld_status="SUCESS_HOLD_REGULAR_REVLN_RSLT"

#             else:
#                 rev_res_hld_status="SUCESS_NO_RSLT_HOLD_DTLS_FOUND"
#     else:
#         rev_res_hld_status="SUCESS_NO_RSLT_HOLD_DTLS_FOUND"


#     return rev_res_hld_status         #WITH_HELD 2/9-End

            
class RevaluationSendMemo(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_course_id")
            start_date = request.data.get("memo_date")
            # end_date = request.data.get("end_date")
            exam = request.data.get("exam")
            c_code = request.data.get("c_code")
            c_name = request.data.get("c_name")
            section_id = request.data.get("section_id")
            # rslt_hld_dtls_rvln = request.data.get("rslt_hld_dtls_rvln") #WITH_HELD 3/9 start
            

            rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
            if rev_crs_obj.status_id == RESULT_HOLD: #WITH_HELD
                return format_response(False,"Sorry!Result under hold state",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')   #WITH_HELD
            #WITH_HELD 3/9 End

            #-------------allow result generation of selected program students only - start-------------------------

            DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
            programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
            programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
            programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
            
            if programme_id not in [80,81,82,83,84,85,86,87,88,89,90,91,23,24,21,20,22,11,12,13,14,15,16,17,18,19,93]:
                return format_response(False,"Sorry! Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            #----------allow result generation of selected program students only - end-------------------------------------------------

            RevaluationCourse_tot_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application).count()
            RevaluationCourse_cmpltd_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application,status_id=COMPLETED_STATE).count()
            if(RevaluationCourse_tot_cnt != RevaluationCourse_cmpltd_cnt):
                return format_response(False,"Sorry! evaluation of all courses applied for revaluation is not completed for selected student. Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            #----------------------------------memo generation - start ----------------------------------------------------
            else:
                RevaluationCourse_object=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application).all()
                for revaluation_course_obj in RevaluationCourse_object:
                    ### Create a datetime obj with given string date ###
                    str_to_date1 = datetime.datetime.strptime(start_date,'%Y-%m-%d')
                    # str_to_date2 = datetime.datetime.strptime(end_date,'%Y-%m-%d')

                    ### Converts datetime obj to formatted string date ###
                    # formatted_startdate = datetime.datetime.strftime(str_to_date1,'%d-%m-%Y')
                    # formatted_enddate = datetime.datetime.strftime(str_to_date2,'%d-%m-%Y')

                    rev_crs = RevaluationCourse.objects.filter(pk = revaluation_course_obj.id).first()

                    crs_name = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
                    crs_code = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                    course = f"{crs_name}({crs_code})"

                    # rev_wth_hld_fn_status=rev_with_hld_fn(rev_crs_id,request.user) #WITH_HELD  -4/9-Start

                    mark_status = "not changed"
                    # rev_rslt_hld_dtls = f"  "   #WITH_HELD
                    if rev_crs.new_mark != "NA":
                        org_mark = mark_decryption(rev_crs.actual_mark)
                        new_mark = round_to_nearest_integer(float(mark_decryption(rev_crs.new_mark)))
                        # mark_status = f"changed from {org_mark} to {new_mark}.\n\nThe marks will be updated to candidate portal on a later date"
                        # mark_status = f"changed"
                        mark_status = f"changed from {org_mark} to {new_mark}.\n\n"

                        # if rev_wth_hld_fn_status=="NO_RSLT_HOLD_DTLS_FOUND":   
                        #     mark_status = f"changed from {org_mark} to {new_mark}" 
                        #     rev_rslt_hld_dtls = f"  " #WITH_HELD
                        # if rev_wth_hld_fn_status=="HOLD_SUPPLEMENTARY": #WITH_HELD
                        #     mark_status = f"changed from {org_mark} to {new_mark}" #WITH_HELD
                        #     rev_rslt_hld_dtls = f"The upcoming supplementary result will be holded and the candidate may contact the tabulation section once the result is published for releasing the result." #WITH_HELD
                        # if rev_wth_hld_fn_status=="HOLD_REGULAR_REVLN_RSLT": #WITH_HELD
                        #     mark_status = f"changed" #WITH_HELD
                        #     rev_rslt_hld_dtls = f"The revaluation result has been holded due to the registration of supplementary exam. The candidate may contact the tabulation section for releasing the result." #WITH_HELD 


                    # std_det_obj = StudentDetail.objects.filter(candidate_code = rev_crs.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()
                    stud_user_obj = User.objects.filter(pk = rev_crs.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()

                    emailid = stud_user_obj.email
                    email_subject = f"{exam}-Revaluation of Answer Books."
                    email_content = f"Shri./Smt,\n\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that upon revaluation his/her ESA mark for {course} has {mark_status}.  \n\n\nRegards,\nTeam SLCM."   
                    # email_content = f"Shri./Smt,\n\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that upon revaluation his/her ESA mark for {course} has {mark_status}. \n {rev_rslt_hld_dtls} \n\n\nRegards,\nTeam SLCM."   #WITH_HELD -4/9 - end
                    # print("\nEmailID: ", emailid)

                    data = {'to_email':emailid,
                            'email_body': email_content, 
                            'email_subject': f'{email_subject}'}
                    
                
                    memo_type_obj = MemoTypeMaster.objects.filter(code=MEMO_TYPE_CODE_REVALUATION).first() #Scrutiny

                    start_date_db = datetime.datetime.strftime(str_to_date1,'%Y-%m-%d')

                    memo_template = MemoTemplateMaster.objects.create(
                        memo_type=memo_type_obj,
                        start_date=start_date_db,
                        # end_date=end_date_db,
                        subject=email_subject,
                        content=email_content,
                        created_by = request.user,
                        comments = section_id
                    )

                    stud_id = User.objects.filter(username=c_code).first()
                    mem_gen_sts = MemoGenerationStatus.objects.create(
                        memo_template = memo_template,
                        user = stud_id,
                        revaluation_course=rev_crs,
                        created_by = request.user
                    )

                    ### Change RevaluationCourse Status ###
                    memo_gen_state = State.objects.get(label='MEMO GENERATED')
                    rev_crs.status = memo_gen_state
                    rev_crs.save()
                    
                    ### Send Mail ###
                    Util.send_email(data)


                #----------------------------------memo generation - end ----------------------------------------------------#
                # #WITH_HELD - 5/9-start
                # rev_wth_hld_fn_status=rev_with_hld_fn_apply(rev_crs_id,request.user)
                # print(" rev_wth_hld_fn_status APPLY : ",rev_wth_hld_fn_status)
                # if rev_wth_hld_fn_status=="SUCESS_HOLD_REGULAR_REVLN_RSLT":
                #     return format_response(False,"Sorry!The revaluation result is under hold due to supplementary result of the selected examination & Email Sent To Student Successfully",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

                # else:   #WITH_HELD 5/9 -end
                            
                #------------------------------To Generate Result - Start ----------------------------------------------------#
                if programme_class_id != MCA and programme_class_id != MBA:
                    #-------------To call procedure for deleting moderation if modderation already exist - start-------------------#
                    comment_text = '& deleted for Revaluation res generation'
                    rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
                    exam_reg_id= rev_crs_obj.revaluation_application.exam_registration.id
                    input_data={"exam_reg_id":exam_reg_id}
                    params = config_uat2()
                    conn = psycopg2.connect(**params)
                    cur=conn.cursor()
                    cur.execute("CALL uok.moderation_delete_proc(%s, %s)", (Json(input_data), comment_text))
                    # cur.execute("CALL uok.moderation_delete_proc(%s)", (Json(input_data),))
                    conn.commit()
                    conn.close()

                    #-------------To call procedure for deleting moderation if modderation already exist - end-------------------#

                #-------------To call procedure for apply moderation - start-------------------#
                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
                programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
                student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
                exam_obj=rev_crs_obj.revaluation_application.exam_registration.exam
                moderation_definition_obj=ModerationDefinition.objects.filter(exam=exam_obj).first()
                moderation_definition_id=moderation_definition_obj.id
                moderation_status_id=ModerationStatus.objects.filter(moderation_definition=moderation_definition_obj).first().id
                user_id = request.user.id

                moderation_id_array=[]
                moderation_id_array.append(moderation_definition_id)
                mod_status_id_list=[]
                mod_status_id_list.append(moderation_status_id)
                programme_type_list =[]
                programme_type_list.append(programme_type_id)
                programme_group_list = []
                programme_group_list.append(programme_group_id)
                programme_class_list = []
                programme_class_list.append(programme_class_id)
                programme_id_list = []
                programme_id_list.append(programme_id)
                student_semester_id_list = []
                student_semester_id_list.append(student_semester_id)
                effected_by_list = []
                effected_by_list.append(user_id)

                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"moderation_definition":moderation_id_array,"moderation_status":mod_status_id_list,"student_semester":student_semester_id_list,"effected_by":effected_by_list}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("call uok.moderation_effect_proc(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                print("AFTER MODERATION : ",result[0])

                #-------------To call procedure for apply moderation - end-------------------#

                #-------------To call procedure for generate result - start-------------------#

                result_generation_status_id=ResultGenerationStatus.objects.filter(exam=exam_obj).first().id
                eval_type=2
                result_generation_status_id_list = []
                result_generation_status_id_list.append(result_generation_status_id)
                eval_type_id_list = []
                eval_type_id_list.append(eval_type)

                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"res_gen_status":result_generation_status_id_list,"student_semester":student_semester_id_list,"eval_type":eval_type_id_list}

                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("call uok.result_generate_proc(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                print("AFTER RESULT GENERATION : ",result[0])

                #-------------To call procedure for generate result - end-------------------#


                #------------------------------To Generate Result - End ----------------------------------------------------#

                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                # data =data,
                status_code=status.HTTP_200_OK,
                template_name='rev_status_report_list.html')

        except psycopg2.Error as e:
            # Catch PostgreSQL exceptions
            error_message = str(e)

            if "duplicate key value violates unique constraint" in error_message:
                return format_response(False,"Sorry! Can't able to generate result twice.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            else:
                logger.error(error_message, exc_info=True)
                return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='rev_status_report_list.html')

        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')


class RevaluationMemoView(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_crs_id")
            prog_id = request.data.get("programme_id")

            
            rev_crs_obj = RevaluationCourse.objects.filter(id=rev_crs_id).first()

            crs_name = rev_crs_obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
            crs_code = rev_crs_obj.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
            course = f"{crs_name}({crs_code})"


            stud_details = ScruitinyMemoDetailsSerializer(rev_crs_obj).data
            
            user = request.user
            staff_base = StaffBase.objects.filter(user=user).first()
            staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data
            
            sub_sect_list = [x.sub_section for x in staff_section]
   
            sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
            sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()
 

            std_cc = StudentDetail.objects.values_list("candidate_code").filter(candidate_code = rev_crs_obj.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()[0]

            mem_sts_obj = MemoGenerationStatus.objects.filter(revaluation_course = rev_crs_obj, user__username=std_cc).first()

            with open("memo_gen.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            memo_std_id = str(mem_sts_obj.id)

            encrypted_id = f.encrypt(bytes(memo_std_id, 'utf-8'))

            mem_temp_obj = MemoTemplateMaster.objects.filter(pk=mem_sts_obj.memo_template.id).first()


            start_date = datetime.datetime.strftime(mem_temp_obj.start_date,'%d-%m-%Y')

            staff_sect = mem_temp_obj.comments

            # rev_wth_hld_fn_status=rev_with_hld_fn(rev_crs_id,request.user)   #WITH_HELD 6/9-start
            
            mark_status = "not changed"
            # rev_rslt_hld_dtls = f"  " #WITH_HELD
            if rev_crs_obj.new_mark != "NA":
                org_mark = mark_decryption(rev_crs_obj.actual_mark)
                new_mark = round_to_nearest_integer(float(mark_decryption(rev_crs_obj.new_mark)))
                # mark_status = f"changed"
                mark_status = f"changed from {org_mark} to {new_mark}"

                # if rev_wth_hld_fn_status=="NO_RSLT_HOLD_DTLS_FOUND": #WITH_HELD
                #     mark_status = f"changed from {org_mark} to {new_mark}"
                #     rev_rslt_hld_dtls = f"  " #WITH_HELD
                # if rev_wth_hld_fn_status=="HOLD_SUPPLEMENTARY": #WITH_HELD
                #     mark_status = f"changed from {org_mark} to {new_mark}" #WITH_HELD
                #     rev_rslt_hld_dtls = f"The upcoming supplementary result will be holded and the candidate may contact the tabulation section once the result is published for releasing the result." #WITH_HELD
                # if rev_wth_hld_fn_status=="HOLD_REGULAR_REVLN_RSLT": #WITH_HELD
                #     mark_status = f"changed" #WITH_HELD
                #     rev_rslt_hld_dtls = f"The revaluation result has been holded due to the registration of supplementary exam. The candidate may contact the tabulation section for releasing the result." #WITH_HELD

            data={
                "stud_details":stud_details,
                "staff_section":staff_sect,
                "start_date":start_date,
                # "end_date":end_date,
                "qr":str(encrypted_id),
                "mark_status":mark_status,
                "course":course,
                # "rev_rslt_hld_dtls":rev_rslt_hld_dtls  #WITH_HELD 6/9-end
                }
            
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_list.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')



class RevaluationSendMultipleMemo(ListAPIView):
    def post(self,request):
        try:

            prog_id = request.data.get("programme_id")
            revaluation = request.data.get('reval')

            rev_data = revaluation.split(',')

            user = request.user
            staff_base = StaffBase.objects.filter(user=user).first()
            staff_section = StaffSection.objects.filter(staff=staff_base) #Multiple data

            sub_sect_list = [x.sub_section for x in staff_section]
   
            sub_sec_prg = SubsectionProgramme.objects.filter(programme=prog_id,sub_section__in = sub_sect_list).first()
            sub_sect = SubsectionMaster.objects.filter(id=sub_sec_prg.sub_section.id).first()
            
            today = datetime.date.today()
            current_date = today.strftime('%Y-%m-%d')
            year = today.strftime("%Y")

            
            for rev_crs_id in rev_data:

                rev_crs = RevaluationCourse.objects.filter(pk = rev_crs_id).first()

                stud_details = ScruitinyMemoDetailsSerializer(rev_crs).data

                exam = f"{stud_details['exam_title']}({stud_details['exam_code']})"
                c_name = stud_details["candidate_name"]
                c_code = stud_details["candidate_code"]

                section_id = f"{sub_sect.name}/ {year}"

                crs_name = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
                crs_code = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                course = f"{crs_name}({crs_code})"


                mark_status = "not changed"
                if rev_crs.new_mark != "NA":
                    mark_status = "changed"

                stud_user_obj = User.objects.filter(pk = rev_crs.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()

                emailid = stud_user_obj.email
                email_subject = f"{exam}-Revaluation of Answer Books."
                email_content = f"Shri./Smt,\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that upon revaluation his/her ESA mark for {course} has {mark_status}.\n\nRegards,\nTeam SLCM."
                # print("\nEmailID: ", emailid)

                data = {'to_email':emailid,
                        'email_body': email_content, 
                        'email_subject': f'{email_subject}'}
                

                memo_type_obj = MemoTypeMaster.objects.filter(code=MEMO_TYPE_CODE_REVALUATION).first() #Revaluation

                memo_template = MemoTemplateMaster.objects.create(
                    memo_type=memo_type_obj,
                    start_date=current_date,
                    # end_date=end_date_db,
                    subject=email_subject,
                    content=email_content,
                    created_by = request.user,
                    comments = section_id
                )

                stud_id = User.objects.filter(username=c_code).first()
                mem_gen_sts = MemoGenerationStatus.objects.create(
                    memo_template = memo_template,
                    user = stud_id,
                    revaluation_course=rev_crs,
                    created_by = request.user
                )

                
                ### Change RevaluationCourse Status ###
                memo_gen_state = State.objects.get(label='MEMO GENERATED')
                rev_crs.status = memo_gen_state
                rev_crs.save()
                
                ### Send Mail ###
                Util.send_email(data)


            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data =data,
            status_code=status.HTTP_200_OK,
            template_name='rev_status_report_list.html')
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')


#------------------------------------Student Result Modal View - Start-------------------------------------------------------------------------------------------------------------------------------

class StudentResultModalView(APIView):
    
    def post(self,request):
        try:
            # user= request.user
            exam_data =request.data["exam_value"]
            std_usr_id = request.data["usr_id"]
            exam_id = Examination.objects.get(id=exam_data)
            user=User.objects.filter(id=std_usr_id).first()  #Student User Id
            examreg = ExamRegistration.objects.filter(student_semester__student_details__student__user=user,exam=exam_id)

            prgm_grp_ttl = examreg.first().student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_group.title
            
            request.data['candidate_code']=user.username
            request.data['exam'] = exam_id.id
            request.data['prgm'] =  examreg.first().student_semester.colg_batch_prgm_sem.prgm_semester.programme.id
            request.data['sem'] = request.data['semester'] 
            
            request.data['request_type'] = ERP_API_TYPE_STUDENT_RESULT_VIEW
            
            other_api_url = 'http://10.20.20.105/certificates/single-student-details-marklist/'+str(user)
            # other_api_url = 'http://erp:8000/certificates/single-student-details-marklist/'+str(user)
            # other_api_url = 'http://10.20.20.142/certificates/single-student-details-marklist/'+str(user)

            api_key = 'a205ce2c1554fb6f3d905805c99c8078d41d5a01'
            
            headers = {
                'Authorization': f'Token {api_key}',
                'Accept': 'application/json',
                'Content-Type': 'application/json',
                'data':json.dumps(request.data)
            }

            try:
                response = requests.get(other_api_url, headers=headers,verify=False)
                response.raise_for_status()  # This checks for HTTP error responses
                api_resp=response.json()
                api_resp_data = api_resp['data']
                
            except Exception as e:
                logger.error(e,exc_info=True)
            

            prgm_type_id = examreg.first().student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_type.id
            prgm_class_id = examreg.first().student_semester.colg_batch_prgm_sem.prgm_semester.programme.programme_class.id
            stud_sem = StudentSemester.objects.filter(student_details__student__user=user).first()
            
            examregcousr= ExamRegistrationCourseMapper.objects.filter(exam_registration__in = examreg,student_semester_course__student_semester__student_details__student__user=user)
            # .order_by('student_semester_course__prgm_sem_course__course_order')
            spl_courses=[]
            spl_courses1=[]

            spl_courses=[i.id for i in examregcousr if i.exam_type_id==3]
            if spl_courses==[]:

                examregcousr1=examregcousr

            else:

                examregcousr1=spl_courses
    
            digitfalsenum = DigitalFalseNumber.objects.filter(exam_registration_course__in=examregcousr1)

            #internal mark
            internalmark_list=[]
            internalmark_list2=[]
            exmprgmsemeters= ExamProgrammeSemesterMapping.objects.get(exam=exam_id)
            examsem=exmprgmsemeters.programme_semester.semester.id

            spl_courses1=[i.student_semester_course_id for i in examregcousr if i.exam_type_id==3]
            if spl_courses1==[]:

                internalmark=StudentSemesterCourseInternalMark.objects.filter(
                student_semester_course__student_semester__student_details__student__user=user,
                student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem
            ).all().order_by('student_semester_course__prgm_sem_course__course_order')

            else:
                internalmark=StudentSemesterCourseInternalMark.objects.filter(
                student_semester_course__student_semester__student_details__student__user=user,student_semester_course_id__in=spl_courses1,
                student_semester_course__student_semester__colg_batch_prgm_sem__prgm_semester__semester_id=examsem
            ).all().order_by('student_semester_course__prgm_sem_course__course_order')
                
            ##-----------------------------$$ Internal marks fetch $$-----------------------------##
            sub_course_set = set()

            for intern in internalmark:
                # if intern.student_semester_course.prgm_sem_course.sub_course:
                #     cours_name= intern.student_semester_course.prgm_sem_course.course.name + '(' + intern.student_semester_course.prgm_sem_course.sub_course.name +')'
                #     # cours_name = intern.student_semester_course.prgm_sem_course.sub_course.title
                #     cours_code = intern.student_semester_course.prgm_sem_course.sub_course.code
                # else:
                cours_name = intern.student_semester_course.prgm_sem_course.course.title
                
                prgm_sem_crs = intern.student_semester_course.prgm_sem_course
                
                if prgm_sem_crs.sub_course:
                    cours_code = f"{prgm_sem_crs.course.code} {prgm_sem_crs.sub_course.title}"
                    sub_course_set.add(prgm_sem_crs.course.code)
                else:
                    cours_code = prgm_sem_crs.course.code

                cours_type = intern.student_semester_course.prgm_sem_course.course.course_type.id
                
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
                    intrr_vale=list(filter(lambda x:x.get('course_code')==cours_code,internalmark_list))
                    if intrr_vale:
                        inter_value_dict=intrr_vale[0]
                        inter_value_dict['inern']+=inter

                    else:
                        internalmark_list.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'course_type':cours_type,'internstatus':'True'})
                        internalmark_list2.append({"inern":inter,'course_name':cours_name,'course_code':cours_code,'course_type':cours_type,'internstatus':'True'})

                else:
                    intrr_value= {'intrr_value': 'NA','internstatus':'False'}
                    internalmark_list.append(internal_mark_dict)

            ##-----------------------------$$ Internal marks End $$-----------------------------##
                    
            ##-----------------------------$$ External marks $$-----------------------------##
            
            externalmark_list=[]
            studmodertatmark =[]
            stdgracemark = []
            #==============PLVF Mark ===========================#
            plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum,student_semester_course__student_semester__student_details__student__user=user)

            if not plvfmarkentry:
                    plvfmarkentry = 'NA'
            else:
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
                    prgm_sem_crs = plvf.student_semester_course.prgm_sem_course

                    if prgm_sem_crs.sub_course:
                        cours_code = f"{prgm_sem_crs.course.code} {prgm_sem_crs.sub_course.title}"
                        sub_course_set.add(prgm_sem_crs.course.code)
                    else:
                        cours_code = prgm_sem_crs.course.code

                    cours_type = plvf.student_semester_course.prgm_sem_course.course.course_type.id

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

                    plvffinalmark_dict={'final':plvffinalmark_list,'course_name':cours_name,'course_code':cours_code,'course_type':cours_type}
                    wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=plvf.digital_false_no, status_id=ACTIVE_STATE)
                    if wth_hld:
                        plvffinalmark_dict['externalstatus'] = False
                    else:
                        plvffinalmark_dict['externalstatus'] = True
                        abst = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course = plvf.digital_false_no.exam_registration_course.student_semester_course
                        ).first()
                        if abst.status_id == 25 or abst.status_id == 26:
                            plvffinalmark_dict['externalstatus'] = 'Absent'
                    externalmark_list.append(plvffinalmark_dict)

            ##-----------------------------$$ External marks END $$-----------------------------##
            

            ##-----------------------------$$ ESA marks $$-----------------------------##
            falsenumark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)
            for mark in falsenumark:
                
                # falsemark.append(mark)
                finalmark_list = 0
                digi_mark = mark.digital_false_no

                # if intern.student_semester_course.prgm_sem_course.sub_course:
                #     cours_name= mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name + '(' + mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.name +')'
                #     # cours_name = intern.student_semester_course.prgm_sem_course.sub_course.title
                #     cours_code = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.sub_course.code
                # else:
                cours_nme = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.title

                prgm_sem_crs = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course
                cors_code = prgm_sem_crs.course.code
                if prgm_sem_crs.sub_course:
                    cors_code = f"{prgm_sem_crs.course.code} {prgm_sem_crs.sub_course.title}"
                    sub_course_set.add(prgm_sem_crs.course.code)
                else:
                    cors_code = prgm_sem_crs.course.code
                
                cours_type = mark.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id

                #==================False NumberMark Decryption=====================#
                if mark:
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    #-----------------------------if revaluation mark exists, take revaluation mark instead of esa mark - start--------------------------------
                    RevaluationCourseObj=RevaluationCourse.objects.filter(digital_false_no=mark.digital_false_no,revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION,status_id=RESULT_GENERATED).first()
                    if RevaluationCourseObj:
                        if (RevaluationCourseObj.new_mark != "0") and (RevaluationCourseObj.new_mark != "NA"):
                            lenth=len(RevaluationCourseObj.new_mark) - 1
                            mymark=RevaluationCourseObj.new_mark[2:lenth]
                            #-----------------------------if revaluation mark exists, take revaluation mark instead of esa mark - end--------------------------------
                        else:
                            lenth=len(mark.mark) - 1
                            mymark=mark.mark[2:lenth]
                    
                    else:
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
                    for studmodemark in studmodemarks:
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
                
                #==================== plvfmarkentry ====================================#
                plvfmarkentry = PLVFMarkEntry.objects.filter(digital_false_no=digi_mark,student_semester_course__student_semester__student_details__student__user=user).first()
                if not plvfmarkentry:
                    plvfmarkentry = 'NA'
                else:
                    plvf_value=0
                    with open ("pvt_key_me.pem", "r") as privatefile:
                        private_key = privatefile.read()
                    
                    f = Fernet(private_key.encode())
                    
                    lenth=len(plvfmarkentry.mark) - 1
                    plvfmark=plvfmarkentry.mark[2:lenth]
                    
                    decrypted_message = f.decrypt((str(plvfmark).encode()))
                    plvf_mark_dict= {'plvf_mark': decrypted_message.decode()}
                    
                    plvf_value =plvf_mark_dict['plvf_mark']
                    finalmark_list = float(finalmark_list) + float(plvf_value)
                    plvf_crs_type_code = plvfmarkentry.student_semester_course.prgm_sem_course.course.course_type.code
                    
                     
                extre_vale=list(filter(lambda x:x.get('course_code')==cors_code,externalmark_list))
                finalmark_dict = {}
                
                if extre_vale:
                    extr_value_dict=extre_vale[0]

                    ### PG Project/Dissertation, ESA = plvf which includes dfm + viva mark ###
                    ### Other Courses with external mark, ESA = dfm + plvf ###
                    if not (prgm_grp_ttl == PG_PGM and int(plvf_crs_type_code) in PROJECT_COURSE_CODE):
                        extr_value_dict['final']=finalmark_list
 
                else:
                    finalmark_dict={'final':finalmark_list,'course_name':cours_nme,'course_code':cors_code,'course_type':cours_type}
                
                

                d_f_no = FalseNumberMark.objects.filter(id=mark.id).last()
                wth_hld = WithHeldStudentsCourse.objects.filter(digital_false_no=d_f_no.digital_false_no, status_id=ACTIVE_STATE)
                
                if finalmark_dict != {}:
                    if wth_hld:
                        finalmark_dict['externalstatus'] = False
                    else:
                        finalmark_dict['externalstatus'] = True

                        abst = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course = mark.digital_false_no.exam_registration_course.student_semester_course
                        ).first()
                        if abst.status_id == 25 or abst.status_id == 26:
                            finalmark_dict['externalstatus'] = 'Absent'
                    externalmark_list.append(finalmark_dict)

            ##-----------------------------$$ ESA mark END $$-----------------------------##

                    
            ##-----------------------------$$ Grade card fetching $$-----------------------------##
            digital_marks_list=[]
            falsenumbermark = FalseNumberMark.objects.filter(digital_false_no__in=digitfalsenum)

            for false_mark in falsenumbermark:
                # digi_mark=false_mark.digital_false_no
                digital_marks_list.append(false_mark.digital_false_no)
            if falsenumbermark:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digital_marks_list)
                gradeserializer = GradeCardSerializer(gradecard,many=True)
            
            else:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
                gradeserializer = GradeCardSerializer(gradecard,many=True)

            grade_list=[]
            gragdata=gradeserializer.data
            for grd in gragdata:
                grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "grade_course_type":grd['course_type'], "total": grd['description']})
            
            #================================PLVF Grade Card Fetching===========================#
            plvf_marks_list=[]
            plvfmarks = PLVFMarkEntry.objects.filter(digital_false_no__in=digitfalsenum)

            for plvfmark in plvfmarks:
                # digi_mark=false_mark.digital_false_no
                plvf_marks_list.append(plvfmark.digital_false_no)
                
            if plvfmarks:
                gradecard = GradeCard.objects.filter(digital_false_no__in=plvf_marks_list)
                gradeserializer = GradeCardSerializer(gradecard,many=True)
            else:
                gradecard = GradeCard.objects.filter(digital_false_no__in=digitfalsenum)
                gradeserializer = GradeCardSerializer(gradecard,many=True)

            plvf_gragdata=gradeserializer.data
            for grd in plvf_gragdata:
                grade_list.append({"grade":grd['grade'], "grade_status":grd['status'],"grade_couser":grd['course_code'], "grade_course_type":grd['course_type'], "total": grd['description']})
               
            ##-----------------------------$$ Grade card END $$-----------------------------##

            # ------------------------------------------------------------------------------
            # ------------------------------------------------------------------------------
            # StudentSemesterCourseInternalMark
            # ------------------------------------------------------------------------------
            # sgpa= SGPA.objects.filter(student_semester__student_details__student__user=user)
            # ------------------------------------------------------------------------------
            # ------------------------------------------------------------------------------


            ##-----------------------------$$ SGPA $$-----------------------------##
 
            # examprgmsem mapping to get semester
            exmprgmsemeter= ExamProgrammeSemesterMapping.objects.get(exam=exam_id)
            current_semester=exmprgmsemeter.programme_semester.semester.title
            prgm_id = exmprgmsemeter.programme_semester.programme.id
            prgmsem = ProgrammeSemester.objects.filter(programme=prgm_id).last()
            final_sem=prgmsem.semester.title
            
            #condition checking current semester equal to final semester
            if current_semester==final_sem:
                cgpa_status=True
            else:
                cgpa_status=False
            
            sgpa= SGPA.objects.filter(
                student_semester__student_details__student__user=user,student_semester__colg_batch_prgm_sem__prgm_semester__semester_id = examsem,
                exam_reg__in = examreg
                )
            ##--- ExamRegistration value migration to SGPA table ongoing ---##
            if not sgpa.exists():
                sgpa= SGPA.objects.filter(
                student_semester__student_details__student__user=user,student_semester__colg_batch_prgm_sem__prgm_semester__semester_id = examsem
                )

            sgpaserilizer =SGPASerializer(sgpa,many=True)

            mark_dict_list ={"status":cgpa_status,"sgpa_mark":sgpaserilizer.data}


            ##-----------------------------$$ SGPA END $$-----------------------------##


            # external_data=[]
            # new_data=[]
            # # finalmarkdata = []
            exam_datas = {"exam_name":exmprgmsemeter.exam.title,"exam_code":exmprgmsemeter.exam.code,"exam_year":exmprgmsemeter.exam.year,"exam_month":exmprgmsemeter.exam.month,"semester":current_semester,"programme_id":prgm_id,"programme_class":prgm_class_id}
            f = Fernet(private_key.encode())



            # ### lambda function checks if course already exists in --external_data-- list ###
            # crs_prsnt = lambda crs_code,extr_data:any(crs_code in ele['coure'] for ele in extr_data)
            
            # if len(externalmark_list) > 0:
            #     course_codes = []

            #     for ext in externalmark_list:
            #         for inte in internalmark_list:
            #             if ext['course_code'] == inte['course_code']:

            #                 x=float(ext['final'])+float(inte['inern']) 
            #                 external_data.append({"externalstatus":ext['externalstatus'], "course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":ext['final'],"coure":inte['course_code'],"course_type":inte['course_type']})
            #             else:
            #                 if inte['course_type'] == 13 or inte['course_type'] == 9:

            #                     if not crs_prsnt(inte['course_code'],external_data):
                    
            #                         x=float(inte['inern'])
            #                         external_data.append({"externalstatus":ext['externalstatus'], "course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":'-',"coure":inte['course_code'],"course_type":inte['course_type']})

            #         if ext['course_type'] == 7:
            #             x=float(inte['inern'])
            #             external_data.append({"externalstatus":ext['externalstatus'], "course_name":ext['course_name'],"total":ext['final'],"intern":'-',"final":ext['final'],"coure":ext['course_code'],"course_type":ext['course_type']})


            #     graderesultstatr=[]
            #     for i in grade_list:
            #         for j in  external_data:

            #             if i['grade_couser'] == j['coure']:
            #                 graderesultstatr.append(i['grade_status'])
            #                 if(j['coure'] not in course_codes):
            #                     lenth=len(i['total']) - 1
            #                     plvfmark=i['total'][2:lenth]
            #                     decrypted_message = f.decrypt((str(plvfmark).encode()))
            #                     new_data.append({"externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'course_type':j['course_type'],'gradestatus':i['grade_status'],'total':decrypted_message.decode(),'grade':i['grade'],'intern':j['intern']})
                                 
            #                 course_codes.append(j['coure'])

            #                 ##----------Internal only ------------##
                            
            #                 if j['course_type'] == 13 or j['course_type'] == 9:
            #                     if(j['coure'] not in course_codes):
                                    
            #                         gra_d = i['grade']
            #                         if prgm_grp_ttl == PG_PGM and prgm_class_id != 18:
            #                             gra_d = ''

            #                         new_data.append({"externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'course_type':j['course_type'],'gradestatus':'PASS','total':j['total'],'grade':gra_d,'intern':j['intern']})

            #                     course_codes.append(j['coure'])


            #                 # else:
            #                 #     for x in new_data:
            #                 #         course = j['coure']
            #                 #         if x['course_code'] == course:
            #                 #             lenth=len(x['total']) - 1
            #                 #             plvfmark=x['total'][2:lenth]
            #                 #             decrypted_message = f.decrypt((str(plvfmark).encode()))
            #                 #             x['total'] = x['total'] + decrypted_message.decode()
            # else:
            #     for inte in internalmark_list:
            #         external_data.append({"externalstatus":'ABSENT', "course_name":inte['course_name'],"total":'-',"intern":inte['inern'],"final":'-',"coure":inte['course_code'],"course_type":inte['course_type']})
            
            #     graderesultstatr=[]
            #     for j in  external_data:
            #         new_data.append({"user": int(request.user.id), "externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'course_type':j['course_type'],'gradestatus':'ABSENT','total':j['total'],'grade':'ABSENT','intern':j['intern']})
         
            # finalmarkdata = []
            # coursecodeslist = []
            # for i in internalmark_list:
            #     for j in new_data:
            #         if i['course_code'] == j['course_code']:

            #             if(i['course_code'] not in coursecodeslist):
                            
            #                 finalmarkdata.append({"externalstatus":i['internstatus'],'final':j['final'],'course_name':i['course_name'],'course_code':i['course_code'],'course_type':i['course_type'],'gradestatus':j['gradestatus'],'total':j['total'],'grade':j['grade'],'intern':i['inern']})
            #                 coursecodeslist.append(i['course_code'])

            # for i in externalmark_list:
            #     for j in new_data:
            #         if i['course_code'] == j['course_code']:
            #             if(i['course_code'] not in coursecodeslist):
                            
            #                 finalmarkdata.append({"externalstatus":i['externalstatus'],'final':j['final'],'course_name':i['course_name'],'course_code':i['course_code'],'course_type':i['course_type'],'gradestatus':j['gradestatus'],'total':j['total'],'grade':j['grade'],'intern':j['intern']})
            #                 coursecodeslist.append(i['course_code'])

            # for i in internalmark_list:
            #     for j in new_data:
            #         if(i['course_code'] not in coursecodeslist):
                                             

            #             ### 13=>Internal Only,  9=>Field Practicum ###
            #             if(i['course_type']==13 or i['course_type']==9):
            #                 try:
            #                     coursparam=CourseParameters.objects.filter(code=MAX_CA_COURSE_PARAM_CODE).first()
            #                     coursparamval=CourseParametersProgrammeType.objects.filter(course_parms=coursparam,programme_type_id=prgm_type_id).first()
            #                     maxMark=CourseParamsValue.objects.filter(course_parms_programme_type=coursparamval,course__code=i['course_code'],status_id=ACTIVE_STATE).last().course_parmas_value
            #                 except Exception as e:
            #                     logger.warning("\nCourse Param Not Available!")
            #                     maxMark = "100"

            #                 # grades = ''
            #                 # gradestatus = "PASS"

            #             ### ABSENT cases and EXCEPTIONS handler ###
            #             else:
            #                 maxMark = "100"

            #             abst = ExamRegistrationCourseMapper.objects.filter(
            #             student_semester_course__student_semester = stud_sem,
            #             exam_registration__exam=exam_id,
            #             student_semester_course__prgm_sem_course__course__code = i['course_code']
            #             ).first()
                        
            #             percentage = (float(i['inern'])/ float(maxMark)) * 100
            #             gpoints = percentage / 10
                        
            #             if gpoints>=9.0 :
            #                 grades = 'A+'
            #             if gpoints>=8.0 and gpoints<9.0:
            #                 grades = 'A'    
            #             if gpoints>=7.0 and gpoints<8.0:
            #                 grades = 'B'
            #             if gpoints>=6.0 and gpoints<7.0:
            #                 grades = 'C'    
            #             if gpoints>=5.0 and gpoints<6.0:
            #                 grades = 'D'
            #             if gpoints>=4.0 and gpoints<5.0:
            #                 grades = 'E'
            #             if gpoints<4.0:
            #                 grades = 'F'
            #             ### All PG except MPES(class=18) do not have to show grades ###
            #             if prgm_grp_ttl == PG_PGM and prgm_class_id != 18:
            #                 grades = ""

            #             stud_status = '-'
            #             if abst:
            #                 if abst.status.id in [25,26]:
            #                     stud_status = 'AB'
                    
            #             if percentage >= 50:
            #                 gradestatus = "PASS"
            #             else:
            #                 gradestatus = "FAIL"


            #             finalmarkdata.append({"externalstatus":i['internstatus'],'final':stud_status,'course_name':i['course_name'],'course_code':i['course_code'],'gradestatus':gradestatus,'total':i['inern'],'grade':grades,'intern':i['inern']})

            #             coursecodeslist.append(i['course_code'])


            # ##------------------------------External only courses------------------------------##
                               
            # extrnl_crs_list = list(unique_everseen([x["course_code"] for x in externalmark_list]))
            # final_crs_list = list(unique_everseen([x["course_code"] for x in finalmarkdata]))
                
            # finaldata_check_required = (lambda extrnl_list, final_list: any(element not in final_list for element in extrnl_list))(extrnl_crs_list, final_crs_list)
            
            # if finaldata_check_required:
            #     for ext in externalmark_list:

            #         if ext["course_code"] not in final_crs_list:

            #             ### MPES have duplicate courses for practical mark entry ### --> PatchWork
            #             if prgm_class_id == 18:
            #                 for fn in finalmarkdata:
            #                     if ext["course_code"] == fn["course_code"]+ " (P)":
            #                         # fn["final"] += ext["final"]
            #                         fn["practical"] = ext["final"]
                        
            #             ### Courses with external marks only are feteched here (Particulary for PG Viva voce) ###
            #             else:    
            #                 grade_det = list(filter(lambda x:x.get('course_code')==ext["course_code"],plvf_gragdata))[0]
            #                 finalmarkdata.append(
            #                     {"externalstatus":ext['externalstatus'],
            #                     'final':ext["final"],
            #                     'course_name':ext['course_name'],
            #                     'course_code':ext['course_code'],
            #                     'gradestatus':grade_det["status"],
            #                     'total':ext["final"],
            #                     'grade':grade_det["grade"],
            #                     'intern':'-'}
            #                                     )
                        
            # ##------------------------------External only courses END------------------------------##
                            
            # ##------------------------------SubCourse Exists(B.tech) ------------------------------##

            # if sub_course_set != {}:
            #     ### Fetches all sub_courses entries of each course and merge and replace with a single entry ###
            #     for sub_crs in sub_course_set:
            #         ### Generator returns index of subcourses ###
            #         crs_indx_lst = (i for i,item in enumerate(finalmarkdata) if sub_crs in item["course_code"])

            #         frst_indx = next(crs_indx_lst,None)
            #         intr_mark = finalmarkdata[frst_indx]["intern"]
            #         fin_mark = finalmarkdata[frst_indx]["final"]
            #         temp_dict = finalmarkdata[frst_indx]

            #         for indx in crs_indx_lst:
            #             intr_mark += finalmarkdata[indx]["intern"]
            #             fin_mark += finalmarkdata[indx]["final"]
                        
            #             del finalmarkdata[indx]

            #         temp_dict["course_code"] = sub_crs
            #         temp_dict["intern"] = intr_mark
            #         temp_dict["final"] = fin_mark

            #         finalmarkdata.insert(frst_indx,temp_dict)

            ##------------------------------SubCourse END ------------------------------##

            
            finalmarkdata_new = api_resp_data['data'][0]['internalData']

            return format_response(True,STUDENT_RESULT_SUCCESS_MSG,data={"user":request.user.id, "intern_mark":internalmark_list, "internal_data":finalmarkdata_new,"sgpa_list":mark_dict_list, "internalmark_list2":internalmark_list2,"exam_data":exam_datas,"grade_list":grade_list,"externalmark_list":externalmark_list},status_code=status.HTTP_200_OK,template_name='student_result_view.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)  


        # if len(externalmark_list) > 0:
        #     course_codes = []
        #     for ext, inte in zip(externalmark_list, internalmark_list):
        #             if ext['course_code'] == inte['course_code']:
        #                 x=float(ext['final'])+float(inte['inern']) 
        #                 external_data.append({"externalstatus":ext['externalstatus'], "course_name":inte['course_name'],"total":x,"intern":inte['inern'],"final":ext['final'],"coure":inte['course_code']})
        #             else:
        #                 external_data.append({"externalstatus":'ABSENT', "course_name":j['course_name'],"total":'-',"intern":j['inern'],"final":j['inern'],"coure":j['course_code'] })
            
        #     graderesultstatr=[]
        #     for i,j in zip(grade_list, internalmark_list):
        #         if i['grade_couser'] == j['coure']:
        #             graderesultstatr.append(i['grade_status'])
        #             if(j['coure'] not in course_codes):
        #                 lenth=len(i['total']) - 1
        #                 plvfmark=i['total'][2:lenth]
        #                 decrypted_message = f.decrypt((str(plvfmark).encode()))
        #                 new_data.append({"externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':i['grade_status'],'total':decrypted_message.decode(),'grade':i['grade'],'intern':j['intern']})
        #             course_codes.append(j['coure'])
        #         else:
        #             new_data.append({"externalstatus":'ABSENT', "course_name":j['course_name'],"total":'-',"intern":j['inern'],"final":j['inern'],"coure":j['course_code'] })
        # else:
        #     for inte in internalmark_list:
        #         external_data.append({"externalstatus":'ABSENT', "course_name":inte['course_name'],"total":'-',"intern":inte['inern'],"final":'-',"coure":inte['course_code']})
        
        #     graderesultstatr=[]
        #     for j in  external_data:
        #         new_data.append({"user": int(request.user.id), "externalstatus":j['externalstatus'],'final':j['final'],'course_name':j['course_name'],'course_code':j['coure'],'gradestatus':'ABSENT','total':j['total'],'grade':'ABSENT','intern':j['intern']})

#---------------------------------------------Student Result Modal View - End---------------------------------------------------------------------------------------------------------------------------------------

# REVALUATION RESULT REGENERATE - START(1/1)

class RevaluationResultRegenerate(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_course_id")
            start_date = request.data.get("memo_date")
            # end_date = request.data.get("end_date")
            exam = request.data.get("exam")
            c_code = request.data.get("c_code")
            c_name = request.data.get("c_name")
            section_id = request.data.get("section_id")
            
            rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()

            #-------------allow result generation of selected program students only - start-------------------------

            DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
            programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
            programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
            programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
            

            if programme_id not in [80,81,82,83,84,85,86,87,88,89,90,91,23,24,21,20,22,11,12,13,14,15,16,17,18,19]:
                return format_response(False,"Sorry! Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            #----------allow result generation of selected program students only - end-------------------------------------------------

            RevaluationCourse_tot_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application).count()
            RevaluationCourse_cmpltd_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application,status_id=INACTIVE_STATE).count()
            if(RevaluationCourse_tot_cnt != RevaluationCourse_cmpltd_cnt):
                return format_response(False,"Sorry! evaluation of all courses applied for revaluation is not completed for selected student. Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')
            else:
                ## rev_wth_hld_fn_status=rev_with_hld_fn(rev_crs_id,request.user) #WITH_HELD  -7/9-Start
                ## if rev_wth_hld_fn_status=="HOLD_REGULAR_REVLN_RSLT" or rev_wth_hld_fn_status=="HOLD_SUPPLEMENTARY": #WITH_HELD  -7/9-End
                   
                #----------------------------------memo generation - start ---------------------------------------------------

                RevaluationCourse_object=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application).all()
                for revaluation_course_obj in RevaluationCourse_object:
                    ### Create a datetime obj with given string date ###
                    str_to_date1 = datetime.datetime.strptime(start_date,'%Y-%m-%d')
                    # str_to_date2 = datetime.datetime.strptime(end_date,'%Y-%m-%d')

                    ### Converts datetime obj to formatted string date ###
                    # formatted_startdate = datetime.datetime.strftime(str_to_date1,'%d-%m-%Y')
                    # formatted_enddate = datetime.datetime.strftime(str_to_date2,'%d-%m-%Y')

                    rev_crs = RevaluationCourse.objects.filter(pk = revaluation_course_obj.id).first()

                    crs_name = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.name
                    crs_code = rev_crs.digital_false_no.exam_registration_course.student_semester_course.prgm_sem_course.course.code
                    course = f"{crs_name}({crs_code})"

                    # rev_wth_hld_fn_status=rev_with_hld_fn(rev_crs_id,request.user) #WITH_HELD  -8/9-Start

                    mark_status = "not changed"
                    # rev_rslt_hld_dtls = f"  "  #WITH_HELD
                    if rev_crs.new_mark != "NA":
                        org_mark = mark_decryption(rev_crs.actual_mark)
                        new_mark = round_to_nearest_integer(float(mark_decryption(rev_crs.new_mark)))
                        # mark_status = f"changed from {org_mark} to {new_mark}.\n\nThe marks will be updated to candidate portal on a later date"
                        # mark_status = f"changed"
                        mark_status = f"changed from {org_mark} to {new_mark}.\n\n"

                        # if rev_wth_hld_fn_status=="NO_RSLT_HOLD_DTLS_FOUND":   
                        #     mark_status = f"changed from {org_mark} to {new_mark}" 
                        #     rev_rslt_hld_dtls = f"  " #WITH_HELD
                        # if rev_wth_hld_fn_status=="HOLD_SUPPLEMENTARY": #WITH_HELD
                        #     mark_status = f"changed from {org_mark} to {new_mark}" #WITH_HELD
                        #     rev_rslt_hld_dtls = f"The upcoming supplementary result will be holded and the candidate may contact the tabulation section once the result is published for releasing the result." #WITH_HELD
                        # if rev_wth_hld_fn_status=="HOLD_REGULAR_REVLN_RSLT": #WITH_HELD
                        #     mark_status = f"changed" #WITH_HELD
                        #     rev_rslt_hld_dtls = f"The revaluation result has been holded due to the registration of supplementary exam. The candidate may contact the tabulation section for releasing the result." #WITH_HELD 


                    # std_det_obj = StudentDetail.objects.filter(candidate_code = rev_crs.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()
                    stud_user_obj = User.objects.filter(pk = rev_crs.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()

                    emailid = stud_user_obj.email
                    email_subject = f"{exam}-Revaluation of Answer Books."
                    email_content = f"Shri./Smt,\n\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that upon revaluation his/her ESA mark for {course} has {mark_status}.  \n\n\nRegards,\nTeam SLCM."   
                    # email_content = f"Shri./Smt,\n\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that upon revaluation his/her ESA mark for {course} has {mark_status}. \n {rev_rslt_hld_dtls} \n\n\nRegards,\nTeam SLCM."   #WITH_HELD -8/9 - end
                    # print("\nEmailID: ", emailid)

                    data = {'to_email':emailid,
                            'email_body': email_content, 
                            'email_subject': f'{email_subject}'}
                    
                
                    memo_type_obj = MemoTypeMaster.objects.filter(code=MEMO_TYPE_CODE_REVALUATION).first() #Scrutiny

                    start_date_db = datetime.datetime.strftime(str_to_date1,'%Y-%m-%d')

                    memo_template = MemoTemplateMaster.objects.create(
                        memo_type=memo_type_obj,
                        start_date=start_date_db,
                        # end_date=end_date_db,
                        subject=email_subject,
                        content=email_content,
                        created_by = request.user,
                        comments = section_id
                    )

                    stud_id = User.objects.filter(username=c_code).first()
                    mem_gen_sts = MemoGenerationStatus.objects.create(
                        memo_template = memo_template,
                        user = stud_id,
                        revaluation_course=rev_crs,
                        created_by = request.user
                    )

                    ### Change RevaluationCourse Status ###
                    memo_gen_state = State.objects.get(label='MEMO GENERATED')
                    rev_crs.status = memo_gen_state
                    rev_crs.save()
                    
                    ### Send Mail ###
                    Util.send_email(data)


                #----------------------------------memo generation - end ----------------------------------------------------#
                #WITH_HELD - 9/9-start
                # rev_wth_hld_fn_status=rev_with_hld_fn_apply(rev_crs_id,request.user)
                # print(" rev_wth_hld_fn_status APPLY : ",rev_wth_hld_fn_status)
                # if rev_wth_hld_fn_status=="SUCESS_HOLD_REGULAR_REVLN_RSLT":
                #     return format_response(False,"Sorry!The revaluation result is under hold due to supplementary result of the selected examination & Email Sent To Student Successfully",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

                # else:   #WITH_HELD 9/9 -end
                #------------------------------To Generate Result - Start ----------------------------------------------------#

                #-------------To call procedure for deleting moderation if modderation already exist - start-------------------#

                rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
                exam_reg_id= rev_crs_obj.revaluation_application.exam_registration.id
                input_data={"exam_reg_id":exam_reg_id}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("CALL uok.rev_rslt_regen_moderation_delete_proc(%s)", (Json(input_data),))
                conn.commit()
                conn.close()

                #-------------To call procedure for deleting moderation if modderation already exist - end-------------------#

                #-------------To call procedure for apply moderation - start-------------------#
                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
                programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
                student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
                exam_obj=rev_crs_obj.revaluation_application.exam_registration.exam
                moderation_definition_obj=ModerationDefinition.objects.filter(exam=exam_obj).first()
                moderation_definition_id=moderation_definition_obj.id
                moderation_status_id=ModerationStatus.objects.filter(moderation_definition=moderation_definition_obj).first().id
                user_id = request.user.id

                moderation_id_array=[]
                moderation_id_array.append(moderation_definition_id)
                mod_status_id_list=[]
                mod_status_id_list.append(moderation_status_id)
                programme_type_list =[]
                programme_type_list.append(programme_type_id)
                programme_group_list = []
                programme_group_list.append(programme_group_id)
                programme_class_list = []
                programme_class_list.append(programme_class_id)
                programme_id_list = []
                programme_id_list.append(programme_id)
                student_semester_id_list = []
                student_semester_id_list.append(student_semester_id)
                effected_by_list = []
                effected_by_list.append(user_id)

                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"moderation_definition":moderation_id_array,"moderation_status":mod_status_id_list,"student_semester":student_semester_id_list,"effected_by":effected_by_list}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("call uok.moderation_effect_proc(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                print("AFTER MODERATION : ",result[0])

                #-------------To call procedure for apply moderation - end-------------------#

                #-------------To call procedure for generate result - start-------------------#

                result_generation_status_id=ResultGenerationStatus.objects.filter(exam=exam_obj).first().id
                eval_type=2
                result_generation_status_id_list = []
                result_generation_status_id_list.append(result_generation_status_id)
                eval_type_id_list = []
                eval_type_id_list.append(eval_type)

                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"res_gen_status":result_generation_status_id_list,"student_semester":student_semester_id_list,"eval_type":eval_type_id_list}

                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("call uok.result_generate_proc_regen_rev(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                print("AFTER RESULT REGENERATION : ",result[0])

                #-------------To call procedure for generate result - end-------------------#


                #------------------------------To Generate Result - End ----------------------------------------------------#

                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                # data =data,
                status_code=status.HTTP_200_OK,
                template_name='rev_status_report_list.html')

        except psycopg2.Error as e:
            # Catch PostgreSQL exceptions
            error_message = str(e)

            if "duplicate key value violates unique constraint" in error_message:
                return format_response(False,"Sorry! Can't able to generate result twice.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            else:
                logger.error(error_message, exc_info=True)
                return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='rev_status_report_list.html')

        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

# REVALUATION RESULT REGENERATE - END(1/1)


# REVALUATION RESULT REGENERATE-WITHOUT SENDING EMAIL - START(1/1)

class RevaluationResultRegenerateWithoutMemoGeneration(ListAPIView):
    def post(self,request):
        try:
            rev_crs_id = request.data.get("rev_course_id")
            start_date = request.data.get("memo_date")
            # end_date = request.data.get("end_date")
            exam = request.data.get("exam")
            c_code = request.data.get("c_code")
            c_name = request.data.get("c_name")
            section_id = request.data.get("section_id")
            
            rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()

            #-------------allow result generation of selected program students only - start-------------------------

            DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
            programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
            programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
            programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
            

            if programme_id not in [80,81,82,83,84,85,86,87,88,89,90,91,23,24,21,20,22,11,12,13,14,15,16,17,18,19]:
                return format_response(False,"Sorry! Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            #----------allow result generation of selected program students only - end-------------------------------------------------

            RevaluationCourse_tot_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application).count()
            RevaluationCourse_cmpltd_cnt=RevaluationCourse.objects.filter(revaluation_application=rev_crs_obj.revaluation_application,status_id=INACTIVE_STATE).count()
            if(RevaluationCourse_tot_cnt != RevaluationCourse_cmpltd_cnt):
                return format_response(False,"Sorry! evaluation of all courses applied for revaluation is not completed for selected student. Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')
            else:
                #------------------------------To Generate Result - Start ----------------------------------------------------#

                #-------------To call procedure for deleting moderation if modderation already exist - start-------------------#

                rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
                exam_reg_id= rev_crs_obj.revaluation_application.exam_registration.id
                input_data={"exam_reg_id":exam_reg_id}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("CALL uok.rev_rslt_regen_moderation_delete_proc(%s)", (Json(input_data),))
                conn.commit()
                conn.close()

                #-------------To call procedure for deleting moderation if modderation already exist - end-------------------#

                #-------------To call procedure for apply moderation - start-------------------#
                DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
                programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
                programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
                programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
                programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
                student_semester_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.student_semester.id
                exam_obj=rev_crs_obj.revaluation_application.exam_registration.exam
                moderation_definition_obj=ModerationDefinition.objects.filter(exam=exam_obj).first()
                moderation_definition_id=moderation_definition_obj.id
                moderation_status_id=ModerationStatus.objects.filter(moderation_definition=moderation_definition_obj).first().id
                user_id = request.user.id

                moderation_id_array=[]
                moderation_id_array.append(moderation_definition_id)
                mod_status_id_list=[]
                mod_status_id_list.append(moderation_status_id)
                programme_type_list =[]
                programme_type_list.append(programme_type_id)
                programme_group_list = []
                programme_group_list.append(programme_group_id)
                programme_class_list = []
                programme_class_list.append(programme_class_id)
                programme_id_list = []
                programme_id_list.append(programme_id)
                student_semester_id_list = []
                student_semester_id_list.append(student_semester_id)
                effected_by_list = []
                effected_by_list.append(user_id)

                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"moderation_definition":moderation_id_array,"moderation_status":mod_status_id_list,"student_semester":student_semester_id_list,"effected_by":effected_by_list}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur = conn.cursor()
                cur.execute("call uok.moderation_effect_proc(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                print("AFTER MODERATION : ",result[0])

                #-------------To call procedure for apply moderation - end-------------------#

                #-------------To call procedure for generate result - start-------------------#

                result_generation_status_id=ResultGenerationStatus.objects.filter(exam=exam_obj).first().id
                eval_type=2
                result_generation_status_id_list = []
                result_generation_status_id_list.append(result_generation_status_id)
                eval_type_id_list = []
                eval_type_id_list.append(eval_type)

                input_data={"programme_type":programme_type_list,"programme_group":programme_group_list,"programme_class":programme_class_list,"programme":programme_id_list,"res_gen_status":result_generation_status_id_list,"student_semester":student_semester_id_list,"eval_type":eval_type_id_list}

                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("call uok.result_generate_proc_regen_rev(%s,%s)",(Json(input_data),'res'))
                conn.commit()
                result = cur.fetchone()
                conn.close()

                print("AFTER RESULT REGENERATION : ",result[0])

                #-------------To call procedure for generate result - end-------------------#


                #------------------------------To Generate Result - End ----------------------------------------------------#

                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                # data =data,
                status_code=status.HTTP_200_OK,
                template_name='rev_status_report_list.html')

        except psycopg2.Error as e:
            # Catch PostgreSQL exceptions
            error_message = str(e)

            if "duplicate key value violates unique constraint" in error_message:
                return format_response(False,"Sorry! Can't able to generate result twice.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            else:
                logger.error(error_message, exc_info=True)
                return format_response(False, BAD_GATEWAY, {}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name='rev_status_report_list.html')

        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

# REVALUATION RESULT REGENERATE-WITHOUT SENDING EMAIL - END(1/1)


#  STATUS CHANGE - 2/2 - START
class StatusChng(ListAPIView):
    def post(self, request):
        try:

            rev_crs_id = request.data.get("rev_crs_id")
            prog_id = request.data.get("programme_id")

            rev_crs_obj = RevaluationCourse.objects.filter(id=rev_crs_id,revaluation_application__revaluation_application_type=REV_APPLN_TYPE_REVALUATION).first()
            if rev_crs_obj:
                RevaluationFalseNumberMarkObjExstChk=RevaluationFalseNumberMark.objects.filter(digital_false_no=rev_crs_obj.digital_false_no).exists()
                if (RevaluationFalseNumberMarkObjExstChk==True):
                    RevaluationFalseNumberMarkObj=RevaluationFalseNumberMark.objects.filter(digital_false_no=rev_crs_obj.digital_false_no).first()
                    FalseNumberMarkObj=FalseNumberMark.objects.filter(digital_false_no=rev_crs_obj.digital_false_no).first()

                    org_mark = mark_decryption(FalseNumberMarkObj.mark)
                    new_mark = mark_decryption(RevaluationFalseNumberMarkObj.mark)

                    completed_state = State.objects.get(label='COMPLETED')

                    if (float(org_mark)>=float(new_mark)):
                        rev_crs_obj.status = completed_state
                        rev_crs_obj.save()
                    else:
                        return format_response(
                            False,
                            "Sorry! You can not able to change the status. ",
                            {},
                            BAD_GATEWAY_ERROR_CODE,
                            status_code=status.HTTP_400_BAD_REQUEST,
                        )

                else:
                    return format_response(
                        False,
                        "Sorry! You can not able to change the status.Revaluation Mark Entry Not Started Yet ",
                        {},
                        BAD_GATEWAY_ERROR_CODE,
                        status_code=status.HTTP_400_BAD_REQUEST,
                    )

                return format_response(
                True,
                "Sucessfully changed status!",
                data ={},
                status_code=status.HTTP_200_OK,
                template_name='rev_status_report_list.html'
                )
            else:
                return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

#  STATUS CHANGE - 2/2 - END