from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from django.shortcuts import render
from rest_framework import status
from django.utils import timezone
from util.constants import(
  logger,
  format_response,
  FETCH_SUCCESS_MSG,   
  BAD_GATEWAY_ERROR_CODE,
  BAD_GATEWAY,
  ACTIVE_STATE,
  PENDING_STATE,
  REQUESTED,
  DISPATCHEDFROMUNIVERSITY,
  REJECTED,
  ALLOCATED,
  RECEIVEDATCOLLEGE,
  COMPLETED_STATE
)
from util.models import (
  AnswerSheetList,
  AnswerSheetRequest,
  State,
  AnswerSheetAllocate,
  AnswerSheetUsed,
  UserProfiles,
  AnswerSheetDamage,
  AnswerSheetDfmMapper
)
from cryptography.fernet import Fernet

from django.db import transaction
import qrcode
import base64
from io import BytesIO
from django.shortcuts import render
from django.core.exceptions import ObjectDoesNotExist
from datetime import date
from datetime import date
# from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.serialization import load_pem_public_key,load_pem_private_key
import os
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.ciphers import algorithms, modes, Cipher
from cryptography.hazmat.primitives import padding
from django.db import IntegrityError
from django.db.models import Sum,Max,F,Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from cryptography.hazmat.backends import default_backend
import base64

def encrypt_bundlecode(bundle_code):
    # Ensure the input is in bytes
    if isinstance(bundle_code, str):
        bundle_code = bundle_code.encode()

    # Load the symmetric key from the PEM file
    key_filename = "bundlecodekey.pem"
    with open(key_filename, 'r') as f:
        lines = f.readlines()
        base64_key = ''.join(lines[1:-1])  # Skip the header and footer
        key = base64.b64decode(base64_key)
    
    # Generate a random initialization vector (IV)
    iv = os.urandom(16)
    
    # Create a cipher object using AES in CBC mode
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    
    # Pad the data to ensure it's a multiple of the block size
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(bundle_code) + padder.finalize()
    
    # Encrypt the padded data
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    
    # Prepend the IV to the encrypted data for use in decryption
    return iv + encrypted




def decrypt_bundlecode(encrypted_bundle_code):
    # Load the symmetric key from the PEM file
    key_filename = "bundlecodekey.pem"
    with open(key_filename, 'r') as f:
        lines = f.readlines()
        base64_key = ''.join(lines[1:-1])  # Skip the header and footer
        key = base64.b64decode(base64_key)
    
    # Extract the IV from the beginning of the encrypted data
    iv = encrypted_bundle_code[:16]
    ciphertext = encrypted_bundle_code[16:]
    
    # Create a cipher object using AES in CBC mode
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    
    # Decrypt the data
    padded_data = decryptor.update(ciphertext) + decryptor.finalize()
    
    # Remove padding
    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    data = unpadder.update(padded_data) + unpadder.finalize()
    
    return data.decode('utf-8')

