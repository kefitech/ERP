import datetime
import json
import logging
import traceback
from datetime import datetime
from re import template
from datetime import timedelta


import cryptography
from django.contrib import auth, messages
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F, Q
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
from river.utils.exceptions import RiverException
from simple_history.utils import (
    bulk_create_with_history,
    bulk_update_with_history,
)

from util.constants import *
from util.models import *
from util.pagination import *
from util.serializers import *

from .serializers import *
class Demandcost(ListAPIView):

    def get(self, request):
        try:

            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={
                   
                },
                status_code=status.HTTP_200_OK,
                template_name="dcb.html",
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
    def post(self, request):
        try:
            
            
            examcode = request.POST.get("examcode")
            
        
            candidatecode = request.POST.get("candcode")
            
            collegecode= request.POST.get("collegecode")
            
            total_amount = 0
            total_balance = 0
            fee_details = []
            if candidatecode:
                nameobj=User.objects.filter(username=str(candidatecode)).first()
                

                firstname=nameobj.first_name
                lastname=nameobj.last_name
                fullname = f"{firstname} {lastname}"
                created=User.objects.filter(username=str(candidatecode)).first()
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
                    penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().start_date
                    penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date
                    if created_on>=normalstartdate and created_on<=normalenddate:
                        fine=0
                    elif created_on>=finestartdate and created_on<=fineenddate:
                        fee_parameter = FeeParameters.objects.get(name='With fine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=superfinestartdate and created_on<=superfinenddate:
                        fee_parameter = FeeParameters.objects.get(name='With superfine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=penaltystartdate and created_on<=penaltyenddate:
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
                            payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candidatecode).first()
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
            
            elif examcode is not None and collegecode == '':

                examobj=Examination.objects.filter(code=str(examcode)).first()
                examregobj=ExamRegistration.objects.filter(exam_id=examobj.id).all()
                for examreg in examregobj:
                    demand=0

                    tfee=[]
                    pfee=[]
                    profee=[]

                    examregid=examreg.id
                    candid=ExamRegistration.objects.filter(id=examregid).first().created_by_id
                    candicode=User.objects.filter(id=candid).first().username
                    firstname=User.objects.filter(id=candid).first().first_name
                    lastname=User.objects.filter(id=candid).first().last_name

                    fullname = f"{firstname} {lastname}"
                    created_id=User.objects.filter(username=str(candicode)).first().id


                    fee_consession=StudentBase.objects.filter(user_id=created_id).first().fee_concession_status
                    

                    paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                    if paymentregobj:
                        remitted_date=paymentregobj.created_on
                    
                        
                        remitt_date = remitted_date.replace(tzinfo=None).date()  # Convert to datetime.date
                    
                    examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()
                    for examregcors in examregcorsobj:

                        studsemobj=examregcors.student_semester_course_id
                        examtype=examregcors.exam_type_id
                                          
                                        
                        studsemcorsemobj=StudentSemesterCourse.objects.filter(id=studsemobj).all()
                        for studsemcorsem in studsemcorsemobj:
                            prgmsemcorsid=studsemcorsem.prgm_sem_course_id
                            prgcorsobj=ProgrammeCourseSemester.objects.filter(id=prgmsemcorsid).first()

                
                            prgsemid=prgcorsobj.programme_semester_id
                            prgsemobj=ProgrammeSemester.objects.filter(id=prgsemid).first()
                        
                    



                            corsid=prgcorsobj.course_id
                            corstypeid=CourseMaster.objects.filter(id=corsid).first().course_type_id
                            if corstypeid in (1,2,3,4,5,6,11,12,14,15,16,17,18,19,10):
                                fee_parameter = FeeParameters.objects.get(name='Theory per paper')
                                fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                tfee.append(fee_amount)
                            elif corstypeid in(8,9):
                                fee_parameter = FeeParameters.objects.get(name='Practical per paper')
                                fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                pfee.append(fee_amount)
                            elif corstypeid==7:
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
                    penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().start_date
                    penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date
                    if created_on>=normalstartdate and created_on<=normalenddate:
                        fine=0
                    elif created_on>=finestartdate and created_on<=fineenddate:
                        fee_parameter = FeeParameters.objects.get(name='With fine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=superfinestartdate and created_on<=superfinenddate:
                        fee_parameter = FeeParameters.objects.get(name='With superfine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=penaltystartdate and created_on<=penaltyenddate:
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
                            payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candicode).first()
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
                            if float(amount1)!=0.00:
                                collection_amnt=paymentregobj.amount_to_paid
                                demand=collection_amnt
                            else:
                                dcbhistoryobj=Dcbhistory.objects.filter(examreg_id=examregid,status_id=ACTIVE_STATE).first()
                                if dcbhistoryobj:
                                    collection_amnt=dcbhistoryobj.amount
                                else:
                                    collection_amnt=0

                    balance=float(demand)-float(collection_amnt)
                    total_amount += float(collection_amnt)
                    total_balance += balance   
                    b_list = {"fullname":fullname,"amnt":float(collection_amnt),"demand":demand,"candidatecode":candicode,"balance":balance,"remittdate":remitt_date,"name":2}


                    fee_details.append(b_list)

            elif collegecode and examcode:
                exam_id=Examination.objects.filter(code=str(examcode)).first()

                collobj=AffiliatedCollege.objects.filter(code=str(collegecode)).first()
                colldeptobj=CollegeDepartment.objects.filter(college_id=collobj.id).all()

                for colldept in colldeptobj:
                    collprgmobj=CollegeProgramme.objects.filter(college_department_id=colldept.id).all()
                    for collgprgm in collprgmobj:
                        collegebatchobj=CollegeBatchProgramme.objects.filter(college_programm_id=collgprgm.id).all()
                        for collegebatch in collegebatchobj:
                            collbatchsemobj=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm_id=collegebatch.id).all()
                            for collbatchsem in collbatchsemobj:
                                studsemobj=StudentSemester.objects.filter(colg_batch_prgm_sem_id=collbatchsem.id).all()
                                
                                for studsem in studsemobj:
                                    examregobj=ExamRegistration.objects.filter(student_semester_id=studsem.id,exam_id=exam_id).all()
                                    total_paid=[]
                                    for examreg in examregobj:
                                        demand=0

                                        tfee=[]
                                        pfee=[]
                                        profee=[]

                                        examregid=examreg.id
                                        candid=ExamRegistration.objects.filter(id=examregid).first().created_by_id
                                        candicode=User.objects.filter(id=candid).first().username
                                        firstname=User.objects.filter(id=candid).first().first_name
                                        lastname=User.objects.filter(id=candid).first().last_name

                                        fullname = f"{firstname} {lastname}"
                                        created_id=User.objects.filter(username=str(candicode)).first().id

                                        fee_consession=StudentBase.objects.filter(user_id=created_id).first().fee_concession_status

                                            
                                        paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                                        if paymentregobj:
                                            remitted_date=paymentregobj.created_on
                                            remitt_date = remitted_date.replace(tzinfo=None).date() 
                                        examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()
                                        for examregcors in examregcorsobj:

                                            studsemobj=examregcors.student_semester_course_id
                                            examtype=examregcors.exam_type_id
                                          
                                        
                                            studsemcorsemobj=StudentSemesterCourse.objects.filter(id=studsemobj).all()
                                            for studsemcorsem in studsemcorsemobj:
                                                prgmsemcorsid=studsemcorsem.prgm_sem_course_id
                                                prgcorsobj=ProgrammeCourseSemester.objects.filter(id=prgmsemcorsid).first()

                
                                                prgsemid=prgcorsobj.programme_semester_id
                                                prgsemobj=ProgrammeSemester.objects.filter(id=prgsemid).first()
                                                semid=prgsemobj.semester_id
                    



                                                corsid=prgcorsobj.course_id
                                                corstypeid=CourseMaster.objects.filter(id=corsid).first().course_type_id
                                                if corstypeid in (1,2,3,4,5,6,11,12,14,15,16,17,18,19,10):
                                                    fee_parameter = FeeParameters.objects.get(name='Theory per paper')
                                                    fee_def = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                                    if fee_def:
                                                        fee_amount = fee_def.amount
                                                        tfee.append(fee_amount)
                                                elif corstypeid in(8,9):
                                                    fee_parameter = FeeParameters.objects.get(name='Practical per paper')
                                                    fee_def = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                                    if fee_def:   
                                                        pfee.append(fee_def.amount)
                                                elif corstypeid==7:
                                                    fee_parameter = FeeParameters.objects.get(name='Project/Thesis/Dissertation')
                                                    fee_def = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                                    if fee_def:
                                                        profee.append(fee_def.amount)
                                            total_fee=sum(tfee)+sum(pfee)+sum(profee)
                                        fee_parameter = FeeParameters.objects.get(name='Mark list')
                                        marklist_fee = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                        if marklist_fee:
                                            marklistfee = marklist_fee.amount
                                        fee_parameter = FeeParameters.objects.get(name='CV camp')
                                        camp_fee = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                        if camp_fee:
                                            campfee = camp_fee.amount
                                        fee_parameter = FeeParameters.objects.get(name='Application')

                                        application_fee = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                        if application_fee:
                                            applicationfee = application_fee.amount
                                        examid=ExamRegistration.objects.filter(id=examregid).first().exam_id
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
                                        penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().start_date
                                        penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date
                                        if created_on>=normalstartdate and created_on<=normalenddate:
                                            fine=0
                                        elif created_on>=finestartdate and created_on<=fineenddate:
                                            fee_parameter = FeeParameters.objects.get(name='With fine')
                                            fine_def= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                            if fine_def:
                                                fine = fine_def.amount
                                        elif created_on>=superfinestartdate and created_on<=superfinenddate:
                                            fee_parameter = FeeParameters.objects.get(name='With superfine')
                                            fine_def= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                            if fine_def:
                                                fine = fine_def.amount
                                        elif created_on>=penaltystartdate and created_on<=penaltyenddate:
                                            fee_parameter = FeeParameters.objects.get(name='With penalty')
                                            fine_def= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                            if fine_def:
                                                fine = fine_def.amount
                                        else:
                                            fee_parameter = FeeParameters.objects.get(name='With penalty')
                                            fine_def= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first()
                                            if fine_def:
                                                fine = fine_def.amount
                                        
                    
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
                                                pyt_type=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()

                                                if pyt_type:
                                                    created_on = pyt_type.created_on
                                                    exam_id=ExamRegistration.objects.filter(id=examregid).first().exam_id
                                                    examreg_id=ExamRegistration.objects.filter(exam_id=exam_id).all()
                                                    demandobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id__in=examreg_id,status_id=SUCCESS_STATE).all()
                                                    exm_id=[i.id for i in examreg_id]
                                                    payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candicode).first()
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
                                                if float(amount1)!=0.00:
                                                   collection_amnt=paymentregobj.amount_to_paid
                                                   demand=collection_amnt
                                                else:
                                                    dcbhistoryobj=Dcbhistory.objects.filter(examreg_id=examregid,status_id=ACTIVE_STATE).first()
                                                    if dcbhistoryobj:
                                                        collection_amnt=dcbhistoryobj.amount
                                                    else:
                                                        collection_amnt=0
                                        
                                        balance=float(demand)-float(collection_amnt)
                                        total_amount += float(collection_amnt)
                                        total_balance += balance   
                                        b_list = {"fullname":fullname,"amnt":float(collection_amnt),"demand":demand,"candidatecode":candicode,"balance":balance,"remittdate":remitt_date,"name":3,}
                    

                                        fee_details.append(b_list)

            else:
                print("No Credential is Passed")
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data={"fee_details":fee_details,
                      "total_amount": total_amount,
                      "total_balance": total_balance, 
                        
                },
                status_code=status.HTTP_200_OK,
                template_name='dcb.html',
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
        
