from cryptography.fernet import Fernet
from iteration_utilities import unique_everseen 
from collections import defaultdict, Counter
from itertools import zip_longest, groupby
from datetime import datetime
from django.db.models import F, FloatField, Prefetch, Q, Sum
from django.db.models.functions import Cast

from util.constants import  *

from certificates.serializers import (
    AllSemSGPASerializer,
    CollegeSerializer,
    GradeCardSerializer,
    ProgrammeSemesterListSerializers,
    SGPASerializer,
    SubsectionProgramGroupSerializer,
    SubsectionProgramSerializer,
    SubsectionProgramTypeSerializer,
)

from util.models import (
    SGPA,
    CollegeProgramme,
    AttendanceUpload,
    AttendanceStudents,
    AttendanceCollegeWorkingDays,
    CourseMaster,
    StudentSemesterCourse,
    CourseParamsValue,
    DigitalFalseNumber,
    Examination,
    ExamProgrammeSemesterMapping,
    ExamRegistration,
    ExamRegistrationCourseMapper,
    FalseNumberMark,
    GradeCard,
    MarkListTypeMaster,
    PLVFMarkEntry,
    Programme,
    ProgrammeCourseSemester,
    ProgrammeGroupMaster,
    ProgrammeSemester,
    ResultPublish,
    ProgrammeSemesterCourseType,
    StudentCertificate,
    StudentCertificateApproval,
    StudentCertificateApprovalDetails,
    StudentCertificateApprovalHeirarchy,
    StudentCertificateTypeMaster,
    StudentGraceMark,
    StudentMarkList,
    StudentModerationMark,
    StudentSemester,
    StudentSemesterCourseInternalMark,
    SubsectionCollege,
    SubsectionProgramme,
    UniversityRegulationSchemeProgramme,
    UniversityRegulationSchemeProgrammeParams,
    UserProfiles,
    WithHeldStudentsCourse,
    ResultGenerationStatus,
    SyllabusMaster,SchemeMaster,
    RevaluationCourse,StudentDetail,
    AdmissionYearMaster
)

def digits_to_words(digits_str):
    digit_words = {
        '0': 'ZERO', '1': 'ONE', '2': 'TWO', '3': 'THREE', '4': 'FOUR',
        '5': 'FIVE', '6': 'SIX', '7': 'SEVEN', '8': 'EIGHT', '9': 'NINE','.':'POINT'
    }
    words = [digit_words[digit] for digit in digits_str]
    return ' '.join(words)


def round_to_nearest_integer(number):
    if number - int(number) < 0.5:
        return int(number)
    else:
        return int(number) + 1


def mark_decrypt(data):
    try:
        with open("pvt_key_me.pem", "r") as privatefile:
            private_key = privatefile.read()
        f = Fernet(private_key.encode())
        decrypted_mark = f.decrypt(
            (str(data[2 : len(data) - 1]).encode())
        ).decode()
        return float(decrypted_mark)
    except Exception as e:
        return 0.0


def find_ug_ccpa_grade(gpoints):

    if gpoints>=9.00 and gpoints<=10.00 :
        grades = 'A+'
    elif gpoints>=8.00 and gpoints<9.00:
        grades = 'A'    
    elif gpoints>=7.00 and gpoints<8.00:
        grades = 'B'
    elif gpoints>=6.00 and gpoints<7.00:
        grades = 'C'    
    elif gpoints>=5.00 and gpoints<6.00:
        grades = 'D'
    elif gpoints>=3.50 and gpoints<5.00:
        grades = 'E'
    elif gpoints<3.50:
        grades = 'F'
    return grades


