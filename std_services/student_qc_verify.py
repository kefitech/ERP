from rest_framework.views import APIView  
from rest_framework.generics import ListAPIView
from util.constants import (
    BAD_GATEWAY,
    BAD_GATEWAY_ERROR_CODE,
    FETCH_SUCCESS_MSG,   
    format_response,
    logger,
)
from util.models import (
    User,
    StudentSemester,
    QualificationCertificate,
    StudentDetail,
    MigrationVerification,
    GenuinesVerification
)
from django.shortcuts import render
from rest_framework import status
from django.utils import timezone



class StudentDetailQC(APIView):
  def get(self,request):
    return render(request, 'student_qc_verify.html')
  
  def post(self, request):
    candid = request.data.get('candid')
    cand_name = User.objects.filter(username = candid).first().first_name
    pgm = StudentSemester.objects.filter(student_details__candidate_code = candid
                                         ).values_list('colg_batch_prgm_sem__prgm_semester__programme__name').first()
    return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data = {'candname':cand_name, 'pgm':pgm},
                status_code=status.HTTP_200_OK,
                template_name="student_qc_verify.html",
            )
  
    
class QualificationCertificateVerification(ListAPIView):
  def post(self, request):
    try:
      candid = request.data.get('candid')
      stud_det = StudentDetail.objects.filter(candidate_code = candid).first()
      qcverify = request.data.get('qcverification')  
      if qcverify:
        for i in qcverify:
          qcverification = QualificationCertificate.objects.create(
              student_details = stud_det,
              university = i["uni"],
              prerequisite = i["pgm"],
              certificate_type = i["type"],
              details = i["det"],
              created_by = request.user,
              created_on = timezone.now()
          )
        flag = 1
      else:
        flag=0
      return format_response(
        True,
        FETCH_SUCCESS_MSG,
        data = {'flag':flag},
        status_code=status.HTTP_200_OK,
        template_name="student_qc_verify.html",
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
    
  
class MigrationVerify(ListAPIView):
  def post(self, request):
    try:
      flag = 2
      candid = request.data.get('candid')
      stud_det = StudentDetail.objects.filter(candidate_code = candid).first()
      migrationverify = request.data.get('migrationverification')
      mig_verify_exists = MigrationVerification.objects.filter(student_details=stud_det).exists()
      date = migrationverify["date"]
      if mig_verify_exists:
        flag = 0
      elif migrationverify  and any(migrationverify.values()) and date:    
        mig_verify = MigrationVerification.objects.create(
              student_details = stud_det,
              is_verified = migrationverify["verifiedon"],
              created_by = request.user,
              created_on = timezone.now(),
              verified_date = date)
        
        flag = 1
      
      return format_response(
                  True,
                  FETCH_SUCCESS_MSG,
                  data = {'flag':flag },
                  status_code=status.HTTP_200_OK,
                  template_name="student_qc_verify.html",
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

class GeuninesVerificationIdFetch(ListAPIView):
  def post(self, request):
    try:
      user=request.user
      userobj = User.objects.filter(id=user.id).first()
      username =f'{userobj.first_name} {userobj.last_name}'
      return format_response(
                  True,
                  FETCH_SUCCESS_MSG,
                  data = {'username':username },
                  status_code=status.HTTP_200_OK,
                  template_name="student_qc_verify.html",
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
   
class GeuninesVerify(ListAPIView):
  def post(self, request):
    try:
      flag=0
      candid = request.data.get('candid')
      stud_det = StudentDetail.objects.filter(candidate_code = candid).first()
      genuinesverify = request.data.get('genuinesverification')
      date = genuinesverify["date"]

      if genuinesverify  and any(genuinesverify.values()) and date:
        mgen_verify = GenuinesVerification.objects.create(
              student_details = stud_det,
              is_verified = genuinesverify["verifiedon"],
              created_by = request.user,
              created_on = timezone.now(),
              verified_date = date)
        
        flag = 1

      return format_response(
                  True,
                  FETCH_SUCCESS_MSG,
                  data = {'flag':flag },
                  status_code=status.HTTP_200_OK,
                  template_name="student_qc_verify.html",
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