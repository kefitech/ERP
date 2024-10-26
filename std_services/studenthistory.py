from rest_framework import status
import math
from collections import defaultdict
from django.shortcuts import render
from rest_framework.views import APIView  
from certificates.serializers import (
    AllSemSGPASerializer,
    MarkGradeSerializers,
    ConsolidatedMarkSerializer
)
from util.constants import (
    ACTIVE_STATE,
    BAD_GATEWAY,
    BAD_GATEWAY_ERROR_CODE,
    FETCH_SUCCESS_MSG,   
    format_response,
    logger,
    B_TECH
)
from util.models import (
    StudentDetail,
    Programme,
    SchemeSyllabusYear,
    SyllabusMaster,
    SGPA,
    StudentSemesterCourse,
    GradeCardExtention,
    UniversityRegulationSchemeProgrammeParams,
    ProgrammeSemester
)

from tabulation.rank_register import find_class
from certificates.certificate_utilities import b_tech_class

class studenthistory(APIView):
    def get(self, request):                  
        return render(request, 'Studenthistory.html')
            

    def post(self, request):
        try:

            candid=request.data.get('candid')
            studet=StudentDetail.objects.filter(candidate_code=candid,status_id=ACTIVE_STATE).first()
            studname=f'{studet.student.user.first_name} {studet.student.user.last_name}'
                      
            #------------------------->Academic Details Section <------------------------
                        
            #Taking semester details examcode etc for comparing i.e for the outer loop to loop through semesters
            sgpa=SGPA.objects.filter( 
                student_semester__student_details__candidate_code=candid,  
            ).order_by('student_semester','exam_reg')
            sem_exam_details=AllSemSGPASerializer(sgpa,many=True).data

            #To take data of the entire courses to display in student exam details
            gce=GradeCardExtention.objects.filter(
                student_semester_course__student_semester__student_details__candidate_code=candid
            ).order_by('student_semester_course__prgm_sem_course__course__code','student_semester_course__student_semester') 
            markdetails=MarkGradeSerializers(gce,many=True).data
            con_mark_det=[]

                                        #------->Consolidated List <------
            
            #Taking data for the consolidated list 
            #Using distinct because we dont want the courses to repeat again since we need a consolidated list.
            stusemcrs=StudentSemesterCourse.objects.filter(student_semester__student_details__candidate_code=candid).order_by('prgm_sem_course__course__code','student_semester')
           
            for i in stusemcrs:
                grdcrd=GradeCardExtention.objects.filter(student_semester_course=i).distinct(
                    'student_semester_course__prgm_sem_course__course__code').order_by(
                    'student_semester_course__prgm_sem_course__course__code') 
                conmrk=ConsolidatedMarkSerializer(grdcrd,many=True).data
                con_mark_det.extend(conmrk)
            
                                        #------->Final Grade & Mark <-------

            #To take data of highest mark and grade of semesters for pass condition.
            sgpadup=SGPA.objects.filter(
                student_semester__student_details__candidate_code=candid,  
                status_id=48
            ).order_by('student_semester')
            pass_sem_mrk=AllSemSGPASerializer(sgpadup,many=True).data
            #This function returns each semester with highest mark and avoids duplication of semesters by comparing totalmarks with same semester.
            def sgpa_mark_filter(sgpa_mark):
                """
                Returns SGPA list with highest mark.
                """
                max_totals = defaultdict(float)
                for item in sgpa_mark:
                    semester_id = item['semester']
                    total = float(item['total'])
                    if total > max_totals[semester_id]:
                        max_totals[semester_id] = total
                sgpa_mark=[item for item in sgpa_mark if float(item['total']) == max_totals[item['semester']]]
                seen_semester_ids=set ()
                new_sgpa_mark = []
                for item in sgpa_mark:
                    semester_id = item['semester']
                    if semester_id not in seen_semester_ids:
                        seen_semester_ids.add(semester_id)
                        new_sgpa_mark.append(item)
                return new_sgpa_mark
            sgpamark=sgpa_mark_filter(pass_sem_mrk)

           #------------------------------->Consolidated Details Section <--------------------------   
                                                  
                    #----->This section returns secured marks out of aggregrate marks and class of pass students <----                              
                                    #------> Taking aggregate marks <-----

           #Fetching programme id  
            pgmcod=candid[:3]
            prgm=Programme.objects.filter(code=pgmcod).first()

            #Checking whether the student have written complete sem exams.

            #taking whole semester list of the programme            
            sem=ProgrammeSemester.objects.filter(programme=prgm).order_by('semester')
            pgm_sem_lis=[i.semester.title for i in sem]
            sgpa_sem_lis=[i['semester'] for i in sgpamark]  #passed semesters list 

            check=sorted(pgm_sem_lis)==sorted(sgpa_sem_lis) #If true the student have written exams in all semester and passed.

            #Taking pgmtypeid and pgmid to pass as parameters to find_class function
            pgm=stusemcrs[0].prgm_sem_course.programme_semester.programme
            pgmtypid=pgm.programme_type.id 
            pgmcls=pgm.programme_class.id
            pgmid=pgm.id

            course = 'Btech' if pgmtypid ==  8 and pgmcls == 6 else 'Other'
            
            if check:  

                #Fetching scheme id  
                adm_yr=studet.admission_year.id
                sylbs=SyllabusMaster.objects.filter(programme_id=pgm.id)
                for i in sylbs:
                    sylbsyr=SchemeSyllabusYear.objects.filter(syllabus=i,admission_year_id=adm_yr)
                    scheme=[j.scheme.id for j in sylbsyr] 

                #Taking aggregate marks using programmeid and scheme id
              
                totmar=UniversityRegulationSchemeProgrammeParams.objects.filter(
                    regulation_scheme_pgm__programme__id=pgm.id,
                    regulation_scheme_pgm__scheme__id__in=scheme,
                    parameter__code='103'   #103-code for aggregate mark
                    ).first()
                agg_mark=totmar.parameter_value
                
                #------> Finding class , secured marks & class<------                    

                if pgmtypid ==  8 and pgmcls == 6 : #Btech                  
                    credits = sum(float(i['sgpa']) * int(i['total_credits']) for i in sgpamark)
                    total_credits = sum(int(i['total_credits']) for i in sgpamark)
                    gnd_total = sum(float(i['total']) for i in sgpamark)
                    sec_mark = f"{gnd_total}/{agg_mark}"
                    cgpa = credits / total_credits
                    finalcgpa = round(cgpa,3)       
                    per= (10 * cgpa) - 2.5
                    perc = math.floor(per * 100) / 100
                    percent=f"{perc:.2f}"
                    cls = b_tech_class(credits,total_credits) 
                                                        
                else: 
                    gnd_total = sum(float(i['total']) for i in sgpamark)               
                    sec_mark = f"{gnd_total}/{agg_mark}"
                    cls = find_class(agg_mark,gnd_total,pgmtypid,pgmid)
                    per = float(gnd_total)/float(agg_mark)*100
                    # percent=f"{per:.2f}%"
                    perc = math.floor(per * 100) / 100
                    percent = f"{perc:.2f}"
                    finalcgpa = ' '
                    
            else:
                sec_mark = ' '
                cls = ' '
                percent = ' '
                finalcgpa = ' '

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'studname':studname, 'course':course, 'semdetails':sem_exam_details, 'markdetails':markdetails, 
                      'conmarkdet':con_mark_det, 'totalmark':sgpamark, 'secmark':sec_mark, 'cgpa':finalcgpa, 'mrkclass':cls, 'perc':percent}, 
                status_code=status.HTTP_200_OK,
                template_name="Studenthistory.html",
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
  

# ce3
# id=58038
# password= pbkdf2_sha256$216000$nHBplOMSznnT$+GJXz5DFzt8Q/UyXQv23/D/4AyqJ56riduEKvEDCHbw=

# examinationstore
# id=58043

# Controller of exams
# id=58044

# group id=54

# groupuserid
# 105152
# 105151
# 105150