def consolidated_grade_card_fetch(finalmarkdata,sgpa_mark,prgm_name):
    words_list = prgm_name.split("And")
    corecors1name = words_list[0]
    corecors2name = words_list[-1]
    course_code_list = [item['course_code'] for item in finalmarkdata]
    prgm_sem_id_list=[item['prgm_sem_id'] for item in sgpa_mark]
    pgrmsemcorstype_list = ProgrammeSemesterCourseType.objects.filter(programme_course_semester__programme_semester__id__in=prgm_sem_id_list,programme_course_semester__course__code__in=course_code_list).all() 
    langcors = [item.comments for item in pgrmsemcorstype_list if item.course_type.id == 1]  
    addlangcors = [item.comments for item in pgrmsemcorstype_list if item.course_type.id == 14]
    funcors = [item.comments for item in pgrmsemcorstype_list if item.course_type.id == 2]
    corecors1 = [item.comments for item in pgrmsemcorstype_list if item.course_type.id == 15] 
    corecors2 = [item.comments for item in pgrmsemcorstype_list if item.course_type.id == 16]
    opencors = [item.comments for item in pgrmsemcorstype_list if item.course_type.id == 5]
    #-----------------language-course-------------
    langcorslist = [item for item in finalmarkdata if item['course_code'] in langcors]
    langcors_sum_credit_point = sum(float(course['credit_point']) for course in langcorslist)
    langcors_sum_credits = sum(int(course['credits']) for course in langcorslist)
    langccpa=round((langcors_sum_credit_point/langcors_sum_credits),2)
    #-----------------Additiona-language-course-------------
    addlangcorslist = [item for item in finalmarkdata if item['course_code'] in addlangcors]
    addlangcors_sum_credit_point = sum(float(course['credit_point']) for course in addlangcorslist)
    addlangcors_sum_credits = sum(int(course['credits']) for course in addlangcorslist)
    addlangccpa=round((addlangcors_sum_credit_point/addlangcors_sum_credits),2) if addlangcorslist else None #Code updated on 4/6 to check condition when opencorslist is empty
    #-----------------Foundation-course-------------
    funcorslist = [item for item in finalmarkdata if item['course_code'] in funcors]
    funcors_sum_credit_point = sum(float(course['credit_point']) for course in funcorslist)
    funcors_sum_credits = sum(int(course['credits']) for course in funcorslist)
    funcorsccpa=round((funcors_sum_credit_point/funcors_sum_credits),2)
    #-----------------Core_course 1-------------
    corecors1list = [item for item in finalmarkdata if item['course_code'] in corecors1]
    corecors1_sum_credit_point = sum(float(course['credit_point']) for course in corecors1list)
    corecors1_sum_credits = sum(int(course['credits']) for course in corecors1list)
    corecors1ccpa=round((corecors1_sum_credit_point/corecors1_sum_credits),2)
    #-----------------Core Course 2-------------
    corecors2list = [item for item in finalmarkdata if item['course_code'] in corecors2]
    corecors2_sum_credit_point = sum(float(course['credit_point']) for course in corecors2list)
    corecors2_sum_credits = sum(int(course['credits']) for course in corecors2list)
    corecors2ccpa=round((corecors2_sum_credit_point/corecors2_sum_credits),2)
    #-----------------Open Course-------------
    opencorslist = [item for item in finalmarkdata if item['course_code'] in opencors]
    opencors_sum_credit_point = sum(float(course['credit_point']) for course in opencorslist)
    opencors_sum_credits = sum(int(course['credits']) for course in opencorslist)
    opencorsccpa=round((opencors_sum_credit_point/opencors_sum_credits),2) if opencorslist else None #Code updated on 26/5 to check condition when opencorslist is empty
    #--------------------CCPA and CCPA(s)----------
    ccpascredit = corecors2_sum_credits + corecors1_sum_credits
    ccpacredit =   langcors_sum_credits + addlangcors_sum_credits + funcors_sum_credits + corecors1_sum_credits + corecors2_sum_credits + opencors_sum_credits
    ccpa = ((langcors_sum_credit_point+addlangcors_sum_credit_point+funcors_sum_credit_point+corecors1_sum_credit_point+corecors2_sum_credit_point+opencors_sum_credit_point)/ccpacredit)
    ccpas = ((corecors1_sum_credit_point+corecors2_sum_credit_point)/ccpascredit)
    ccpa=float(str(ccpa)[:5])
    ccpas=float(str(ccpas)[:5])
    ccpagrade = find_ug_ccpa_grade(ccpa)
    ccpasgrade = find_ug_ccpa_grade(ccpas)
    consolidated_grade_card_dict ={
        "langccpa":langccpa,
        "langcors_sum_credits":langcors_sum_credits,
        "addlangccpa":addlangccpa,
        "addlangcors_sum_credits":addlangcors_sum_credits,
        "funcorsccpa":funcorsccpa,
        "funcors_sum_credits":funcors_sum_credits,
        "corecors1ccpa":corecors1ccpa,
        "corecors1_sum_credits":corecors1_sum_credits,
        "corecors2ccpa":corecors2ccpa,
        "corecors2_sum_credits":corecors2_sum_credits,
        "opencorsccpa":opencorsccpa,
        "opencors_sum_credits":opencors_sum_credits,
        "ccpascredit":ccpascredit,
        "ccpas":ccpas,
        "ccpasgrade":ccpasgrade,
        "ccpacredit":ccpacredit,
        "ccpa":ccpa,
        "ccpagrade":ccpagrade,
        "ccpasgrade":ccpasgrade,
        "corecors1name":corecors1name,
        "corecors2name": corecors2name
    }
    return consolidated_grade_card_dict


