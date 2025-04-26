from re import template
from util.models import *
from util.models import *
from util.serializers import *
from rest_framework import status # basically sent back status
from util.constants import *
import logging
import datetime 
from util.models import *
from util.models import *
from util.serializers import *
from util.constants import *
import logging
import datetime
from datetime import datetime
from rest_framework.generics import ListAPIView
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.pagination import *
from .serializers import *
logger=logging.getLogger(__name__)
from operator import itemgetter
from django.db import transaction  
from django.db.models import IntegerField
from django.db.models.functions import Cast
from certificates.certificate_utilities import finalMpesGrade

def round_to_nearest_integer(number):
    if number - int(number) < 0.5:
        return int(number)
    else:
        return int(number) + 1



class RankGenerateview(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='rank_generate.html')
        except Exception as e: 
                    
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')
        
    def post(self, request):
        try:
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype'] 
            pgm=request.data['prgm_id']
            pgmgrp = request.data['pgmgrp']
            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],
                status_id=RESULT_GENERATED
            ).first()
            if rslt_pblish:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()  
              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    
             

                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []

            # for i in colg_batch_prgm_sem:
            
                #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #stud_sem_list=[y.id for y in stud_sem]
                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)                        
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                      
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
        
                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                readmitted_studlist = [i for i in readmitted_stud]
                
                # modmark = StudentModerationMark.objects.filter(
                #             digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                #             ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                #             ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]
                
                candid = int(stud_details_list[0].candidate_code[3:5])
                 #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                if candid < 22:                
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                
                #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                else:
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                        comments = "passedbygracemark"
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                        and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]

                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]

                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]
                
            
                for x in stud_sem_exam_reg_list:
                    with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                    if with_held is False:
                        serializer_data =StudentRankSerializer(x).data
                        student_list.append(serializer_data)
                new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
                #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
                rank_postion=1
                student_list=[]
                if (pgmtype == '8' and pgmgrp == '4' and pgm == '94') or (pgmtype == '7' and pgmgrp == '3'):
                    for unique_mark in unique_marks:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                else:
                    for unique_mark in unique_marks[:10]:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                    # rank_postion+=1
                ranklist=[]
                exam = Examination.objects.filter(id=exam_id).first()
                prg = Programme.objects.filter(id = prgm_id).first()
                for i in student_list:
                        rank_postion+=1    
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i['candidate_code']
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i['candidate_code'])

                    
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
                            data=response.json()
                            grade = None            
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                                grade = finalMpesGrade(final)
                                
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i["mark_details"]}/{i["agr_total"]}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i["mark_details"]}/{i["agr_total"]}'
                            user_address = UserAddress.objects.filter(user_profile__user__username = i['candidate_code']).first()
                            clg_code = i['candidate_code'][5:8]
                            clg = AffiliatedCollege.objects.filter(code = clg_code).first()
                            student = User.objects.filter(username = i['candidate_code']).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i['candidate_code']).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()

                            ranklist.append(
                                {
                                    'exam_name': exam.title,
                                    'exam_month': exam.month,
                                    'exam_year': exam.year,
                                    # 'rank': i['rank'],
                                    'programme': prg.title,
                                    'candidate_code': i['candidate_code'],
                                    'student_image' : image_url,
                                    'student_full_name': studname,
                                    'address_line_1': user_address.address_line_1,
                                    'address_line_2': user_address.address_line_2,
                                    'address_line_3': user_address.address_line_3,
                                    'zip_code': user_address.zip_code,
                                    'district': user_address.district.title,       
                                    'mark_details': i['mark_details'],
                                    'agr_total': i['agr_total'],
                                    'college_name': clg.name,
                                    'college_code': clg_code , 
                                    'class':grade if grade is not None else i['class'],
                                    'final':final
                                })                                       
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                ranklist.sort(key=lambda x: x['final'], reverse=True)
                top_ranks = []  # Stores students up to rank 3 (including ties)
                rank = 0  # Current rank position
                prev_final = None  # Track previous 'final' score
                count = 0  # Count of students added

                for idx, item in enumerate(ranklist):
                    # Update rank only if 'final' score is different from previous
                    if item['final'] != prev_final:
                        rank += 1
                    
                    item['rank'] = rank  # Assign rank
                    top_ranks.append(item)  # Add to final list
                    prev_final = item['final']  # Update previous final score
                    count += 1

                    # Stop when the last assigned rank exceeds 3, while including ties
                    if rank >= 3 and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                        break
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':top_ranks},status_code=status.HTTP_200_OK,template_name='rank_generate.html')
                
                # return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_generate.html')
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='rank_generate.html'
                )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')

