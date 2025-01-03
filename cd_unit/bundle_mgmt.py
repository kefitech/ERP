from re import template
from django.shortcuts import render,redirect
from rest_framework.serializers import Serializer
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth       
from django.shortcuts import render,redirect
from util.models import *
from util.models import *
from util.serializers import *
from django.http import HttpResponse,Http404 # witten httpresponse
from django.shortcuts import get_object_or_404 # 404 if object is not exists
from rest_framework.views import APIView# normal view can written API data
from rest_framework.response import Response# get a perticular response every thing is okey then give 200 response
from rest_framework import status # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User
from iteration_utilities import unique_everseen #for remove dict
import json
from util.constants import *
import logging,traceback
from rest_framework import generics 
import datetime
from django.db.models import Q
from rest_framework.exceptions import APIException
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib import auth
from datetime import datetime
from river.utils.exceptions import RiverException  
from rest_framework.generics import ListAPIView
from simple_history.utils import bulk_create_with_history,bulk_update_with_history
from util.pagination import *
import ast
from .serializers import *
from iteration_utilities import unique_everseen
import logging,traceback
logger=logging.getLogger(__name__)



class DateWiseExamList(ListAPIView):  
    def get(self,request):
        return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegenview.html")


    def post(self,request):
        try:
            
            user = request.user
            # jsondata = request.GET.get
            exam_date= request.data["exam_date"]
            str_date = str(exam_date)            
            staffbase=StaffBase.objects.filter(user=request.user).first()   
            staffsection=StaffSection.objects.filter(staff=staffbase)
            subsection=[]
            for  subsect in staffsection:
                subsection.append(subsect.sub_section)
            district_list = []
            subsectionprg=SubsectionProgramme.objects.filter(sub_section_id__in=subsection)
            prg=[]
            for subsectprg in subsectionprg:
                prg.append(subsectprg.programme)
                
            programme_semester=ProgrammeSemester.objects.filter(programme__in=prg) 
            examprgsem=ExamProgrammeSemesterMapping.objects.filter(programme_semester__in=programme_semester)
            examlist=[]
            for exam in examprgsem:
                examlist.append(exam.exam)
            exam_date = ExaminationSchedule.objects.filter(exam__in=examlist,start_date=str_date,status_id=ACTIVE_STATE).all()
            
            serialzier_data = ExamScheduleSerialzer(exam_date,many=True)
            
            templist=list(unique_everseen(serialzier_data.data))

            return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={'exam_list':templist},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegenview.html")
        except Exception as e:
            
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundlegenview.html")  
        
        
class ExamwiseBundleList(ListAPIView): 
    def post(self,request):
        try:
            user=request.user
            created_by=user
            exam_id = request.data["exam_id"]
            date = request.data["date"]
            str_date = str(date) 
           
               
            examlist=[]  
            examschdl = ExaminationSchedule.objects.filter(exam_id=exam_id,start_date=str_date).all()
            for i in examschdl:
                examlist.append(i.programme_semester_course.id)
           
            # bundlelist=[]
            templist=[]

            bundleobj=BundleMaster.objects.filter(programme_course_semester_id__in=examlist).all()
            if not bundleobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'exam_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegenview.html")
               
            else:                
                districts=District.objects.all()
                bundle_list=[]
                for dist in districts:                    
                    bundleobj=BundleMaster.objects.filter(programme_course_semester_id__in=examlist,exam_center__College__district=dist).all()
                    if bundleobj:
                        serialzier_data = ExaminationCenterExamMappingSerialzer(bundleobj,many=True)
                        templist=list(unique_everseen(serialzier_data.data))
                        bundle_list.append(templist)
                       
                return format_response(True,EXAM_FETCH_SUCCESS_MSG,data={'exam_list':bundle_list},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegenview.html")
               
        except Exception as e:
            
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundlegenview.html")

class AllBundleView(ListAPIView):
    def get(self,request):
        
        return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegenview.html")
   
    def post(self,request):
        
        try:
            created_by = request.user.id
            bundle_id_list = request.data['bundle_id_list']
            bundlenew=list(bundle_id_list)

            if bundle_id_list:
                bundle_data = bundle_id_list.split(',')
            bundleobj = BundleMaster.objects.filter(id__in=bundle_data).order_by('bundle_code')
            
            serialzier_data = BundleViewSerialzer(bundleobj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data={"bundle_list":serialzier_data.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundlegenview.html")                
        except BundleSlip.DoesNotExist:
            return format_response(False,BUNDLE_NOT_FOUND_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)   
        
        
        
class BundleSlipPrint(ListAPIView):
   
    def post(self,request):
        try:
            user = request.user
            created_by = request.user.id
            created_on = timezone.now()
            bundle_id = request.POST.get('bundle_id')
        
            bundleslipdata=BundleSlip.objects.filter(bundle_id=bundle_id).first()
            slipdata=bundleslipdata.slip_data
            # slipdatanew=ast.literal_eval(slipdata)
            slipdatanew=json.loads(slipdata)
            bundlecode=slipdatanew.get("bundle_code")
            val="".join(bundlecode.split("|"))
            slipdatanew["bundle_code"] = val
            
            examcode=slipdatanew.get("exam_code")
            bundleobj=BundleMaster.objects.filter(id=bundle_id).first()
            programme_course_semester=bundleobj.programme_course_semester.id
            examobj=Examination.objects.filter(code=examcode).first()
            examscheduleobj = ExaminationSchedule.objects.filter(exam_id=examobj.id,programme_semester_course_id=programme_course_semester).first()
            startdate=examscheduleobj.start_date
            
            splitdate=startdate.strftime('%d-%m-%Y')
            
            # newdate=datetime.strptime(splitdate,'%Y-%m-%d')
            with open ("pbl_bnd_key.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())
            encrypted_message = f.encrypt(str(bundle_id).encode())
            stateid=State.objects.filter(label="ACTIVE").first()
            username = UserProfiles.objects.filter(user_id=created_by).first()
            fullname = username.full_name
            BundleSlipPrintStatusobj=BundleSlipPrintStatus.objects.filter(bundle_id=bundle_id).first()
            if BundleSlipPrintStatusobj==None:
                bundleslipadd=BundleSlipPrintStatus(created_by_id=created_by,created_on=created_on,bundle_id=bundle_id,print_count=1,status=stateid,comments=fullname + "Printed")
                bundleslipadd.save()
                
            else:
                
                printcount=BundleSlipPrintStatusobj.print_count
                printcount+=1
                BundleSlipPrintStatusobj.print_count=printcount
                BundleSlipPrintStatusobj.updated_by_id=created_by
                BundleSlipPrintStatusobj.updated_on=created_on
                BundleSlipPrintStatusobj.comments=fullname + "Printed"
                
                BundleSlipPrintStatusobj.save()
                
                   
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data={"slipdata":slipdatanew,"startdate":splitdate,"bundleid":bundle_id,"bundle_qrdata":str(encrypted_message)},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundleslip_print.html")
        except Exception as e:
        
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundleslip_print.html")         
            





class QPwiseBundleList(ListAPIView): 
    def get(self,request):
        return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html")
    def post(self,request):
        try:
            user=request.user
            created_by=user
            qp_code = request.data["qp_code"]
            bundleobj=BundleMaster.objects.filter(qp_code=qp_code,status__label__in=["COLLECTED","GENERATED","DELIVERED UNIVERSITY","DELIVERED CAMP"]).all()
            if not bundleobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'bundle_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html")
            else:  
                bundle_list=[]  
                serialzier_data = QPBundleListSerialzer(bundleobj,many=True)
                bundle_list.append(serialzier_data.data)
                return format_response(True,"success",data={'bundle_list':bundle_list},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_allocation.html")

class CampwiseBundleListWithCount(ListAPIView):

    def get(self, request):
        try:
            camps = CampMasterSerializers(CampMaster.objects.filter(status_id=ACTIVE_STATE).all(), many=True).data
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                {
                    'camps': camps
                }, 
                status_code=status.HTTP_200_OK, 
                template_name="bundle_generation/bundle_camp_allocation_with_count.html"
            )
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_allocation_with_count.html")


class BundleListView(ListAPIView): 
    def post(self,request):
        try:
            user=request.user
            created_by=user
            bundle_id_list = request.data["bundle_id_list"]
            bundleobj=BundleMaster.objects.filter(id__in=bundle_id_list,status__label__in=["COLLECTED","GENERATED"]).all()
            if not bundleobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'exam_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html")
            else:  
                bundle_list=[]  
                serialzier_data = QPBundleListSerialzer(bundleobj,many=True)
                bundle_list.append(serialzier_data.data)
                campobj=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE)).all()
                campserialiser=CampListSerialzer(campobj,many=True)
                cmpdata = campserialiser.data
                subcamp = SubCampMaster.objects.filter(camp_id = campserialiser.data[0]["id"],status_id=ACTIVE_STATE)
                subcamplist = []
                for i in subcamp:
                    subcampdict = {
                        "id":i.id,
                        "name":i.name,
                    }
                    subcamplist.append(subcampdict)
                
                if not subcamplist:
                    subcamplist = "NA"
                return format_response(True,"success",data={'bundle_list':bundle_list,"camplist":campserialiser.data,"subcamplist":subcamplist},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html") 
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_allocation.html")


class BundleAlocateToCamp(ListAPIView): 
    def post(self,request):
        try:
            user=request.user
            created_by=user
            created_on=timezone.now() 
            bundle_id_list = request.data["bundle_id_list"]
            camp_id=request.data["camp_id"]
            subcamp_id=request.data["subcamp_id"]
            bundleobj=BundleMaster.objects.filter(id__in=bundle_id_list,status__label__in=["COLLECTED","GENERATED"]).all()
            bundleslipdata=BundleSlip.objects.filter(bundle_id__in=bundle_id_list,status__label__in=["COLLECTED","GENERATED"]).all()
            stateid=State.objects.get(label="DELIVERED UNIVERSITY")
            newlist=[]
            if not (bundleobj or bundleslipdata):
                return format_response(False,BUNDLE_NOT_FOUND_MSG,data={},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html") 
            for bundle in bundleobj:
                bundle.status=stateid
                bundle.comments="DELIVERED UNIVERSITY"
                bundle.updated_by=request.user
                bundle.updated_on=timezone.now() 
                bulk_update_with_history(bundleobj, BundleMaster, ['status','comments','updated_by','updated_on'], batch_size=500)
            for bundleslip in bundleslipdata:
                bundleslip.status=stateid
                bundleslip.comments="DELIVERED UNIVERSITY"
                bundleslip.updated_by=request.user
                bundleslip.updated_on=timezone.now()                    
                bulk_update_with_history(bundleslipdata, BundleSlip, ['status','comments','updated_by','updated_on'], batch_size=500)
            for j in bundle_id_list:
                BundleCampobj = BundleCamp(bundle_id=j,camp_id=camp_id,sub_camp_id = subcamp_id,created_by=user,created_on=created_on,status=stateid,comments="DELIVERED UNIVERSITY")                
                newlist.append(BundleCampobj)
            bundle_objs = bulk_create_with_history(newlist, BundleCamp, batch_size=500)
            return format_response(True,BUNDLE_ALLOCATED_MSG,status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html")
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_allocation.html")
        
        
class CampList(ListAPIView):
    
    def get(self,request):
        try:


            campObj = CampMaster.objects.filter(status__label="ACTIVE").all()
            
            campserializer = CampSerialzer(campObj,many=True)
            return format_response(True,FETCH_SUCCESS_MSG,data = {"camp_list":campserializer.data,},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="bundle_generation/bundle_camp_list.html")         

class SuCampList(ListAPIView):
    
    def post(self,request):
        try:
            campid = request.data["campid"]

            subcamp = SubCampMaster.objects.filter(camp_id = campid,status_id=ACTIVE_STATE).exclude(camp_closure='closed')
            subcamplist = []
            for i in subcamp:
                subcampdict = {
                    "id":i.id,
                    "name":i.name,
                }
                subcamplist.append(subcampdict)
            
            if not subcamplist:
                subcamplist = "NA"
            
            return format_response(True,FETCH_SUCCESS_MSG,data = {"subcamplist":subcamplist},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="bundle_generation/bundle_camp_list.html")         
        
class CampWiswQpcode(ListAPIView):
    
    def post(self,request):
        try:



            camp_id = request.data["camp_id"]
            user = request.user
        
            qp_codes = BundleCamp.objects.filter(camp_id=camp_id,status__label__in=["COLLECTED","GENERATED","DELIVERED UNIVERSITY","DELIVERED CAMP"]).exclude(sub_camp__camp_closure='closed').values("bundle__qp_code")
            qp_query = QuestionPaper.objects.filter(status_id=ACTIVE_STATE,qp_code__in=qp_codes)
            if not qp_query:
                return format_response(True,"qpnot found",data={'bundle_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")
                
            qp_codeserializer = CampQuestionPaperSerialzer(qp_query,many=True)
            templist=list(unique_everseen(qp_codeserializer.data))
            
            return format_response(True,QP_CODE_CAMP_SUCCESS_MSG,data = {"qp_code_list":templist,},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")
        except Exception as e:
          
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="bundle_generation/bundle_camp_list.html")       
        

class CampwiseBundleList(ListAPIView): 
    
    def post(self,request):
        try:
         
            user=request.user
            created_by=user
            qp_code = request.data["qp_code"]
           
            bundleobj=BundleMaster.objects.filter(qp_code=qp_code,exam_center__isnull=False,status__label__in=["COLLECTED","GENERATED","DELIVERED UNIVERSITY","DELIVERED CAMP"]).all()
        
            if not bundleobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'bundle_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")
            else:  
                bundle_list=[]  
                
                serialzier_data = CampBundleListSerialzer(bundleobj,many=True)
                # bundle_list.append(serialzier_data.data)
                return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data={'bundle_list':serialzier_data.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")
        except Exception as e:
          
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_list.html")
            
            
class CampBundleView(ListAPIView):
   
    def post(self,request):
        try:
            created_by = request.user.id
           
            bundle_id = request.data['bundle_id']
            bundleslipdata=BundleSlip.objects.filter(bundle_id=bundle_id).first()
            slipdata=bundleslipdata.slip_data
            # slipdatanew=ast.literal_eval(slipdata)
            slipdatanew=json.loads(slipdata)
            bundlecode=slipdatanew.get("bundle_code")
            val="".join(bundlecode.split("|"))
            slipdatanew["bundle_code"] = val
            
            bundlecampobj=BundleCamp.objects.filter(bundle_id=bundle_id).first()
            date_of_distribution=bundlecampobj.created_on
            date_of_distribution_splitdate=date_of_distribution.strftime('%d-%m-%Y')
            
            date_of_receival=bundlecampobj.updated_on
            date_of_receval_splitdate=date_of_distribution.strftime('%d-%m-%Y')
            
            Bundlematerobj=BundleMaster.objects.filter(id=bundle_id).first()
            total_count=Bundlematerobj.total_count
            statusname=Bundlematerobj.status.label
            
            
            slipdatanew.update({"date_of_distribution":date_of_distribution_splitdate,"date_of_receival":date_of_receval_splitdate,"total_count":total_count,"status":statusname})
            
            bundle_record= BundleMaster.history.filter(id=bundle_id).all()       
            serializer= BundlerecordHistorySerializer(bundle_record,many=True)
           
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data={"bundle_data":slipdatanew,"history":serializer.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")                
        except BundleSlip.DoesNotExist:
            return format_response(False,BUNDLE_NOT_FOUND_MSG,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_404_NOT_FOUND,template_name="bundle_generation/bundle_camp_list.html")
        except Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_list.html")
            
            
            
class BundleReallocation(APIView):
    def post(self,request):
        try:
            created_by = request.user.id
            bundle_id = request.data['bundle_id']
            
            Bundobj=BundleCamp.objects.filter(bundle_id=bundle_id).first()
            
            Bundlemastobj=BundleMaster.objects.filter(id=bundle_id).first()
            
            bundstatus=Bundobj.status_id
            
            if bundstatus==DELIVERED_UNIVERSITY:
             
                Bundobj.delete()
                bundle_master = BundleMaster.objects.get(id=bundle_id)
                
                
                bundle_master.status_id= COLLECTED
                
                
                bundle_master.save()
                

                
                return format_response(True,BUNDLE_CANCEL_SUCCESS,data={ "bundle_id":bundle_id},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_list.html")                

        except Exception as e:
            
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_camp_list.html")
class AOQpcodeList(APIView): 
    def get(self,request):
        try:
            jsondata = request.GET.get
            CampRoleAllocationobj=CampRoleAllocation.objects.filter(camp_user=request.user,camp_group__group__name="Administrative Officer",status_id=ACTIVE_STATE).first()
            campschl=CampRoleAllocationobj.camp_schedule.id
            CampScheduleobj=CampSchedule.objects.filter(id=campschl).first()
            BundleCampobj=BundleCamp.objects.filter(sub_camp_id=CampScheduleobj.sub_camp.id).all()
            bundlelist=[]
            for i in BundleCampobj:
                bundlelist.append(i.bundle.id)
            BundleMasterobj=BundleMaster.objects.filter(id__in=bundlelist).all()
            qpcode_list_serializer=QpcodeListSerializer(BundleMasterobj,many=True)
            templist=list(unique_everseen(qpcode_list_serializer.data))
            return format_response(True,"success",data={"qp_code_list":templist},status_code=status.HTTP_201_CREATED,template_name="bundle_generation/ao_bundle_allocation_list.html")
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/ao_bundle_allocation_list.html")
        
        
        
        
        
        
class AOBundleList(ListAPIView): 
    
    def post(self,request):
        try:
         
            user=request.user
            created_by=user
            qp_code = request.data["qp_code"]
            CampRoleAllocationobj=CampRoleAllocation.objects.filter(camp_user=request.user,camp_group__group__name="Administrative Officer",status_id=ACTIVE_STATE).first()
          
            campschl=CampRoleAllocationobj.camp_schedule.id
           
            CampScheduleobj=CampSchedule.objects.filter(id=campschl).first()
            BundleCampobj=BundleCamp.objects.filter(sub_camp_id=CampScheduleobj.sub_camp.id).all()
            bundlelist=[]
            for i in BundleCampobj:
                bundlelist.append(i.bundle.id)
            BundleMasterobj=BundleMaster.objects.filter(id__in=bundlelist,qp_code=qp_code).all()
            if not BundleMasterobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'bundle_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/ao_bundle_allocation_list.html")
            else: 
                campname=CampScheduleobj.sub_camp.name
                schedulecamp=CampScheduleobj.camp_display_name
                start_date=CampScheduleobj.start_date
                start_date_splitdate=start_date.strftime('%d-%m-%Y')
                end_date=CampScheduleobj.end_date
                end_date_splitdate=end_date.strftime('%d-%m-%Y')
                BundleCampobj=BundleCamp.objects.filter(sub_camp_id=CampScheduleobj.sub_camp.id).all()
                allocated_bundle_count=len(BundleCampobj)
                ReceBundleCampobj=BundleCamp.objects.filter(sub_camp_id=CampScheduleobj.sub_camp.id,status__label__in=["RECEIVED","EVALUATED","DELIVERED CAMP"]).all()
                received_bundle_count=len(ReceBundleCampobj)
                pending_bundle_count=allocated_bundle_count-received_bundle_count
                
                bundle_list=[]  
                
                serialzier_data = CampBundleListSerialzer(BundleMasterobj,many=True)
                # bundle_list.append(serialzier_data.data)
                return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data={'bundle_list':serialzier_data.data,"campname":campname,"schedulecamp":schedulecamp,"start_date":start_date_splitdate,"end_date":end_date_splitdate,"allocated_bundle_count":allocated_bundle_count,"received_bundle_count":received_bundle_count,"pending_bundle_count":pending_bundle_count},status_code=status.HTTP_200_OK,template_name="bundle_generation/ao_bundle_allocation_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
          
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/ao_bundle_allocation_list.html")
        
        
        
class AOBundleView(ListAPIView):
       
    def post(self,request):
        try:
            created_by = request.user.id
           
            bundle_id = request.data['bundle_id']
            
            bundlecampobj=BundleCamp.objects.filter(bundle_id=bundle_id).first()
            date_of_distribution=bundlecampobj.created_on
            date_of_distribution_splitdate=date_of_distribution.strftime('%d-%m-%Y')
            
            date_of_receival=bundlecampobj.updated_on
            date_of_receval_splitdate=date_of_distribution.strftime('%d-%m-%Y')
            
            Bundlematerobj=BundleMaster.objects.filter(id=bundle_id).first()
            total_count=Bundlematerobj.total_count
            statusname=Bundlematerobj.status.label
            programme_course_semester=Bundlematerobj.programme_course_semester.id
            ExaminationScheduleobj=ExaminationSchedule.objects.filter(programme_semester_course_id=programme_course_semester).first()
            examdate=ExaminationScheduleobj.start_date
            examsplitdate=examdate.strftime('%d-%m-%Y')
            examname=ExaminationScheduleobj.exam.title
            examcode=ExaminationScheduleobj.exam.code
            
            ProgrammeCourseSemesterobj=ProgrammeCourseSemester.objects.filter(id=programme_course_semester).first()
            if ProgrammeCourseSemesterobj.sub_course:
                coursename=ProgrammeCourseSemesterobj.course.name +" ("+ ProgrammeCourseSemesterobj.sub_course.name +")"
            else:
                coursename= ProgrammeCourseSemesterobj.course.name
            course_code=ProgrammeCourseSemesterobj.course.code

            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data={"examname":examname,"examcode":examcode,"coursename":coursename,"course_code":course_code,"examsplitdate":examsplitdate,"total_count":total_count,"date_of_distribution":date_of_distribution_splitdate,"date_of_receival":date_of_receval_splitdate,"status":statusname},status_code=status.HTTP_200_OK,template_name="bundle_generation/ao_bundle_allocation_list.html")                
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/ao_bundle_allocation_list.html")

class BundleListReports(ListAPIView):
    def get(self,request):
        try:
   
            user=request.user
            disticts=District.objects.all()
            district_data=DistrictSerializers(disticts,many=True).data
            #
           
            data={
                "districts":district_data
            }
            
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK,template_name="bundle_generation/Exam_centre_bundle_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/Exam_centre_bundle_list.html")


    def post(self,request):
        try:
   
            user=request.user
            
            exam_center_id=request.data.get("exam_center")
            exam_date=request.data.get("exam_date")
            
           
            bundles=BundleMaster.objects.select_related('exam_center','programme_course_semester','programme_course_semester__course','programme_course_semester__programme_semester','programme_course_semester__programme_semester__programme').filter(exam_center_id=exam_center_id,exam_center__examinationcenterexammapping__exam__schedule_list__start_date=exam_date).all()
            
            bundle_data=BundleWiseViewSerialzer(bundles,many=True).data
           
            bundle_data=list(unique_everseen(bundle_data))
            bundle_in_Collected=len(list(filter(lambda x:x.get("statusname")!=BUNDLE_GENERATED,bundle_data)))
            total_bundles=len(bundle_data)
            data={
                "bundles":bundle_data,
                "total_bundle_generated":total_bundles,
                "total_bundle_collected":bundle_in_Collected
            }
            
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK,template_name="bundle_generation/Exam_centre_bundle_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/Exam_centre_bundle_list.html")



class BundleListReportsExaminationCenters(ListAPIView):
    def post(self,request):
        try:
   
            user=request.user
            
            district_id=request.POST.get("district_id")
            
            exam_ceters=ExaminationCenter.objects.select_related('College','College__district').filter(status__label=ACTIVE,College__district_id=district_id).all()
            exam_centers_data=ExaminationCenterSerializerDistrictWise(exam_ceters,many=True).data
            data={
                "exam_centers":exam_centers_data
            }
            
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK,template_name="bundle_generation/Exam_centre_bundle_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/Exam_centre_bundle_list.html")

class BundleListReportsList(ListAPIView):

    def get(self,request):

        user=request.user
       
        
        return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data={},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_collection_report.html")
    def post(self,request):
        try:
   
            user=request.user
            
            exam_id=request.data.get("exam_id")
            # exam_date=request.POST.get("exam_date")

            exam_center_mapping=ExaminationCenterExamMapping.objects.filter(exam_id=exam_id).all().distinct().values_list('exam_center_id')
            
            bundle_data=BundleMaster.objects.filter(exam_center__in=exam_center_mapping).all()
            exam_details=list(ExamWiseBundleDetails(bundle_data,many=True).data)

            
            exam_details=unique_everseen(exam_details)
            
            
            data={
                "bundles":exam_details
                
            }
           
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_collection_report.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_collection_report.html")




class BundleReportsExamination(ListAPIView):

    def post(self,request):
        try:
           
            exam_date=request.data.get('exam_date')
           
            exam_ceters=Examination.objects.filter(status__label=ACTIVE).prefetch_related('schedule_list').filter(schedule_list__start_date=exam_date).all().distinct()
            
            exam_data=ExamSerializerforBundleReport(exam_ceters,many=True).data
            
            exam_date=unique_everseen(exam_date)
            data={
                "exams":exam_data
            }
            
            return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_collection_report.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/bundle_collection_report.html")
            
    
class CampSheduleByCampID(ListAPIView):

    def post(self, request):
        try:
            camp = CampMaster.objects.get(pk=request.data['camp_id'])
            sub_camps = SubCampMaster.objects.filter(camp_id=camp.id).distinct().values_list('id')
            camp_schedule = CampSchedule.objects.filter(sub_camp_id__in=sub_camps, status_id=ACTIVE_STATE).distinct()
            camp_schedule_data = CampScheduleSerializers(camp_schedule, many=True).data
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                {
                    'camp_schedule': camp_schedule_data
                }, 
                status_code=status.HTTP_200_OK, 
                template_name="bundle_generation/bundle_camp_allocation_with_count.html"
            )
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="bundle_generation/bundle_camp_allocation_with_count.html")


class DistrictsByQPCode(ListAPIView):

    def post(self, request):
        try:
            bundles = BundleMaster.objects.filter(
                qp_code=request.data['qp_code'],
                status__label__in=["COLLECTED","GENERATED"]
            ).distinct().values_list('exam_center_id')
            districts = ExaminationCenter.objects.filter(
                pk__in=bundles,
                status_id=ACTIVE_STATE
            ).distinct()
            dist = []
            for x in districts:
                if x.College.district.id != request.data['camp_id']:
                    dist.append(DistrictSerializers(District.objects.get(pk=x.College.district.id)).data)

            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                {
                    'districts': dist
                }, 
                status_code=status.HTTP_200_OK, 
                template_name="bundle_generation/bundle_camp_allocation_with_count.html"
            )
        except Exception as e:
            print(e)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="bundle_generation/bundle_camp_allocation_with_count.html")


class BundleListBySheetCount(ListAPIView):

    def post(self, request):
        try:
            qp_code = request.data["qp_code"]
            bundleobj=BundleMaster.objects.filter(
                qp_code=qp_code,
                status__label__in=["COLLECTED","GENERATED"],
                exam_center__College__district__in=request.data["district"]
            ).all()
            if not bundleobj:
                return format_response(
                    True,
                    BUNDLE_NOT_FOUND_MSG,
                    data={'bundle_list':"NA"},
                    status_code=status.HTTP_200_OK,
                    template_name="bundle_generation/bundle_camp_allocation_with_count.html"
                )
            else:  
                bundle_list=[]
                for x in  bundleobj:
                    count_enterd = request.data["answer_sheet_count"]
                    total_count = x.total_count
                    serialzier_data = QPBundleListSerialzer(x)
                    bundle_list.append(serialzier_data.data)

                return format_response(
                    True,
                    "success",
                    data={'bundle_list':bundle_list, "selected_as_count":count_enterd},
                    status_code=status.HTTP_200_OK,
                    template_name="bundle_generation/bundle_camp_allocation_with_count.html"
                )
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,template_name="bundle_generation/bundle_camp_allocation_with_count.html")


class BundleListAssignToCamp(ListAPIView):

    def post(self, request):
        try:
            qp_code = request.data["qp_code"]
            camp = request.data["camp"]
            camp_schedule = request.data["camp_schedule"]
            district = request.data["district"]
            answer_sheet_count = request.data["answer_sheet_count"]
            user=request.user
            created_by=user
            created_on=timezone.now() 
            sub_camp = CampSchedule.objects.get(pk=camp_schedule)
            bundleobj=bundleobj=BundleMaster.objects.filter(
                qp_code=qp_code,
                status__label__in=["COLLECTED","GENERATED"],
                exam_center__College__district__in=request.data["district"]
            ).all()

            stateid=State.objects.get(label="DELIVERED UNIVERSITY")
            newlist=[]

            if not (bundleobj or bundleslipdata):
                return format_response(False,BUNDLE_NOT_FOUND_MSG,data={},status_code=status.HTTP_200_OK,template_name="bundle_generation/bundle_camp_allocation.html") 
            
            needed_bundle = []
            count_list = []
            bundle_id_list=[]
            total_count = 0

            for bundle in bundleobj:
                count_list.append(bundle.total_count)
                total_count += bundle.total_count

            for bundle in bundleobj:
                if bundle.total_count == int(answer_sheet_count):
                    needed_bundle.append(bundle)
                    bundle_id_list.append(bundle.id)
                    break
                elif bundle.total_count < int(answer_sheet_count):
                    nearest = min(count_list, key=lambda x:abs(x-int(answer_sheet_count)))
                    if bundle.total_count == nearest:
                        needed_bundle.append(bundle)
                        bundle_id_list.append(bundle.id)
                        break
                    else:
                        pass
                else:
                    final_count += bundle.total_count
                    if final_count < int(answer_sheet_count):
                        needed_bundle.append(bundle)
                        bundle_id_list.append(bundle.id)
                    else:
                        break

            bundleslipdata = BundleSlip.objects.filter(bundle_id__in=bundle_id_list,status__label__in=["COLLECTED","GENERATED"]).all()

            for bundle in needed_bundle:
                bundle.status=stateid
                bundle.comments="DELIVERED UNIVERSITY"
                bundle.updated_by=request.user
                bundle.updated_on=timezone.now() 
            bulk_update_with_history(needed_bundle, BundleMaster, ['status','comments','updated_by','updated_on'], batch_size=500)

            for bundleslip in bundleslipdata:
                bundleslip.status=stateid
                bundleslip.comments="DELIVERED UNIVERSITY"
                bundleslip.updated_by=request.user
                bundleslip.updated_on=timezone.now()                    
            bulk_update_with_history(bundleslipdata, BundleSlip, ['status','comments','updated_by','updated_on'], batch_size=500)

            for j in bundle_id_list:
                already_exist = BundleCamp.objects.filter(bundle_id=j, camp_id=camp, status=stateid).distinct()
                if len(already_exist) == 0:
                    BundleCampobj = BundleCamp()
                    BundleCampobj.bundle_id=j
                    BundleCampobj.camp_id=camp
                    if sub_camp:
                        BundleCampobj.sub_camp_id=sub_camp.sub_camp.id
                    BundleCampobj.created_by=user
                    BundleCampobj.created_on=created_on
                    BundleCampobj.status=stateid
                    BundleCampobj.comments="DELIVERED UNIVERSITY"
                    BundleCampobj.save()
                    newlist.append(BundleCampobj)
            bundle_objs = bulk_create_with_history(newlist, BundleCamp, batch_size=500)
            return format_response(True, BUNDLE_ALLOCATED_MSG, status_code=status.HTTP_200_OK, template_name="bundle_generation/bundle_camp_allocation_with_count.html")
        except Exception as e:
            return format_response(False, BAD_GATEWAY,{}, BAD_GATEWAY_ERROR_CODE, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, template_name="bundle_generation/bundle_camp_allocation_with_count.html")



class RevaluationQPwiseBundleList(ListAPIView): 
    def get(self,request):
        return format_response(True,BUNDLE_FETCH_SUCCESS_MSG,{},status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
    def post(self,request):
        try:
            user=request.user
            created_by=user
            qp_code = request.data["qp_code"]
            bundleobj=BundleMaster.objects.filter(qp_code=qp_code).all()
            bundlelist=[] 
            for i in bundleobj:
                bundlelist.append(i.id)
            RevaluationBundleobj=RevaluationBundle.objects.filter(bundle_id__in=bundlelist,status__label__in=["COLLECTED","GENERATED","DELIVERED UNIVERSITY","DELIVERED CAMP"]).all()
            if not RevaluationBundleobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'bundle_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
            else:  
                bundle_list=[] 
                serialzier_data = QPRevaluationBundleListSerialzer(RevaluationBundleobj,many=True)
              
                bundle_list.append(serialzier_data.data)
                return format_response(True,"success",data={'bundle_list':bundle_list},status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")

class RevaluationBundleListView(ListAPIView): 
    def post(self,request):
        try:
            user=request.user
            created_by=user
            bundle_id_list = request.data["bundle_id_list"]
            bundleobj=RevaluationBundle.objects.filter(bundle_id__in=bundle_id_list,status__label__in=["COLLECTED","GENERATED"]).all()
            if not bundleobj:
                return format_response(True,BUNDLE_NOT_FOUND_MSG,data={'exam_list':"NA"},status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
            else:  
                bundle_list=[]  
                serialzier_data = QPRevaluationBundleListSerialzer(bundleobj,many=True)
                bundle_list.append(serialzier_data.data)
                campobj=CampMaster.objects.filter(status=State.objects.get(label=ACTIVE)).all()
                campserialiser=CampListSerialzer(campobj,many=True)
                return format_response(True,"success",data={'bundle_list':bundle_list,"camplist":campserialiser.data},status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
        except Exception as e:
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")    
        
        
class RevaluationBundleAlocateToCamp(ListAPIView): 
    def post(self,request):
        try:
            user=request.user
            created_by=user
            created_on=timezone.now() 
            bundle_id_list = request.data["bundle_id_list"]
            camp_id=request.data["camp_id"]
            revaluationbundleobj=RevaluationBundle.objects.filter(bundle_id__in=bundle_id_list,status__label__in=["COLLECTED","GENERATED"]).all()
            newlist=[]
            if not (revaluationbundleobj):
                return format_response(False,BUNDLE_NOT_FOUND_MSG,data={},status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html") 
            bundlelist=[]
            stateid=State.objects.get(label="DELIVERED UNIVERSITY")
            for rebundle in revaluationbundleobj:
                bundlelist.append(rebundle.bundle.id)
                rebundle.status=stateid
                rebundle.comments="DELIVERED UNIVERSITY"
                rebundle.updated_by=request.user
                rebundle.updated_on=timezone.now()                    
                bulk_update_with_history(revaluationbundleobj, RevaluationBundle, ['status','comments','updated_by','updated_on'], batch_size=500)
            bundleobj=BundleMaster.objects.filter(id__in=bundlelist,status__label__in=["COLLECTED","GENERATED"]).all()
            bundleslipdata=BundleSlip.objects.filter(bundle_id__in=bundlelist,status__label__in=["COLLECTED","GENERATED"]).all()
            
            for bundle in bundleobj:
                bundle.status=stateid
                bundle.comments="DELIVERED UNIVERSITY"
                bundle.updated_by=request.user
                bundle.updated_on=timezone.now() 
                bulk_update_with_history(bundleobj, BundleMaster, ['status','comments','updated_by','updated_on'], batch_size=500)
          
            for bundleslip in bundleslipdata:
                bundleslip.status=stateid
                bundleslip.comments="DELIVERED UNIVERSITY"
                bundleslip.updated_by=request.user
                bundleslip.updated_on=timezone.now()                    
                bulk_update_with_history(bundleslipdata, BundleSlip, ['status','comments','updated_by','updated_on'], batch_size=500)
           
                
            for j in bundle_id_list:
                BundleCampobj = BundleCamp(bundle_id=j,camp_id=camp_id,created_by=user,created_on=created_on,status=stateid,comments="DELIVERED UNIVERSITY")
                newlist.append(BundleCampobj)
         
            bundle_objs = bulk_create_with_history(newlist, BundleCamp, batch_size=500)
            return format_response(True,BUNDLE_ALLOCATED_MSG,status_code=status.HTTP_200_OK,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
        except Exception as e:
           
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name="bundle_generation/revaluation_bundle_camp_allocation.html")