def dfm_obj_filter(digitfalsenum,program_class_id):
    
    """
    Returns DigitalFalseNumber objects with distinct student_semester_course with highest mark.
    """

    if program_class_id !=6:
    
        grdcard_status=GradeCard.objects.filter(
            digital_false_no__in=digitfalsenum
        ).exclude(status_id=49)

        digitfalsenum=set()
        for i in grdcard_status:
            
            digitfalsenum.add(i.digital_false_no.id)

    dfm_raw_obj_lst = DigitalFalseNumber.objects.filter(id__in=digitfalsenum)
    
    stu_sm_crs_list = [x.exam_registration_course.student_semester_course for x in dfm_raw_obj_lst]
   
    crs_counts = Counter(stu_sm_crs_list)
    
    repeated_course_code_list = list(
        unique_everseen(
            [ele.prgm_sem_course.course.code for ele,count in crs_counts.items() if count>1]
        )
    ) 

    
    ##-- Eliminates all unwanted DFMS --##
    dfm_obj_list =list(
        filter(
            lambda x: (
                (x.exam_registration_course.student_semester_course.prgm_sem_course.course.code in repeated_course_code_list)
                and 
                (GradeCard.objects.filter(digital_false_no = x).exists())
            ),
            dfm_raw_obj_lst
        )
    )
   
    

    if dfm_obj_list != []:

        exam_data = list(
            unique_everseen(
                [x.exam_registration_course.exam_registration.exam.id for x in dfm_obj_list]
            )
        )

        # course_dict = defaultdict(list)
        removable_dfmid_lst = []
        for crs_cd in repeated_course_code_list:
            
            fin_dfm_data = []
            for exm in exam_data:
                
                dfm_tupl = list(
                    filter(
                        lambda x: (
                                x.exam_registration_course.exam_registration.exam.id == exm 
                                and
                                x.exam_registration_course.student_semester_course.prgm_sem_course.course.code == crs_cd
                            ),
                        dfm_obj_list
                        
                    )
                )
               

                if dfm_tupl != []:
                    ##---- Create a list with a tuple of DigitalFalseNumber objects and total mark of that course ----##
                    ##-- [ [(dfm1,dfm2),mark], ....] -->case for subcourse #-- OR --# [ [(dfm1,),mark], ...] -->normal case --##
                    
                    mark_list = []
                    RevaluationCourseObj=RevaluationCourse.objects.filter(
                        digital_false_no__in=dfm_tupl,
                        revaluation_application__revaluation_application_type__code=REVALUATION_APPLICATION,
                        status_id=RESULT_GENERATED
                    )
                    
                    ##-- All available marks fetch Revaluation, Regular, Grace, Moderation --##
                    if RevaluationCourseObj.exists():
                        mark_list = [
                            float(mark_decrypt(x.new_mark) ) 
                            for x in RevaluationCourseObj 
                            if  x.new_mark != 0 and x.new_mark !="NA" and x.new_mark is not None
                        ]

                    if mark_list == []:
                        flno_lst = [ x for x in FalseNumberMark.objects.filter(digital_false_no__in=dfm_tupl) ]
                        mark_list = [float(mark_decrypt(x.mark) ) for x in flno_lst ]
                        

                    mark_list.extend(
                        [mark_decrypt(grc.mark) for grc in StudentGraceMark.objects.filter(digital_false_no__in=dfm_tupl)]
                    )
                    mark_list.extend(
                        [mark_decrypt(mod.mark) for mod in StudentModerationMark.objects.filter(digital_false_no__in=dfm_tupl)]
                    )
                    

                    ##---- Check course type Practical or Internal Only ----## 
                    course_type_id = dfm_tupl[0].exam_registration_course.student_semester_course.prgm_sem_course.course.course_type.id
                    is_practical_or_intrnal = False
                    
                    if mark_list == []:
                        if course_type_id in [13,8,7]:
                            
                            ##---- Remove all other dfms except the last one ----##
                            is_practical_or_intrnal = True
                            dfm_tupl_practical_lst = list(
                                filter(
                                    lambda x:(
                                        x.exam_registration_course.student_semester_course.prgm_sem_course.course.code == crs_cd
                                    ),
                                    dfm_obj_list
                                )
                            )

                            if dfm_tupl_practical_lst[0] not in removable_dfmid_lst:
                                removable_dfmid_lst.extend(dfm.id for dfm in dfm_tupl_practical_lst[:-1])
                                
                            # stud_sem_crs = dfm_tupl[0].exam_registration_course.student_semester_course
                            # stud_intrnl = StudentSemesterCourseInternalMark.objects.filter(student_semester_course = stud_sem_crs).exists()

                            # if stud_intrnl:
                                

                    ##---- In case of ABSENT or SMP // Practical or Internal Only 'mark_list' will be empty ----##
                    if mark_list != []:
                        mark = sum(mark_list)
                        data_lst = [dfm_tupl,mark]
                        fin_dfm_data.append(data_lst)
                        

                    elif not is_practical_or_intrnal:
                        ##-- Get dfms of other exams --##
                        dfm_tupl_temp = list(
                            filter(
                                lambda x: (
                                        x.exam_registration_course.exam_registration.exam_id != exm 
                                        and
                                        x.exam_registration_course.student_semester_course.prgm_sem_course.course.code == crs_cd
                                    ),
                                dfm_obj_list
                            )
                        )

                        ##-- DFM list groupby exam id --##
                        dfm_tupl_temp.sort(key= lambda x : x.exam_registration_course.exam_registration.exam_id)

                        dfm_tup_temp_grouped = [
                            ([i for i in group])
                            for _,group in groupby(
                                dfm_tupl_temp,
                                key=lambda x: x.exam_registration_course.exam_registration.exam
                            )
                        ]

                        ##--- Cheks for any other DFM of this course with present status ---#
                        
                        if any(any(dfm.exam_registration_course.status.id == 24 for dfm in dfm_tup) for dfm_tup in dfm_tup_temp_grouped):
                            removable_dfmid_lst.extend(dfm.id for dfm in dfm_tupl)

                        ##--- If no DFM with present status remove all others except the first one ---#
                        else:
                           
                            # removable_dfmid_lst.extend(dfm.id for dfmtup in dfm_tupl_temp for dfm in dfmtup)
                            
                            removable_dfmid_lst.extend(dfm.id for dfm in dfm_tupl_temp)
                           
                            break
            

            ##--- Sorts the data list with:
            ##------ 1st Priority -> Marks
            ##------ 2nd Priority -> lowest DigitalFalseNumber.id
            mark_list_sorted_new = sorted(
                fin_dfm_data,
                key= lambda x : (-x[1],min(i.id for i in x[0]))
            )
             
            removable_dfmid_lst.extend(y.id for x in mark_list_sorted_new[1:] for y in x[0])
            

            # mark_list_sorted_new = sorted(
            #     fin_dfm_data,
            #     key=lambda x: (-x[1], max(i.id for i in x[0]))
            # )

            # # Initialize the list for removable IDs
           

            # # # Collect the IDs from the first and last elements
            # # removable_dfmid_lst.append(mark_list_sorted_new[0][0][0].id)  # ID of the first element
            # # removable_dfmid_lst.append(mark_list_sorted_new[-1][0][0].id) # ID of the last element

            # if mark_list_sorted_new:
            #     removable_dfmid_lst.append(mark_list_sorted_new[0][0][0].id)  # ID of the first element
            #     removable_dfmid_lst.append(mark_list_sorted_new[-1][0][0].id) # ID of the last element
            
           
        finalized_list = [x for x in digitfalsenum if x not in removable_dfmid_lst]
        
    else:
        finalized_list = digitfalsenum


    return set(finalized_list)


