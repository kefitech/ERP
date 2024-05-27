from re import L, T
from sys import exc_info
from unicodedata import name
from django.db import close_old_connections
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse, request
# from typing_extensions import Required
from util.models import *
from util.serializers import *
from django.http import HttpResponse, Http404  # witten httpresponse
from django.shortcuts import get_object_or_404  # 404 if object is not exists
from rest_framework.views import APIView  # normal view can written API data
# get a perticular response every thing is okey then give 200 response
from rest_framework.response import Response
from rest_framework import status  # basically sent back status
from django.contrib import messages
from django.contrib.auth.models import User, Group
import json
from util.constants import *
from util.urls import *
import logging
import traceback
from rest_framework import generics
import datetime
from django.utils import timezone
from django.db.models import Q
from rest_framework.exceptions import APIException
from django.contrib.auth import authenticate, login as lg, logout
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.authtoken.models import Token
import random
from rest_framework import permissions
from rest_framework.generics import ListAPIView
from django.contrib import messages  # message
# email
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.core.mail import EmailMessage
from django.conf import settings
from django.core.mail import send_mail
from django.core import mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from .serializers import *
from django.core.exceptions import PermissionDenied
logger = logging.getLogger(__name__)
from django.http import JsonResponse
from django.core import serializers

class UserList(APIView):

    def get(self, request):
        try:
            section = SectionMaster.objects.all()


            designations = Group.objects.filter(
            name__in=['Deputy Registrar', 'Assistant Registrar', 'Joint Registrar',
                    'Section Officer', 'Assistant Section Officer', 'SDC', 'SMP',
                    'Messenger', 'Section Officer (M&C)', 'Section Officer (Tabulation)',
                    'Section Officer (M&C III)', 'Receiver']
            )


            return format_response(
                True,
                'success',
                data={'sec': section,"desgn":designations},
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )

    def post(self, request):
        try:
            chc=request.data['checkbox']

            if not chc:
                section_id = request.data['section']
                subsection_id = request.data['subsection_id']
                user_name = StaffSection.objects.filter(sub_section__section__id=section_id,sub_section_id=subsection_id,status_id__in=[ACTIVE_STATE,INACTIVE_STATE])
                user_list = SectionSerializer(user_name, many=True).data
                user_list.sort(key=lambda x: x.get("name"))

                
                return format_response(True, STAFF_REG_FETCH_MSG, data={'userlist': user_list}, status_code=status.HTTP_201_CREATED, template_name='user_list.html')
            else:
                
                user_name = StaffSection.objects.all()
                user_list = SectionSerializer(user_name, many=True).data
                user_list.sort(key=lambda x: x.get("name"))

                    
                return format_response(True, STAFF_REG_FETCH_MSG, data={'userlist': user_list}, status_code=status.HTTP_201_CREATED, template_name='user_list.html')
            


       
          

            
            

           

            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )


class Subsectionview(APIView):

    def get(self, request):
        try:
            
            jsondata = request.GET.get
            sec_id = jsondata("section_id")
            sub_name = SubsectionMaster.objects.filter(section=sec_id)
            sub_id = SubSectionserializer(sub_name,many=True).data

            return format_response(
                True,
                'success',
                data={'sec_id': sub_id},
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )



class UserDisplay(APIView):

    def get(self, request):
        try:
           
           
            jsondata = request.GET.get
            emp = jsondata("empl")
            userid = StaffBase.objects.get(employee_code=emp).user_id
            
            userobj = User.objects.filter(id=userid).first()

            email=userobj.email
            print(email)

           
            group_id = userobj.groups.all()
            group = group_id.values_list('name')
           
            

            user_profile = UserProfiles.objects.filter(user_id=userid).values('full_name', 'mobile_number').first()
            name = user_profile['full_name']
            mobile = user_profile['mobile_number']
            
            print("Status",userobj.is_active)
            user_status=userobj.is_active

            sections=StaffSection.objects.filter(
                staff__employee_code=emp,
                status_id__in=[ACTIVE_STATE,INACTIVE_STATE]
            )

            sec=[]
            for i in sections:
                sec.append(i.sub_section.name)

           

            
            return format_response(
                True,
                'success',
                data={'empl': emp, 'des': group,
                      'finame': name,'ema': email, 'mobi': mobile,
                      "sections":sec,"userstatus":user_status
                      
                      },
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )

            
class EditDisplay(APIView):

    def post(self,request):
        try:
            jsondata = request.data
            uemp =jsondata["empl"]
            staff_base = StaffBase.objects.select_related('user').get(employee_code=uemp)
            user_obj = staff_base.user

            group = user_obj.groups.values_list('id', 'name')

            email = user_obj.email
            mobile = UserProfiles.objects.get(user=user_obj).mobile_number
            first_name = user_obj.first_name
            last_name = user_obj.last_name
                    
       
            designations = Group.objects.filter(
                name__in=['Deputy Registrar', 'Assistant Registrar', 'Joint Registrar',
                        'Section Officer', 'Assistant Section Officer', 'SDC', 'SMP',
                        'Messenger', 'Section Officer (M&C)', 'Section Officer (Tabulation)',
                        'Section Officer (M&C III)', 'Receiver']
            )
         
            designations_data = serializers.serialize('json', designations)
           

            return format_response(
                True,
                'success',
                data={'empl':uemp, 'edes': group,
                      'fname': first_name,'lname':last_name, 'emai': email, 'mobi': mobile,
                     'des':designations_data
                      
                      },

                
                status_code=status.HTTP_200_OK,
                template_name='user_list.html'
            )
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                INTERNAL_SERVER_ERROR,
                {},
                INTERNAL_SERVER_ERROR,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='user_list.html'
            )