class OpTicket(APIView):
    def post(self, request):
        try:
            opnumber = request.data.get("opnumber")
            examcode= request.data.get("exmcode")
            created_by = request.user
            
            examid=Examination.objects.filter(code=str(examcode)).first().id
            kucashobj= kucash_receipt_master.objects.filter(rcpt_num=str(opnumber)).first()
            

            candidatecode=kucashobj.candidate_code
            amount=kucashobj.amount

            created_by_id=User.objects.filter(username=str(candidatecode)).first().id
            examregid=ExamRegistration.objects.filter(created_by_id=created_by_id,exam_id=examid).first().id
            kucashobj.exam_registration_id=examregid
            kucashobj.save()




            dcbhistoryobj=Dcbhistory(created_by=created_by,candidate_code=candidatecode,examreg_id=examregid,amount=amount,status_id=ACTIVE_STATE,opnumber=opnumber)
            dcbhistoryobj.save()
            return format_response(
                True,
                OPDETAIL_MSG,
                data={"message"},
                status_code=status.HTTP_200_OK,
                template_name='dcb.html'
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
class BulkOpTicket(APIView):
    def post(self, request):
        try:
            opnumber = request.POST.get("opnumber")
            candidatecode = request.POST.get("candi")
            amount = request.POST.get("amounts")
            examcode = request.POST.get("examcode")

            created_by = request.user
            
            exam_id=Examination.objects.filter(code=str(examcode)).first().id
            created=User.objects.filter(username=str(candidatecode)).first().id
            examreg_id=ExamRegistration.objects.filter(exam_id=exam_id,created_by_id=created).id
            dcbhistoryobj=Dcbhistory(created_by=created_by,candidate_code=candidatecode,examreg_id=examreg_id,amount=amount,status_id=ACTIVE_STATE)
            dcbhistoryobj.save()
            return format_response(
                True,
                OPDETAIL_MSG,
                data={"message"},
                status_code=status.HTTP_200_OK,
                template_name='dcb.html'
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
class DemandcostPrint(ListAPIView):

    
    def post(self, request):
        try:
            
            
            
            candidatecode=request.data.get('candcode')

            
            
            fee_details = []
            if candidatecode:
                nameobj=User.objects.filter(username=str(candidatecode)).first()

                firstname=nameobj.first_name
                lastname=nameobj.last_name
                fullname = f"{firstname} {lastname}"
                created=User.objects.filter(username=str(candidatecode)).first()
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
                                     
                            if corstypeid in(1,2,3,4,5,6,11,12,14,15,16,17,18,19,10):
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
                    penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().start_date
                    penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date
                    if created_on>=normalstartdate and created_on<=normalenddate:
                        fine=0
                    elif created_on>=finestartdate and created_on<=fineenddate:
                        fee_parameter = FeeParameters.objects.get(name='With fine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=superfinestartdate and created_on<=superfinenddate:
                        fee_parameter = FeeParameters.objects.get(name='With superfine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=penaltystartdate and created_on<=penaltyenddate:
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
                            payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candidatecode).first()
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
                            if float(amount1)!=0.00:
                                collection_amnt=paymentregobj.amount_to_paid
                                demand=collection_amnt
                            else:
                                dcbhistoryobj=Dcbhistory.objects.filter(examreg_id=examregid,status_id=ACTIVE_STATE).first()
                                if dcbhistoryobj:
                                    collection_amnt=dcbhistoryobj.amount
                                else:
                                    collection_amnt=0
                    balance=float(demand)-float(collection_amnt)     
                    b_list = {"fullname":fullname,"amnt":float(collection_amnt),"demand":demand,"semester":semid,"purpose":purpose,"remittdate":remitt_date,"balance":balance,"name":1}
                    


                    fee_details.append(b_list)
            # return Response(data={"fee_details":fee_details}, status=status.HTTP_200_OK, template_name='dcb_print.html',)
            
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data={"fee_details":fee_details},
                status_code=status.HTTP_200_OK,
                template_name='dcb_print.html'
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
class Demandcostsecprint(ListAPIView):

   
    def post(self, request):
        try:
            
            
            examcode = request.data.get("examcode")
            
        
           
            
            collegecode= request.data.get("collegecode")
            
            total_amount = 0
            total_balance = 0
            fee_details = []
           
            
            if examcode is not None and collegecode == '':
                examobj=Examination.objects.filter(code=str(examcode)).first()
                examregobj=ExamRegistration.objects.filter(exam_id=examobj.id).all()
                for examreg in examregobj:
                    demand=0

                    tfee=[]
                    pfee=[]
                    profee=[]

                    examregid=examreg.id
                    candid=ExamRegistration.objects.filter(id=examregid).first().created_by_id
                    candicode=User.objects.filter(id=candid).first().username
                    firstname=User.objects.filter(id=candid).first().first_name
                    lastname=User.objects.filter(id=candid).first().last_name

                    fullname = f"{firstname} {lastname}"
                    created_id=User.objects.filter(username=str(candicode)).first().id


                    fee_consession=StudentBase.objects.filter(user_id=created_id).first().fee_concession_status

                    paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                    if paymentregobj:
                        remitted_date=paymentregobj.created_on
                        remitt_date = remitted_date.replace(tzinfo=None).date()  # Convert to datetime.date

                    examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()
                    for examregcors in examregcorsobj:

                        studsemobj=examregcors.student_semester_course_id
                        examtype=examregcors.exam_type_id
                                          
                                        
                        studsemcorsemobj=StudentSemesterCourse.objects.filter(id=studsemobj).all()
                        for studsemcorsem in studsemcorsemobj:
                            prgmsemcorsid=studsemcorsem.prgm_sem_course_id
                            prgcorsobj=ProgrammeCourseSemester.objects.filter(id=prgmsemcorsid).first()

                
                            prgsemid=prgcorsobj.programme_semester_id
                            prgsemobj=ProgrammeSemester.objects.filter(id=prgsemid).first()
                        
                    



                            corsid=prgcorsobj.course_id
                            corstypeid=CourseMaster.objects.filter(id=corsid).first().course_type_id
                            if corstypeid in (1,2,3,4,5,6,11,12,14,15,16,17,18,19,10):
                                fee_parameter = FeeParameters.objects.get(name='Theory per paper')
                                fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                tfee.append(fee_amount)
                            elif corstypeid in(8,9):
                                fee_parameter = FeeParameters.objects.get(name='Practical per paper')
                                fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                pfee.append(fee_amount)
                            elif corstypeid==7:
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
                    penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().start_date
                    penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date
                    if created_on>=normalstartdate and created_on<=normalenddate:
                        fine=0
                    elif created_on>=finestartdate and created_on<=fineenddate:
                        fee_parameter = FeeParameters.objects.get(name='With fine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=superfinestartdate and created_on<=superfinenddate:
                        fee_parameter = FeeParameters.objects.get(name='With superfine')
                        fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                    elif created_on>=penaltystartdate and created_on<=penaltyenddate:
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
                            payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candicode).first()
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
                            if float(amount1)!=0.00:
                                collection_amnt=paymentregobj.amount_to_paid
                            else:
                                dcbhistoryobj=Dcbhistory.objects.filter(examreg_id=examregid,status_id=ACTIVE_STATE).first()
                                if dcbhistoryobj:
                                    collection_amnt=dcbhistoryobj.amount
                                else:
                                    collection_amnt=0

                    balance=float(demand)-float(collection_amnt)
                    total_amount += float(collection_amnt)
                    total_balance += balance   
                    b_list = {"fullname":fullname,"amnt":float(collection_amnt),"demand":demand,"candidatecode":candicode,"balance":balance,"name":2,"remittdate":remitt_date}


                    fee_details.append(b_list)

            elif collegecode and examcode:
                exam_id=Examination.objects.filter(code=str(examcode)).first()

                collobj=AffiliatedCollege.objects.filter(code=str(collegecode)).first()
                colldeptobj=CollegeDepartment.objects.filter(college_id=collobj.id).all()

                for colldept in colldeptobj:
                    collprgmobj=CollegeProgramme.objects.filter(college_department_id=colldept.id).all()
                    for collgprgm in collprgmobj:
                        collegebatchobj=CollegeBatchProgramme.objects.filter(college_programm_id=collgprgm.id).all()
                        for collegebatch in collegebatchobj:
                            collbatchsemobj=CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm_id=collegebatch.id).all()
                            for collbatchsem in collbatchsemobj:
                                studsemobj=StudentSemester.objects.filter(colg_batch_prgm_sem_id=collbatchsem.id).all()
                                
                                for studsem in studsemobj:
                                    examregobj=ExamRegistration.objects.filter(student_semester_id=studsem.id,exam_id=exam_id).all()
                                    total_paid=[]
                                    for examreg in examregobj:
                                        demand=0

                                        tfee=[]
                                        pfee=[]
                                        profee=[]

                                        examregid=examreg.id
                                        candid=ExamRegistration.objects.filter(id=examregid).first().created_by_id
                                        candicode=User.objects.filter(id=candid).first().username
                                        firstname=User.objects.filter(id=candid).first().first_name
                                        lastname=User.objects.filter(id=candid).first().last_name

                                        fullname = f"{firstname} {lastname}"
                                        created_id=User.objects.filter(username=str(candicode)).first().id

                                        fee_consession=StudentBase.objects.filter(user_id=created_id).first().fee_concession_status

                                            
                                        paymentregobj=ExamRegistrationPaymentType.objects.filter(exam_registration_id=examregid,status_id=SUCCESS_STATE).first()
                                        if paymentregobj:
                                            remitted_date=paymentregobj.created_on
                                            remitt_date = remitted_date.replace(tzinfo=None).date() 
                                        examregcorsobj=ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()
                                        for examregcors in examregcorsobj:

                                            studsemobj=examregcors.student_semester_course_id
                                            examtype=examregcors.exam_type_id
                                          
                                        
                                            studsemcorsemobj=StudentSemesterCourse.objects.filter(id=studsemobj).all()
                                            for studsemcorsem in studsemcorsemobj:
                                                prgmsemcorsid=studsemcorsem.prgm_sem_course_id
                                                prgcorsobj=ProgrammeCourseSemester.objects.filter(id=prgmsemcorsid).first()

                
                                                prgsemid=prgcorsobj.programme_semester_id
                                                prgsemobj=ProgrammeSemester.objects.filter(id=prgsemid).first()
                                                semid=prgsemobj.semester_id
                    



                                                corsid=prgcorsobj.course_id
                                                corstypeid=CourseMaster.objects.filter(id=corsid).first().course_type_id
                                                if corstypeid in (1,2,3,4,5,6,11,12,14,15,16,17,18,19,10):
                                                    fee_parameter = FeeParameters.objects.get(name='Theory per paper')
                                                    fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                                    tfee.append(fee_amount)
                                                elif corstypeid in(8,9):
                                                    fee_parameter = FeeParameters.objects.get(name='Practical per paper')
                                                    fee_amount = FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                                    pfee.append(fee_amount)
                                                elif corstypeid==7:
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
                                        penaltystartdate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().start_date
                                        penaltyenddate=ExaminationDate.objects.filter(exam_id=examid,purpose_id=4).first().end_date
                                        if created_on>=normalstartdate and created_on<=normalenddate:
                                            fine=0
                                        elif created_on>=finestartdate and created_on<=fineenddate:
                                            fee_parameter = FeeParameters.objects.get(name='With fine')
                                            fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                        elif created_on>=superfinestartdate and created_on<=superfinenddate:
                                            fee_parameter = FeeParameters.objects.get(name='With superfine')
                                            fine= FeeDefinition.objects.filter(programme_semester=prgsemobj.id,fee_category_id=examtype,fee_parameter_id=fee_parameter).first().amount
                                        elif created_on>=penaltystartdate and created_on<=penaltyenddate:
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
                                                payment_date = Dcbhistory.objects.filter(examreg_id__in=exm_id,candidate_code=candicode).first()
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
                                                if float(amount1)!=0.00:
                                                   collection_amnt=paymentregobj.amount_to_paid
                                                else:
                                                    dcbhistoryobj=Dcbhistory.objects.filter(examreg_id=examregid,status_id=ACTIVE_STATE).first()
                                                    if dcbhistoryobj:
                                                        collection_amnt=dcbhistoryobj.amount
                                                    else:
                                                        collection_amnt=0
                                        balance=float(demand)-float(collection_amnt)
                                        total_amount += float(collection_amnt)
                                        total_balance += balance   
                                        b_list = {"fullname":fullname,"amnt":float(collection_amnt),"demand":demand,"candidatecode":candicode,"balance":balance,"name":3,"remittdate":remitt_date}
                    
                                        
                                        fee_details.append(b_list)
                                        

            else:
                print("No Credential is Passed")
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data={"fee_details":fee_details,
                      "total_amount": total_amount,
                      "total_balance": total_balance, 
                        
                },
                status_code=status.HTTP_200_OK,
                template_name='dcbsec_print.html',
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