class FetchPgrmGroup(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prg_type=jsondata['prg_typ_id']
            programmeobj=Programme.objects.filter(programme_type_id=prg_type).distinct('programme_group')
            programme_group_list=[i.programme_group  for i in programmeobj]
            programme_group_serializer=ProgmGrupSerializer(programme_group_list,many=True)

            return format_response(True,"success",data={"prggrp":programme_group_serializer.data},status_code=status.HTTP_200_OK,template_name="rank_generate.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')    

        
class ProgrammeFetch(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prggrp=jsondata['prggrp']
            prgtype=jsondata['prgtype']
            programmeobj=Programme.objects.filter(programme_group_id=prggrp,programme_type_id=prgtype).all()
            prgms = ProgrammeSerializers(programmeobj, many=True).data
            return format_response(
                True,
                PROGRAMME_FETCH_SUCCESS_MSG,
                data={"prg": prgms},
                status_code=status.HTTP_200_OK,
                template_name="rank_generate.html",
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html') 
          
class FetchSchemeList(ListAPIView):
    def post(self, request):
        try:
            jsondata=request.data
            prg_id=jsondata['prg_id']
            programmeobj=UniversityRegulationSchemeProgramme.objects.filter(programme_id=prg_id)
            programme_serializer=UniversityRegulationSchemeProgrammeSerializer(programmeobj,many=True)
            return format_response(True,"success",{"prg":programme_serializer.data},status_code=status.HTTP_200_OK,template_name="rank_generate.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')    

class FetchSemesterList(ListAPIView):
    def post(self, request):
        try:
            programme_id = request.POST.get('prg_id')
            sem=ProgrammeSemester.objects.filter(programme=programme_id).order_by('semester__id')
            sem_list=[i.semester for i in sem]

            sem_ser=SemesterMasterSerializer(sem_list,many=True)
            
            return format_response(True,"success",data={'semesters':sem_ser.data[-1]},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  

class FetchExamyearList(ListAPIView):
    def get(self, request):
        try:
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            scheme=request.GET.get('scheme')
            examobj=ExamProgrammeSemesterMapping.objects.filter(programme_semester__programme=prg,programme_semester__semester=sem,scheme=scheme)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  
        
class FetchExamMonthlist(ListAPIView):
    def get(self, request):
        try:
            month = request.GET.get('month_id')
            year = request.GET.get('year_id')
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            scheme=request.GET.get('scheme')

            examobj=ExamProgrammeSemesterMapping.objects.filter(exam__year=year,programme_semester__programme=prg,programme_semester__semester=sem,scheme=scheme)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  

class FetchExamlist(ListAPIView):
    def get(self, request):
        try:
            month = request.GET.get('month_id')
            year = request.GET.get('year_id')
            sem=request.GET.get('sem')
            prg=request.GET.get('prg')
            scheme=request.GET.get('scheme')

            examobj=ExamProgrammeSemesterMapping.objects.filter(exam__month=month,exam__year=year,programme_semester__programme=prg,programme_semester__semester=sem,scheme=scheme)
            examlist=[i.exam for i in examobj]
            exam_ser=ExaminationSerializer(examlist,many=True)
            return format_response(True,"success",data={'exams':exam_ser.data},status_code=status.HTTP_200_OK, template_name='rank_generate.html')    
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')  

def find_class(agr_total,gnd_total,pgmtype,pgm):
    per=float(gnd_total)/float(agr_total)*100
    if pgmtype=='8' and pgm in ('20','21','22','23','24'):
        if per >= 75:
            return 'D'
        elif per >= 60 and per < 75:
            return 'I'
        elif per >= 50 and per < 60:
            return 'II'
        else:
            return ''
    elif pgmtype=='8' and pgm=='92':
        if per >= 80:
            return 'D'
        elif per >= 60 and per < 80:
            return 'I'
        elif per >= 50 and per < 60:
            return 'II'
        else:
            return ''
    else:
        if per >= 60.0:
            return "I"
        elif per < 60 and per >= 50:
            return "II"
        else:
            return ""

class RankGeneratePrint(ListAPIView):

    def post(self, request):
           
            try:
                jsondata=request.data
                exam_id=request.data['exam_id']
                prgm_id=request.data['prgm_id']
                scheme_id=request.data['scheme_id']
                sem_id=request.data['semester_id']
                pgmtype=request.data['pgmtype']
                pgm=request.data['prgm_id']
                pgmgrp = request.data['pgmgrp']
                rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED).first()

                if rslt_pblish:
                    schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

                  
                    examObj=Examination.objects.filter(id=exam_id).first()
                    month_year = ExamSerializermonthyear(examObj).data    
                    
                    # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                    # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                    # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                    # student_list=[]
                    # for i in colg_batch_prgm_sem:
                    #     stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                    #     stud_sem_list=[y.id for y in stud_sem]
                    schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                    admission_year_list=[i.admission_year for i in schemesyallabus]
                    exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                    exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                    colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                    colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                    student_list=[]
                    student_details_list = []
                    stud_sem_exam_reg_list = []

                # for i in colg_batch_prgm_sem:
                
                    #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                    #stud_sem_list=[y.id for y in stud_sem]
                    stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                    stud_sem_list=[y.id for y in stud_sem]
                    stud_details_list=[y.student_details for y in stud_sem]
                    suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                                student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                                ).select_related('student_semester_course__student_semester__student_details'
                                ).distinct('student_semester_course__student_semester__student_details')
                    supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                    
                    failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                    failedstudents = [i.student_semester.student_details for i in failedstudents]
                    
                    readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                    readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                    readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                    readmitted_studlist = [i for i in readmitted_stud]
                    # modmark = StudentModerationMark.objects.filter(
                    #         digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                    #         ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                    #         ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                    # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]           
                    
                    candid = int(stud_details_list[0].candidate_code[3:5])
                    #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                    if candid < 22:                
                        grcmarkstudent = StudentGraceMark.objects.filter(
                            digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                            ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                        grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                    
                    #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                    else:
                        grcmarkstudent = StudentGraceMark.objects.filter(
                            digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                            comments = "passedbygracemark"
                            ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                        grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                    student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                            and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]
            
                    student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                    student_sem_list=[y.id for y in student_sem]
                    exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                    stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]               
                    
                    for x in stud_sem_exam_reg_list:
                        with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                        if with_held is False:
                            serializer_data =StudentRankSerializer(x).data
                            student_list.append(serializer_data)
                    new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True) 
                    #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                    unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
                    rank_postion=1
                    student_list=[]
                    if (pgmtype == '8' and pgmgrp == '4' and pgm == '94') or (pgmtype == '7' and pgmgrp == '3'):
                        for unique_mark in unique_marks:
                            for item in new_student_data:
                                #if unique_mark==round_to_nearest_integer(item['mark_details']):
                                if unique_mark==item['mark_details']:
                                    final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                    item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                    student_list.append(item)
                    else:
                        for unique_mark in unique_marks[:10]:
                            for item in new_student_data:
                                #if unique_mark==round_to_nearest_integer(item['mark_details']):
                                if unique_mark==item['mark_details']:
                                    final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                    item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                    student_list.append(item)
                    # rank_postion+=1
                
                
                
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    ranklist=[]
                    exam = Examination.objects.filter(id=exam_id).first()
                    prg = Programme.objects.filter(id = prgm_id).first()
                    for i in student_list:    
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i['candidate_code']
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i['candidate_code'])

                    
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
                            data=response.json()
                            grade = None
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                                grade = finalMpesGrade(final)
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i["mark_details"]}/{i["agr_total"]}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i["mark_details"]}/{i["agr_total"]}'
                            user_address = UserAddress.objects.filter(user_profile__user__username = i['candidate_code']).first()
                            clg_code = i['candidate_code'][5:8]
                            clg = AffiliatedCollege.objects.filter(code = clg_code).first()
                            student = User.objects.filter(username = i['candidate_code']).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i['candidate_code']).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()

                            ranklist.append(
                                {
                                    'exam_name': exam.title,
                                    'exam_month': exam.month,
                                    'exam_year': exam.year,
                                    "pgmtype":pgmtype,
                                    "pgmgrp":pgmgrp,
                                    "pgm":pgm,
                                    # 'rank': i['rank'],
                                    'programme': prg.title,
                                    'candidate_code': i['candidate_code'],
                                    'student_image' : image_url,
                                    'student_full_name': studname,
                                    'address_line_1': user_address.address_line_1,
                                    'address_line_2': user_address.address_line_2,
                                    'address_line_3': user_address.address_line_3,
                                    'zip_code': user_address.zip_code,
                                    'district': user_address.district.title,       
                                    'mark_details': i['mark_details'],
                                    'agr_total': i['agr_total'],
                                    'college_name': clg.name,
                                    'college_code': clg_code , 
                                    'class':grade if grade is not None else i['class'],
                                    'final':final
                                })
                            
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                    currentdate = datetime.now().strftime("%d/%m/%Y")
                    ranklist.sort(key=lambda x: x['final'], reverse=True)
                    top_ranks = []  # Stores students up to rank 3 (including ties)
                    rank = 0  # Current rank position
                    prev_final = None  # Track previous 'final' score
                    count = 0  # Count of students added

                    for idx, item in enumerate(ranklist):
                        # Update rank only if 'final' score is different from previous
                        if item['final'] != prev_final:
                            rank += 1
                        
                        item['rank'] = rank  # Assign rank
                        top_ranks.append(item)  # Add to final list
                        prev_final = item['final']  # Update previous final score
                        count += 1

                        # Stop when the last assigned rank exceeds 3, while including ties
                        if rank >= 3 and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                            break
                    return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':top_ranks},status_code=status.HTTP_200_OK,template_name='rank_reg_pg_print.html')
                    # return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_reg_pg_print.html')
                else:
                    return format_response(
                        False,
                        RES_NOT_PUBLISH_MSG,
                        data={},
                        status_code=status.HTTP_201_CREATED,
                        template_name='rank_generate.html'
                    )
            except Exception as e: 
                         
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')