class Designation(APIView):
    def get(self, request):
        try:
           
            designations = Group.objects.filter(
                name__in=['Deputy Registrar', 'Assistant Registrar', 'Joint Registrar',
                        'Section Officer', 'Assistant Section Officer', 'SDC', 'SMP',
                        'Messenger', 'Section Officer (M&C)', 'Section Officer (Tabulation)',
                        'Section Officer (M&C III)', 'Receiver']
            )
            designations_data = serializers.serialize('json', designations)

            return JsonResponse({'Desig': designations_data}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(e, exc_info=True)
            return JsonResponse({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class UpdateDisplay(APIView):

    def put(self,request):
        try:
            useremp = request.data["empcode"]
            firname = request.data["fname"]
            lastname = request.data["lname"]
            email = request.data["mail"]
            mobile = request.data["mob"]
            designation = request.data["desi"]


            userid = StaffBase.objects.get(employee_code=useremp).user_id
            edit_user= User.objects.filter(id=userid).first()
            edit_user.first_name=firname
            edit_user.last_name=lastname
            edit_user.email=email
            edit_user.save()
            edit_prof = UserProfiles.objects.filter(user_id=userid).first()
            edit_prof.mobile_number = mobile
            edit_prof.full_name=firname+" "+lastname
            edit_prof.save()

            user_designation=Group.objects.get(id=designation)
            edit_user.groups.clear() 
            edit_user.groups.add(user_designation)

            return format_response(True,STAFF_EDIT_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')



class DeleteDisplay(APIView):

    def put(self,request):
        try:
            
            jsondata = request.data
            
            uname =jsondata["emp"]
            userid = StaffBase.objects.get(employee_code=uname).user_id
            deletestatus = State.objects.get(label=DELETE)
            del_id = UserProfiles.objects.filter(user_id=userid).last()
            del_id.status = deletestatus
            del_id.save()
            
            del_staffbase = StaffBase.objects.filter(user_id=userid).last()
            del_staffbase.status = deletestatus
            del_staffbase.save()
            staffid = StaffBase.objects.get(employee_code=uname).id
            del_staff = StaffSection.objects.filter(staff_id=staffid)
            for  i in del_staff:
                i.status = deletestatus
                i.save()
        
            proflid = UserProfiles.objects.get(user_id=userid).id
            
            del_addr = UserAddress.objects.filter(user_profile_id=proflid).last()
            if del_addr:
                del_addr.status = deletestatus
                del_addr.save()
           

            
            return format_response(True,STAFF_DELETE_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')


class DeactivateDisplay(APIView):

    def put(self,request):
        try:
           
            jsondata = request.data
            
            uname =jsondata["emp"]


            obj=User.objects.get(username=uname)
        

            obj.is_active=False
            
            obj.save()

            return format_response(True,STAFF_DEACTIVATE_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')



class UserActivate(APIView):

    def put(self,request):

        try:
            jsondata = request.data
            
            uname =jsondata["emp"]

            obj=User.objects.get(username=uname)
        

            obj.is_active=True
            
            obj.save()


            return format_response(True,STAFF_DEACTIVATE_MSG,status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='user_list.html')






class ValidateEmail(APIView):
    def get (self,request):
        jsondata = request.GET.get
        email_data = jsondata('email_data')
        if User.objects.filter(email=email_data).exists():
            return  format_response(True,EMAIL_EXIT_MSG,data={"emai_exit":True},status_code=status.HTTP_201_CREATED,template_name='user_list.html')
        else:
            return format_response(True,EMAIL_NOTEXIT_MSG,data={"emai_exit":False},status_code=status.HTTP_201_CREATED,template_name='user_list.html')



        


class StaffSectionChange(APIView):

    def get(self,request):
        try:

            return format_response(True,STAFF_EDIT_MSG,{},
                                   status_code=status.HTTP_201_CREATED,
                                   template_name="staff_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='staff_list.html')



    def post(self,request):
        try:
            jsondata=request.data
            emp=jsondata["emp"]

            staff = UserProfiles.objects.filter(user__username=emp)
 
            fullname, mob, email, ecode = "", "", "", ""
            for i in staff:
                fullname = i.full_name
                mob = i.mobile_number
                email = i.user.email
                ecode = i.user.username

           
          
            
            return format_response(True,STAFF_EDIT_MSG,data={
                "fname":fullname,"mobile":mob,"email":email,"empcode":ecode,
               
            },
                                   status_code=status.HTTP_201_CREATED,
                                   template_name="staff_list.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST,template_name='staff_list.html')
        



class TransferView(APIView):

    def post(self,request):

        try:

            emp = request.data.get("empl")

            staff_profiles = UserProfiles.objects.select_related('user').filter(user__username=emp)
            staff_sections = StaffSection.objects.filter(staff__employee_code=emp, status_id__in=[ACTIVE_STATE, INACTIVE_STATE])
            subsections = SubsectionMaster.objects.all().values_list('id', 'name')

            user_profile = staff_profiles.first()
            user = user_profile.user

            fullname = user_profile.full_name
            mob = user_profile.mobile_number
            mail = user.email
            ecode = user.username

            group_names = user.groups.values_list('name', flat=True)
            staff_section_names = [section.sub_section.name for section in staff_sections]


            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                {"fname": fullname, "mobile": mob, "email": mail, "empcode": ecode, "staffsection": staff_section_names, "desgn": group_names, "Sec": subsections},
                status_code=status.HTTP_200_OK
            )
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST
            )



            
class TransferSection(APIView):

    def post(self,request):
        
        try:

            user = request.user
            created_by = user
           
            curr_sect=request.data.get("cursect")

            new_sect=request.data.get("newsect")

            emp=request.data.get("employe")

            curr=StaffSection.objects.filter(
                staff__employee_code=emp,
                status_id__in=[ACTIVE_STATE,INACTIVE_STATE]
            )

            sec=[]
            for i in curr:
                sec.append(i.sub_section.name)

            new=[]
            for i in curr_sect:
                new.append(int(i))
            
            for i in new:
                
                name=sec[i]
                qs=StaffSection.objects.filter(
                    staff__employee_code=emp,
                    sub_section__name=name
                )
                for obj in qs:
                    obj.status_id=DELETE_STATE
                    obj.save()
               
            sub_section=[]        
            for i in new_sect:

                section_data =SubsectionMaster.objects.filter(id=i).first()
                section_id = section_data.id
                sub_section.append(section_id)


            staff=StaffBase.objects.filter(employee_code=emp).first()

            for i in sub_section:
                    subsection = SubsectionMaster.objects.get(id=i)
                    staffsection = StaffSection(sub_section=subsection, staff=staff,
                                                created_by=created_by,
                                                status=State.objects.get(label='ACTIVE')) 
                    staffsection.save()         

            return format_response(True,FETCH_SUCCESS_MSG,
                                   {},
                                    status_code=status.HTTP_200_OK)
        
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST
            )






# Add new Section and Subsection 

class AddNewSection(APIView):
    def get(self,request):

        try:

            qs=SectionTypeMaster.objects.all()
            return render(request,"add_section.html",{'Type':qs})
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST
            )

    def post(self,request):
        try:
            user = request.user
            created_by = user
      
        
            sect_name=request.data.get("sect")
            desc=request.data.get("description")
            sec_type=request.data.get("sectiontype")


            last_section=SectionMaster.objects.last()
            
  

            if last_section:
                last_code = last_section.code
                last_number = int(last_code)
               
                new_code = last_number + 1
    

            stype=SectionTypeMaster.objects.get(
                id=sec_type
            )

            sec_obj=SectionMaster(
                name=sect_name,
                code=new_code,
                description=desc,
                section_type=stype,
                created_by=created_by,
                status=State.objects.get(label='ACTIVE')
            )
            sec_obj.save()

           

            return format_response(True,FETCH_SUCCESS_MSG,
                                   {},
                                    status_code=status.HTTP_200_OK,
                                    template_name="add_section.html")
        
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="add_section.html"
            )




class SubsectionAdd(APIView):

    def get(self,request):
        try:

            qs=SectionMaster.objects.all()

            return render(request,"add_subsection.html",{'Type':qs})
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST
            )



    def post(self,request):
        try:
            user = request.user
            created_by = user

            sec_id=request.data.get("secid")
            subname=request.data.get("subname")
            desc=request.data.get("desc")



            last_section=SubsectionMaster.objects.last()


            if last_section:
                new_code = int(last_section.code) + 1
            


            sectionobj=SectionMaster.objects.get(
                id=sec_id
            )

            subsec=SubsectionMaster(
                name=subname,
                code=new_code,
                section=sectionobj,
                description=desc,
                created_by=created_by,
                status=State.objects.get(label='ACTIVE')

            )

            subsec.save()
    



            return format_response(True,FETCH_SUCCESS_MSG,
                                   {},
                                    status_code=status.HTTP_200_OK,
                                    template_name="add_subsection.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="add_subsection.html"
            )





class SubsectionProgramm(APIView):

    def get(self,request):

        try:

            qs=SectionMaster.objects.all()

            pgtype=ProgrammeTypeMaster.objects.all()

            pggrp=ProgrammeGroupMaster.objects.all()

            pgclass=ProgrammeClassMaster.objects.all()

            return render(request, "subsection_prgm.html", {
                "sec": qs,
                "ptype":pgtype,
                "pgrp":pggrp,
                "pclass":pgclass
                })
        
                                    
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="subsection_prgm.html"
            )


    def post(self,request):

        try:
            user = request.user
            created_by = user
            

            sub_id=request.data.get("subid")
            pg_id=request.data.get("pgid")
            des=request.data.get("desc")


            sub=SubsectionMaster.objects.get(id=sub_id)
            pg=Programme.objects.get(id=pg_id)

    

            subprgm_obj=SubsectionProgramme(
                sub_section=sub,
                programme=pg,
                description=des,
                created_by=created_by,
                status=State.objects.get(label='ACTIVE')

            )

            subprgm_obj.save()


            return  format_response(True,FETCH_SUCCESS_MSG,
                                   {},
                                    status_code=status.HTTP_200_OK,
                                    template_name="subsection_prgm.html")
                                  
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="subsection_prgm.html"
            )