def final_pass_month_and_year(sem_list,sgpaserilizer):
    m_n_y_obj = datetime.min
    for sem in sem_list:
        temp_list = []
        for sgpa in list(sgpaserilizer.data):
            if sem == sgpa["semester_id"]:
                temp_list.append(sgpa)
        
        ##------- Gets all PASSed sgpa and sorts by examcode -------##
        if len(temp_list) > 1:
            temp_list = sorted(
                list(
                    filter(
                    lambda x : x['status'] == 48, temp_list
                )),
                key=lambda y: y['exam']['exam__code']
            )
        if temp_list:
            month = temp_list[0]['exam']['exam__month']
            year = temp_list[0]['exam']['exam__year']
            
            date_obj = datetime.strptime(f"{month} {year}","%B %Y")
            if m_n_y_obj < date_obj:
                m_n_y_obj = date_obj
                exam_cd = temp_list[0]['exam']['exam__code']
                exam_name = temp_list[0]['exam']['exam__title']
        else:
            m_n_y_obj =m_n_y_obj
            exam_cd = 'nil'
            exam_name = 'nil'
    mnth_n_yr = m_n_y_obj.strftime("%B %Y")

    return mnth_n_yr,exam_cd,exam_name


def course_wise_month_n_yr(dfms,student_semester_course):
    """
    Returns the final month and year and pass status with highest marks and the course_pass_status of the < StudentSemesterCourse >  input
    \nOutput: month_and_year, pass status
    """
    """
    Gets multiple student semester course for courses with sub courses.
    """
    try:

        exam_status = [x.status_id for x in student_semester_course]
            
        if PASSED in exam_status:
            pass_status = "P"
        else:
            pass_status = "F"
            return "-", pass_status
        
        if dfms != []:

            # total_attempt_nos = len(dfms)/len(student_semester_course)
            # if total_attempt_nos > 1:
            
            pgm_cls_without_improvement = [B_TECH, BCOM_LLB, BA_LLB, BBA_LLB, LLB, MBA, MCA, BPED, MPES]
            pgm_cls_id = student_semester_course[0].prgm_sem_course.programme_semester.programme.programme_class.id
            
            if pgm_cls_id not in pgm_cls_without_improvement:
                grd_card = GradeCard.objects.filter(
                    digital_false_no__exam_registration_course__student_semester_course__in = student_semester_course
                    ).all()
                
                published_gradecards = list(
                    filter(
                        lambda x : ResultPublish.objects.filter(exam_id=x.digital_false_no.exam_registration_course.exam_registration.exam.id, status__label="RESULT PUBLISHED"),
                        grd_card
                    )   
                )

                multiple_pass = all(gc.status.id == PASSED for gc in published_gradecards)
                
                reg_type_code = DigitalFalseNumber.objects.filter(
                    id__in=dfms
                    ).values_list('exam_registration_course__exam_type__code',flat=True).all()
                
                if multiple_pass and reg_type_code[0] != EXAM_TYPE_REGULAR:
                    pass_status = "I"


            fin_dfm = DigitalFalseNumber.objects.filter(id__in = dfms).first()

            month_and_year = f"{fin_dfm.exam_registration_course.exam_registration.exam.month} \
                            {fin_dfm.exam_registration_course.exam_registration.exam.year}"
        else:
            ##----- For Courses with no Exam Registration get regular exam details -----##
            student_semester = student_semester_course[0].student_semester
            exam_reg = ExamRegistration.objects.filter(student_semester = student_semester).order_by('exam__code').first()
            month_and_year = f"{exam_reg.exam.month} {exam_reg.exam.year}"

        return month_and_year,pass_status
    
    except Exception as e:
        logger.error(e,exc_info=True)
        return "-","-"
    

def sgpa_mark_filter(sgpa_mark):
    """
    Returns SGPA list with highest mark.
    """
    max_totals = defaultdict(float)
    for item in sgpa_mark:
        semester_id = item['semester_id']
        total = float(item['total'])
        if item["status"] == 48 and total > max_totals[semester_id]:
            max_totals[semester_id] = total
    sgpa_mark=[item for item in sgpa_mark if float(item['total']) == max_totals[item['semester_id']]]
    seen_semester_ids=set ()
    new_sgpa_mark = []
    for item in sgpa_mark:
        semester_id = item['semester_id']
        if semester_id not in seen_semester_ids:
            seen_semester_ids.add(semester_id)
            new_sgpa_mark.append(item)
    return new_sgpa_mark


def sgpa_mark_filter_two(sgpa_mark):
    """
    Returns a list of Best [SGPA total] and [sgpa points] of given SGPA s.
    """
    max_totals = defaultdict(float)
    for item in sgpa_mark:
        semester_id = item['semester_id']
        total = float(item['total'])
        if total > max_totals[semester_id]:
            max_totals[semester_id] = total
    sgpa_mark=[item for item in sgpa_mark if float(item['total']) == max_totals[item['semester_id']]]

    seen_semester_ids=set ()
    new_sgpa_mark = []
    sgpa = []
    for item in sgpa_mark:
        semester_id = item['semester_id']
        if semester_id not in seen_semester_ids:
            seen_semester_ids.add(semester_id)
            new_sgpa_mark.append(float(item['total']))
            sgpa.append(float(item['sgpa']))
    return new_sgpa_mark, sgpa


# def exam_reg_course_filter(examregcousr,finalmarkdata):
#     """
#     Returns only the registered course data.
#     """
#     reg_coursecode_list = [x.student_semester_course.prgm_sem_course.course.code for x in examregcousr]
    
#     return [d for d in finalmarkdata if d["course_code"] in reg_coursecode_list ]

def exam_reg_course_filter(examregcousr,finalmarkdata,internalmark):
    """
    Returns only the registered course data.
    """
    reg_coursecode_list = [x.student_semester_course.prgm_sem_course.course.code for x in examregcousr]
    internal_course_list = [x.student_semester_course.prgm_sem_course.course.code for x in internalmark      #for taking supplementary internal courses
                            if x.internal_mark_type and x.internal_mark_type.code in [EXAM_TYPE_SUPPLEMENTARY,EXAM_TYPE_IMPROVEMENT] ] 
    
    return [d for d in finalmarkdata if d["course_code"] in reg_coursecode_list or d["course_code"] in internal_course_list]