#Examination Store section updates the name & number of answer sheets in a bundle
class AnswerSheetAdd(APIView):
  def get(self,request):
    try:
      # # Generate a Fernet key
      # key = Fernet.generate_key()

      # # Save the key to a file
      # with open('answer_sheet_bundle.key', 'wb') as key_file:
      #     key_file.write(key)
      ans_sheet_lis=AnswerSheetList.objects.all().order_by('id')        
      if ans_sheet_lis.exists():
        papertype=AnswerSheetList.objects.values_list('paper_type',flat=True).distinct()
        status_id=ans_sheet_lis.values_list('status_id',flat=True).distinct()
        state=State.objects.filter(id__in=status_id).values('id','label')
        status_dict={state['id']:state['label'] for state in state}        

        anssheetlis=[{
          'id':i.id,
          'slno':index+1,
          'papertype':i.paper_type,
          'name':i.name,
          'count':i.count,
          'status':status_dict.get(i.status_id, 'Unknown')
          } for index,i in enumerate(ans_sheet_lis)
        ]
      
        return render(request, 'answer_sheet_add.html', {'anssheetlis': anssheetlis,'papertype':papertype})
      else:
        return render(request, 'answer_sheet_add.html')
    
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
  def post(self,request):
    try:
      user=request.user
      papertype=request.data.get("papertype")
      bundlename=request.data.get("bndlname")
      no_of_sheet=request.data.get("sheetno")
      desc=request.data.get("des")          
      last_code=AnswerSheetList.objects.aggregate(Max('code'))['code__max'] #creating unique code for each new entry
      next_code='101' if last_code is None else int(last_code)+1            #for the first entry code would be 101 
      try:      
        ans_sheet_lis=AnswerSheetList.objects.create(
            created_by=user,
            name=bundlename,
            count=no_of_sheet,
            code=next_code,
            paper_type=papertype,
            description=desc,
            created_on=timezone.now(),
            status_id=ACTIVE_STATE
          )
        msg="Successful"
        flag=1
      except IntegrityError as e:
        if 'name' in str(e):  
          msg = "Sheet Name already exists."
        else:
          msg = "error"
        flag = 0
    
      return format_response(
      True,
      FETCH_SUCCESS_MSG,
      data={'flag':flag,'msg':msg},
      status_code=status.HTTP_200_OK,
      template_name="answer_sheet_add.html"
    )

    
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
# Allows activating the currently used answer sheet lists and for deactivating previous answer sheet bundles.
class AnswerSheetActivate(ListAPIView):
  def post(self,request):
    try:
      flag=0
      ans_sheet_id=request.data.get('id')
      ans_sheet_action=request.data.get('action')
      ans_sheet_lis=AnswerSheetList.objects.get(id=ans_sheet_id)
      if ans_sheet_action=="activate":
        ans_sheet_lis.status_id=ACTIVE_STATE
      else:
        ans_sheet_lis.status_id=PENDING_STATE
      ans_sheet_lis.save()
      flag=1
      return format_response(
      True,
      FETCH_SUCCESS_MSG,
      data={},
      status_code=status.HTTP_200_OK,
      template_name="answer_sheet_add.html"
    )

    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
    