class GetProgramme(APIView):

    def get(self,request):
        try:
           

            ptype=request.GET.get("ptype")
            pgrp=request.GET.get("pgp")
            pclass=request.GET.get("pcls")



            pglist=Programme.objects.filter(
                programme_type_id=ptype,
                programme_class_id=pclass,
                programme_group_id=pgrp
            )

            pgl=ProgrammeMasterSerializers(pglist,many=True)

            

            return format_response(True,FETCH_SUCCESS_MSG,
                                   {"pg":pgl.data},
                                    status_code=status.HTTP_200_OK,
                                    template_name="subsection_prgm.html")
        


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="subsection_prgm.html"
            )




class SubsectionProgramRemove(APIView):

    def get(self,request):

        try:
            section = SectionMaster.objects.all()
            return render(request, 'sect_prgm_remove.html',{'sect': section})
            
            
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="sect_prgm_remove.html"
            )
    
    def post(self,request):
        try:

            sub=request.data.get("subid")

            pgd_id=request.data.get("pgid")

           

            for i in pgd_id:
                obj=SubsectionProgramme.objects.filter(
                    sub_section_id=sub,
                    programme_id=i
                ).delete()



            return  format_response(True,FETCH_SUCCESS_MSG,
                                   {},
                                    status_code=status.HTTP_200_OK,
                                    template_name="sect_prgm_remove.html")


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="sect_prgm_remove.html"
            )




class SubsecPrgm(APIView):

    def get(self,request):
        try:

            sub=request.GET.get("sub_id")

            qs=SubsectionProgramme.objects.filter(
                sub_section=sub
            )

            prg=[]

            for i in qs:
                prg.append((i.programme.id,i.programme.title,i.programme.code))

                

            return format_response(True,FETCH_SUCCESS_MSG,
                                   {"prgm":prg},
                                    status_code=status.HTTP_200_OK,
                                    template_name="subsection_prgm.html")
        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="sect_prgm_remove.html"
            )
        



class ResetPassword(APIView):

    def put(self,request):
        try:

            empcode=request.data.get("emp")
            user=User.objects.get(username=empcode)


            new_password = "Staff@1234"              
            user.set_password(new_password)
            user.save()




            return  format_response(True,FETCH_SUCCESS_MSG,
                                   {},
                                    status_code=status.HTTP_200_OK,
                                    template_name="user_list.html")


        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
                template_name="user_list.html"
            )
            