def find_grade_ug(prg_type,prg_grp,prg_class,gpoints):
    if prg_type == 8 and prg_grp == 3 and prg_class == 15:
        if gpoints>=9.00 and gpoints<=10.00 :
            grades = 'A+'
        elif gpoints>=8.00 and gpoints<9.00:
            grades = 'A'    
        elif gpoints>=7.00 and gpoints<8.00:
            grades = 'B+'
        elif gpoints>=6.00 and gpoints<7.00:
            grades = 'B'    
        elif gpoints>=5.00 and gpoints<6.00:
            grades = 'C+'
        elif gpoints>=4.00 and gpoints<5.00:
            grades = 'C'
        elif gpoints > 0.0 and gpoints < 4.00:
            grades = 'D'
        elif gpoints == 0.0:
            grades = '-'
            
    elif prg_type == 8 and prg_grp == 3 and prg_class == 6:
        if gpoints>=10.0:
            grades = 'S'	
        elif gpoints>=9.0 and gpoints<10.0:
            grades = 'A+'
        elif gpoints>=8.5 and gpoints<9.0:
            grades = 'A'	
        elif gpoints>=8.0 and gpoints<8.5:
            grades = 'B+'
        elif gpoints>=7.5 and gpoints<8.0:
            grades = 'B'	
        elif gpoints>=7.0 and gpoints<7.5:
            grades = 'C+'
        elif gpoints>=6.5 and gpoints<7.0:
            grades = 'C'
        elif gpoints>=6.0 and gpoints<6.5:
            grades = 'D'
        elif gpoints>=5.5 and gpoints<6.0:
            grades = 'P'
        elif gpoints<5.5:
            grades = 'F'
    
    return grades


def find_class(agr_total, gnd_total,prg_class_id):
    if gnd_total !=0 and agr_total !=0 :
        per = float(gnd_total) / float(agr_total) * 100 if float(agr_total) > float(gnd_total) else  float(agr_total) / float(gnd_total) * 100
                        
        if prg_class_id in [MCA,MBA]:
            if per >= 75.0:
                return "FIRST CLASS WITH DISTINCTION"
            elif per >= 60.0:
                return "FIRST CLASS"
            elif per < 60 and per >= 50:
                return "SECOND CLASS"
            else:
                return "-"
        else:    
            if per >= 60.0:
                return "FIRST CLASS"
            elif per < 60 and per >= 50:
                return "SECOND CLASS"
            else:
                return "THIRD CLASS"
    else :
        return 0


def find_gpa_bed(prg_type, prg_grp, prg_class, ca, totalec):
   
   
    if ca == 'AB' or ca == '-':
        
        return 0.0

    if prg_type == 8 and prg_grp == 3 and prg_class == 15:

        if ca != 0:
            gpa = (((0 + ca) * 100) / (0 + totalec)) / 10
            inpart,decpart=str(gpa).split('.')
            gpaa=f"{inpart}.{decpart[:2]}"
            return float(gpaa)  # Rounding GPA to two decimal places
        else:
            return 0.0  # Handle the case where totalec is zero
        
    elif prg_type == 8 and prg_grp == 3 and prg_class == 6:
        if ca != 0:
            gpa = (((0 + ca) * 100) / (0 + totalec)) / 10
            return round(gpa, 2)  # Rounding GPA to two decimal places
        else:
            return 0.0  # 
    else:
        return None
        

def find_grade(gnd_total,agr_total):
    if gnd_total !=0 and agr_total !=0 :
        per = float(gnd_total) / float(agr_total) * 100
        if per >= 60.0:
            return "FIRST CLASS"
        elif per >= 59 and per <= 50:
            return "SECOND CLASS"
        else:
            return "THIRD CLASS"
    else :
        return 0


def find_gpa_btech(prcnt):
    """
    Returns gpa from mark percentage.
    """
    if prcnt>=90.0:
        gpa = 10
    elif prcnt>=85.0 and prcnt<90.0:
        gpa=9.0
    elif prcnt>=80.0 and prcnt<85.0:
        gpa=8.5
    elif prcnt>=75.0 and prcnt<80.0:
        gpa=8.0
    elif prcnt>=70.0 and prcnt<75.0:
        gpa=7.5
    elif prcnt>=65.0 and prcnt<70.0:
        gpa=7.0
    elif prcnt>=60.0 and prcnt<65.0:
        gpa=6.5
    elif prcnt>=55.0 and prcnt<60.0:
        gpa=6.0
    elif prcnt>=50.0 and prcnt<55.0:
        gpa=5.5
    elif prcnt<50.0:
        gpa=0.0

    return gpa

##------------------------Grade / Class Processing Utilities------------------------##
    