#Displaying count of answer sheets requested by colleges to the press and examination store
class AnswerSheetRequestView(APIView):
  def get(self,request):
    try:
      ans_sheet_req_lis = AnswerSheetRequest.objects.filter(status_id__in=[REQUESTED, ACTIVE_STATE, PENDING_STATE]).select_related(
        'college', 'answer_sheet').order_by('college__code','created_on')
      if ans_sheet_req_lis.exists():
        statuses = State.objects.filter(id__in=[REQUESTED, ACTIVE_STATE, PENDING_STATE]).values('id', 'label')
        status_dict = {status['id']: status['label'] for status in statuses}

        page=request.GET.get('page',1)
        itemsonpage=10
        paginator= Paginator(ans_sheet_req_lis,itemsonpage)
        ans_sheet_req_lis = paginator.page(page)

        # try:
        #   ans_sheet_req_lis = paginator.page(page)
        # except PageNotAnInteger:
        #   ans_sheet_req_lis = paginator.page(1)
        # except EmptyPage:
        #   ans_sheet_req_lis = paginator.page(paginator.num_pages)
        
        ans_sheet = [
          {
          'index': index + (ans_sheet_req_lis.start_index() ),  
          'date':str(i.created_on)[:10],        
          'name': f'{i.college.name}({i.college.code})',
          'type':i.answer_sheet.paper_type,
          'sheetname': i.answer_sheet.name,
          'count': i.bundle_count,
          'status': status_dict.get(i.status_id, 'Unknown')  
          }
          for index, i in enumerate(ans_sheet_req_lis)
        ]

        pagination_info = {
          'has_previous': ans_sheet_req_lis.has_previous(),
          'has_next': ans_sheet_req_lis.has_next(),
          'current_page': ans_sheet_req_lis.number,
          'total_pages': paginator.num_pages,
          'total_items': paginator.count}     
      else:
        ans_sheet=[]
        pagination_info={}
      return render(request, 'answer_sheet_req_view.html', {'anssheetlis': ans_sheet,'pagination': pagination_info})
      
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 


 
#CE3 section retrieves requirement of sheet requested by college for forwarding to controller
class AnswerSheetRequestForward(APIView):
  def get(self,request):
    try:
      ans_sheet_req_lis=AnswerSheetRequest.objects.filter(status_id=REQUESTED).select_related('college','answer_sheet').order_by('college__code')
      if ans_sheet_req_lis.exists():
        label=ans_sheet_req_lis[0].status.label

        page=request.GET.get('page',1)
        items_on_page=10
        paginator=Paginator(ans_sheet_req_lis,items_on_page)
        ans_sheet_req_lis=paginator.page(page)

        ans_sheet=[
          { 'id':i.id,
            'index': index + (ans_sheet_req_lis.start_index()),            
            'name':f'{i.college.name}({i.college.code})',
            'type':i.answer_sheet.paper_type,
            'sheetname':i.answer_sheet.name,
            'count':i.bundle_count,
            'status':label
          } for index,i in enumerate(ans_sheet_req_lis)
        ]

        pagination_info = {
          'has_previous': ans_sheet_req_lis.has_previous(),
          'has_next': ans_sheet_req_lis.has_next(),
          'current_page': ans_sheet_req_lis.number,
          'total_pages': paginator.num_pages,
          'total_items': paginator.count}

      else:
        ans_sheet=[]
        pagination_info={}
      return render(request, 'answer_sheet_req_fwd.html', {'anssheetlis': ans_sheet,'pagination': pagination_info})

    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
  def post(self,request):
    try:
      clg_rqst_list=request.data.get('anssheetreq',[])
      ids=[i['id'] for i in clg_rqst_list]      
      ans_sheet_lis=AnswerSheetRequest.objects.filter(id__in=ids).update(status_id=PENDING_STATE)
      
      return format_response(
      True,
      FETCH_SUCCESS_MSG,
      data={},
      status_code=status.HTTP_200_OK,
      template_name="answer_sheet_req_fwd.html")               
                            
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
    