class RankGenerateTop10(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type)
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
        except Exception as e: 
                     
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate_top10.html')
        
    def post(self, request):
        try:
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype']
            pgm=request.data['prgm_id']
            pgmgrp = request.data['pgmgrp']

            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).first()

            if rslt_pblish:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    
             
                # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                # student_list=[]
                # for i in colg_batch_prgm_sem:
                #     stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #     stud_sem_list=[y.id for y in stud_sem]
                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []


            # for i in colg_batch_prgm_sem:
            
                #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #stud_sem_list=[y.id for y in stud_sem]
                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]

                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]

                readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                readmitted_studlist = [i for i in readmitted_stud]
                
                # modmark = StudentModerationMark.objects.filter(
                #             digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                #             ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                #             ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]
                
                candid = int(stud_details_list[0].candidate_code[3:5])
                 #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                if candid < 22:                
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                
                #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                else:
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                        comments = "passedbygracemark"
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                        and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]
                    
                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]               
                for x in stud_sem_exam_reg_list:
                    with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                    if with_held is False:
                        serializer_data =StudentRankSerializer(x).data
                        student_list.append(serializer_data)
                new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
                #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
                rank_postion=1
                student_list=[]
                if (pgmtype == '8' and pgmgrp == '4' and pgm == '94') or (pgmtype == '7' and pgmgrp == '3'):
                    for unique_mark in unique_marks:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                else:
                    for unique_mark in unique_marks[:10]:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                    # rank_postion+=1
                ranklist=[]
                exam = Examination.objects.filter(id=exam_id).first()
                prg = Programme.objects.filter(id = prgm_id).first()
                for i in student_list:    
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i['candidate_code']
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i['candidate_code'])

                    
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
                            data=response.json()
                            grade = None
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                                grade = finalMpesGrade(final)
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i["mark_details"]}/{i["agr_total"]}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i["mark_details"]}/{i["agr_total"]}'
                            user_address = UserAddress.objects.filter(user_profile__user__username = i['candidate_code']).first()
                            clg_code = i['candidate_code'][5:8]
                            clg = AffiliatedCollege.objects.filter(code = clg_code).first()
                            student = User.objects.filter(username = i['candidate_code']).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i['candidate_code']).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()

                            ranklist.append(
                                {
                                    'exam_name': exam.title,
                                    'exam_month': exam.month,
                                    'exam_year': exam.year,
                                    # 'rank': i['rank'],
                                    'programme': prg.title,
                                    'candidate_code': i['candidate_code'],
                                    'student_image' : image_url,
                                    'student_full_name': studname,
                                    'address_line_1': user_address.address_line_1,
                                    'address_line_2': user_address.address_line_2,
                                    'address_line_3': user_address.address_line_3,
                                    'zip_code': user_address.zip_code,
                                    'district': user_address.district.title,       
                                    'mark_details': i['mark_details'],
                                    'agr_total': i['agr_total'],
                                    'college_name': clg.name,
                                    'college_code': clg_code , 
                                    'class':grade if grade is not None else i['class'],
                                    'final':final
                                })
                            
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                # ranklist = sorted(list({d['final'] for d in ranklist}),reverse=True)
                ranklist.sort(key=lambda x: x['final'], reverse=True)
                top_ranks = []  # Stores students up to rank 3 (including ties)
                rank = 0  # Current rank position
                prev_final = None  # Track previous 'final' score
                count = 0  # Count of students added

                for idx, item in enumerate(ranklist):
                    # Update rank only if 'final' score is different from previous
                    if item['final'] != prev_final:
                        rank += 1
                    
                    item['rank'] = rank  # Assign rank
                    top_ranks.append(item)  # Add to final list
                    prev_final = item['final']  # Update previous final score
                    count += 1

                    # Stop when the last assigned rank exceeds 10, while including ties
                    if rank >= 10 and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                        break
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':top_ranks},status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
                # return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
             
                #return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={'ranklist':new_student_data[:10]},#status_code=status.HTTP_200_OK,template_name='rank_generate_top10.html')
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='rank_generate_top10.html'
                )
        except Exception as e: 
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate_top10.html')