def ug_grade_classifier(programme_details,ccpa_or_gpa=None):
    """ Returns the Final Grade, 
    Takes programme_deails < dict > and CCPA < int > as arguments \n
    programme_details = {"programme_type":<int>,"programme_group":<int>,"programme_class":<int>}\n
    ccpa = <float>
    """

    prg_type = programme_details.get("programme_type")
    prg_grp  = programme_details.get("programme_group")
    prg_class  = programme_details.get("programme_class")
    
    ##----------------- B.Ed -----------------##
    if prg_type == 8 and prg_grp == 3 and prg_class == 15:
        if ccpa_or_gpa>=9.00 and ccpa_or_gpa<=10.00 :
            grades = 'A+'
        elif ccpa_or_gpa>=8.00 and ccpa_or_gpa<9.00:
            grades = 'A'    
        elif ccpa_or_gpa>=7.00 and ccpa_or_gpa<8.00:
            grades = 'B+'
        elif ccpa_or_gpa>=6.00 and ccpa_or_gpa<7.00:
            grades = 'B'    
        elif ccpa_or_gpa>=5.00 and ccpa_or_gpa<6.00:
            grades = 'C+'
        elif ccpa_or_gpa>=4.00 and ccpa_or_gpa<5.00:
            grades = 'C'
        elif ccpa_or_gpa<4.00:
            grades = 'D'
    ##----------------- B.Tech -----------------##
    elif prg_type == 8 and prg_grp == 3 and prg_class == 6:
        if ccpa_or_gpa>=10.0:
            grades = 'S'	
        elif ccpa_or_gpa>=9.0 and ccpa_or_gpa<10.0:
            grades = 'A+'
        elif ccpa_or_gpa>=8.5 and ccpa_or_gpa<9.0:
            grades = 'A'	
        elif ccpa_or_gpa>=8.0 and ccpa_or_gpa<8.5:
            grades = 'B+'
        elif ccpa_or_gpa>=7.5 and ccpa_or_gpa<8.0:
            grades = 'B'	
        elif ccpa_or_gpa>=7.0 and ccpa_or_gpa<7.5:
            grades = 'C+'
        elif ccpa_or_gpa>=6.5 and ccpa_or_gpa<7.0:
            grades = 'C'
        elif ccpa_or_gpa>=6.0 and ccpa_or_gpa<6.5:
            grades = 'D'
        elif ccpa_or_gpa>=5.5 and ccpa_or_gpa<6.0:
            grades = 'P'
        elif ccpa_or_gpa<5.5:
            grades = 'F'
    ##----------------- All other UG & MPES -----------------##
    else:
        if ccpa_or_gpa>=9.00 and ccpa_or_gpa<=10.00 :
            grades = 'A+'
        elif ccpa_or_gpa>=8.00 and ccpa_or_gpa<9.00:
            grades = 'A'    
        elif ccpa_or_gpa>=7.00 and ccpa_or_gpa<8.00:
            grades = 'B'
        elif ccpa_or_gpa>=6.00 and ccpa_or_gpa<7.00:
            grades = 'C'    
        elif ccpa_or_gpa>=5.00 and ccpa_or_gpa<6.00:
            grades = 'D'
        elif ccpa_or_gpa>=3.50 and ccpa_or_gpa<5.00:
            grades = 'E'
        elif ccpa_or_gpa<3.50:
            grades = 'F'
        else:
            grades = '--'

    return grades


def find_bed_ug_ccpa(std_det):
    """ Returns CCPA of B.ed, Takes < StudentDetails >  obj as input"""

    std_sem_list = StudentSemester.objects.filter(student_details = std_det).all()
    
    ccpa_clc = 0.0
    total_credit = 0.0
    for std_sem in std_sem_list:

        sgpa_obj = SGPA.objects.filter(student_semester=std_sem).exclude(exam_reg__status_id = 5).all()
        sgpa_seralizer = AllSemSGPASerializer(sgpa_obj, many=True)
        _, sgpa_mark = sgpa_mark_filter_two(list(sgpa_seralizer.data))
        

        course_list = StudentSemesterCourse.objects.filter(
            student_semester = std_sem).values_list('prgm_sem_course__course')

        course_param = CourseParamsValue.objects.filter(
                course_parms_programme_type__course_parms__code=COURSE_PARAM_CREDIT,
                course__in=course_list
            ).values_list("course_parmas_value").all()
        tot_credit_per_sem=sum(float(x[0]) for x in course_param)

        total_credit += tot_credit_per_sem
        ccpa_clc += sgpa_mark[0] * tot_credit_per_sem

    ccpa = float(f'{ccpa_clc/total_credit:.3f}')

    return ccpa

def find_ug_ccpa(digitfalsenum):
    """Returns the CCPA.\n
    Digital False Number list with unique student-semester-course as arguments \n
    """
                                       
    grd_lst = GradeCard.objects.filter(digital_false_no__in = digitfalsenum).values_list(
            "digital_false_no__exam_registration_course__student_semester_course__prgm_sem_course__course__code",
            "credit_point"
            )
    
    crs_lst = [x[0] for x in grd_lst]
    tot_credit_point = sum(float(x[1]) for x in grd_lst)

    course_param = CourseParamsValue.objects.filter(
            course_parms_programme_type__course_parms__code=COURSE_PARAM_CREDIT,
            course__code__in=crs_lst
        ).values_list("course_parmas_value").all()
    tot_credit=sum(float(x[0]) for x in course_param)

    ccpa = tot_credit_point / tot_credit ## Normal CCPA
        
    return ccpa

def find_grade_two(stud_det,prg_class_id):
    """
        Returns the final grade of given <StudentDetail object>.
    """
    
    ##-------------------------- Published DFM Fetch --------------------------##

    examlist = ExamRegistrationCourseMapper.objects.filter(
        student_semester_course__student_semester__student_details=stud_det,
    ).values_list("exam_registration__exam__id", flat=True).distinct()

    res_published = ResultPublish.objects.filter(
        exam_id__in=examlist, status__label="RESULT PUBLISHED"
    ).all()

    exm_published = [x.exam.id for x in res_published]

    examregcousr = ExamRegistrationCourseMapper.objects.filter(
        exam_registration__exam_id__in = exm_published, 
        student_semester_course__student_semester__student_details = stud_det
    ).exclude( Q(status_id__in=[25,26]) | Q(status__isnull=True)).all()

    digitfalsenum_raw = set(
        DigitalFalseNumber.objects.filter(
            exam_registration_course__in=examregcousr
        ).values_list("id", flat=True)
    )
    
    ### Compare and remove low mark dfms ###
    digitfalsenum = dfm_obj_filter(digitfalsenum_raw,prg_class_id)

    ##-------------------------- Published DFM Fetch END--------------------------##
    
    prgm = examregcousr.first().student_semester_course.prgm_sem_course.programme_semester.programme

    prg_type = prgm.programme_type.id
    prg_grp = prgm.programme_group.id
    prg_class = prgm.programme_class.id
    
    ##-------------------------- CCPA Calculation --------------------------##
    
    ##------------------Professional UG B.ed & B.tech------------------##
    if prg_type == 8 and prg_grp == 3 and prg_class in [15,6]:
        ccpa = find_bed_ug_ccpa(stud_det)

    ##------------------Other UG------------------##
    else:
        ccpa = find_ug_ccpa(digitfalsenum)
    
    
    ##-------------------------- Grade --------------------------##
    prgm_det = {
        "programme_type":prg_type,
        "programme_group":prg_grp,
        "programme_class":prg_class,
    }
    
    grades = ug_grade_classifier(programme_details=prgm_det, ccpa_or_gpa=ccpa)

    return grades