#Controller of Exams approves the college requirements forwarded by CE3
class AnswerSheetApproval(APIView):
  def get(self,request):
    try:
      ans_sheet_req_lis=AnswerSheetRequest.objects.filter(status_id=PENDING_STATE).select_related('college','answer_sheet').order_by('college__code')
      if ans_sheet_req_lis.exists():
        label=ans_sheet_req_lis[0].status.label

        page=request.GET.get('page',1)
        items_on_page=10
        paginator=Paginator(ans_sheet_req_lis,items_on_page)
        ans_sheet_req_lis=paginator.page(page)

        ans_sheet=[{
          'id':i.id,
          'index':index+(ans_sheet_req_lis.start_index()),
          'name':f'{i.college.name}({i.college.code})',
          'type':i.answer_sheet.paper_type,
          'sheetname':i.answer_sheet.name,
          'count':i.bundle_count,
          'status':label} for index, i in enumerate(ans_sheet_req_lis)]
        
        pagination_info = {
          'has_previous': ans_sheet_req_lis.has_previous(),
          'has_next': ans_sheet_req_lis.has_next(),
          'current_page': ans_sheet_req_lis.number,
          'total_pages': paginator.num_pages,
          'total_items': paginator.count}
      else:
        ans_sheet = []
        pagination_info={}
      return render(request, 'answer_sheet_approval.html', {'anssheetlis': ans_sheet,'pagination':pagination_info})

    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
  def post(self,request):
    try:

      clg_rqst_list=request.data.get('anssheetreq',[])
      action=request.data.get('action')
      ids=[i['id'] for i in clg_rqst_list]
      stat=REJECTED if action=="reject" else ACTIVE_STATE
      ans_sheet_lis=AnswerSheetRequest.objects.filter(id__in=ids).update(status_id=stat)
      
      return format_response(
      True,
      FETCH_SUCCESS_MSG,
      data={},
      status_code=status.HTTP_200_OK,
      template_name="answer_sheet_approval.html"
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

#Examination Store allocates sheets to college based on their request and dispatch it
class AnswerSheetAllocated(APIView):
  def get(self,request):
    try:
      ans_sheet_req_lis=AnswerSheetRequest.objects.filter(status_id=ACTIVE_STATE).select_related('college','answer_sheet').order_by('college__code')
      if ans_sheet_req_lis.exists():
        label=ans_sheet_req_lis[0].status.label   
        

        page=request.GET.get('page',1)
        items_on_page=10
        paginator=Paginator(ans_sheet_req_lis,items_on_page)  
        ans_sheet_req_lis=paginator.page(page)
        ans_sheet=[{
          'id':i.id,
          'index':index+1,
          'name':f'{i.college.name}({i.college.code})',
          'type':i.answer_sheet.paper_type,
          'sheetname':i.answer_sheet.name,
          'count':i.bundle_count,
          'status':label}
          for index, i in enumerate(ans_sheet_req_lis)]
        
        pagination_info = {
          'has_previous': ans_sheet_req_lis.has_previous(),
          'has_next': ans_sheet_req_lis.has_next(),
          'current_page': ans_sheet_req_lis.number,
          'total_pages': paginator.num_pages,
          'total_items': paginator.count}
        
      else:
        ans_sheet=[]    
        pagination_info={}
      return render(request, 'answer_sheet_allocate.html', {'anssheetlis': ans_sheet,'pagination':pagination_info})
    
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
  #Print screen with qr code for allocated sheets
  @transaction.atomic
  def post(self,request):
    try:
      user=request.user
      answer_sheet_allocated=request.data.get('anssheetallocate',[])
      ans_sheet_req=AnswerSheetRequest.objects.filter( 
          id=answer_sheet_allocated['id'],            
          college__name=answer_sheet_allocated['name'],
          answer_sheet__name=answer_sheet_allocated['sheetname']
        ).select_related('college','answer_sheet').last()
      
      current_date = date.today()
      sheettype=ans_sheet_req.answer_sheet.paper_type
      clg_dist=ans_sheet_req.college.district.title[:1]
      clg_code=ans_sheet_req.college.code
      clg_name=f"{ans_sheet_req.college.name}({clg_code})"
      bndl_code=ans_sheet_req.answer_sheet.code
      csdetails=UserProfiles.objects.filter(user_id=ans_sheet_req.created_by_id).last()
      csdet=f"{csdetails.full_name}  {csdetails.mobile_number}"
      allocated_limit=int(answer_sheet_allocated['allocated'])
      papertype=ans_sheet_req.answer_sheet.name
      paperno=ans_sheet_req.answer_sheet.count

      finaldata=[]
      qr_codes=[]
      
      for i in range(allocated_limit):
        try:
          ans_sheet_allo=AnswerSheetAllocate.objects.filter(answer_sheet_req__answer_sheet__name=answer_sheet_allocated['sheetname']).latest('id') 
          last_value=ans_sheet_allo.bundle_code[-5:]
          inc_val=int(last_value)+1
        except ObjectDoesNotExist:
          inc_val=1
        seq_no=f"{inc_val:05d}"
        sequence_no=f"{clg_dist}{clg_code}A{bndl_code}{seq_no}"
        pktcode=sequence_no[-2:]

        with open('answer_sheet_bundle.key', 'rb') as key_file:
          key = key_file.read()

        fernet = Fernet(key)

        
        encrypted_data = fernet.encrypt(sequence_no.encode())
        # print("Encrypted Data:", encrypted_data)
        # decrypted_data = fernet.decrypt(encrypted_data)
        # print("Decrypted Data:", decrypted_data.decode())

        ans_sheet_req.status_id=DISPATCHEDFROMUNIVERSITY
        ans_sheet_req.save()

        
        ans_sheet_allocate=AnswerSheetAllocate.objects.create(
          answer_sheet_req=ans_sheet_req,
          bundle_allocated=1,   
          bundle_code=sequence_no,
          created_by=user,
          created_on=timezone.now(),
          status_id=ALLOCATED  
        )

        # Data to encode
        data = encrypted_data
        encoded_data = base64.urlsafe_b64encode(data).decode('utf-8')

        # encoded_data = base64.b64encode(data).decode('utf-8')
        
        # Generate the QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        # Convert the image to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        # qr_codes.append(f"data:image/png;base64,{qr_code_base64}")
        qr_codes=(f"data:image/png;base64,{qr_code_base64}")
  
        finaldata.append({'bundlecode':sequence_no,'packetcode':pktcode,'clgname':clg_name,'sheettype':sheettype,'papertype':papertype,
                          'qrcode':qr_codes,'paperno':paperno,'date':current_date,'csdet':csdet})
        
      return render(request, "answer_sheet_allocate_print.html", {'bundledetails': finaldata})               
    except Exception as e:
      logger.error(e, exc_info=True)
      return format_response(
          False,
          BAD_GATEWAY,
          {},
          BAD_GATEWAY_ERROR_CODE,
          status_code=status.HTTP_400_BAD_REQUEST,
      ) 
 

#CE3 section approves/rejects damage count given by colleges
class AnswerSheetDamageApproval(APIView):
  def get(self,request):
    try:
      ans_sheet_dmg=AnswerSheetDamage.objects.filter(status_id=PENDING_STATE).select_related('answer_sheet_lst','college').order_by('answer_sheet_lst')
      if ans_sheet_dmg.exists():
        label=ans_sheet_dmg[0].status.label
        
        page=request.GET.get('page',1)
        items_on_page=10
        paginator=Paginator(ans_sheet_dmg,items_on_page)  
        ans_sheet_dmg=paginator.page(page)

        ans_sheet_dmg_lis=[{
          'id':i.id,
          'index':index+1,
          'college':i.college.name,
          'papertype':i.answer_sheet_lst.paper_type,
          'sheetname':i.answer_sheet_lst.name,
          'sheetsdmg':i.sheets_damaged,
          'sheetsmiss':i.sheets_missing,
          'status':label
        } for index,i in enumerate(ans_sheet_dmg)] 
        
        pagination_info = {
          'has_previous': ans_sheet_dmg.has_previous(),
          'has_next': ans_sheet_dmg.has_next(),
          'current_page': ans_sheet_dmg.number,
          'total_pages': paginator.num_pages,
          'total_items': paginator.count}
      
      else:
        ans_sheet_dmg_lis=[]    
        pagination_info={}
      return render(request, 'answer_sheet_damage_approval.html', {'anssheetlis': ans_sheet_dmg_lis,'pagination':pagination_info})
    
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
  
  def post(self,request):
    try:
      anssheetdmg=request.data.get('anssheetdmg',[])
      action=request.data.get('action')
      ids=[i['id'] for i in anssheetdmg]
      stat=REJECTED if action=='reject' else ACTIVE_STATE
      ans_sheet_dmg=AnswerSheetDamage.objects.filter(id__in=ids).update(status_id=stat)
      
      return format_response(
      True,
      FETCH_SUCCESS_MSG,
      data={},
      status_code=status.HTTP_200_OK,
      template_name="answer_sheet_damage_approval.html"
      )
                      
                            
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 

#CE3 section, examination store and press can view the answer sheet inventory of different colleges
class AnswerSheetInventoryView(APIView):
  def get(self,request):
    try:
      #Takes list of all colleges and different types of answer sheets and avoids duplication.
      #Compares whether all these college has got answer sheet damage approval. If so subtracting the damaged & missing sheets from
      #current no of sheets(no of bundle * total no of sheets in each bundle -(sheetsdamaged+sheetsmissing))
      anssheetreq=AnswerSheetRequest.objects.filter(status_id=RECEIVEDATCOLLEGE).select_related('answer_sheet','college').order_by('id')

      clg=list({i.college.name for i in anssheetreq})            #avoids duplication so each college appears once 
      sheetname=list({i.answer_sheet.name for i in anssheetreq}) 
      anssheet=[]
      # for clg in clg:
      anssheet.extend(AnswerSheetAllocate.objects.filter(answer_sheet_req__college__name__in=clg,
                                                  answer_sheet_req__answer_sheet__name__in=sheetname,
                                                  status_id=RECEIVEDATCOLLEGE
                                                  ).select_related(
                                                  'answer_sheet_req__answer_sheet',
                                                  'answer_sheet_req__college'
                                                  ).values(
                                                  'answer_sheet_req__college__name',
                                                  'answer_sheet_req__answer_sheet__name',
                                                  'answer_sheet_req__answer_sheet__paper_type'                                                    
                                                  ).annotate(
                                                  totalcount=Sum('bundle_allocated')*F('answer_sheet_req__answer_sheet__count') #totalsheet=no of bundle * sheets in one bundle
                                                  ).distinct().order_by('answer_sheet_req__college__code'))
      
      itemsonpage=10
      paginator=Paginator(anssheet,itemsonpage)
      page=request.GET.get('page',1)
      anssheet=paginator.page(page)

      ans_sheet_inv=[]
      index=0
      for i in anssheet:  
        remainingsheet=i['totalcount']
        collegename=i['answer_sheet_req__college__name']
        answersheetname=i['answer_sheet_req__answer_sheet__name']
        anssheetdmg=AnswerSheetDamage.objects.filter(status_id=ACTIVE_STATE,
                                                     answer_sheet_lst__name=answersheetname,
                                                     college__name=collegename                                                    
                                                      ).aggregate(sheetsdamaged=Sum('sheets_damaged'),
                                                      sheetsmissing=Sum('sheets_missing'))
        anssheetused=AnswerSheetUsed.objects.filter(status_id=ACTIVE_STATE,
                                                     answer_sheet__name=answersheetname,
                                                     college__name=collegename                                                    
                                                      ).aggregate(sheetsused=Sum('sheets_used'))
        mainsheetused=AnswerSheetDfmMapper.objects.filter(status_id=COMPLETED_STATE,
        digital_false_no__exam_registration_course__student_semester_course__student_semester__colg_batch_prgm_sem__college_batch_prgm__college_programm__college_department__college__name=collegename      
        ).aggregate(sheetused=Count('answer_sheet__serial_num'))

        remainingsheet-= (anssheetdmg['sheetsdamaged'] or 0) + (anssheetdmg['sheetsmissing'] or 0)
        remainingsheet-= anssheetused['sheetsused'] or 0
        remainingsheet-= mainsheetused['sheetused'] or 0
        index +=1       
        ans_sheet_inv.append({
          'index':index,
          'college':collegename,
          'papertype':i['answer_sheet_req__answer_sheet__paper_type'],
          'sheetname':answersheetname,
          'inventory':remainingsheet
        })
      return render(request, 'answer_sheet_inventory.html', {'anssheetinv': ans_sheet_inv})
    
    except Exception as e:
      logger.error(e,exc_info=True)
      return format_response(
        False,
        BAD_GATEWAY,
        {},
        BAD_GATEWAY_ERROR_CODE,
        status_code=status.HTTP_400_BAD_REQUEST,
      ) 
  