class RankGenerateTop10Print(ListAPIView):

    def post(self, request):
        try:
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype']
            pgm=request.data['prgm_id']
            pgmgrp = request.data['pgmgrp']

            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).first()

            if rslt_pblish:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()

              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    
             
                # schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).first()
                # print(schemesyallabus.admission_year)
                # colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year=schemesyallabus.admission_year,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                # colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                # student_list=[]
                # for i in colg_batch_prgm_sem:
                #     stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #     stud_sem_list=[y.id for y in stud_sem]
                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []

            # for i in colg_batch_prgm_sem:
            
                #stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=i.id)
                #stud_sem_list=[y.id for y in stud_sem]
                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                
                readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                readmitted_studlist = [i for i in readmitted_stud]
                
                # modmark = StudentModerationMark.objects.filter(
                #             digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                #             ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                #             ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]
                #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                
                candid = int(stud_details_list[0].candidate_code[3:5])
                 #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                if candid < 22:                
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                
                #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                else:
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                        comments = "passedbygracemark"
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                        and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]           

                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
                stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]               
                for x in stud_sem_exam_reg_list:
                    with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                    if with_held is False:
                        serializer_data =StudentRankSerializer(x).data
                        student_list.append(serializer_data)
                new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
                #unique_marks = sorted(list({round_to_nearest_integer(d['mark_details']) for d in new_student_data}),reverse=True)
                unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
                rank_postion=1
                student_list=[]
                if (pgmtype == '8' and pgmgrp == '4' and pgm == '94') or (pgmtype == '7' and pgmgrp == '3'):
                    for unique_mark in unique_marks:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                else:
                    for unique_mark in unique_marks[:10]:
                        for item in new_student_data:
                            #if unique_mark==round_to_nearest_integer(item['mark_details']):
                            if unique_mark==item['mark_details']:
                                final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm)
                                item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                                student_list.append(item)
                
                    # rank_postion+=1
                currentdate = datetime.now().strftime("%d/%m/%Y")
                ranklist=[]
                exam = Examination.objects.filter(id=exam_id).first()
                prg = Programme.objects.filter(id = prgm_id).first()
                for i in student_list:    
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i['candidate_code']
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i['candidate_code'])

                    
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
                            data=response.json()
                            grade = None
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                                grade = finalMpesGrade(final)
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i["mark_details"]}/{i["agr_total"]}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i["mark_details"]}/{i["agr_total"]}'
                            user_address = UserAddress.objects.filter(user_profile__user__username = i['candidate_code']).first()
                            clg_code = i['candidate_code'][5:8]
                            clg = AffiliatedCollege.objects.filter(code = clg_code).first()
                            student = User.objects.filter(username = i['candidate_code']).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i['candidate_code']).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()
                            ranklist.append(
                                {
                                    'exam_name': exam.title,
                                    'exam_month': exam.month,
                                    'exam_year': exam.year,
                                    "pgmtype":pgmtype,
                                    "pgmgrp":pgmgrp,
                                    "pgm":pgm,
                                    # 'rank': i['rank'],
                                    'programme': prg.title,
                                    'candidate_code': i['candidate_code'],
                                    'student_image' : image_url,
                                    'student_full_name': studname,
                                    'address_line_1': user_address.address_line_1,
                                    'address_line_2': user_address.address_line_2,
                                    'address_line_3': user_address.address_line_3,
                                    'zip_code': user_address.zip_code,
                                    'district': user_address.district.title,       
                                    'mark_details': i['mark_details'],
                                    'agr_total': i['agr_total'],
                                    'college_name': clg.name,
                                    'college_code': clg_code , 
                                    'class':grade if grade is not None else i['class'],
                                    'final':final
                                })
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                ranklist.sort(key=lambda x: x['final'], reverse=True)
                top_ranks = []  # Stores students up to rank 3 (including ties)
                rank = 0  # Current rank position
                prev_final = None  # Track previous 'final' score
                count = 0  # Count of students added

                for idx, item in enumerate(ranklist):
                    # Update rank only if 'final' score is different from previous
                    if item['final'] != prev_final:
                        rank += 1
                    
                    item['rank'] = rank  # Assign rank
                    top_ranks.append(item)  # Add to final list
                    prev_final = item['final']  # Update previous final score
                    count += 1

                    # Stop when the last assigned rank exceeds 10, while including ties
                    if rank >= 10 and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                        break
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':top_ranks},status_code=status.HTTP_200_OK,template_name='rank_reg_pg_print_top10.html')
                # return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':student_list},status_code=status.HTTP_200_OK,template_name='rank_reg_pg_print_top10.html')
            else:
                return format_response(
                    False,
                    RES_NOT_PUBLISH_MSG,
                    data={},
                    status_code=status.HTTP_201_CREATED,
                    template_name='rank_generate_top10.html'
                )
        except Exception as e: 
                    
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate_top10.html')