def find_class_two(agr_total, gnd_total, prg_class_id):
    per = float(gnd_total) / float(agr_total) * 100
    if prg_class_id in [MCA,MBA]:
        if per >= 75.0:
            return "D"
        elif per >= 60.0:
            return "I"
        elif per < 60 and per >= 50:
            return "II"
        else:
            return "-"
    else:    
        if per >= 60.0:
            return "I"
        elif per < 60 and per >= 50:
            return "II"
        else:
            return "III"
        


# def finalMpesGrade(cgpa):
#     cgpa=float(cgpa)

#     if cgpa == 10:
#         return "O (Outsatanding)"
#     elif cgpa < 10 and cgpa >= 9:
#         return "A+ (Exceptional)"
#     elif cgpa < 9 and cgpa >= 8.5:
#         return "A (Excellent)" 
#     elif cgpa < 8.5 and cgpa >= 8:
#         return "B+ (Very Good)"
#     elif cgpa < 8 and cgpa >= 7.5:
#         return "B (Good)"
#     elif cgpa < 7.5 and cgpa >= 7:
#         return "C+ (Above Average)"
#     elif cgpa < 7 and cgpa >= 6.5:
#         return "C (Above Satisfactory)"
#     elif cgpa < 6.5 and cgpa >= 6:
#         return "D+ (Satisfactory)"
#     elif cgpa < 6 and cgpa >= 5:
#         return "D (Pass)"
#     elif cgpa < 5:
#         return "F (Fail)"
    
def find_honours_grade(per):
    per = float(per)

    if per >= 90.0:
        return "A+"
    elif per >= 80.0 and per <90.0:
        return "A"
    elif per >= 70.0 and per <80.0:
        return "B"
    elif per >= 60.0 and per <70.0:
        return "C"
    elif per >= 50.0 and per <60.0:
        return "D"
    elif per >= 40.0 and per <50.0:
        return "E"
    else:
        return "F"




def finalMpesGrade(cgpa):
    cgpa=float(cgpa)

    if cgpa >=9 and cgpa <= 10:
        return "O"
    elif cgpa >= 8.5 and cgpa < 9:
        return "A+"
    elif cgpa >= 8 and cgpa <8.5:
        return "A" 
    elif cgpa >= 7.5 and cgpa <8:
        return "B+"
    elif cgpa >= 7 and cgpa <7.5:
        return "B"
    elif cgpa >= 6.5 and cgpa <7:
        return "C+"
    elif cgpa >= 6 and cgpa <6.5:
        return "C"
    elif cgpa >= 5.5 and cgpa <6:
        return "D+"
    
    elif cgpa >= 5 and cgpa <5.5:
        return "D"
    else :
        return "F"
##------------------------Grade / Class Processing Utilities -END- ------------------------##




##------------------------MPES certificate compaining practical and core---START-----------##

def mpescoursefinallist(finalmarkdata,prgm_type_id):

    for mrk in finalmarkdata:
        course_code = ''
        course_code = mrk["course_code"]
        credit = (
                    CourseParamsValue.objects.filter(
                        course__code = course_code,
                        course_parms_programme_type__course_parms__title="Credits",
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    )
                    .values("course__code")
                    .order_by("course__code")
                    .annotate(
                        credits=Cast(
                            "course_parmas_value", FloatField()
                        )
                    )
                    
                )
        max_mark = (
                    CourseParamsValue.objects.filter(
                        course__code = course_code,
                        course_parms_programme_type__course_parms__title="External Marks",
                        course_parms_programme_type__programme_type_id=prgm_type_id,
                    )
                    .values("course__code")
                    .order_by("course__code")
                    .annotate(
                        max_mark=Cast(
                            "course_parmas_value", FloatField()
                        )
                    )
        )
                    
        
        max_mark_list=[item['max_mark'] for item in max_mark]
        credits_list = [item['credits'] for item in credit]
        mrk["credits"]=credits_list[0]
        mrk["external_max"]=max_mark_list[0]

    # Create a dictionary to store (P) course data temporarily
    p_courses = {}
    # Iterate through the courses data
    for course in finalmarkdata:
        # Check if the course code has "(P)" suffix
        if " P" in course['course_code'] or "(P)" in course['course_code']:
            # Extract the course code without "(P)"
            course_code_without_p = course['course_code'].replace(" (P)", "").replace(" P", "")
            # Add or update the (P) course data
            if course_code_without_p not in p_courses:
                p_courses[course_code_without_p] = {'practical_mark': course['final'], 'p_credit': course['credits'],'practical_max':course['external_max']}
            else:
                p_courses[course_code_without_p]['practical_mark'] = course['final']
                p_courses[course_code_without_p]['p_credit'] += course['credits']
                p_courses[course_code_without_p]['practical_max'] += course['external_max']
            
    # Iterate through the courses data again to update non-(P) courses
    for course in finalmarkdata:
        # Check if the course code does not have "(P)" suffix
        if " P" not in course['course_code'] or "(P)" not in course['course_code']:
            # Update the non-(P) course data if there is corresponding (P) course data
            if course['course_code'] in p_courses:
                course['practical_mark'] = p_courses[course['course_code']]['practical_mark']
                course['credits'] += p_courses[course['course_code']]['p_credit']
                course['practical_max'] = p_courses[course['course_code']]['practical_max']
            
    for i in finalmarkdata:
        value = i.get('practical_mark')
        if value is  None:
            i['practical_mark'] = '-'
            i['practical_max'] = '-'
        
    # Remove the query set with the course code containing "(P)"
    finalmarkdata = [course for course in finalmarkdata if " P" not in course['course_code'] and "(P)" not in course['course_code']]
    for i in finalmarkdata:
        if (i['final'] == 'AB') or (i['final'] =='-'): 
            pass
        else:
            i['final']=round_to_nearest_integer(float(i['final']))
        i['intern']=round_to_nearest_integer(float(i['intern']))
        if (i['practical_mark'] == 'AB') or (i['practical_mark'] =='-'):
            pass
        else: 
            i['practical_mark']=round_to_nearest_integer(float(i['practical_mark']))
        
        i['grade_point']="{:.1f}".format(float(i['grade_point']))
        i['credit_point']="{:.1f}".format(float(i['credit_point']))


    for i in finalmarkdata:
        if i['practical_mark'] == '-':
            i['total_max_mark'] = i['intern_max'] + i['external_max']
        else : #code updated on 22/4/25 to solve practical mark not being included in final marks when comparing with coursemin
            total = (i.get("total")) if i.get("total")!= '-' else 0
            if float(total) < float(i.get("course_min")):
                totalmark = float(total) + float(i.get("practical_mark"))  
                if totalmark > float(i.get("course_min")):
                    i["gradestatus"] = "PASS"          
            i['total_max_mark'] = i['intern_max'] + i['external_max']  + i['practical_max']

    return finalmarkdata


