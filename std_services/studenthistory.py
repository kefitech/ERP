from rest_framework import status
from rest_framework.response import Response
from collections import defaultdict, Counter
# from util.constants import *
from datetime import datetime
from functools import reduce
from operator import add
from re import T, template
from configparser import ConfigParser
from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import connection
# import datetime
from django.conf import settings
from django.db.models.functions import Right
import math
# from util.models import *
# from util.models import *
# from .serializers import *
from django.http import Http404, HttpResponse  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from django.shortcuts import redirect, render
from django.utils import timezone
from iteration_utilities import unique_everseen  # for remove dict
from rest_framework import status  # basically sent back status
from rest_framework import generics, permissions
from rest_framework.exceptions import APIException
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import (
    Response,
)  # get a perticular response every thing is okey then give 200 response
from rest_framework.serializers import Serializer
from rest_framework.views import APIView  # normal view can written API data
import psycopg2
from psycopg2.extras import Json
from util.constants import *
from river.models import State
from river.utils.exceptions import RiverException
import result
from camp_mgmt.assignexaminer import ExminersApproval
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


class studenthistory(APIView):
    def get(self, request):                  
        return render(request, 'Studenthistory.html')
            

    def post(self, request):
        try:

            candid=request.data.get('candid')
            studet=StudentDetail.objects.filter(candidate_code=candid).last()
            studname=studet.student.user.first_name+' '+studet.student.user.last_name
            
            #------------------------->Academic Details Section <------------------------
                        
            #Taking semester details examcode etc for comparing i.e for the outer loop to loop through semesters
            sgpa=SGPA.objects.filter( #47421551031
                student_semester__student_details__candidate_code=candid,  #47421551014
            ).order_by('student_semester')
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
                student_semester__student_details__candidate_code=candid,  #47421551014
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
            pgm=Programme.objects.filter(code=pgmcod).first()

            #Checking whether the student have written complete sem exams.

            #taking whole semester list of the programme            
            sem=ProgrammeSemester.objects.filter(programme=pgm).order_by('semester')
            pgm_sem_lis=[i.semester.title for i in sem]
            sgpa_sem_lis=[i['semester'] for i in sgpamark]  #passed semesters list 

            check=sorted(pgm_sem_lis)==sorted(sgpa_sem_lis) #If true the student have written exams in all semester and passed.
            
            if check:
                #Fetching scheme id  
                studet=StudentDetail.objects.filter(candidate_code=candid,status_id=ACTIVE_STATE).first()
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
                
                                    #------> Fetching scored marks <-----

                #Taking total marks for all senester from SGPA
                gnd_total=0.0
                for i in sgpamark:
                    gnd_total+=float(i['total'])                    
                    sec_mark=f"{gnd_total}/{agg_mark}"
                                                        
                                    #------> Finding class <------
                
                #Taking pgmtypeid and pgmid to pass as parameters to find_class function
                pgm=stusemcrs[0].prgm_sem_course.programme_semester.programme
                pgmtypid=pgm.programme_type.id 
                pgmid=pgm.id
                cls=find_class(agg_mark,gnd_total,pgmtypid,pgmid)
                per=float(gnd_total)/float(agg_mark)*100
                percent=f"{per:.2f}%"
                # perc = math.floor(per * 100) / 100
                # percent=f"{perc:.2f}"
                
            else:
                sec_mark=' '
                cls=' '
                percent=' '

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'studname':studname,'semdetails':sem_exam_details,'markdetails':markdetails,'conmarkdet':con_mark_det,'totalmark':sgpamark,'secmark':sec_mark,'mrkclass':cls,'perc':percent}, 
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
  