class ProvisionalRankViewTop10(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type) 
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='provisionalranklisttop10.html')
        except Exception as e: 
                    
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='provisionalranklisttop10.html')

    def post(self, request):
        try:
            user = request.user
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype'] 
            pgm=request.data['prgm_id']
            pgmgrp=request.data['prgmgrp']
            rank_limit=request.data['rank']
            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).exists()
            
            if rslt_pblish:
                flag = 1
                provisionalranklist(exam_id,prgm_id,scheme_id,sem_id,pgmtype,pgm,user)
                pro_rank_lis = ProvisionalRankList.objects.filter(prov_rank_gen__exam_id=exam_id, status_id=ACTIVE_STATE)
                
                
                ranklist=[]
                for i in pro_rank_lis:
                    if prgm_id in ['77','78','358','71','72','73','74']:
                        student = User.objects.filter(username = i.candidate_code).first()
                        studname = f'{student.first_name} {student.last_name}'
                        userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                        profle = base64.b64decode(userprofile.profile_pic)
                        image_url = base64.b64encode(profle).decode()
                        final = f'{i.earned_total}/{i.agg_total}'
                        
                        ranklist.append({
                            'candidateCode': i.candidate_code,
                            'studentFullName': studname,
                            'studentImage': image_url ,
                            # 'rank': i.rank,
                            'markDetails': i.earned_total,
                            'agrTotal': i.agg_total,
                            'final':final
                        })
                    else:
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i.candidate_code
                        stusem=StudentSemester.objects.filter(
                            student_details__candidate_code=i.candidate_code
                        ).first()
                        pgmid = stusem.colg_batch_prgm_sem.prgm_semester.programme.id
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i.candidate_code)

                    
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
                            data=response.json() 
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i.earned_total}/{i.agg_total}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i.earned_total}/{i.agg_total}'
                                
                            student = User.objects.filter(username = i.candidate_code).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()
                            ranklist.append({
                                'candidateCode': i.candidate_code,
                                'studentFullName': studname,
                                'studentImage': image_url ,
                                # 'rank': i.rank,
                                'markDetails': i.earned_total,
                                'agrTotal': i.agg_total,
                                'final':final
                            })
                            
                            
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                    ranklist.sort(key=lambda x: x['final'], reverse=True)
                    top_ranks = []  # Stores students up to rank 3 (including ties)
                    rank = 0  # Current rank position
                    prev_final = None  # Track previous 'final' score
                    count = 0  # Count of students added

                    for idx, item in enumerate(ranklist):
                        # Update rank only if 'final' score is different from previous
                        if item['final'] != prev_final:
                            rank += 1
                        
                        item['rank'] = rank  # Assign rank
                        top_ranks.append(item)  # Add to final list
                        prev_final = item['final']  # Update previous final score
                        count += 1

                        # Stop when the last assigned rank exceeds 10, while including ties
                        if rank >= 10 and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                            break
                        
                    
            else:
                ranklist = []
                flag=0 
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'ranklist':top_ranks,'flag':flag},
            status_code=status.HTTP_200_OK,
            template_name="provisionalranklist.html"
            )

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='provisionalranklist.html')




class ProvisionalRankView(ListAPIView):

    def get(self,request):
        try:
            staffbase=StaffBase.objects.filter(user=request.user).first()           
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[subsect.sub_section  for  subsect in staffsection]
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prgm_type=[]
            for subsectprg in subsectionprg:
                if subsectprg.programme.programme_type not in prgm_type:
                    prgm_type.append(subsectprg.programme.programme_type) 
            prg_type_ser=ProgrammeTypeMasterSerializer(prgm_type,many=True)
            return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"prg_type_ser":prg_type_ser.data},status_code=status.HTTP_200_OK,template_name='provisionalranklist.html')
        except Exception as e: 
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='provisionalranklist.html')
        
    def post(self, request):
        try:
            user = request.user
            jsondata=request.data
            exam_id=request.data['exam_id']
            prgm_id=request.data['prgm_id']
            scheme_id=request.data['scheme_id']
            sem_id=request.data['semester_id']
            pgmtype=request.data['pgmtype'] 
            pgm=request.data['prgm_id']
            pgmgrp=request.data['prgmgrp']
            rank_limit=request.data['rank']
            rslt_pblish = ResultGenerationStatus.objects.filter(
                exam_id=request.data['exam_id'],status_id=RESULT_GENERATED
            ).exists()

            if rslt_pblish:
                flag = 1
                provisionalranklist(exam_id,prgm_id,scheme_id,sem_id,pgmtype,pgm,user)
                pro_rank_lis = ProvisionalRankList.objects.filter(prov_rank_gen__exam_id=exam_id, status_id=ACTIVE_STATE)
                # pro_rank_lis = (
                #     ProvisionalRankList.objects
                #     .annotate(rank_int=Cast('rank', IntegerField()))
                #     .filter(prov_rank_gen__exam_id=exam_id, status_id=ACTIVE_STATE, rank_int__range=(1, rank_limit))
                #     .order_by('rank_int'))
                ranklist=[]
                for i in pro_rank_lis:
                    if prgm_id in ['77','78','358','71','72','73','74']:
                        student = User.objects.filter(username = i.candidate_code).first()
                        studname = f'{student.first_name} {student.last_name}'
                        userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                        profle = base64.b64decode(userprofile.profile_pic)
                        image_url = base64.b64encode(profle).decode()
                        final = f'{i.earned_total}/{i.agg_total}'
                        ranklist.append({
                            'candidateCode': i.candidate_code,
                            'studentFullName': studname,
                            'studentImage': image_url ,
                            # 'rank': i.rank,
                            'markDetails': i.earned_total,
                            'agrTotal': i.agg_total,
                            'final':final
                        })
                    else:
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i.candidate_code
                        stusem=StudentSemester.objects.filter(
                            student_details__candidate_code=i.candidate_code
                        ).first()
                        pgmid = stusem.colg_batch_prgm_sem.prgm_semester.programme.id
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i.candidate_code)

                    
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
                            data=response.json() 
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i.earned_total}/{i.agg_total}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i.earned_total}/{i.agg_total}'
                                
                            student = User.objects.filter(username = i.candidate_code).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()
                            ranklist.append({
                                'candidateCode': i.candidate_code,
                                'studentFullName': studname,
                                'studentImage': image_url ,
                                # 'rank': i.rank,
                                'markDetails': i.earned_total,
                                'agrTotal': i.agg_total,
                                'final':final
                            })
                            ranklist.sort(key=lambda x: x['final'], reverse=True)
                            # for idx, item in enumerate(ranklist[:3], start=1):
                            #     item['rank'] = idx

                            top_ranks = []  # Stores students up to rank 3 (including ties)
                            rank = 0  # Current rank position
                            prev_final = None  # Track previous 'final' score
                            count = 0  # Count of students added

                            for idx, item in enumerate(ranklist):
                                # Update rank only if 'final' score is different from previous
                                if item['final'] != prev_final:
                                    rank += 1
                                
                                item['rank'] = rank  # Assign rank
                                top_ranks.append(item)  # Add to final list
                                prev_final = item['final']  # Update previous final score
                                count += 1

                                # Stop when the last assigned rank exceeds 3, while including ties
                                if rank >= 3 and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                                    break
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


                    
                   
            else:
                ranklist = []
                flag=0 
            return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'ranklist':top_ranks,'flag':flag},
            status_code=status.HTTP_200_OK,
            template_name="provisionalranklist.html"
            )

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='provisionalranklist.html')