##------------------------MPES certificate compaining practical and core---END-------------##



#-------------BPED Parts wise course classification--------------------------##
def Bped_part_classify(finalmarkdata):

    parts = {
        "A": {"totalcredits": 0, "totalcreditpoints": 0},
        "B": {"totalcredits": 0, "totalcreditpoints": 0},
        "C": {"totalcredits": 0, "totalcreditpoints": 0},
        "D": {"totalcredits": 0, "totalcreditpoints": 0},
        "E": {"totalcredits": 0, "totalcreditpoints": 0},
    }

    part_mapping = {
        "CC": "A",
        "EC": "A",
        "PC": "B",
        "TP": "C",
        "CA": "D",
        "IN": "E",
    }

    for i in finalmarkdata:
        course_code = i["course_code"]
        credits = float(i["credits"])
        credit_point = float(i["credit_point"])
        
        for prefix, part in part_mapping.items():
            if prefix in course_code:
                parts[part]["totalcredits"] += credits
                parts[part]["totalcreditpoints"] += credit_point
                break  # Exit the loop once a match is found

    # Trim totalcreditpoints to 2 decimal places without rounding
    for part in parts:
        totalcreditpoints = parts[part]["totalcreditpoints"]
        parts[part]["totalcreditpoints"] = float(f"{totalcreditpoints:.3f}"[:-1])

    return parts


def CSS_Grade(cgpa):
    
    cgpa=float(cgpa)

    if cgpa >=9 and cgpa <= 10:
        return "O (Outstanding)"
    elif cgpa >= 8.5 and cgpa < 9:
        return "A+ (Excellent)"
    elif cgpa >= 8 and cgpa <8.5:
        return "A (Very Good)" 
    elif cgpa >= 7 and cgpa <8:
        return "B+ (Good)"
    elif cgpa >= 6 and cgpa <7:
        return "B (Above Average)"
    elif cgpa >= 5.5 and cgpa <6:
        return "C (Average)"
    elif cgpa >= 5 and cgpa <5.5:
        return "D (Pass)"
    elif cgpa < 5:
        return "F (Fail)"
    



def bped_grade_calc(cgpa):

        if cgpa >= 9:
            return "A+ Outstanding"
        elif cgpa >= 8 and cgpa < 9:
            return "A Excellent"
        elif cgpa >=7 and cgpa < 8:
            return "B Very Good"
        elif cgpa >=6 and cgpa < 7:
            return "C Good"
        elif cgpa >=5 and cgpa < 6:
            return "D Satisfactory"
        elif cgpa >=4 and cgpa < 5:
            return "E Adequate"
        elif cgpa < 4:
            return "F Failure"



def Bped_GradeCGPA(partwisedata):
    totalcredits = 0
    totalcreditspoints = 0

    for key in partwisedata:
        totalcredits += partwisedata[key]["totalcredits"]
        totalcreditspoints += partwisedata[key]["totalcreditpoints"]

    cgpa = totalcreditspoints / totalcredits
    cgpa = float(f"{cgpa:.3f}"[:-1])

    grade = bped_grade_calc(cgpa)

    

    return cgpa,grade



def b_tech_class(credit_result,total_credit):
    if credit_result != 0:
        b_tec_cgpa = credit_result / total_credit
        b_tec_cgpa = round(b_tec_cgpa, 2)
        if b_tec_cgpa >= 8.0 :
            return "First Class with Distinction"
        elif b_tec_cgpa < 8.0 and b_tec_cgpa >= 6.5:
            return "First Class"
        elif b_tec_cgpa < 6.5:
            return "Second Class" 

    else :
        return "none"
    

def Bped_internship_calculation(ca,credit):

    grade_point = ca / 5 

    credit_point = grade_point * credit

    if  grade_point >= 9.00:
        grades = 'A+'
    elif grade_point >= 8.00 and grade_point < 9.00:
        grades = 'A'
    elif grade_point >= 7.00 and grade_point < 8.00:
        grades = 'B'
    elif grade_point >= 6.00 and grade_point < 7.00:
        grades = 'C'
    elif grade_point >= 5.00 and grade_point < 6.00:
        grades = 'D'
    elif grade_point >= 4.00 and grade_point < 5.00:
        grades = 'E'
    elif grade_point < 4.00 :
        grades = 'F'


    return grade_point,credit_point,grades
