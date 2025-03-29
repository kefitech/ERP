from django.shortcuts import render
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView # normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
from rest_framework import generics
# import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from util.pagination import *
from rest_framework.pagination import PageNumberPagination
from rest_framework.generics import ListAPIView, CreateAPIView
from rest_framework import renderers,viewsets
from django.contrib import auth
from django.contrib.auth.models import User,Group
from django.http import HttpResponseRedirect
from django_filters.rest_framework import DjangoFilterBackend, filterset #for django filter
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)
from django_filters import rest_framework as filter  
import logging,traceback
from logging import *
from rest_framework.exceptions import (
 APIException,               #for api exception
 ValidationError
)

logger=logging.getLogger(__name__)
from django.contrib.auth import authenticate,login , logout
from rest_framework.permissions import AllowAny ,IsAuthenticated 
import base64 
from datetime import datetime as dt, date
from cachetools import cached, LRUCache, TTLCache
from random import randint
from django.core.mail import EmailMessage
import threading
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import uuid
from cryptography.fernet import Fernet

import ast

def answer_sheet_qr_decrypt(base64val):
    """Returns decrypted QR data"""

    with open ("fernet_key.pem", "r") as hfile:
        private_key = hfile.read()
        
    f = Fernet(private_key)
    
    try:
        myStr=ast.literal_eval(str(base64val))

    except Exception as x:
        logger.error(x,exc_info=True)
        return None

    decrypted_message = f.decrypt(myStr)
    message=decrypted_message.decode()
    return message


def qr_validator_api_call(encrypted_qr_data):
    """ Returns API response of given encrypted_qr_data """

    stripped_string = encrypted_qr_data.lstrip("b'").rstrip("'")
    other_api_url = 'http://10.20.20.142/qr_map/answer-sheet/qr-valdtr'
    # other_api_url = 'http://erp:8888/qr_map/answer-sheet/qr-valdtr'
    api_key = settings.SUPER_USER_API_KEY
    
    headers = {
        'Authorization': f'Token {api_key}',
        'Accept': 'application/json',
        'Content-Type': 'application/json',
    }

    try:
        response = requests.get(other_api_url, data=stripped_string, headers=headers, verify=False)
        response.raise_for_status()  # Checks for HTTP error responses
        api_resp=response.json()

        return api_resp

    except Exception as e:
        logger.error(e,exc_info=True)
        return {"success":False, "message":api_resp["message"], "data":{"valid":False,}}


