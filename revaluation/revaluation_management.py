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
            if camp_id == 'All':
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

        ex_rg = ExamRegistration.objects.filter(exam=exam,student_semester__colg_batch_prgm_sem__prgm_semester__programme__id = data_set["programme_id"], student_semester__colg_batch_prgm_sem__prgm_semester__semester__id = data_set["semester_id"] )
        ex_rg_crs = ExamRegistrationCourseMapper.objects.filter(exam_registration__in = ex_rg)
        dfm_tab = DigitalFalseNumber.objects.filter(exam_registration_course__in = ex_rg_crs )
        
        
        rev_crs = RevaluationCourse.objects.filter(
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
                                            "digitalfalseno":rev["encrypted_dfm"]
                                            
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

                
            mark_status = "not changed"
            if rev_crs_obj.new_mark != "NA":
                org_mark = mark_decryption(rev_crs_obj.actual_mark)
                new_mark = mark_decryption(rev_crs_obj.new_mark)
                # mark_status = f"changed"
                mark_status = f"changed from {org_mark} to {new_mark}"


            data={
                "stud_details":stud_details,
                "staff_section":f"{sub_sect.name}/ {year}",
                "curnt_date":current_date,
                "qr":"Student Memo ID Here.",
                "mark_status":mark_status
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
            
            rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()

            #-------------allow result generation of b.ed students only - start-------------------------

            DigitalFalseNumberObj=DigitalFalseNumber.objects.filter(id=rev_crs_obj.digital_false_no.id).last()
            programme_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.id
            programme_type_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_type.id
            programme_group_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_group.id
            programme_class_id=DigitalFalseNumberObj.exam_registration_course.student_semester_course.prgm_sem_course.programme_semester.programme.programme_class.id
            

            if programme_id not in [80,81,82,83,84,85,86,87,88,89,90,91,23,24,21,20,22,11,12,13]:
                return format_response(False,"Sorry! Not able to publish result and generate memo.",{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='rev_status_report_list.html')

            #----------allow result generation of b.ed students only - end-------------------------------------------------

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


                    mark_status = "not changed"
                    if rev_crs.new_mark != "NA":
                        org_mark = mark_decryption(rev_crs.actual_mark)
                        new_mark = mark_decryption(rev_crs.new_mark)
                        # mark_status = f"changed from {org_mark} to {new_mark}.\n\nThe marks will be updated to candidate portal on a later date"
                        # mark_status = f"changed"
                        mark_status = f"changed from {org_mark} to {new_mark}.\n\n"


                    # std_det_obj = StudentDetail.objects.filter(candidate_code = rev_crs.revaluation_application.exam_registration.student_semester.student_details.candidate_code).first()
                    stud_user_obj = User.objects.filter(pk = rev_crs.revaluation_application.exam_registration.student_semester.student_details.student.user.id).first()

                    emailid = stud_user_obj.email
                    email_subject = f"{exam}-Revaluation of Answer Books."
                    email_content = f"Shri./Smt,\n\t{c_name} Candidate with Register Number {c_code} at the {exam} is informed that upon revaluation his/her ESA mark for {course} has {mark_status}.\n\nRegards,\nTeam SLCM."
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




                #------------------------------To Generate Result - Start ----------------------------------------------------#

                #-------------To call procedure for deleting moderation if modderation already exist - start-------------------#

                rev_crs_obj = RevaluationCourse.objects.filter(pk = rev_crs_id).first()
                exam_reg_id= rev_crs_obj.revaluation_application.exam_registration.id
                input_data={"exam_reg_id":exam_reg_id}
                params = config_uat2()
                conn = psycopg2.connect(**params)
                cur=conn.cursor()
                cur.execute("CALL uok.moderation_delete_proc(%s)", (Json(input_data),))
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

            mark_status = "not changed"
            if rev_crs_obj.new_mark != "NA":
                org_mark = mark_decryption(rev_crs_obj.actual_mark)
                new_mark = mark_decryption(rev_crs_obj.new_mark)
                # mark_status = f"changed"
                mark_status = f"changed from {org_mark} to {new_mark}"



            data={
                "stud_details":stud_details,
                "staff_section":staff_sect,
                "start_date":start_date,
                # "end_date":end_date,
                "qr":str(encrypted_id),
                "mark_status":mark_status,
                "course":course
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