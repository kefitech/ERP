from rest_framework import status
import math
import json
import re
from rest_framework.response import Response
import requests
from collections import defaultdict
from django.conf import settings
from django.shortcuts import render
from rest_framework.views import APIView  
from util.constants import *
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
    ProgrammeSemester,
    UserProfiles,
    UserAddress,
    StudentBase,
    ReadmissionStudDetail,
    StudentTransferRequest,
    AffiliatedCollege,
    AdmissionYearMaster,
    User,
    ExamRegistration,
    ExamRegistrationPaymentType,
    ExamRegistrationCourseMapper,
    ProgrammeCourseSemester,
    CourseMaster,
    FeeParameters,
    FeeDefinition,
    Examination,
    ExaminationDate,
    Dcbhistory,
    StudentCertificateApplication,
    DigitalFalseNumber



)

from tabulation.rank_register import find_class
from certificates.certificate_utilities import b_tech_class


def get_student_image(studdetails):
        
        
        c_code=studdetails.candidate_code
        # admissionyear=studdetails.admission_year.admission_year
        prgm_code= c_code[0:3]
        admisyr = int(c_code[3:5])
        adyr = AdmissionYearMaster.objects.values('admission_year')
        
        admissionYear = [x['admission_year'] for x in adyr if x['admission_year']%100 == admisyr]
        
        if admissionYear:
            admissionyear = admissionYear[0]
        
        col_code = c_code[5:8]
        try:
            image_url=settings.BASE_FILE_PATH+'media/photo/'+str(admissionyear)+'/'+str(prgm_code)+'/'+str(col_code)+'/'+str(c_code)+'.jpg'
            

            return image_url  
        except:
            return ""