class AnswerSheetPrintingPage(ListAPIView):

    def get(self, request):
        try:
            
            ansr_type = AnswerSheetGenType.objects.filter(status_id=ACTIVE_STATE).order_by('title').values('id','title')
            # pgm_types = ProgrammeGroupSerializer(
            #     ProgrammeGroupMaster.objects.filter(status_id=ACTIVE_STATE).order_by('title'),
            #     many=True
            # ).data
        
            try:
                hist_serializer = AnswerSheetHistorySerializer(
                    AnswerSheetGeneration.objects.filter(status_id=ACTIVE_STATE).order_by('-created_on'), 
                    many=True
                ).data
            except Exception as e:
                hist_serializer = []
            data = {
                "ans_type":ansr_type,
                # "pgm_types": pgm_types,
                "sheet_history": hist_serializer
            }
            return render(request, 'answer_sheet_printing.html', data)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,ANSWER_SHEET_PRINT_FAILURE_MSG,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='answer_sheet_printing.html')


    def post(self, request):
        try:

            seq_start_zfill = request.data['seq_start']
            zfill_count = []
            for x in seq_start_zfill:
                if x == '0':
                    zfill_count.append(x)
                else:
                    break

            loop_count = int(request.data['total_count'])
            sequance_start = int(request.data['seq_start'])
            sequance_end = int(request.data['seq_end'])

            # progrm = ProgrammeGroupMaster.objects.filter(id=request.data['pgm_type']).first()
            answr_gen_typ = AnswerSheetGenType.objects.filter(id=request.data['ans_type']).first()

            bundle_size = int(request.data['total_count'])/int(request.data['seq_end'].lstrip('0'))

            answersheet = AnswerSheetGeneration()
            answersheet.start = seq_start_zfill
            answersheet.end = request.data['seq_end']
            # answersheet.programme_group = progrm
            answersheet.total_count = int(request.data['total_count'])
            answersheet.order_id = request.data['order_id']
            answersheet.bundle_size = int(bundle_size) + 1
            answersheet.created_by_id = request.user.id
            answersheet.status_id = ACTIVE_STATE
            answersheet.comments = "Answer sheet printed"
            answersheet.answer_sheet_type = answr_gen_typ
            answersheet.save()

            data = []
            # seq1 = request.data['seq_start']
            seq = int(request.data['seq_start'])
            y = sequance_start

            with open ("fernet_key.pem", "r") as privatefile:
                private_key = privatefile.read()
            fernet_pvt_key = Fernet(private_key.encode())


            datetostring = dt.today().strftime('%d%m%y')
            # print(f"{datetostring=}")

            # NOTE: To get the printer number from usergroup categry or 
            # NOTE: If auth_user group is type PRINTING1 prntr = 01 elseif PRINTING2 prntr_no = 02
            # NOTE: On the assumption that only one printerExists.
            prntr_no = "01"
            

            sheet_serial_no_tst = AnswerSheetSerialNumber.objects.filter(
                created_on__date=date.today(),
                # created_by= Said-user--Printer-Number..
                status_id=ACTIVE_STATE
            ).last()

            prev_ppr_no = 0
            if sheet_serial_no_tst:
                prev_ppr_no = int(sheet_serial_no_tst.endorsement_number[-5:])
                if prev_ppr_no + loop_count > 99999:
                    # NOTE: This limits the total print per day
                    # return ERROR
                    pass

            for x in range(1, loop_count+1):
                
                prev_ppr_no += 1
                ppr_no_fill = str(prev_ppr_no).zfill(5)
                # print(f'{ppr_no_fill=}')
                endorsement_number = f"P{prntr_no}{datetostring}{ppr_no_fill}"
                # print(f"{endorsement_number=}")


                # pvt_key = uuid.uuid4() 
                # pvt_key_str = str(pvt_key) + "|" + endorsement_number

                pvt_key_str = endorsement_number
                pvt_key_bytes = bytes(pvt_key_str, 'utf-8')
                qr_data = fernet_pvt_key.encrypt(pvt_key_bytes)

                answer_sheet_exist = AnswerSheetSerialNumber.objects.filter(false_number=qr_data).first()
                if not answer_sheet_exist:
                    data_two = {}
                    data_two['no'] = x
                    data_two['seq_no'] = str(seq).zfill(len(zfill_count)+1)
                    data_two['qr_data'] = str(qr_data)

                    data.append(data_two)
                    if y >= sequance_end:
                        seq = int(request.data['seq_start'])
                        y = seq
                    else:
                        seq += 1
                        y += 1

                    # sheet_serial_no = AnswerSheetSerialNumber.objects.filter(status_id=ACTIVE_STATE).last()

                    answersheetsingle = AnswerSheetSerialNumber()
                    answersheetsingle.as_gen = answersheet
                    answersheetsingle.serial_num = data_two['seq_no']
                    answersheetsingle.false_number = qr_data
                    # if sheet_serial_no:
                    #     answersheetsingle.endorsement_number = int(sheet_serial_no.endorsement_number) + 1
                    # else:
                    #     answersheetsingle.endorsement_number = 1
                    answersheetsingle.endorsement_number = endorsement_number
                    answersheetsingle.created_by_id = request.user.id
                    answersheetsingle.status_id = ACTIVE_STATE
                    answersheetsingle.comments = "Answer sheet printed"
                    answersheetsingle.save()

                    pvt_key = answersheetsingle.endorsement_number
                    # pvt_key_str = str(pvt_key)
                    # pvt_key_bytes = bytes(pvt_key_str, 'utf-8')
                    # qr_data = fernet_pvt_key.encrypt(pvt_key_bytes)
                    data_two['offce_use_no'] = pvt_key

                else:
                   x += 1
                   continue

            # NOTE: This section of code can be reduced by using template_file_url in AnswerSheetGenType 
            if answr_gen_typ.title == 'PG-001':
                # template_name='facing_sheet/facing_sheet_pg.html'
                template_name='facing_sheet/facing_sheet_print_2024_P.html'
            elif answr_gen_typ.title == 'UG-001':
                template_name='facing_sheet/facing_sheet_print_UG.html'
            print(data,"===data")
            return format_response(
                True,
                ANSWER_SHEET_PRINT_SUCCESS_MSG,
                data,
                status.HTTP_200_OK,
                template_name=template_name
            )
        except Exception as e:
            print(e,"====error===")
            logger.error(e,exc_info=True)
            return format_response(
                False,
                ANSWER_SHEET_PRINT_FAILURE_MSG,
                {},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='answer_sheet_printing.html'
            )