class ProvisionalRankListPrint(ListAPIView):

    def post(self, request):
           
            try:
                jsondata=request.data
                exam_id=request.data['exam_id']
                prgm_id=request.data['prgm_id']
                scheme_id=request.data['scheme_id']
                sem_id=request.data['semester_id']
                pgmtype=request.data['pgmtype']
                pgm=request.data['prgm_id']
                rank_limit=request.data['rank']
                pgmgrp=request.data['prgmgrp']
                pro_rank_lis = ProvisionalRankList.objects.filter(prov_rank_gen__exam_id=exam_id, status_id=ACTIVE_STATE)
                exam = Examination.objects.filter(id=exam_id).first()
                prg = Programme.objects.filter(id = prgm_id).first()
                ranklist=[]
                for i in pro_rank_lis:
                    if prgm_id in ['77','78','358','71','72','73','74']:
                        student = User.objects.filter(username = i.candidate_code).first()
                        studname = f'{student.first_name} {student.last_name}'
                        userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                        profle = base64.b64decode(userprofile.profile_pic)
                        image_url = base64.b64encode(profle).decode()
                        final = f'{i.earned_total}/{i.agg_total}'
                        user_address = UserAddress.objects.filter(user_profile__user__username = i.candidate_code).first()
                        clg_code = i.candidate_code[5:8]
                        clg = AffiliatedCollege.objects.filter(code = clg_code).first()
                        student = User.objects.filter(username = i.candidate_code).first()
                        studname = f'{student.first_name} {student.last_name}'
                        userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                        profle = base64.b64decode(userprofile.profile_pic)
                        image_url = base64.b64encode(profle).decode()

                        ranklist.append(
                            {
                                'exam_name': exam.title,
                                'exam_month': exam.month,
                                'exam_year': exam.year,
                                "pgm":pgm,
                                # 'rank': i.rank,
                                "pgmtype":pgmtype,
                                "pgmgrp":pgmgrp,
                                'programme': prg.title,
                                'candidate_code': i.candidate_code,
                                'student_image' : image_url,
                                'student_full_name': studname,
                                'address_line_1': user_address.address_line_1,
                                'address_line_2': user_address.address_line_2,
                                'address_line_3': user_address.address_line_3,
                                'zip_code': user_address.zip_code,
                                'district': user_address.district.title,       
                                'mark_details': i.earned_total,
                                'agr_total': i.agg_total,
                                'college_name': clg.name,
                                'college_code': clg_code , 
                                'class':i.final_class,
                                'final':final
                            })
                    else:
                    
                        user=request.user
                        userid=user.id
                        request.data['candidate_code']=i.candidate_code
                        request.data['prgm']=prgm_id
                        # other_api_url = 'http://erp:8889/certificates/sigle-student-consolidated/'+str(i.candidate_code)
                        other_api_url = 'http://10.20.20.105/certificates/sigle-student-consolidated/'+str(i.candidate_code)

                    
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
                            data=response.json()
                            grade = None
                            if pgmtype == '8' and pgmgrp == '4' and pgm == '94': #MPES 
                                final = data[0]['sgpaList']['cgpa']
                                grade = finalMpesGrade(final)
                            elif pgmtype == '7' and pgmgrp == '3': #Newgen UG
                                final = data[0]['consolgradecard']['ccpas']
                            # elif pgmtype == '7' and pgmgrp == '4': #Newgen PG
                            #     final = f'{i.earned_total}/{i.agg_total}'
                            # elif pgmtype == '8' and pgmgrp == '3' and (pgm in ['11','12','13']): #Btech
                            #     final = data[0]['consolgradecard']['ccpa']
                            # elif pgmtype == '5':
                            #     final = data[0]['consolgradecard']['ccpa']
                            else:
                                final = f'{i.earned_total}/{i.agg_total}'
                            user_address = UserAddress.objects.filter(user_profile__user__username = i.candidate_code).first()
                            clg_code = i.candidate_code[5:8]
                            clg = AffiliatedCollege.objects.filter(code = clg_code).first()
                            student = User.objects.filter(username = i.candidate_code).first()
                            studname = f'{student.first_name} {student.last_name}'
                            userprofile = UserProfiles.objects.filter(user__username = i.candidate_code).first()
                            profle = base64.b64decode(userprofile.profile_pic)
                            image_url = base64.b64encode(profle).decode()

                            ranklist.append(
                                {
                                    'exam_name': exam.title,
                                    'exam_month': exam.month,
                                    'exam_year': exam.year,
                                    "pgmtype":pgmtype,
                                    "pgmgrp":pgmgrp,
                                    "pgm":pgm,
                                    # 'rank': i.rank,
                                    'programme': prg.title,
                                    'candidate_code': i.candidate_code,
                                    'student_image' : image_url,
                                    'student_full_name': studname,
                                    'address_line_1': user_address.address_line_1,
                                    'address_line_2': user_address.address_line_2,
                                    'address_line_3': user_address.address_line_3,
                                    'zip_code': user_address.zip_code,
                                    'district': user_address.district.title,       
                                    'mark_details': i.earned_total,
                                    'agr_total': i.agg_total,
                                    'college_name': clg.name,
                                    'college_code': clg_code , 
                                    'class':grade if grade is not None else i.final_class,
                                    'final':final
                                })
                            
                        except requests.exceptions.RequestException as e:
                            logger.error(e, exc_info=True)
                            print(f'Request error: {e}')
                            return Response({'error': 'Unable to make the API request'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

                ranklist.sort(key=lambda x: x['final'], reverse=True)
                top_ranks = []  # Stores students up to rank 3 (including ties)
                rank = 0  # Current rank position
                prev_final = None  # Track previous 'final' score
                count = 0  # Count of students added
                for idx, item in enumerate(ranklist):
                    # Update rank only if 'final' score is different from previous
                    if item['final'] != prev_final:
                        rank += 1
                    
                    item['rank'] = rank  # Assign rank
                    top_ranks.append(item)  # Add to final list
                    prev_final = item['final']  # Update previous final score
                    count += 1

                    # Stop when the last assigned rank exceeds rank limit, while including ties
                    if rank >= int(rank_limit) and (idx + 1 < len(ranklist) and ranklist[idx + 1]['final'] != prev_final):
                        break   
                currentdate = datetime.now().strftime("%d/%m/%Y")
                return format_response(True,MOD_EFFECT_SUCCESS_MSG,data={"startdate": currentdate,'ranklist':top_ranks},status_code=status.HTTP_200_OK,template_name='provisional_ranklist_print.html')
               
            except Exception as e: 
                         
                return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='rank_generate.html')


def provisionalranklist(exam_id,prgm_id,scheme_id,sem_id,pgmtype,pgm,user):
    
    prov_rank_generated = ProvisionalRankGenerateStatus.objects.filter(exam_id = exam_id ,status_id = PROVISIONAL_RANK_LIST_GENERATED).exists()

    if prov_rank_generated:
        pass
    else:
        with transaction.atomic():
            
            schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()              
            examObj=Examination.objects.filter(id=exam_id).first()
            
            if examObj.code[:3] in ['595','600','607']:
                pgmid = [77,78,358]
                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id__in=pgmid,scheme=scheme_id
                                                                  ).select_related('syllabus__programme').all()
                month_year = ExamSerializermonthyear(examObj).data
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id__in=pgmid,prgm_semester__programme__id__in=pgmid,prgm_semester__semester__id=sem_id
                                                                                 ).select_related('college_batch_prgm__batch__academic_year','college_batch_prgm__college_programm__programme','prgm_semester__programme','prgm_semester__semester'
                                                                                 ).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                student_list=[] 
                student_details_list = []
                stud_sem_exam_reg_list = []

                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                

                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                
                readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                readmitted_studlist = [i for i in readmitted_stud]
                
                # modmark = StudentModerationMark.objects.filter(
                #             digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                #             ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                #             ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]
                #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                
                candid = int(stud_details_list[0].candidate_code[3:5])
                 #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                if candid < 22:                
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                
                #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                else:
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                        comments = "passedbygracemark"
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                        and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]
                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                exam_reg = ExamRegistration.objects.filter(student_semester_id__in=student_sem_list,status_id=13
                                                        ).distinct('student_semester__student_details')
                
            elif examObj.code[:3] in ['655','656','657','658']:
                pgmid = [71,72,73,74]
                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id__in=pgmid,scheme=scheme_id
                                                                  ).select_related('syllabus__programme').all()
                month_year = ExamSerializermonthyear(examObj).data
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id__in=pgmid,prgm_semester__programme__id__in=pgmid,prgm_semester__semester__id=sem_id
                                                                                 ).select_related('college_batch_prgm__batch__academic_year','college_batch_prgm__college_programm__programme','prgm_semester__programme','prgm_semester__semester'
                                                                                 ).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]
                student_list=[] 
                student_details_list = []
                stud_sem_exam_reg_list = []

                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
                stud_details_list1=[y.student_details.candidate_code for y in stud_sem]
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                

                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                
                readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                readmitted_studlist = [i for i in readmitted_stud]
                
                # modmark = StudentModerationMark.objects.filter(
                #             digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                #             ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                #             ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]
                #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                
                candid = int(stud_details_list[0].candidate_code[3:5])
                 #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                if candid < 22:                
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                
                #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                else:
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                        comments = "passedbygracemark"
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                        and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]

                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                exam_reg = ExamRegistration.objects.filter(student_semester_id__in=student_sem_list,status_id=13
                                                        ).distinct('student_semester__student_details')
            
            else:
                schm_reg_param = UniversityRegulationSchemeProgrammeParams.objects.filter(regulation_scheme_pgm__programme__id=prgm_id,regulation_scheme_pgm__scheme__id=scheme_id,parameter__code='103').first()  
              
                examObj=Examination.objects.filter(id=exam_id).first()
                month_year = ExamSerializermonthyear(examObj).data    
             

                schemesyallabus=SchemeSyllabusYear.objects.filter(syllabus__programme__id=prgm_id,scheme=scheme_id).all()
                admission_year_list=[i.admission_year for i in schemesyallabus]
                exam_adm_year = ExaminationAdmissionYear.objects.filter(exam=exam_id).all()
                exam_adm_year_list=[i.admission_year for i in exam_adm_year]
                colg_batch_prgm_sem=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__batch__academic_year__in=exam_adm_year_list,college_batch_prgm__college_programm__programme__id=prgm_id,prgm_semester__programme__id=prgm_id,prgm_semester__semester__id=sem_id).all()
                colg_batch_prgm_list=[i.id for i in colg_batch_prgm_sem]

                student_list=[]
                student_details_list = []
                stud_sem_exam_reg_list = []

                stud_sem=StudentSemester.objects.filter(colg_batch_prgm_sem__in=colg_batch_prgm_list)
                stud_sem_list=[y.id for y in stud_sem]
                stud_details_list=[y.student_details for y in stud_sem]
            
                suppexmregcrs = ExamRegistrationCourseMapper.objects.filter(
                            student_semester_course__student_semester__student_details__in = stud_details_list ,exam_type_id=3
                            ).select_related('student_semester_course__student_semester__student_details'
                            ).distinct('student_semester_course__student_semester__student_details')
                supply_stud_det =[i.student_semester_course.student_semester.student_details for i in suppexmregcrs]
                
                failedstudents = StudentSemesterCourse.objects.filter(
                    student_semester__student_details__in = stud_details_list,
                    status_id = 49
                    ).distinct('student_semester__student_details')
                failedstudents = [i.student_semester.student_details for i in failedstudents]
                    
                readmitted_students =  ReadmissionStudDetail.objects.filter(stud_detail_id__in = stud_details_list)
                readmitted_stud_list = [i.stud_detail_id for i in readmitted_students]
                readmitted_stud = StudentDetail.objects.filter(comments__istartswith = 're')
                readmitted_studlist = [i for i in readmitted_stud]
                
                # modmark = StudentModerationMark.objects.filter(
                #             digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in = stud_details_list ,
                #             ).select_related('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details'
                #             ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details')
                # mod_mark_stud = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in modmark]
                #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                
                candid = int(stud_details_list[0].candidate_code[3:5])
                 #For 22 admission onwards students who got gracemarks should be taken and before 22 admissions students who got gracemarks should be avoided
                if candid < 22:                
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]
                
                #For 22 admission onwards if the student passes the subject with grace marks such students should be avoided from rank list
                else:
                    grcmarkstudent = StudentGraceMark.objects.filter(
                        digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__in=stud_details_list,
                        comments = "passedbygracemark"
                        ).distinct('digital_false_no__exam_registration_course__student_semester_course__student_semester__student_details__candidate_code')
                    grcmarkstudents = [i.digital_false_no.exam_registration_course.student_semester_course.student_semester.student_details for i in grcmarkstudent]

                student_details_list = [ i for i in stud_details_list if i not in supply_stud_det and i not in failedstudents 
                                        and i not in readmitted_stud_list and i not in readmitted_studlist and i not in grcmarkstudents]
                
                student_sem=StudentSemester.objects.filter(student_details__in=student_details_list)
                student_sem_list=[y.id for y in student_sem]
                
                exam_reg = ExamRegistration.objects.filter(exam_id=exam_id,student_semester_id__in=student_sem_list,status_id=13).all()
            
            stud_sem_exam_reg_list=[j.student_semester for j in exam_reg]
        
            for x in stud_sem_exam_reg_list:
                with_held = WithHeldStudents.objects.filter(exam_registration__student_semester=x,status_id=ACTIVE_STATE).exists()
                if with_held is False:
                    serializer_data =StudentRankSerializer(x).data
                    student_list.append(serializer_data)
            new_student_data = sorted(student_list, key=itemgetter('mark_details'),reverse=True)
            unique_marks = sorted(list({d['mark_details'] for d in new_student_data}),reverse=True)
            rank_postion=1
            student_list=[]
            for unique_mark in unique_marks[:10]:
                for item in new_student_data:
                    if unique_mark==item['mark_details']:
                        final_class = find_class(schm_reg_param.parameter_value,item["mark_details"],pgmtype,pgm) 
                        item.update( {"exam_name":month_year["title"],"exam_code":month_year["code"],"exam_year":month_year["year"],"exam_month":month_year["month"],"agr_total":schm_reg_param.parameter_value,"rank":rank_postion,"class":final_class})
                        student_list.append(item)
                # rank_postion+=1

            prov_rank_gen = ProvisionalRankGenerateStatus.objects.create(
                exam_id = exam_id,
                created_by = user,
                created_on = timezone.now(),
                status_id = PROVISIONAL_RANK_LIST_GENERATED
            )
            for i in student_list:
                user_address = UserAddress.objects.filter(
                    user_profile__user__username = i['candidate_code']
                ).first()
                address = f'{user_address.address_line_1}{user_address.address_line_2}{user_address.address_line_3}{user_address.zip_code}'
                earned_total = int(i['mark_details'] * 100) / 100

                prov_rank_list = ProvisionalRankList.objects.create(
                    prov_rank_gen = prov_rank_gen,
                    candidate_code = i['candidate_code'],
                    # rank = i['rank'],
                    final_class = i['class'],
                    earned_total = i['mark_details'],
                    agg_total = i['agr_total'],
                    created_by = user,
                    created_on = timezone.now(),
                    status_id = ACTIVE_STATE
                )