class studenthistory(APIView):
    def get(self, request):                  
        return render(request, 'Studenthistory.html')
            

    def post(self, request):
        try:

            candid=request.data.get('candid')
            studet=StudentDetail.objects.filter(candidate_code=candid,status_id=ACTIVE_STATE).first()
            studname=f'{studet.student.user.first_name} {studet.student.user.last_name}'

            #------------------------->Profile Details Section <------------------------

            studprofile = UserProfiles.objects.filter(user__username=candid)
            DateOB =studprofile[0].date_of_birth
            gender=studprofile[0].gender.name
            emailId=studprofile[0].user.email
            mobileNo=studprofile[0].mobile_number

            col_code = candid[5:8]
            

            userAddressdetails= UserAddress.objects.filter(
                user_profile__id=studprofile[0].id
            ).first()
           
            candPermenent = userAddressdetails.address_line_1
            # candComunication = userAddressdetails[0].address_line_2
            
            StudentbaseObj=StudentBase.objects.filter(
                user__username=candid
            ).first()
            feeConcessionDetails=StudentbaseObj.fee_concession_status

            image=get_student_image(studet)

            #------------------------->Institution Details Section <------------------------

        
            ReadnissionObj=ReadmissionStudDetail.objects.filter(stud_detail_id=studet)
            ReadnissionCount=ReadnissionObj.count()

            studTransferObj=StudentTransferRequest.objects.filter(stud_base=StudentbaseObj)
            studtransferCount=studTransferObj.count()
            if studtransferCount > 0:
                oldcollegeid=studTransferObj[0].par_candidate_code
                old_colg=oldcollegeid[5:8]
                oldInstitutionobj=AffiliatedCollege.objects.filter(code=old_colg).first()
                oldInstitution=oldInstitutionobj.name

            currentInstitutionobj=AffiliatedCollege.objects.filter(code=col_code).first()
            currentInstitution=currentInstitutionobj.name
           
            if ReadnissionCount > 0 :
                ReadnissionBtach = ReadnissionObj[0].colg_batch_program_sem_id.college_batch_prgm.batch.title
                oldScheme = ReadnissionObj[0].old_scheme.name
                NewScheme = ReadnissionObj[0].re_admitted_scheme.name

            
            
            # -------------------DCB Details--------------------------------
            
            
            
            fee_details = []
            nameobj=User.objects.filter(username=str(candid)).first()
                

            firstname=nameobj.first_name
            lastname=nameobj.last_name
            fullname = f"{firstname} {lastname}"
            created=User.objects.filter(username=str(candid)).first()
            examregobj=ExamRegistration.objects.filter(created_by_id=created.id).all()
            
        

            for examreg in examregobj:
                demand=0
                tfee=[]
                pfee=[]
                profee=[]
                tcount = 0
                pcount = 0
                procount = 0
                total_fee=0

                examregid=examreg.id

                fee_consession=StudentBase.objects.filter(user_id=created.id).first().fee_concession_status
                

                paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                if paymentregobj:
                    remitted_date=paymentregobj.created_on
                    remitt_date = remitted_date.replace(tzinfo=None).date()  # Convert to datetime.date

                examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()
                for examregcors in examregcorsobj:
                    studsemobj=examregcors.student_semester_course_id
                    examtype=examregcors.exam_type_id
                    if examtype==1:
                        purpose="Regular"
                    if examtype==2:
                        purpose="improvement"
                    if examtype==3:
                        purpose="supplementary"
                    if examtype==4:
                        purpose="Notional Registration"

                    studsemcorsemobj=StudentSemesterCourse.objects.filter(id=studsemobj).all()
                    
                    for studsemcors in studsemcorsemobj:
                        

                        prgmsemcorsid=studsemcors.prgm_sem_course_id
                
                        prgcorsobj=ProgrammeCourseSemester.objects.filter(id=prgmsemcorsid).first()
            
                        prgsemid=prgcorsobj.programme_semester_id
                        prgsemobj=ProgrammeSemester.objects.filter(id=prgsemid).first()
                        semid=prgsemobj.semester_id
                    
                
                        corsid=prgcorsobj.course_id
                        corstypeid=CourseMaster.objects.filter(id=corsid).first().course_type_id
                        
                                    
                        if corstypeid in(1,2,3,4,5,6,11,12,14,15,16,17,18,19,10,22):
                            tcount=tcount+1
                        
                            fee_parameter = FeeParameters.objects.get(name='Theory per paper')
                            fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                            tfee.append(fee_amount)
                        elif corstypeid in(8,9):
                            pcount=pcount+1
                            fee_parameter = FeeParameters.objects.get(name='Practical per paper')
                            fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                            pfee.append(fee_amount)

                        elif corstypeid==7:
                            procount=procount+1
                            fee_parameter = FeeParameters.objects.get(name='Project/Thesis/Dissertation')
                            fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                            profee.append(fee_amount)

                    

                    total_fee=sum(tfee)+sum(pfee)+sum(profee)
                    

                fee_parameter = FeeParameters.objects.get(name='Mark list')

                marklistfee = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                fee_parameter = FeeParameters.objects.get(name='CV camp')
                campfee = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                fee_parameter = FeeParameters.objects.get(name='Application')

                applicationfee = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount

                examid=ExamRegistration.objects.filter(id=examregid).first().exam_id
                examcode=Examination.objects.filter(id=examid).first().code
                created_onobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                if created_onobj:
                    created_onobj=created_onobj.created_on
                    created_on = created_onobj.replace(tzinfo=None).date()  # Convert to datetime.date
    
                normalstartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=1).first().start_date
                normalenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=1).first().end_date

                finestartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=2).first().start_date
                fineenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=2).first().end_date
                superfinestartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=3).first().start_date
                superfinenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=3).first().end_date
                penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first()
                if penaltystartdate:
                    penaltystartdate = penaltystartdate.start_date
                    penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date

                if created_on>=normalstartdate and created_on<=normalenddate:
                    fine=0
                elif created_on>=finestartdate and created_on<=fineenddate:
                    fee_parameter = FeeParameters.objects.get(name='With fine')
                    fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                elif created_on>=superfinestartdate and created_on<=superfinenddate:
                    fee_parameter = FeeParameters.objects.get(name='With superfine')
                    fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                if penaltystartdate:
                    if created_on>=penaltystartdate and created_on<=penaltyenddate:
                        fee_parameter = FeeParameters.objects.get(name='With penalty')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                else:
                    fee_parameter = FeeParameters.objects.get(name='With penalty')
                    fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                
                
                if fee_consession==False:
                    paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                    if paymentregobj:
                        collection_amnt=paymentregobj.amount_to_paid

                        demand=float(collection_amnt)
                    else:
                        collection_amnt=0
                        demand=total_fee+fine+marklistfee+campfee+applicationfee

                else:
                    

                    examtype=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).first().exam_type_id

                    if examtype==1:
                        created_on=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first().created_on

                        exam_id=ExamRegistration.objects.filter(id=examregid).first().exam_id

                        examreg_id=ExamRegistration.objects.filter(exam_id=exam_id).all()                     
                        demandobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id__in=examreg_id,status_id=SUCCESS_STATE).all()
                        exm_id=[i.id for i in examreg_id]
                        payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candid).first()
                        if payment_date:
                            remitted_date=payment_date.created_on
                            remitt_date = remitted_date.replace(tzinfo=None).date()
                        for i in demandobj:
                            demands=i.amount_to_paid
                            if demands!=0:
                                demand=demands                                                     

                    else:

                        demand=total_fee+fine+marklistfee+campfee+applicationfee 
                    paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                    if paymentregobj:
                        amount1=paymentregobj.amount_to_paid
                        if float(amount1)!=0:
                            collection_amnt=paymentregobj.amount_to_paid
                            demand=collection_amnt
                        else:
                            dcbhistoryobj=Dcbhistory.objects.filter(examreg_id=examregid,status_id=ACTIVE_STATE).first()
                            if dcbhistoryobj:
                                collection_amnt=dcbhistoryobj.amount
                            else:
                                collection_amnt=0

                balance=float(demand)-float(collection_amnt)     
                b_list = {"fullname":fullname,"amnt":float(collection_amnt),"demand":demand,"semester":semid,"examcode":examcode,"purpose":purpose,"remittdate":remitt_date,"balance":balance,"name":1}
                

                fee_details.append(b_list)
         


            # ----------------- Degree Certificate Details ----------------------

            cert_appln = StudentCertificateApplication.objects.filter(
                stud_base__user = nameobj,
                status__id= COMPLETED_STATE,
                degree_cert_type_id = '1'
                )

            applicationNo = '-' 
            applicationDate = '-'
            folio_number = '-'
            date_of_issue = '-'
            duplicate_folio = '-'
            duplicate_date_issue = '-'

            if cert_appln:

                applicationNo = cert_appln[0].application_number
                applicationDate =  cert_appln[0].application_date

                folioNumberfield = cert_appln[0].folio_number

                # Use regex to ignore extra spaces and capture the date at the end
                match = re.search(r"(\S+)\s+(\d{2}/\d{2}/\d{2})$", folioNumberfield)
                if match:
                    folio_number = match.group(1)  # '0824083'
                    date_of_issue = match.group(2)  # '14/11/24'
                    
                

            # check for the case of duplicate degree 

            duplicate_cert_appln = StudentCertificateApplication.objects.filter(
                stud_base__user = nameobj,
                status__id= COMPLETED_STATE,
                degree_cert_type__id__in = ['2','3','4']
                )
            
            if duplicate_cert_appln : 

                
                duplicatefoliofield = duplicate_cert_appln[0].folio_number


                match = re.search(r"(\S+)\s+(\d{2}/\d{2}/\d{2})$", duplicatefoliofield)
                if match:
                    duplicate_folio = match.group(1)  # '0824083'
                    duplicate_date_issue = match.group(2)  # '14/11/24'
                   
                






            #------------------------->Academic Details Section <------------------------
                        
            #Taking semester details examcode etc for comparing i.e for the outer loop to loop through semesters
            sgpa=SGPA.objects.filter( 
                student_semester__student_details__candidate_code=candid,  
            ).order_by('student_semester','exam_reg')
            sem_exam_details=AllSemSGPASerializer(sgpa,many=True).data
            digino = DigitalFalseNumber.objects.filter(
                exam_registration_course__student_semester_course__student_semester__student_details__candidate_code=candid
            ).values_list("id",flat=True)
            #To take data of the entire courses to display in student exam details
            gce=GradeCardExtention.objects.filter(
                student_semester_course__student_semester__student_details__candidate_code=candid,
                digital_false_no_id__in = digino
            ).order_by('student_semester_course__prgm_sem_course__course__code','student_semester_course__student_semester')
            
            markdetails=MarkGradeSerializers(gce,many=True).data
            con_mark_det=[]

            #Checking whether the student is lateral entry
            stud_sem_list = [i.student_semester.colg_batch_prgm_sem.prgm_semester.semester.title for i in sgpa]
            lateral_entry = False
            if not ('1' in stud_sem_list and '2' in stud_sem_list):
                lateral_entry = True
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
            if lateral_entry:  
                pgm_sem_lis = [i for i in pgm_sem_lis if i not in ['1', '2']]  #1st and 2nd semester is not required for lateral entry students
            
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


            data= {

                    'studname':studname,
                    'DateOfBirth' : DateOB,
                    'CandidateCode' : candid,
                    'gender' : gender,
                    'emailId' : emailId,
                    'mobile' : mobileNo,
                    'Relegion' : "-",
                    "Caste" : "-",
                    'studentImage' : image,
                    'StudentAddress' : candPermenent,
                    'FeeConcession' : feeConcessionDetails,
                    'MigrationDetails' : '-',
                    'CurrentInstituton' : currentInstitution,
                    'TransferCount' : studtransferCount,
                    'ReadmissionCount' : ReadnissionCount,
                    'OldColg': oldInstitution if studtransferCount > 0 else '-',
                    'NewColg' : currentInstitution if studtransferCount > 0 else '-',
                    'whetherReadmitted' : 'Yes' if  ReadnissionCount > 0 else 'No',
                    'ReadmittedBatch' : ReadnissionBtach if  ReadnissionCount > 0 else '-',
                    'SchemeChanged' : 'Yes' if  ReadnissionCount > 0 else 'No',
                    'oldScheme': oldScheme if  ReadnissionCount > 0 else '-',
                    'NewScheme' : NewScheme if  ReadnissionCount > 0 else '-',

                    'course':course,
                    'semdetails':sem_exam_details,
                    'markdetails':markdetails, 
                    'conmarkdet':con_mark_det,
                    'totalmark':sgpamark,
                    'secmark':sec_mark,
                    'cgpa':finalcgpa,
                    'mrkclass':cls,
                    'perc':percent ,

                    
                    'feeDetails': fee_details,
                    'applicationNo': applicationNo if applicationNo is not None and cert_appln is not None else '-',
                    'applicationDate': applicationDate if cert_appln is not None else None,
                    'folioNumber': folio_number if cert_appln is not None else None,
                    'dateOfIssue': date_of_issue if cert_appln is not None else None,
                    'duplicateAppln': 'YES' if duplicate_cert_appln else 'NO',
                    'duplicatefolio': duplicate_folio if duplicate_cert_appln else '-',
                    'duplicateDateissue': duplicate_date_issue if duplicate_cert_appln else '-',
                

                    
                }
            
            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data = data,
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
  