class AnswerSheetBundleAllocation(ListAPIView):

    def get(self, request):
        try:
            users = SerializerUser(
                User.objects.filter(groups__name=SECTION_OFFICER_PRINTING).all(),
                many=True
            ).data
            try:
                hist_serializer = AnswerSheetBundleSerializer(
                    AnswerSheetBundleVerification.objects.filter(status_id__in=[ACTIVE_STATE, PENDING_STATE]).order_by('created_on'), 
                    many=True
                ).data
            except Exception as e:
                hist_serializer = []
            data = {
                "users": users,
                "sheet_history": hist_serializer
            }
            return render(request, 'answersheet_bundle_allocation.html', data)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,ANSWER_SHEET_PRINT_FAILURE_MSG,{},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='answer_sheet_printing.html')


    def post(self, request):
        try:
            sheet = AnswerSheetGeneration.objects.filter(order_id=request.data['order_id']).last()
            bundles = sheet.total_count/sheet.bundle_size
            sheets = AnswerSheetSerialNumber.objects.filter(as_gen=sheet).distinct('endorsement_number').order_by('endorsement_number')
            sheets_values = AnswerSheetSerialNumber.objects.filter(
                as_gen=sheet
            ).distinct('endorsement_number').order_by('endorsement_number').values_list('endorsement_number', flat=True)
            # print(sheets_values)
            chunks = [sheets[x:x+int(bundles)] for x in range(0, len(sheets), int(bundles))]
            chunks_values = [sheets_values[x:x+int(bundles)] for x in range(0, len(sheets_values), int(bundles))]
            # print(chunks_values)

            seq = ''

            # print("agavae", request.data['qr_data'])

            if request.data['qr_data'] != '':
                # with open ("fernet_key.pem", "r") as hfile:
                #     private_key = hfile.read()
                # f = Fernet(private_key)
                # # myStr=ast.literal_eval(str(base64val))
                # decrypted_message = f.decrypt(b'gAAAAABjP_ZLm8EjdBoTdr1SsmHv41e_BlLgFtIfZA-PHh6us_8MOAzOOt0Yd8iw5LQZhgBNS_ACxaeyF75A15JDDg74UcLTsYXR7MMEftl3yMfL1_14vkca5cuBVDNBHx7hJtUmeIKJ')
                # message=decrypted_message.decode()
                seq = request.data['qr_data']
            elif request.data['seq_no'] != '':
                seq = request.data['seq_no']
            else:
                messages.error(request,"Invalid Sequance Number.")

            try:
                list_item = list(str(seq) in sublist for sublist in chunks_values).index(True)
                # print(list(str(seq) in sublist for sublist in chunks_values).index(True))

                selected_bundle = chunks_values[list_item]

                ans_bndle = AnswerSheetBundleVerification.objects.filter(as_gen=sheet, endorsement_number=(str(selected_bundle[0]) + 'to' + str(selected_bundle[-1]))).first()
                if not ans_bndle:
                    ans_bndle = AnswerSheetBundleVerification()
                    ans_bndle.as_gen = sheet
                    ans_bndle.start = selected_bundle[0] 
                    ans_bndle.end = selected_bundle[-1]
                    ans_bndle.endorsement_number = (str(selected_bundle[0]) + ' to ' + str(selected_bundle[-1]))
                    ans_bndle.total_number = len(selected_bundle)
                    ans_bndle.comments = request.data['user']
                    ans_bndle.status_id = PENDING_STATE
                    ans_bndle.created_by_id =request.user.id
                    ans_bndle.created_on = timezone.now()
                    ans_bndle.save()
                    messages.success(request,ANSWER_SHEET_BUNDLE_SUCCESS_MSG)
                    return format_response(
                        True,
                        ANSWER_SHEET_BUNDLE_SUCCESS_MSG,
                        {},
                        status.HTTP_200_OK,
                        template_name='answersheet_bundle_allocation.html'
                    )
                else:
                    messages.error(request,"Already Allocated.")
                    return format_response(
                        False,
                        ANSWER_SHEET_BUNDLE_SUCCESS_MSG,
                        {},
                        status.HTTP_200_OK,
                        template_name='answersheet_bundle_allocation.html'
                    )
            except Exception as e:
                messages.error(request, ANSWER_SHEET_INVALID_SEQUENCE_NUMBER_MSG)
                return format_response(
                    False,
                    ANSWER_SHEET_INVALID_SEQUENCE_NUMBER_MSG,
                    {},
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    template_name='answersheet_bundle_allocation.html'
                )
        except Exception as e:
            messages.error(request,"Sorry something went wrong")
            logger.error(e,exc_info=True)
            return format_response(
                False,
                ANSWER_SHEET_PRINT_FAILURE_MSG,
                {},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='answersheet_bundle_allocation.html'
            )


class AnswerSheetBundleVerificationView(ListAPIView):

    def get(self, request):
        try:
            return render(request, 'bundle_verification.html', {"user_data":None})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,ANSWER_SHEET_PRINT_FAILURE_MSG,{"user_data":None},status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name='bundle_verification.html')


    def post(self, request):
        try:
            try:
                # with open ("fernet_key.pem", "r") as hfile:
                #         private_key = hfile.read()
                # f = Fernet(private_key)
                # # myStr=ast.literal_eval(str(base64val))
                # decrypted_message = f.decrypt(request.data['snumber'])
                message=request.data['snumber']
            except Exception as e:
                message=request.data['snumber']
            ans_serial = AnswerSheetSerialNumber.objects.filter(endorsement_number=message).first()
            ans_bndle = AnswerSheetBundleVerification.objects.filter(as_gen=ans_serial.as_gen).first()
            user = AnswerSheetBundleSerializer(ans_bndle).data
            # messages.error(request, ANSWER_SHEET_INVALID_SEQUENCE_NUMBER_MSG)
            return render(request, 'bundle_verification.html', {"user_data":user})
        except Exception as e:
            messages.error(request,"Sorry something went wrong")
            logger.error(e,exc_info=True)
            return format_response(
                False,
                ANSWER_SHEET_PRINT_FAILURE_MSG,
                {"user_data":None},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='bundle_verification.html'
            )
        
class AnswerSheetQRCodeValidator(ListAPIView):
    """ Returns a <dict> of ExamRegistrationCourseMapper_id --exam_reg_crs_id-- and QP code --qp_code--\n 
        from given New AnswerSheet QR encrypted data. """

    def get(self,request):
        try:
            # print("Request.Body : ",request.body)
            qr_det = answer_sheet_qr_decrypt(str(request.body))
            
            
            if qr_det is None:
                return format_response(
                        True,
                        INVALID_QRCODE,
                        {"valid":False},
                        BAD_GATEWAY_ERROR_CODE,
                        status_code=status.HTTP_400_BAD_REQUEST,
                    )

            endorsment_no = qr_det

            answr_sheet_dfm = AnswerSheetDfmMapper.objects.filter(
                answer_sheet__endorsement_number = endorsment_no
            )

            # NOTE: This Table needs to be created in the longrun inorder to access old data.
            # NOTE: This is done to reduce db lookup latency for latest entries.
            answr_sheet_dfm_backup = False

            ##-------- Check Primary Table for Entry --------##
            if answr_sheet_dfm.exists():
                existing_as_dfm_obj = answr_sheet_dfm.first()
            ##-------- Check Secondary Table for Entry --------##
            # NOTE: This Table needs to be created in the longrun inorder to access old data.
            # elif answr_sheet_dfm_backup.exists():
            elif answr_sheet_dfm_backup:
                existing_as_dfm_obj = answr_sheet_dfm_backup.first()
            else:
                return format_response(
                    True,
                    "Student Mapping Not Found.",
                    {"valid":False},
                    BAD_GATEWAY_ERROR_CODE,
                    status_code=status.HTTP_200_OK,
                )
            # print(f'\n\n{existing_as_dfm_obj=}')
            # print(f'{endorsment_no=}')

            exam_reg_crs = existing_as_dfm_obj.digital_false_no.exam_registration_course
            qp_code = existing_as_dfm_obj.qp.qp_code

            data = {
                "exam_reg_crs_id": exam_reg_crs.id,
                "qp_code": qp_code
            }

            return format_response(True,FETCH_SUCCESS_MSG,data={"data":data,"valid":True},status_code=status.HTTP_200_OK)

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
