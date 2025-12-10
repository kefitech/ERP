from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.http import HttpResponseNotFound
from django.template.loader import get_template
from django.conf import settings
from util.models import *
from util.serializers import * 
from datetime import datetime as dt  
import requests, socket, paramiko, os 
import json
import psutil 
from .ssh_config import  hostname_qp, port_qp, username_qp, password_qp, remote_file_path_qp  
from django.http import FileResponse  
import io
 
 
######################################################################################################

comments = "FYUGP"
headers = {"Content-Type": "application/json",}
# URL='http://localhost:5000'
URL="http://10.20.20.91" 
#-----------------------------------------------------

addUserActivityLog_url = URL+"/addUserActivityLog"
getColYrofadmn_url = URL+"/getColYrofadmn"
getColYrAdSem_url = URL+"/getColYrAdSem"
getAllCollege_url = URL+"/getAllCollege"
addDateExtension_url = URL+"/addDateExtension"
delDateExtension_url = URL+"/delDateExtension"
getInstitutionPlanDetails_url = URL + "/getInstitutionPlanDetails"
getProgrammeType_url = URL + "/getProgrammeType"
getExaminationType_url = URL + "/getExaminationType"
getQpDeliveryType_url = URL + "/getQpDeliveryType"
getAdmnYear4Exam_url = URL + "/getAdmnYear4Exam"
getExaminationPurpose_url = URL + "/getExaminationPurpose"
addExam_url = URL + "/addExam"
getExamDetails_url = URL + "/getExamDetails"
approveExam_url = URL + "/approveExam" 
deleteExam_url = URL + "/deleteExam" 
getTimeTableExam_url = URL + "/getTimeTableExam"
getCourseDistribution_url = URL + "/getCourseDistribution"
addExamSchedule_url = URL + "/addExamSchedule"
getExamScheduleDetails_url = URL + "/getExamScheduleDetails"
getExamScheduleDetailsWithCourse_url = URL + "/getExamScheduleDetailsWithCourse"
approveExamSchedule_url = URL + "/approveExamSchedule"
deleteExamSchedule_url = URL + "/deleteExamSchedule" 
getColDisc_url = URL + "/getColDisc"
getExamRegisteredCands_url = URL + "/getExamRegisteredCands"
setHallticketStatus_url = URL + "/setHallticketStatus"
getStudentSemRegCors_url = URL + "/getStudentSemRegCors"
getStudentSemRegCorsExam_url = URL + "/getStudentSemRegCorsExam"
getHallticketInstructions_url = URL + "/getHallticketInstructions"
addHallticket_url = URL + "/addHallticket"
chkHallticketPublished_url = URL + "/chkHallticketPublished"
getCourseDesc_url = URL + "/getCourseDesc"
getBasketPrint_url = URL+"/getBasketPrint"
getcrscat_url = URL+"/getCourseCategory"
getColYrAdSemstfdisc_url = URL+"/getColYrAdSemStfDiscDet"
getCourseRegdCandidates_url = URL+"/getCourseRegdCandidates"
getExamScheduledCourses_url = URL + "/getExamScheduledCourses"
getCAentrdCandidates_url = URL + "/getCAentrdCandidates"
getExamRegisteredCandswithCourse_url = URL + "/getExamRegisteredCandswithCourse"
getstfdisccomb_url = URL+"/getColStfDiscDetCombined"
getProgramme_url = URL + "/getProgramme"
getColYrAdSemDisCourse_url = URL+"/getColYrAdSemDisCourse"
approveCAmark_url = URL + "/approveCAmark"
getCAentrdStatus_url = URL + "/getCAentrdStatus"
generateTS_url = URL + "/generateTS"
Statistics_url = URL + "/getResultStatistics"
getExamResultDate_url = URL + "/getExamResultDate"
saveResultDates_url = URL + "/saveResultDates"
getResultWithheldCands_url = URL + "/getResultWithheldCands"
editResultStatus_url = URL + "/editResultStatus"
getExamRegisteredCandsCA_url = URL + "/getExamRegisteredCandsCA"
getexistingDetailsApi_url = URL + "/getExamRegisteredCandsForDateExtension"
addDateExtensionCeEse_url = URL+"/addDateExtensionCeEse"
getRevaluation_Report_url = URL + "/getRevaluationRegisteredCandsForReports"
getExamFeeDetails_url = URL + "/getExamFeeDetails"
getTeacherIndexCardDetails_url = URL + "/getTeacherIndexCardDetails"
addExamScheduleSup_url = URL + "/addExamScheduleSup"
getExamScheduleDetailsSup_url = URL + "/getExamScheduleDetailsSup"
getExamScheduledCoursesOnly_url = URL + "/getExamScheduledCoursesOnly"
setQPSchemeName_url = URL + "/setQPSchemeName"

######################################################################################################

def getuserdetails(request):   
    user = request.user    
    userid = UserProfiles.objects.get(user = user).id
    desig = "staff"  

    context={
        'userid':userid,
        'desig':desig,
    }
    return context

def get_real_ip():
    """
    Get the real IP address of the machine by checking all network interfaces.
    """
    real_ip = None
    for interface, addresses in psutil.net_if_addrs().items():
        for addr in addresses:
            # Look for IPv4 addresses that are not loopback
            if addr.family == socket.AF_INET and addr.address != "127.0.0.1":
                real_ip = addr.address
                break
        if real_ip:
            break
    return real_ip or "0.0.0.0"  # Default to "0.0.0.0" if no valid address is found

def get_client_ip(request):
    """
    Get the IP address of the client making the request.
    """
    ip_address = request.META.get('REMOTE_ADDR', '0.0.0.0')
    # Check if the IP is a loopback address
    if ip_address in ("127.0.0.1", "::1"):
        # Fallback to the real IP from the server's network interfaces
        ip_address = get_real_ip()
    return ip_address


def addLog(request,created_by_id, event_name, description):
    # ip_address = socket.gethostbyname(socket.gethostname())
    ip_address = get_client_ip(request)

    log_response = requests.post(addUserActivityLog_url, headers=headers, json={
                                                            "created_by_id":created_by_id, 
                                                            "event_name":event_name, 
                                                            "description":description, 
                                                            "ip_address":ip_address,
                                                            "app_type":"ERP"
                                                        }) 
    if log_response.status_code == 200:
        log_select = log_response.json() 
    else:
        log_select = []
    return log_select

######################################################################################################

def getColYrofadmn(request,college_id,chk_print):
    yrofadmn_response = requests.post(getColYrofadmn_url, headers=headers, json={"college_id":college_id,"chk_print":chk_print}) 
    if yrofadmn_response.status_code == 200:
        yrofadmn_select = yrofadmn_response.json() 
    else:
        yrofadmn_select = []
    return yrofadmn_select

def getColYrAdSemesterWithvalue (request, college_id, yrofadmn, chk_print) :
    sem_response = requests.post(getColYrAdSem_url, headers=headers, json={"college_id":college_id, "yrofadmn_id":yrofadmn, "chk_print":chk_print}) 
    if sem_response.status_code == 200:
        sem_select = sem_response.json()
    else:
        sem_select = []
    return sem_select

def getAllCollege(request,college_id):
    college_response = requests.post(getAllCollege_url, headers=headers, json={"college_id":college_id}) 
    if college_response.status_code == 200:
        college_select = college_response.json() 
    else:
        college_select = []
    return college_select

def getInstitutionPlanDetails(request):
    ip_response = requests.post(getInstitutionPlanDetails_url, headers=headers) 
    if ip_response.status_code == 200:
        ip_select = ip_response.json() 
    else:
        ip_select = []
    return ip_select

def getProgrammeType(request, user_id):
    pt_response = requests.post(getProgrammeType_url, headers=headers, json={"user_id":user_id}) 
    if pt_response.status_code == 200:
        pt_select = pt_response.json() 
    else:
        pt_select = []
    return pt_select

def getExaminationType(request):
    et_response = requests.post(getExaminationType_url, headers=headers) 
    if et_response.status_code == 200:
        et_select = et_response.json() 
    else:
        et_select = []
    return et_select

def getQpDeliveryType(request):
    qt_response = requests.post(getQpDeliveryType_url, headers=headers) 
    if qt_response.status_code == 200:
        qt_select = qt_response.json() 
    else:
        qt_select = []
    return qt_select

def getAdmnYear4Exam(request):
    ay_response = requests.post(getAdmnYear4Exam_url, headers=headers) 
    if ay_response.status_code == 200:
        ay_select = ay_response.json() 
    else:
        ay_select = []
    return ay_select

def getAdmnYear4Exam(request):
    ay_response = requests.post(getAdmnYear4Exam_url, headers=headers) 
    if ay_response.status_code == 200:
        ay_select = ay_response.json() 
    else:
        ay_select = []
    return ay_select

def getExaminationPurpose(request):
    ep_response = requests.post(getExaminationPurpose_url, headers=headers) 
    if ep_response.status_code == 200:
        ep_select = ep_response.json() 
    else:
        ep_select = []
    return ep_select

def getExamDetails(request):
    e_response = requests.post(getExamDetails_url, headers=headers) 
    if e_response.status_code == 200:
        e_select = e_response.json() 
    else:
        e_select = [] 
    return e_select

def getCourseDistributionExam(request):   
    notfn_title = request.GET.get('notfn_title') 
    sem = request.GET.get('sem') 
    cd_select = getCourseDistribution(request,0,6,sem)   
    return JsonResponse({'Data': cd_select})

def getCourseDistribution(request, pgm_id, batch_id, semester_id):                                                                 
    cd_response = requests.post(getCourseDistribution_url, headers=headers, json={"pgm_id":pgm_id, 
                                                                        "batch_id":batch_id,
                                                                        "semester_id":semester_id
                                                                        }) 
    if cd_response.status_code == 200:
        cd_select = cd_response.json() 
    else:
        cd_select = []  
    return cd_select

def getExamScheduleDetails(request):
    notfn_title = request.GET.get('notfn_title') 
    e_response = requests.post(getExamScheduleDetails_url, headers=headers, json={"notfn_title":notfn_title}) 
    if e_response.status_code == 200:
        e_select = e_response.json() 
    else:
        e_select = []   
    for item in e_select: 
        # Convert start_date to 'DD/MM/YYYY'
        start_date_str = item.get('start_date', 0)
        start_date_obj = datetime.datetime.strptime(start_date_str, '%a, %d %b %Y %H:%M:%S GMT')
        item['start_date'] = start_date_obj.strftime('%d/%m/%Y')

        # Convert start_time to 'h:mm AM/PM'
        start_time_str = item.get('start_time')
        start_time_obj = datetime.datetime.strptime(start_time_str, '%H:%M')
        item['start_time'] = start_time_obj.strftime('%I:%M %p')
    return JsonResponse({'Data': e_select})

def getColDisc(request):
    cd_response = requests.post(getColDisc_url, headers=headers, json={"college_id":0}) 
    if cd_response.status_code == 200:
        cd_select = cd_response.json() 
    else:
        cd_select = []
    return cd_select

def getExamRegisteredCands(request):
    notfn_title = request.GET.get('notfn_title').strip()
    prgstud_id = request.GET.get('prgm_id') 
    if prgstud_id is None:
        prgstud_id = 0
    college_id = request.GET.get('college_id') 
    if college_id == 0 or college_id is None:
        context = getuserdetails(request)
        college_id = context['college_id']  
    regn_status = request.GET.get('regn_status') 
    prgm_id = request.GET.get('prgm_crs_id') 
    if prgm_id is  None:
        prgm_id = 0
    course_id = request.GET.get('course_id') 
    if course_id is None:
        course_id = 0

    rc_response = requests.post(getExamRegisteredCands_url, headers=headers, json={"notfn_title": notfn_title,
                                                                            "prgm_id": prgm_id,
                                                                            "college_id":college_id,
                                                                            "regn_status":regn_status,
                                                                            "prgstud_id":prgstud_id,
                                                                            "course_id":course_id
                                                                            }) 
    
    if rc_response.status_code == 200:
        rc_select = rc_response.json()  
    else:
        rc_select = [] 
    
    for item in rc_select:
        prgm_code = item.get('prg_code')  
        col_code = item.get('col_code')  
        c_code = item.get('candcod').lower()      
        image_url = settings.BASE_FILE_PATH + 'media/photo' + item.get('photo_url')  
        item['image_url'] = image_url

    filtered_rc_select = rc_select 
    return JsonResponse({'Data': filtered_rc_select})

def getExamRegisteredCandsCA(request):
    notfn_title = request.GET.get('notfn_title', '').strip()
    prgstud_id = request.GET.get('prgm_id') or 0
    college_id = request.GET.get('college_id')
    if college_id in [None, '0']:
        context = getuserdetails(request)
        college_id = context.get('college_id')
    regn_status = request.GET.get('regn_status')
    prgm_id = request.GET.get('prgm_crs_id')
    course_id = request.GET.get('course_id') or 0

    rc_response = requests.post(getExamRegisteredCandsCA_url, headers=headers, json={"notfn_title": notfn_title,
                                                                            "prgm_id": prgm_id,
                                                                            "college_id":college_id,
                                                                            "regn_status":regn_status,
                                                                            "prgstud_id":prgstud_id,
                                                                            "course_id":course_id
                                                                            }) 
    
    if rc_response.status_code == 200:
        rc_select = rc_response.json()  
    else:
        rc_select = [] 
    
    for item in rc_select:
        prgm_code = item.get('prg_code')  
        col_code = item.get('col_code')  
        c_code = item.get('candcod').lower()      
        image_url = settings.BASE_FILE_PATH + 'media/photo' + item.get('photo_url')  
        item['image_url'] = image_url

    filtered_rc_select = rc_select 
    return JsonResponse({'Data': filtered_rc_select})


def getStudentSemRegCors(request):
    stud_id = request.GET.get('stud_id')  
    semester_id = request.GET.get('semester_id')
    stud_response = requests.post(getStudentSemRegCors_url, headers=headers, json={"stud_id":stud_id, 
                                                                        "semester_id":semester_id
                                                                        })       
    if stud_response.status_code == 200:
        stud_select = stud_response.json()
    else:
        stud_response = []
    return JsonResponse({'Data': stud_select})

def getStudentSemRegCorsExam(request):
    candcod = request.GET.get('candcod')  
    exammonth = request.GET.get('exammonth')
    examyear = request.GET.get('examyear') 
    semester_id = request.GET.get('semester_id') 
    notfn_title = request.GET.get('notfn_title') 
    prgstud_id = request.GET.get('prgstud_id')
    col_id = request.GET.get('col_id')
    
    stud_response = requests.post(getStudentSemRegCorsExam_url, headers=headers, json={"candcod":candcod, 
                                                                        "exammonth":exammonth,
                                                                        "examyear":examyear,
                                                                        "semester_id":semester_id,
                                                                        "notfn_title":notfn_title,
                                                                        "prgstud_id":prgstud_id,
                                                                        "col_id":col_id
                                                                        })       
    if stud_response.status_code == 200:
        stud_select = stud_response.json()
    else:
        stud_response = []
    return JsonResponse({'Data': stud_select})

def getHallticketInstructions(request):
    hti_response = requests.post(getHallticketInstructions_url, headers=headers)       
    if hti_response.status_code == 200:
        hti_select = hti_response.json()
    else:
        hti_response = []
    return JsonResponse({'Data': hti_select})

def chkHallticketPublished(request):
    notfn_title = request.GET.get('notfn_title') 
    prgm_id = request.GET.get('prgm_id')  
    college_id = request.GET.get('college_id')   
    chk_response = requests.post(chkHallticketPublished_url, headers=headers, json={"notfn_title": notfn_title,
                                                                            "prgm_id": prgm_id,
                                                                            "college_id":college_id
                                                                            })  
    if chk_response.status_code == 200:
        chk_data = chk_response.json()
        if chk_data:
            return JsonResponse({'Data': chk_data})  # Returning the array of data
        else:
            return JsonResponse({'Data': []})  # Return an empty array if no data
    else:
        return JsonResponse({'Data': []}, status=500)

def getCourseDesc(request):
    programmecode = request.GET.get('programmecode') 
    clcode = request.GET.get('clcode')  
    semestercode = request.GET.get('semestercode')   
    exammonth = request.GET.get('exammonth')  
    examyear = request.GET.get('examyear')  
    response = requests.post(getCourseDesc_url, headers=headers, json={"programme_id":programmecode,
                                                                           "college_id":clcode,
                                                                           "semester_id":semestercode,
                                                                           "exammonth":exammonth,
                                                                           "examyear":examyear                                                                           
                                                                           })       
    if response.status_code == 200:
        select = response.json()
    else:
        select = [] 
    return JsonResponse({'Data': select})

def getColYrAdSemDisciplineAllotted4StaffWithValue(request, college_id, yrofadmn, sem, allotted_user_id, chk_print):                    
    disc_response = requests.post(getColYrAdSemstfdisc_url, headers=headers, json={"college_id":college_id, 
                                                                        "yrofadmn_id":yrofadmn, 
                                                                        "sem_id":sem,
                                                                        "allotted_user_id":allotted_user_id, 
                                                                        "chk_print":chk_print})    
    if disc_response.status_code == 200:
        disc_select = disc_response.json() 
    else:
        disc_select = []     
    return disc_select

def getcourseCategoryWithvalue(request, chk_print, desig):
    crscat_response = requests.post(getcrscat_url, headers=headers, json={"chk_print":chk_print, "desig":desig}) 
    if crscat_response.status_code == 200:
        crscat_select = crscat_response.json() 
    else:
        crscat_select = []   
    return crscat_select

def getBasketWithValue(request,programme_id,course_type_id,semester_id,college_id,batch_id):
    disc_response = requests.post(getBasketPrint_url, headers=headers, json={
        "pgm_id": programme_id,
        "course_type_id": course_type_id, 
        "sem_id": semester_id,
        "college_id": college_id,
        "batch_id": batch_id
    })                    
    if disc_response.status_code == 200:
        cur_select = disc_response.json()  
    else:
        cur_select = [] 
    return cur_select

def getStaffDisciplineDetails(request,college_id):
    stfdisc_response = requests.post(getstfdisccomb_url, headers=headers, json={"college_id": college_id}) 
    if stfdisc_response.status_code == 200:
        stfdisc_select = stfdisc_response.json() 
    else:
        stfdisc_select = []
    return stfdisc_select

def getCAentrdCandidatesWithValue(request,college_id,programme_id,notfn_title,course_id):
 
    chk_response = requests.post(getCAentrdCandidates_url, headers=headers, json={"programme_id": programme_id,
                                                                            "notfn_title": notfn_title,
                                                                            "course_id":course_id,
                                                                            "college_id":college_id
                                                                            })  
 
    if chk_response.status_code == 200:
        chk_data = chk_response.json() 
   
        # decryption
        if chk_data is not None:    
            with open("pvt_key_me.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key.encode())         
            for item in chk_data:
                ca_theory_fa = item['ca_theory_fa']   
                if ca_theory_fa: 
                    decrypted_message = f.decrypt(ca_theory_fa.encode())  
                    if decrypted_message.isdigit():             
                        item['ca_theory_fa'] = float(decrypted_message.decode())
                    else:             
                        item['ca_theory_fa'] = decrypted_message.decode()

                ca_theory_sa = item['ca_theory_sa']
                if ca_theory_sa:
                    decrypted_message = f.decrypt(ca_theory_sa.encode())   
                    if decrypted_message.isdigit():             
                        item['ca_theory_sa'] = float(decrypted_message.decode())
                    else:             
                        item['ca_theory_sa'] = decrypted_message.decode()

                ca_theory_sum = item['ca_theory_sum']
                if ca_theory_sum:
                    decrypted_message = f.decrypt(ca_theory_sum.encode())              
                    if decrypted_message.isdigit():             
                        item['ca_theory_sum'] = float(decrypted_message.decode())
                    else:             
                        item['ca_theory_sum'] = decrypted_message.decode()

                ca_practical_fa = item['ca_practical_fa']
                if ca_practical_fa:
                    decrypted_message = f.decrypt(ca_practical_fa.encode())              
                    if decrypted_message.isdigit():             
                        item['ca_practical_fa'] = float(decrypted_message.decode())
                    else:             
                        item['ca_practical_fa'] = decrypted_message.decode()

                ca_practical_sa = item['ca_practical_sa']
                if ca_practical_sa:
                    decrypted_message = f.decrypt(ca_practical_sa.encode())              
                    if decrypted_message.isdigit():             
                        item['ca_practical_sa'] = float(decrypted_message.decode())
                    else:             
                        item['ca_practical_sa'] = decrypted_message.decode()  

                ca_practical_sum = item['ca_practical_sum']
                if ca_practical_sum:
                    decrypted_message = f.decrypt(ca_practical_sum.encode())              
                    if decrypted_message.isdigit():             
                        item['ca_practical_sum'] = float(decrypted_message.decode())
                    else:             
                        item['ca_practical_sum'] = decrypted_message.decode() 

                esa_theory = item['esa_theory']
                if esa_theory:
                    decrypted_message = f.decrypt(esa_theory.encode())              
                    if decrypted_message.isdigit():             
                        item['esa_theory'] = float(decrypted_message.decode())
                    else:             
                        item['esa_theory'] = decrypted_message.decode() 

                esa_practical = item['esa_practical']
                if esa_practical:
                    decrypted_message = f.decrypt(esa_practical.encode())              
                    if decrypted_message.isdigit():             
                        item['esa_practical'] = float(decrypted_message.decode())
                    else:             
                        item['esa_practical'] = decrypted_message.decode()    
    else:
        chk_data = []
     
    return chk_data

def getExamScheduledCoursesWithValue(request,college_id,semester,month,year,examdate):  
    if semester=='' or month=='' or year=='': 
        select = []
    else:
        response = requests.post(getExamScheduledCourses_url, headers=headers, json={"college_id":college_id,
                                                                            "semester":semester,
                                                                            "month":month,
                                                                            "year":year,
                                                                            "examdate":examdate                                                                           
                                                                            })       
        if response.status_code == 200:
            select = response.json()
        else:
            select = [] 

    return select

def getCourseRegdCandidatesWithValue(request,college_id,batch_id,semester_id,programme_id,course_id,chk_print):
    stud_response = requests.post(getCourseRegdCandidates_url, headers=headers, json={"college_id":college_id, 
                                                                                        "yrofadmn_id":batch_id, 
                                                                                        "sem_id":semester_id,
                                                                                        "pgm_id":programme_id,
                                                                                        "course_id":course_id,
                                                                                        "chk_print":chk_print})    
                
    if stud_response.status_code == 200:
        stud_select = stud_response.json() 
    else:
        stud_select = []  
    return stud_select

def getBasket(request):
    programme_id = request.GET.get('programme_id')  
    course_type_id = request.GET.get('course_type_id')  
    semester_id = request.GET.get('semester_id')  
    college_id = request.GET.get('college_id')  
    batch_id = request.GET.get('batch_id')  
    cur_select = getBasketWithValue(request,programme_id,course_type_id,semester_id,college_id,batch_id) 
    return JsonResponse({'Data': cur_select})  

def getExamScheduledCourses(request):
    college_id = int(request.POST.get('college', 0))  
    semester = request.GET.get('semester') 
    month = request.GET.get('month')  
    year = request.GET.get('year')   
    examdate = request.GET.get('examdate')  

    select = getExamScheduledCoursesWithValue(request,college_id,semester,month,year,examdate)
 
    return JsonResponse({'Data': select})

def getProgramme(request, user_id):
    response = requests.post(getProgramme_url, headers=headers, json={"user_id":user_id}) 
    if response.status_code == 200:
        select = response.json() 
    else:
        select = []   
    return select

def getColYrAdSemDisCourse(request):    
    college_id = request.GET.get('college_id')
    discipline = request.GET.get('discipline')  
    coursecategory = request.GET.get('coursecategory')  
    sem = request.GET.get('sem')      
    batch_id = request.GET.get('yrofadmn')    
    batch_type = request.GET.get('batch_type') 
    disc_response = requests.post(getColYrAdSemDisCourse_url, headers=headers, json={"pgm_id":discipline, 
                                                                        "course_type_id":coursecategory, 
                                                                        "sem_id":sem,
                                                                        "college_id":college_id,
                                                                        "batch_id":batch_id,
                                                                        "batch_type":batch_type
                                                                        })       
    if disc_response.status_code == 200:
        disc_select = disc_response.json()
    return JsonResponse({'Data': disc_select})

def getCourseRegdCandidates(request):
    college_id = request.GET.get('college_id')
    batch_id = request.GET.get('batch_id')
    semester_id = request.GET.get('semester_id')
    programme_id = request.GET.get('programme_id')
    course_id = request.GET.get('course_id')
    chk_print = request.GET.get('chk_print')
    stud_select = getCourseRegdCandidatesWithValue(request,college_id,batch_id,semester_id,programme_id,course_id,chk_print)
    return JsonResponse({'Data': stud_select})

def getCAentrdCandidates(request):
    college_id = request.GET.get('college_id')
    programme_id = request.GET.get('programme_id')   
    notfn_title = request.GET.get('notfn_title')  
    course_id = request.GET.get('course_id')   
    chk_data = getCAentrdCandidatesWithValue(request,college_id,programme_id,notfn_title,course_id)
 
    return JsonResponse({'Data': chk_data}, status=200)

def getResultWithheldCands(request):
    notfn_title = request.GET.get('notfn_title')
    prgm_id = request.GET.get('prgm_id')
    college_id = request.GET.get('college_id')
    response = requests.post(getResultWithheldCands_url, headers=headers, json={"notfn_title":notfn_title,
                                                                                "prgm_id":prgm_id,
                                                                                "college_id":college_id
                                                                                })       
    if response.status_code == 200:
        select = response.json()
    return JsonResponse({'Data': select})
  

def getExamResultDate(payload):
    """
    Function to call the Flask API and fetch exam result data.
    """
    try:
        erd_response = requests.post(getExamResultDate_url, json=payload, headers=headers)
        if erd_response.status_code == 200:
            return erd_response.json()
        else:
            return None
    except requests.exceptions.RequestException as e:
         
        return None


def saveExamResultDate(payload):
    """
    Function to call the Flask API and save exam result data.
    """
    try:
        erd1_response = requests.post(saveResultDates_url, json=payload, headers=headers)
        if erd1_response.status_code == 200:
            return {"status": "success", "data": erd1_response.json()}
        else:
            return {"status": "error", "message": erd1_response.text, "status_code": erd1_response.status_code}
    except requests.exceptions.RequestException as e:
        
        return {"status": "error", "message": str(e)}
    
def getTimeTableExamWithValue(notfn_title):
    tt_response = requests.post(getTimeTableExam_url, headers=headers, json={"notfn_title": notfn_title})  
    if tt_response.status_code == 200:
        tt_select = tt_response.json()  
    else:
        tt_select = []    
    return tt_select 

def getTimeTableExam(request):
    notfn_title = request.GET.get('notfn_title') 
    tt_select = getTimeTableExamWithValue(notfn_title)
    return JsonResponse({'Data': tt_select})


def getExamScheduleDetailsSup(request):     
    notfn_title = request.GET.get('notfn_title')  
    e_response = requests.post(getExamScheduleDetailsSup_url, headers=headers, json={"notfn_title":notfn_title}) 
    if e_response.status_code == 200:
        e_select = e_response.json() 
    else:
        e_select = []    

    for item in e_select: 
        # Convert start_date to 'DD/MM/YYYY'
        start_date_str = item.get('start_date', 0)
        start_date_obj = datetime.datetime.strptime(start_date_str, '%a, %d %b %Y %H:%M:%S GMT')
        item['start_date'] = start_date_obj.strftime('%d/%m/%Y')

        # Convert start_time to 'h:mm AM/PM'
        start_time_str = item.get('start_time')
        start_time_obj = datetime.datetime.strptime(start_time_str, '%H:%M')
        item['start_time'] = start_time_obj.strftime('%I:%M %p')

    return JsonResponse({'Data': e_select})

def getExamScheduledCoursesOnly(request): 
    notfn_title = request.GET.get('notfn_title')   
    examdate = request.GET.get('examdate')  
    college_id = 0
    response = requests.post(getExamScheduledCoursesOnly_url, headers=headers, json={"notfn_title":notfn_title,                                                                  
                                                                            "examdate":examdate,
                                                                            "college_id":college_id                                                                           
                                                                            })       
    if response.status_code == 200:
        select = response.json()
    else:
        select = []  
    return JsonResponse({'Data': select})

######################################################################################################   
 
def DateExtnClgBasketSave(request, comments, semester_id, batch_id, programme_id, college_id, active_from, active_to, created_by_id, group_id):
    log_select = addLog(request, created_by_id, 'DateExtnClgBasketSave',"comments-"+comments+", semester_id-"+str(semester_id)+", batch_id-"+str(batch_id)+", programme_id-"+str(programme_id)+", college_id-"+str(college_id)+", active_from-"+str(active_from)+", active_to-"+str(active_to)+", group_id-"+str(group_id)+", status_id-"+"1")  
    response = requests.post( addDateExtension_url, headers=headers,json={
                                                        "comments":comments,     
                                                        "semester_id": semester_id,
                                                        "batch_id": batch_id,
                                                        "programme_id": programme_id,
                                                        "college_id": college_id,
                                                        "active_from": active_from,
                                                        "active_to": active_to,
                                                        "created_by_id": created_by_id,
                                                        "group_id": group_id,
                                                        "status_id": "1"
                                                        },data=None) 
    if response.status_code == 200:
        data = response.json()  

######################################################################################################  

def DateExtnClgBasket(request):
    try:  
        chk_print = 2            
        yrofadmn_select = getColYrofadmn(request,0,chk_print)  
        sem_select = getColYrAdSemesterWithvalue (request,0,0,chk_print)    
        college_select = getAllCollege(request,0) 
        ip_select = getInstitutionPlanDetails(request)  
        if ip_select is not None:  
            for item in ip_select:
                date_obj = datetime.datetime.strptime(item['activefrom'], '%a, %d %b %Y %H:%M:%S %Z')
                item['activefrom'] = date_obj.strftime('%d %b %Y')
                date_obj = datetime.datetime.strptime(item['activeto'], '%a, %d %b %Y %H:%M:%S %Z')
                item['activeto'] = date_obj.strftime('%d %b %Y')

        context = {
            'yrofadmn_select': yrofadmn_select,
            'sem_select': sem_select,
            'college_select':college_select,
            'ip_select':ip_select,
        } 
        return render(request, 'date_extn_clg_basket.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def DateExtnClgBasketSubmit(request):
    try:  
        if request.method == 'POST': 
            context = getuserdetails(request)
            created_by_id = context['userid']  
            
            programme_id = 0            

            if request.POST.get('action')  == 'save':  
                if request.POST.get('selectall') == 'on':
                    selectall = 1
                else:
                    selectall = 0   
                yrofadmn = request.POST.get('yrofadmn')
                sem = request.POST.get('sem')
                group = request.POST.get('group')
                date_from = request.POST.get('date_from')
                date_to = request.POST.get('date_to')

                college_selected = request.POST.getlist('college')  
                if selectall == 1:
                    college_id = 0 
                    DateExtnClgBasketSave(request, comments, sem, yrofadmn, programme_id, college_id, date_from, date_to, created_by_id, group)
                else:            
                    for i in college_selected:
                        college_id = i                         
                        DateExtnClgBasketSave(request, comments, sem, yrofadmn, programme_id, college_id, date_from, date_to, created_by_id, group)

            else:
                batch_id = request.POST.get('yrofadmn_hidden')
                group_id = request.POST.get('enabledfor_hidden')
                active_from = request.POST.get('activefrom_hidden')
                active_to = request.POST.get('activeto_hidden')
                college_id = request.POST.get('college_hidden')
                log_select = addLog(request, created_by_id, 'DateExtnClgBasketSubmit-Delete',"comments-"+comments+", batch_id-"+str(batch_id)+", programme_id-"+str(programme_id)+", college_id-"+str(college_id)+", active_from-"+str(active_from)+", active_to-"+str(active_to)+", group_id-"+str(group_id))  
                response = requests.post( delDateExtension_url, headers=headers,json={
                                                        "comments":comments,     
                                                        "batch_id": batch_id,
                                                        "programme_id": programme_id,
                                                        "college_id": college_id,
                                                        "active_from": active_from,
                                                        "active_to": active_to,
                                                        "created_by_id": created_by_id,
                                                        "group_id": group_id
                                                        },data=None) 
                                                                                                  
                if response.status_code == 200:
                    data = response.json()    

        return DateExtnClgBasket(request)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
 
def ExamConfiguration(request):         
    try:
        
        context = getuserdetails(request)
        user_id = context['userid']  
 

        pt_select=getProgrammeType(request, user_id)
        et_select=getExaminationType(request)
        qt_select=getQpDeliveryType(request)
        ay_select=getAdmnYear4Exam(request)
        ep_select=getExaminationPurpose(request)

        year = timezone.now().year
        date_list=[]
        for y in range(year, year+2):
            date_list.append(y)   
        
        context = {
            "exam_type_list" : et_select,
            "qp_delivery_list" : qt_select,
            "prg_typ" : pt_select,
            "datelist" : date_list,
            "ay_select" : ay_select,
            "exam_purpose_list" : ep_select
        } 
        return render(request, 'exam_add_fyugp.html',context)
    except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

def ExamConfigurationSubmit(request):         

    try:
        if request.method == 'POST':  
            context = getuserdetails(request)
            created_by_id = context['userid']  
            status_fetch=State.objects.filter(label='PENDING').first()
            status_id=status_fetch.id
            prg_type=request.POST.get('prg_type')
            sem=request.POST.get('sem')            
            month=request.POST.get('month')
            year=request.POST.get('year')             
            exam_type_id=request.POST.get('examType')
            question_paper_delivery_type_id=request.POST.get('questionPaperDeliveryType')
            season_id=request.POST.get('season')   
            order_number=request.POST.get('order_number')
            notification_title=request.POST.get('notif_title')            
            notification_date=request.POST.get('notif_date')
            attendance_upload_end_date=request.POST.get('attendance_upload_end_date')             
            admission_year_list=request.POST.get('admissionYearList')
            if admission_year_list:
                admission_year_array = "{" + ",".join(f"{year.strip()}" for year in admission_year_list.split(',')) + "}"
            admission_year_list=admission_year_array
            exam_purpose_list_str=request.POST.get('purposeList')  
            
            exam_purpose_list = json.loads(exam_purpose_list_str)
            formatted_list = []
            for item in exam_purpose_list:
                formatted_list.append(f'{{{item["purposeId"]}, "{item["startDate"]}", "{item["endDate"]}"}}')
            exam_purpose_list = '{' + ', '.join(formatted_list) + '}'
            my_file = request.FILES.get('myFile')   
            if my_file:
                encodedZip = base64.b64encode(my_file.read())
                pdf = encodedZip.decode('utf-8')   
                notification_url = pdf            
            log_select = addLog(request, created_by_id, 'ExamConfigurationSubmit',"comments-"+str(comments)+", prg_type-"+str(prg_type)+
                                ", sem-"+str(sem)+", month-"+str(month)+", year-"+str(year)+", created_by_id-"+str(created_by_id)+
                                ", exam_type_id-"+str(exam_type_id)+", question_paper_delivery_type_id-"+str(question_paper_delivery_type_id)+
                                ", season_id-"+str(season_id)+", status_id-"+str(status_id)+
                                ", order_number-"+str(order_number)+", notification_title-"+str(notification_title)+
                                # ", notification_url-"+str(notification_url)+
                                ", notification_date-"+str(notification_date)+", attendance_upload_end_date-"+str(attendance_upload_end_date)+
                                ", admission_year_list-"+str(admission_year_list)+", exam_purpose_list-"+str(exam_purpose_list))  
            response = requests.post( addExam_url, headers=headers,json={
                                                                "comments":comments,     
                                                                "prg_type": prg_type,
                                                                "sem": sem,
                                                                "month": month,
                                                                "year": year,
                                                                "created_by_id": created_by_id,
                                                                "exam_type_id": exam_type_id,
                                                                "question_paper_delivery_type_id": question_paper_delivery_type_id,
                                                                "season_id": season_id,
                                                                "status_id": status_id,
                                                                "order_number": order_number,
                                                                "notification_title": notification_title,
                                                                "notification_url": notification_url,
                                                                "notification_date": notification_date,
                                                                "attendance_upload_end_date": attendance_upload_end_date, 
                                                                "admission_year_list": admission_year_list,
                                                                "exam_purpose_list": exam_purpose_list
                                                                },data=None)             
            if response.status_code == 200:
                data = response.json()              
                return JsonResponse({
                        'success': True,
                        'message': 'Success!'
                    })
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'Failed!'
                })
        # ExamConfiguration(request)
 
    except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    
def ExamList(request):         
    try: 
        et_select=getExamDetails(request)      
        context = {
            "et_select" : et_select
        } 
        return render(request, 'exam_list_fyugp.html',context)
    except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

def ExamListSubmit(request):         
    try:
        if request.method == 'POST':  
            context = getuserdetails(request)
            created_by_id = context['userid']  

            notfn_title = request.POST.get('notfn_title')  
            if notfn_title is None:
                return ExamList(request)

            if request.POST.get('action')  == 'approve': 
                status_fetch=State.objects.filter(label='ACTIVE').first()
                status_id=status_fetch.id 
                log_select = addLog(request, created_by_id, 'ExamListSubmit-approve',"comments-"+str(comments)+", created_by_id-"+str(created_by_id)+
                                    ", status_id-"+str(status_id)+", notfn_title-"+str(notfn_title))  
                response = requests.post( approveExam_url, headers=headers,json={
                                                                        "comments":comments,     
                                                                        "created_by_id": created_by_id,
                                                                        "status_id": status_id,
                                                                        "notfn_title": notfn_title
                                                                        },data=None)             
                if response.status_code == 200:
                    data = response.json() 
            elif request.POST.get('action')  == 'delete': 
                status_fetch=State.objects.filter(label='ACTIVE').first()
                status_id=status_fetch.id 
                log_select = addLog(request, created_by_id, 'ExamListSubmit-delete',"comments-"+str(comments)+", created_by_id-"+str(created_by_id)+
                                    ", status_id-"+str(status_id)+", notfn_title-"+str(notfn_title))  
                response = requests.post( deleteExam_url, headers=headers,json={
                                                                        "comments":comments,     
                                                                        "created_by_id": created_by_id,
                                                                        "status_id": status_id,
                                                                        "notfn_title": notfn_title
                                                                        },data=None)             
                if response.status_code == 200:
                    data = response.json() 
            return ExamList(request)
    
    except Exception as e:
        logger.error(e,exc_info=True)
        return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)
    
def ExamTimeTable(request):
    try:
        et_all = getExamDetails(request)
        # to include all exams
        # et_select = [row for row in et_all if str(row.get('is_regular')) == "1"]
        et_select = et_all
 
        context = {
               'et_select':et_select
        }  
   
        return render(request, 'exam_schedule_fyugp.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    
def ExamTimeTableSubmit(request):
    try:
        if request.method == 'POST': 
            context = getuserdetails(request)
            created_by_id = context['userid']   
            notfn_title = request.POST.get('notfn_title')  
            if notfn_title is None:
                return ExamTimeTable(request)

            if request.POST.get('action')  == 'save': 
                ca_mark_entry_last_date=request.POST.get('camarkdate')    
                course_data = []
                index = 0
                while f'start_date_{index}' in request.POST:
                    course = {
                        'option_id': request.POST.get(f'option_id_{index}'),
                        'start_date': request.POST.get(f'start_date_{index}'),
                        'start_time': request.POST.get(f'start_time_{index}'),
                        'end_time': '12:00:00'
                        # 'end_time': request.POST.get(f'end_time_{index}')
                    }
                    course_data.append(course)
                    index += 1

                formatted_list = []
                for item in course_data:
                    formatted_list.append(f'{{{item["option_id"]}, "{item["start_date"]}", "{item["start_time"]}", "{item["end_time"]}"}}')
                course_timetable_list = '{' + ', '.join(formatted_list) + '}'
                log_select = addLog(request, created_by_id, 'ExamTimeTableSubmit-save',"comments-"+str(comments)+", created_by_id-"+str(created_by_id)+
                    ", status_id-2"+", notfn_title-"+str(notfn_title)+", ca_mark_entry_last_date-"+str(ca_mark_entry_last_date)+", course_timetable_list-"+str(course_timetable_list))
                tt_response = requests.post(addExamSchedule_url, headers=headers, json={"comments": comments,
                                                                                        "status_id": "2",
                                                                                        "created_by_id": created_by_id,
                                                                                        "notfn_title": notfn_title,
                                                                                        "ca_mark_entry_last_date": ca_mark_entry_last_date,
                                                                                        "course_timetable_list":course_timetable_list
                                                                                        })  
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()  
                else:
                    tt_select = [] 
                return ExamTimeTable(request)
            elif request.POST.get('action')  == 'approve': 
                log_select = addLog(request, created_by_id, 'ExamTimeTableSubmit-approve',"created_by_id-"+str(created_by_id)+
                    ", status_id-1"+", notfn_title-"+str(notfn_title))               
                tt_response = requests.post(approveExamSchedule_url, headers=headers, json={"status_id": "1",
                                                                                        "created_by_id": created_by_id,
                                                                                        "notfn_title": notfn_title
                                                                                        })     
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()  
                else:
                    tt_select = [] 
                return ExamTimeTable(request)     
            elif request.POST.get('action')  == 'delete': 
                log_select = addLog(request, created_by_id, 'ExamTimeTableSubmit-delete',"created_by_id-"+str(created_by_id)+
                    ", status_id-1"+", notfn_title-"+str(notfn_title))               
                tt_response = requests.post(deleteExamSchedule_url, headers=headers, json={"status_id": "1",
                                                                                        "created_by_id": created_by_id,
                                                                                        "notfn_title": notfn_title
                                                                                        })     
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()  
                else:
                    tt_select = [] 
                return ExamTimeTable(request)           
            elif request.POST.get('action')  == 'print': 
                SEMESTER_NAMES = {
                        1: "First",
                        2: "Second",
                        3: "Third",
                        4: "Fourth",
                        5: "Fifth",
                        6: "Sixth",
                        7: "Seventh",
                        8: "Eighth",
                    }
                et_select = getExamDetails(request)                 
                for item in et_select: 
                    if notfn_title == item.get('notfn_title',0) :
                        mnyr = item.get('month',0) + ' ' + item.get('year',0)    
                        semester_id =  item.get('semester_id',0)  
                        semester = SEMESTER_NAMES.get(semester_id, "Unknown") 
                
                tt_response = requests.post(getExamScheduleDetails_url, headers=headers, json={"notfn_title": notfn_title}) 
                
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()
                else:
                    tt_select = [] 
                for item in tt_select: 
                    # Convert start_date to 'DD/MM/YYYY, Day'
                    start_date_str = item.get('start_date',0)
                    start_date_obj = datetime.datetime.strptime(start_date_str, '%a, %d %b %Y %H:%M:%S GMT')
                    item['start_date'] = start_date_obj.strftime('%A, %d/%m/%Y')

                    # Convert start_time to 'h:mm AM/PM'
                    start_time_str = item.get('start_time')
                    start_time_obj = datetime.datetime.strptime(start_time_str, '%H:%M')
                    item['start_time'] = start_time_obj.strftime('%I:%M %p')

                if tt_select != []:
                    log_select = addLog(request, created_by_id, 'ExamTimeTableSubmit-print',"notfn_title-"+str(notfn_title)) 
                    ttc_response = requests.post(getExamScheduleDetailsWithCourse_url, headers=headers, json={"notfn_title": notfn_title}) 
                    if ttc_response.status_code == 200:
                        ttc_select = ttc_response.json()
                    else:
                        ttc_select = [] 
                    context = {
                    'notfn_title':notfn_title,
                    'tt_select': tt_select,
                    'print':'1',
                    'mnyr':mnyr,
                    'ttc_select': ttc_select,
                    'semester':semester
                    } 
                    return render(request, 'timetable_pdf.html',context)  
                else:
                    log_select = addLog(request, created_by_id, 'ExamTimeTableSubmit-generate',"notfn_title-"+str(notfn_title)) 
                    tt_select = getTimeTableExamWithValue(notfn_title) 
                    context = {
                        'notfn_title':notfn_title,
                        'tt_select': tt_select,
                        'print':'0',
                        'mnyr':mnyr
                    } 
                    return render(request, 'timetable_pdf.html',context)

            return ExamTimeTable(request)

    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
     
def HTGeneration(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request) 
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}), key=lambda x: x[1])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[1])
                        
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select
        }  
        return render(request, 'hallticket_generate_fyugp.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    
def HTGenerationSubmit(request):
    try:     
        context = getuserdetails(request)
        created_by_id = context['userid']   
        notfn_title = request.GET.get('notfn_title') 
        prgm_id = request.GET.get('prgm_id')  
        college_id = request.GET.get('college_id')   
        action = request.GET.get('action')
        chkstud = request.GET.get('chkstud')  # This is a comma-separated string
        reason = request.GET.get('reason')  # Get the reason parameter 

        if notfn_title is None or prgm_id is None or college_id is None:
            return HTGeneration(request)

        if action == 'generate': 
            status_id = HALLTICKET_GENERATE_STATE
            comments = "Hallticket Generated"
        elif action == 'withheld': 
            status_id = HALLTICKET_WITHHELD_STATE
            comments = f"Hallticket Withhold: {reason}"  # Include the reason in the comments
        else:
            return JsonResponse({'Data': 'Invalid action'}, status=400)

        selected_stud_ids = chkstud.split(',')  
        formatted_list = []
        for stud_id in selected_stud_ids: 
            formatted_list.append(f'{{{stud_id}}}')
            tt_response = requests.post(setHallticketStatus_url, headers=headers, json={
                "comments": comments,
                "created_by_id": created_by_id,
                "status_id": status_id,
                "notfn_title": notfn_title,
                "prgm_id": prgm_id,
                "college_id": college_id,
                "stud_id": stud_id
            })  

        stud_list = '{' + ', '.join(formatted_list) + '}'     
        log_select = addLog(request, created_by_id, 'HTGenerationSubmit', f"comments-{comments}, created_by_id-{created_by_id}, status_id-2, notfn_title-{notfn_title}, prgm_id-{prgm_id}, college_id-{college_id}, stud_list-{stud_list}")

        return JsonResponse({'Data': log_select})
    except Exception as e:
        logger.error(e, exc_info=True)
        return JsonResponse({'error': 'An error occurred'}, status=500)
 
def HTView(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request) 
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}), key=lambda x: x[1])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[1])
                        
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select
        }  
        return render(request, 'hallticket_view_fyugp.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    
def HTViewSubmit(request):
    try:  
        if request.method == 'POST':    
            context = getuserdetails(request)
            created_by_id = context['userid']   
            notfn_title = request.POST.get('notfn_title') 
            prgm_id = request.POST.get('prgm_id')  
            college_id = request.POST.get('college_id')  
            status_id = 13
            comments = "Hallticket Published"
            regn_status = 12 # ht generated
             
            if notfn_title is None or prgm_id is None or college_id is None:
                return HTView(request)
            
            log_select = addLog(request, created_by_id, 'HTViewSubmit', f"comments-{comments}, created_by_id-{created_by_id}, status_id-2, notfn_title-{notfn_title}, prgstud_id-{prgm_id}, college_id-{college_id}")

            rc_response = requests.post(getExamRegisteredCands_url, headers=headers, json={"notfn_title": notfn_title,
                                                                            "prgm_id": 0,
                                                                            "college_id":college_id,
                                                                            "regn_status":regn_status,
                                                                            "prgstud_id":prgm_id,
                                                                            "course_id":0
                                                                            })  
             
            if rc_response.status_code == 200:
                rc_select = rc_response.json()  
            else:
                rc_select = []    
                     
            for item in rc_select: 
                stud_id = item.get('stud_id',0)
                regn_status_id = item.get('regn_status_id',0)
                if regn_status_id == 12: # ht generated
                    tt_response = requests.post(setHallticketStatus_url, headers=headers, json={
                            "comments": comments,
                            "created_by_id": created_by_id,
                            "status_id": status_id,
                            "notfn_title": notfn_title,
                            "prgm_id": prgm_id,
                            "college_id": college_id,
                            "stud_id": stud_id
                        })  
                
            tt_response = requests.post(addHallticket_url, headers=headers, json={
                "comments": comments,
                "created_by_id": created_by_id,
                "status_id": status_id,
                "notfn_title": notfn_title,
                "prgm_id": prgm_id,
                "college_id": college_id 
            })  
            if tt_response.status_code == 200:
                tt_select = tt_response.json()  
            else:
                tt_select = []  
            return HTView(request)                     
    except Exception as e:
        logger.error(e, exc_info=True)
        return JsonResponse({'error': 'An error occurred'}, status=500)
 
def IPPrint(request):
    try:    
        context = getuserdetails(request)
        desig = context['desig']
        college_id = 0
        chk_print = 1    
        college_select = getAllCollege(request,0)  
        yrofadmn_select = getColYrofadmn(request,0,chk_print) 
        batch_id = yrofadmn_select[0]['id']
        sem_select = getColYrAdSemesterWithvalue (request,0,0,chk_print)      
        disc_select = getColYrAdSemDisciplineAllotted4StaffWithValue(request, 0, 0, 0, 0, chk_print)        
        crscat_select = getcourseCategoryWithvalue (request, chk_print, desig)  
        # cur_select = getBasketWithValue(request,0,0,0,college_id,batch_id) 
        cur_select = []
        et_select = getExamDetails(request)  
        year = timezone.now().year
        date_list=[]
        for y in range(year, year+2):
            date_list.append(y)      
        context = {
            'yrofadmn_select': yrofadmn_select,
            'sem_select': sem_select,
            'disc_select': disc_select,
            'crscat_select':crscat_select,
            'college_select':college_select,
            'college_id':college_id,
            'cur_select':cur_select,
            'datelist':date_list,
            'et_select':et_select
        }
        return render(request, 'print.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def IPPrintSubmit(request):
    try:
        if request.method == 'POST': 
            context = getuserdetails(request)
            created_by_id = context['userid']
            college_select = getAllCollege(request,0)  
            college_id = int(request.POST.get('college', 0))  
            college_info = next((college for college in college_select if college['college_id'] == college_id), None)
            if college_info:
                colcod = college_info['college_code']
                colname = college_info['college_name']  + ' (' + colcod + ')'  
            else:
                colcod = 0
                colname = ''
             
            selected_option = request.POST.get('radio_field') 
            if selected_option == 'da': # discipline assignment 
                log_select = addLog(request, created_by_id, 'Reports-discipline assignment', "comments-"+comments+ 
                                            ", college_id-"+str(college_id) )       
                stfdisc_select = getStaffDisciplineDetails(request, college_id)
                context = {             
                    'stfdisc_select': stfdisc_select,
                    'colname': colname,
                    'now':datetime.datetime.now()
                } 
            elif selected_option == 'cr': # course registration  
                   
                yrofadmnTitle = request.POST.get('yrofadmnTitle', 0)
                semTitle = request.POST.get('semTitle', 0)
                discTitle = request.POST.get('discTitle', 0) 
                courseTitle = request.POST.get('courseTitle', 0) 


                programme_id = request.POST.get('discipline', 0)
                course_id = request.POST.get('course', 0)
                semester_id = request.POST.get('sem', 0)
                batch_id = request.POST.get('yrofadmn', 0)
                chk_print = 0

                log_select = addLog(request, created_by_id, 'Reports-course registration', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", batch_id-"+str(batch_id)+", semester_id-"+str(semester_id)+
                                             ", programme_id-"+str(programme_id)+", course_id-"+str(course_id)+", chk_print-"+str(chk_print) )   

                stud_select = getCourseRegdCandidatesWithValue(request,college_id,batch_id,semester_id,programme_id,course_id,chk_print) 
                
                context = {             
                    'stud_select': stud_select,
                    'colname': colname,
                    'now':datetime.datetime.now(),
                    'yrofadmnTitle':yrofadmnTitle,
                    'semTitle':semTitle,
                    'discTitle':discTitle,
                    'courseTitle':courseTitle,
                }  
            elif selected_option == 'er': # exam registration       
                notfnTitle = request.POST.get('notfnTitle', 0) 

                semester_id = request.POST.get('sem_hidden', 0)
                month = request.POST.get('month_hidden', 0)
                year = request.POST.get('year_hidden', 0)
                course_type_id = 0 

                wc_selected = request.POST.get('wc')
                if wc_selected == 'wc':
                    withcand = 1
                else:
                    withcand = 0

                log_select = addLog(request, created_by_id, 'Reports-exam registration', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", semester_id-"+str(semester_id)+", month-"+str(month)+
                                             ", year-"+str(year)+", course_type_id-"+str(course_type_id)  )   
 
                response = requests.post( getExamRegisteredCandswithCourse_url, headers=headers,json={    
                                                "college_id": college_id,                                            
                                                "semester_id":semester_id,
                                                "month": month,
                                                "year": year,
                                                "category_id": course_type_id
                                                },data=None) 
                
                if response.status_code == 200:
                    examstud_select = response.json()  
                else:
                    messages.error(request, 'INVALID DATA')
                    return render(request, '404.html') 
  
                context = {             
                    'examstud_select': examstud_select,
                    'colname': colname,
                    'now':datetime.datetime.now(),
                    'notfnTitle':notfnTitle,
                    'withcand':withcand
                     
                }             
            elif selected_option == 'qp': # QP distribution       

                semester = request.POST.get('sem_hidden') 
                month = request.POST.get('month_hidden')  
                year = request.POST.get('year_hidden')   
                examdate = request.POST.get('examdate') 
                disc_selected = request.POST.getlist('disc_selected[]') 

                notfnTitle = request.POST.get('notfnTitle', 0) 
                date_obj = datetime.datetime.strptime(examdate, "%Y-%m-%d")
                examTitle = date_obj.strftime("%d-%m-%Y")

                log_select = addLog(request, created_by_id, 'Reports-QP distribution', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", semester-"+str(semester)+", month-"+str(month)+
                                             ", year-"+str(year)+", examdate-"+str(examdate)  )  
                
                select = getExamScheduledCoursesWithValue(request,college_id,semester,month,year,examdate)

                prg_select = [program for program in select if str(program['prg_id']) in disc_selected] 
                total_cnt = sum(item['cnt'] for item in prg_select)              

                context = {             
                    'prg_select': prg_select,
                    'colname': colname,
                    'now':datetime.datetime.now(),
                    'notfnTitle':notfnTitle, 
                    'examTitle':examTitle,
                    'total_cnt':total_cnt
                }
            elif selected_option == 'ca': # CA mark list         

                notfnTitle = request.POST.get('notfnTitle', 0) 
                discTitle = request.POST.get('discTitle', 0) 
                courseTitle = request.POST.get('courseTitle', 0) 

                programme_id = request.POST.get('discipline')   
                batch_id = request.POST.get('admnyr_hidden')  
                semester_id = request.POST.get('sem_hidden')  
                course_id = request.POST.get('course')
                notfn_title = request.POST.get('notfn_title')   

                if notfn_title is None:
                    return IPPrint(request)

                log_select = addLog(request, created_by_id, 'Reports-CA mark list', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", programme_id-"+str(programme_id)+", notfn_title-"+str(notfn_title)+
                                            ", course_id-"+str(course_id)  )    

                ca_select = getCAentrdCandidatesWithValue(request,college_id,programme_id,notfn_title,course_id)
                distinct_apr_users = set(entry['apr_user'] for entry in ca_select if entry['apr_user'] != '-') 
                distinct_entry_users = set(entry['entry_user'] for entry in ca_select if entry['entry_user'] != '-')
 
                context = {             
                    'ca_select': ca_select,
                    'colname': colname.upper(),
                    'now':datetime.datetime.now(),
                    'notfnTitle':notfnTitle.upper(), 
                    'discTitle':discTitle.upper(),
                    'courseTitle':courseTitle.upper(),
                    'distinct_apr_users':distinct_apr_users ,
                    'distinct_entry_users':distinct_entry_users 
                }
            elif selected_option == 'cst': # College Mark Entry Status     

                notfnTitle = request.POST.get('notfnTitle', 0) 
                discTitle = request.POST.get('discTitle', 0)               

                programme_id = request.POST.get('discipline',0)   
                batch_id = request.POST.get('admnyr_hidden',0)  
                semester_id = request.POST.get('sem_hidden',0)
                notfn_title = request.POST.get('notfn_title',0)                   
                course_id = 0    

                if notfn_title is None:
                    return IPPrint(request)

                log_select = addLog(request, created_by_id, 'Reports-College Mark Entry Status', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", programme_id-"+str(programme_id)+", notfn_title-"+str(notfn_title)+
                                            ", course_id-"+str(course_id)  ) 

                ca_select = getCAentrdCandidatesWithValue(request,college_id,programme_id,notfn_title,course_id) 
                unique_result_set = set(
                    (item['apr_user'], item['course_code'], item['course_title'],  item['apr_status_id'], item['prg_title'])
                    for item in ca_select
                )
                cst_select = [
                    {'apr_user': apr_user, 'course_code': course_code, 'course_title': course_title,  'apr_status_id': apr_status_id, 'prg_title': prg_title}
                    for apr_user, course_code, course_title,  apr_status_id, prg_title in unique_result_set
                ]
                cst_select.sort(key=lambda x: x['course_code'])
                
 
                context = {             
                    'cst_select': cst_select,
                    'colname': colname.upper(),
                    'now':datetime.datetime.now(),
                    'notfnTitle':notfnTitle.upper(), 
                    'discTitle':discTitle.upper() 
                }
            elif selected_option == 'ust': # University Mark Entry Status       

                notfnTitle = request.POST.get('notfnTitle', 0) 
                discTitle = request.POST.get('discTitle', 0)                  

                programme_id = request.POST.get('discipline')   
                batch_id = request.POST.get('admnyr_hidden')  
                semester_id = request.POST.get('sem_hidden')  
                college_id = 0
                course_id = 0   
                notfn_title = request.POST.get('notfn_title',0)   
                
                if notfn_title is None:
                    return IPPrint(request)

                log_select = addLog(request, created_by_id, 'Reports-University Mark Entry Status ', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", programme_id-"+str(programme_id)+", batch_id-"+str(batch_id)+
                                             ", semester_id-"+str(semester_id)+", course_id-"+str(course_id)  )  

                chk_response = requests.post(getCAentrdStatus_url, headers=headers, json={                                                                     
                                                                            "notfn_title":notfn_title,                                                                            
                                                                            "college_id":college_id,
                                                                            "programme_id": programme_id,
                                                                            "course_id":course_id,
                                                                            })  
 
                if chk_response.status_code == 200:
                    ust_select = chk_response.json()  
 
                context = {             
                    'ust_select': ust_select,
                    'now':datetime.datetime.now(),
                    'notfnTitle':notfnTitle.upper(), 
                    'discTitle':discTitle.upper(), 
                }
            elif selected_option == 'fd': # Fee Details       

                notfnTitle = request.POST.get('notfnTitle', 0) 
                discTitle = request.POST.get('discTitle', 0)                 

                programme_id = request.POST.get('discipline', 0)   
                notfn_title = request.POST.get('notfn_title')    

                if notfn_title is None:
                    return IPPrint(request) 

                log_select = addLog(request, created_by_id, 'Reports-University Mark Entry Status ', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", programme_id-"+str(programme_id)+", notfn_title-"+str(notfn_title))  

                chk_response = requests.post(getExamFeeDetails_url, headers=headers, json={"programme_id": programme_id,
                                                                            "notfn_title": notfn_title,
                                                                            "college_id":college_id
                                                                            })  
 
                if chk_response.status_code == 200:
                    fd_select = chk_response.json()  
                
                context = {             
                    'fd_select': fd_select,
                    'now':datetime.datetime.now(),
                    'notfnTitle':notfnTitle.upper(), 
                    'discTitle':discTitle.upper(), 
                    'colname':colname.upper(),
                }
            elif selected_option == 'cas': # Course Assignment
                batch_id = request.POST.get('yrofadmn',0)  
                semester_id = request.POST.get('sem',0)
                yrofadmnTitle = request.POST.get('yrofadmnTitle',0)
       
                log_select = addLog(request, created_by_id, 'Course Assignment Print', "comments-"+comments+                                   
                                                                        ", college_id-"+str(college_id)+
                                                                        ", batch_id-"+str(batch_id)+
                                                                        ", semester_id-"+str(semester_id)+                                                                   
                                                                        ", chk_flag-"+"1"
                                                                        )  
                chk_response = requests.post(getTeacherIndexCardDetails_url, headers=headers, json={"programme_id":0, 
                                                                        "course_id":0, 
                                                                        "college_id":college_id,
                                                                        "batch_id":batch_id,
                                                                        "semester_id":semester_id,
                                                                        "au_user_id":0,
                                                                        "chk_flag":1
                                                                        })  
                if chk_response.status_code == 200:
                    cas_select = chk_response.json()                      
                    course_assigned = {(item.get('crs_title'), item.get('crs_code'), item.get('clg_title')) for item in cas_select if item.get('tcr_idx_sts') == 1}
                    course_not_assigned = {(item.get('crs_title'), item.get('crs_code'), item.get('clg_title')) for item in cas_select if item.get('tcr_idx_sts') == 0}
                    unassigned_courses = [{"crs_title": title, "crs_code": code, "clg_title": college} for title, code, college in (course_not_assigned - course_assigned)]
                    unassigned_courses.sort(key=lambda x: (x["clg_title"], x["crs_code"]))

                else:
                    cas_select = []
                context = {             
                    'cas_select': cas_select ,
                    'now':datetime.datetime.now(),  
                    'yrofadmnTitle':yrofadmnTitle,
                    'semester_id':semester_id,
                    'unassigned_courses':unassigned_courses,                   
                }
            else: 
                if selected_option == 'ub': # university basket  
                    college_id = 1
                    colname = ""
                
                programme_id = request.POST.get('discipline', 0)
                course_type_id = request.POST.get('coursecategory', 0)
                semester_id = request.POST.get('sem', 0)
                batch_id = request.POST.get('yrofadmn', 0)
                yrofadmnTitle = request.POST.get('yrofadmnTitle', 0)
                semTitle = request.POST.get('semTitle', 0)
                discTitle = request.POST.get('discTitle', 0) 
                catTitle = request.POST.get('catTitle', 0) 

                log_select = addLog(request, created_by_id, 'Reports-Basket ', "comments-"+comments+ 
                                            ", college_id-"+str(college_id)+", programme_id-"+str(programme_id)+", batch_id-"+str(batch_id)+
                                             ", semester_id-"+str(semester_id)+", course_type_id-"+str(course_type_id)  )    
  
                cur_select = getBasketWithValue(request,programme_id,course_type_id,semester_id,college_id,batch_id)

                wd_selected = request.POST.get('wd')
                if wd_selected == 'wd':
                    withdesc = 1
                else:
                    withdesc = 0
                context = {
                    'cur_select':cur_select,
                    'colname':colname,
                    'yrofadmnTitle':yrofadmnTitle,
                    'semTitle':semTitle,
                    'discTitle':discTitle,
                    'now':datetime.datetime.now(),
                    'withdesc':withdesc
                }
            return render(request, 'print_pdf.html',context)

    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def OddSemMarkPushDown(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request)   
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}),key=lambda x: x[2])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[2])           
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select,               
        }   
        return render(request, 'odd_sem_mark_pushdown.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,)
    
def OddSemMarkPushDownSubmit(request):
    try:
        if request.method == 'POST':  
            context = getuserdetails(request)
            created_by_id = context['userid']
            college_id = int(request.POST.get('college_id', 0))  
            batch_id = request.POST.get('admnyr')
            semester_id = request.POST.get('sem')
            programme_id = request.POST.get('prgm_id')
            course_id = request.POST.get('course') 
            reason = request.POST.get('reason') 
            status_id = LECTURE_APPROVED
            comments = "Lecture Approved" + " (" + reason + ")"
            notfn_title = request.POST.get('notfn_title') 

            log_select = addLog(request, created_by_id, 'OddSemMarkPushDownSubmit', "comments-"+comments+", programme_id-"+str(programme_id)+
                                            ", college_id-"+str(college_id)+", batch_id-"+str(batch_id)+", course_id-"+str(course_id)+
                                            ", semester_id-"+str(semester_id)+", created_by_id-"+str(created_by_id)+
                                            ", status_id-"+str(status_id))
                        
            response = requests.post( approveCAmark_url, headers=headers,json={
                                            "comments":comments,
                                            "created_by_id":created_by_id,
                                            "status_id":status_id,
                                            "programme_id":programme_id,     
                                            "college_id": college_id,
                                            "batch_id": batch_id,
                                            "course_id": course_id,
                                            "semester_id":semester_id,
                                            "notfn_title":notfn_title
                                            },data=None) 
            if response.status_code == 200:
                data = response.json()  
            else:
                messages.error(request, 'INVALID DATA')
                return render(request, '404.html') 
        return OddSemMarkPushDown(request)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def OddSemTS(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request)   
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}),key=lambda x: x[2])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[2])           
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select,               
        }   
        return render(request, 'odd_sem_tabulation_sheet.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,)
    
def OddSemTSSubmit(request):
    try:
        if request.method == 'POST':  
            context = getuserdetails(request)
            created_by_id = context['userid'] 
            notfn_title = request.POST.get('notfn_title')
            college_id = request.POST.get('college_id')
            programme_id = request.POST.get('prgm_id') 
            recalculate = 0

            recalculate_checked = request.POST.get('recalculate')
            if recalculate_checked:
                recalculate = 1
 
            notfnTitle = request.POST.get('notfnTitle', 0)
            prgTitle = request.POST.get('prgTitle', 0)
            colTitle = request.POST.get('colTitle', 0)                 

            log_select = addLog(request, created_by_id, 'OddSemTSSubmit', "comments-"+comments+", programme_id-"+str(programme_id)+
                                            ", college_id-"+str(college_id)+", notfn_title-"+str(notfn_title)+", candidate_code-0"+
                                            ", recalculate-"+str(recalculate)+", created_by_id-"+str(created_by_id)+
                                            ", status_id-1")
                        
            response = requests.post( generateTS_url, headers=headers,json={
                                            "programme_id":programme_id,     
                                            "college_id": college_id,
                                            "notfn_title": notfn_title,
                                            "candidate_code":'0',
                                            "comments": comments,
                                            "status_id": 1,
                                            "created_by_id": created_by_id,
                                            "recalculate":recalculate
                                            },data=None) 

                                            
            if response.status_code == 200:
                data = response.json()  
            context = {
                'notfnTitle':notfnTitle,
                'prgTitle':prgTitle,
                'colTitle':colTitle,
                # 'data':data ,
                'data': json.dumps(data),  # Convert data to JSON string
                'now':datetime.datetime.now() 
            }
            return render(request, 'odd_sem_ts_pdf.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def ResultRepublish(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request) 
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}), key=lambda x: x[1])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[1])
                        
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select
        }  
        return render(request, 'result_republish.html',context)
    
 
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    
def ResultRepublishSubmit(request):
    try:
        if request.method == 'POST': 
            context = getuserdetails(request)
            created_by_id = context['userid']   
            notfn_title = request.POST.get('notfn_title')         
            chkstud_list = request.POST.getlist('chkstud')   

            formatted_list = []
            for exam_reg_id in chkstud_list: 
                formatted_list.append(f'{{{exam_reg_id}}}') 
                
                tt_response = requests.post(editResultStatus_url, headers=headers, json={
                    "comments": comments,
                    "created_by_id": created_by_id,
                    "notfn_title": notfn_title,
                    "exam_reg_id": exam_reg_id
                })  

            stud_list = '{' + ', '.join(formatted_list) + '}'   
            log_select = addLog(request, created_by_id, 'ResultRepublishSubmit', f"comments-{comments}, created_by_id-{created_by_id}, notfn_title-{notfn_title}, stud_list-{stud_list}")                

            return ResultRepublish(request)

    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def ExamTimeTableSup(request):
    try:
        et_all = getExamDetails(request)
        et_select = [row for row in et_all if str(row.get('is_regular')) == "0"]
 
        context = {
               'et_select':et_select
        }  
        return render(request, 'exam_schedule_sup_fyugp.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    
def ExamTimeTableSupSubmit(request):
    try:
        if request.method == 'POST': 
            context = getuserdetails(request)
            created_by_id = context['userid']   
            notfn_title = request.POST.get('notfn_title')  
            if notfn_title is None:
                return ExamTimeTableSup(request)

            if request.POST.get('action')  == 'save': 
                ca_mark_entry_last_date=request.POST.get('camarkdate')    
                course_data = []
    
                index = 0
                course_data = []

                while f'start_date_{index}' in request.POST:
                    # collect all option_ids for this index and strip whitespace
                    option_ids = [oid.strip() for oid in request.POST.getlist(f'option_id_{index}') if oid.strip()]
                    option_descs = [oid.strip() for oid in request.POST.getlist(f'option_desc_{index}') if oid.strip()]

                    course = {
                        'option_ids': option_ids,
                        'option_descs': option_descs,
                        'start_date': request.POST.get(f'start_date_{index}').strip(),
                        'start_time': request.POST.get(f'start_time_{index}').strip(),
                        'end_time': '12:00:00'
                        # 'end_time': request.POST.get(f'end_time_{index}').strip()
                    }
                    course_data.append(course)
                    index += 1

                # Format final string
                formatted_list = []
                for item in course_data:
                    option_str = '"{' + ', '.join(item["option_ids"]) + '}" '
                    option_desc_str = '"{' + ', '.join(item["option_descs"]) + '}" '
                    formatted_list.append(
                        f'{{{option_str}, {option_desc_str}, "{item["start_date"]}", "{item["start_time"]}", "{item["end_time"]}"}}'
                    )

                course_timetable_list = "{" + ", ".join(formatted_list) + "}"

                log_select = addLog(request, created_by_id, 'ExamTimeTableSupSubmit-save',"comments-"+str(comments)+", created_by_id-"+str(created_by_id)+
                    ", status_id-2"+", notfn_title-"+str(notfn_title)+", ca_mark_entry_last_date-"+str(ca_mark_entry_last_date)+", course_timetable_list-"+str(course_timetable_list))
                
             
             
                tt_response = requests.post(addExamScheduleSup_url, headers=headers, json={"comments": comments,
                                                                                        "status_id": "2",
                                                                                        "created_by_id": created_by_id,
                                                                                        "notfn_title": notfn_title,
                                                                                        "ca_mark_entry_last_date": ca_mark_entry_last_date,
                                                                                        "course_timetable_list":course_timetable_list
                                                                                        })  
            
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()  
                else:
                    tt_select = [] 
                return ExamTimeTableSup(request)
            elif request.POST.get('action')  == 'approve': 
                log_select = addLog(request, created_by_id, 'ExamTimeTableSupSubmit-approve',"created_by_id-"+str(created_by_id)+
                    ", status_id-1"+", notfn_title-"+str(notfn_title))               
                tt_response = requests.post(approveExamSchedule_url, headers=headers, json={"status_id": "1",
                                                                                        "created_by_id": created_by_id,
                                                                                        "notfn_title": notfn_title
                                                                                        })     
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()  
                else:
                    tt_select = [] 
                return ExamTimeTableSup(request)     
            elif request.POST.get('action')  == 'delete': 
                log_select = addLog(request, created_by_id, 'ExamTimeTableSupSubmit-delete',"created_by_id-"+str(created_by_id)+
                    ", status_id-1"+", notfn_title-"+str(notfn_title))               
                tt_response = requests.post(deleteExamSchedule_url, headers=headers, json={"status_id": "1",
                                                                                        "created_by_id": created_by_id,
                                                                                        "notfn_title": notfn_title
                                                                                        })     
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()  
                else:
                    tt_select = [] 
                return ExamTimeTableSup(request)           
            elif request.POST.get('action')  == 'print': 
                SEMESTER_NAMES = {
                        1: "First",
                        2: "Second",
                        3: "Third",
                        4: "Fourth",
                        5: "Fifth",
                        6: "Sixth",
                        7: "Seventh",
                        8: "Eighth",
                    }
                et_select = getExamDetails(request)                 
                for item in et_select: 
                    if notfn_title == item.get('notfn_title',0) :
                        mnyr = item.get('month',0) + ' ' + item.get('year',0)    
                        semester_id =  item.get('semester_id',0)  
                        semester = SEMESTER_NAMES.get(semester_id, "Unknown") 

                log_select = addLog(request, created_by_id, 'ExamTimeTableSupSubmit-print',"notfn_title-"+str(notfn_title)) 
                tt_response = requests.post(getExamScheduleDetailsSup_url, headers=headers, json={"notfn_title": notfn_title}) 
              
                
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()
                else:
                    tt_select = [] 

                ttc_select = tt_select
                for item in tt_select: 
                    # Convert start_date to 'DD/MM/YYYY, Day'
                    start_date_str = item.get('start_date',0)
                    start_date_obj = datetime.datetime.strptime(start_date_str, '%a, %d %b %Y %H:%M:%S GMT')
                    item['start_date'] = start_date_obj.strftime('%A, %d/%m/%Y')

                    # Convert start_time to 'h:mm AM/PM'
                    start_time_str = item.get('start_time')
                    start_time_obj = datetime.datetime.strptime(start_time_str, '%H:%M')
                    item['start_time'] = start_time_obj.strftime('%I:%M %p')

                if tt_select != []:
                    for item in ttc_select:
                        start_date_str = item.get('start_date', '')
                        if "," in start_date_str:
                            start_date_str = start_date_str.split(",", 1)[1].strip()
                        start_date_obj = datetime.datetime.strptime(start_date_str, "%d/%m/%Y")
                        item['start_date'] = start_date_obj.strftime("%d/%m/%Y")

                    context = {
                    'notfn_title':notfn_title,
                    'tt_select': tt_select,
                    'print':'1',
                    'mnyr':mnyr,
                    'ttc_select': ttc_select,
                    'semester':semester
                    } 
                    return render(request, 'timetable_pdf.html',context)  
                else:
                    log_select = addLog(request, created_by_id, 'ExamTimeTableSupSubmit-generate',"notfn_title-"+str(notfn_title)) 
                    tt_select = getTimeTableExamWithValue(notfn_title)
                    context = {
                        'notfn_title':notfn_title,
                        'tt_select': tt_select,
                        'print':'0',
                        'mnyr':mnyr
                    } 
                    return render(request, 'timetable_pdf.html',context)

            return ExamTimeTableSup(request)

    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def UploadScheme(request):
    try:
        et_select = getExamDetails(request)           
        context = {
               'et_select':et_select,           
        }   
        return render(request, 'fyugp_upload_scheme.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,)
 
@csrf_exempt 
def upload_scheme_file(request):
    if request.method == 'POST':
        file = request.FILES.get('file')
        course_code = request.POST.get('course_code')
        qp_code = request.POST.get('qp_code')
        examdate = request.POST.get('examdate')   

        if not file:
            return JsonResponse({'success': False, 'error': 'No file uploaded'})

        filename = f"{qp_code}{course_code}{examdate}.pdf"
        uploadedfilepath = os.path.join(remote_file_path_qp, filename)

        try:
            ssh_client = paramiko.SSHClient()
            ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh_client.connect(hostname_qp, port_qp, username_qp, password_qp)
            ssh_client.exec_command(f'mkdir -p {remote_file_path_qp}')
            sftp = ssh_client.open_sftp()
            file.seek(0)
            sftp.putfo(file, uploadedfilepath)
            sftp.close()
            ssh_client.close()
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

        file_url = uploadedfilepath
        
        # save file name in Question Bank db
        context = getuserdetails(request)
        created_by_id = context['userid']  
        log_select = addLog(request, created_by_id, 'scheme file uploaded',"course_code-"+str(course_code)+
                            ", examdate-"+str(examdate)+", filename-"+str(filename)+", qp_code-"+str(qp_code))  
        tt_response = requests.post(setQPSchemeName_url, headers=headers, json={"course_code": course_code,
                                                                                "examdate":examdate,
                                                                                "filename":filename,
                                                                                "qp_code":qp_code})  
        return JsonResponse({
            'success': True,
            'file_url': file_url,
            'filename': filename
        })

@csrf_exempt 
def download_scheme_file(request):
    try:
        if request.method == 'POST':
            filename = request.POST.get('filename')
            if not filename:
                return HttpResponse("Missing filename.", status=400) 

            # Connect via SFTP
            ssh_client = paramiko.SSHClient()
            ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh_client.connect(hostname_qp, port_qp, username_qp, password_qp)

            sftp = ssh_client.open_sftp()         
            remote_file = os.path.join(remote_file_path_qp, filename)

            # Load file into memory
            file_obj = io.BytesIO()
            sftp.getfo(remote_file, file_obj)
            sftp.close()
            ssh_client.close()

            # Return PDF inline
            file_obj.seek(0)
            response = FileResponse(file_obj, content_type='application/pdf')
            response['Content-Disposition'] = f'inline; filename="{filename}"'
            return response

        return HttpResponse("Invalid request method.", status=405)

    except FileNotFoundError:
        return HttpResponse("File not found on remote server.", status=404)

    except Exception as e:
        return HttpResponse(f"Error retrieving file: {e}", status=500)

####################################################################################
def result_statistics(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request) 
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}), key=lambda x: x[1])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[1])
                        
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select
        }  

        return render(request, 'result_statistics.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    
def ResultStatisticsPrint(request):
    try:
        if request.method == 'POST': 
            context = getuserdetails(request)
            created_by_id = context['userid']   
            notfn_title = request.POST.get('notfn_title')  
            prgm_id = request.POST.get('prgm_id')  
            college_id = request.POST.get('college_id')
            if notfn_title is None:
                return result_statistics(request)

            api_payload = {
                "notification_title": notfn_title,
                "prgstud_id": prgm_id,
                "col_id": college_id,
            }
            headers = {"Content-Type": "application/json"}

            try:
                response = requests.post(Statistics_url, json=api_payload, headers=headers)
                if response.status_code == 200:
                    api_data = response.json()
                    statistics = api_data
                else:
                    logger.error(f"API call failed with status code {response.status_code}")
                    statistics = []
            except Exception as e:
                logger.error(f"API call error: {e}")
                statistics = []

            if notfn_title is None:
                return result_statistics(request)

            elif request.POST.get('action') == 'print': 
                et_select = getExamDetails(request)                 
                for item in et_select: 
                    if notfn_title == item.get('notfn_title', 0):
                        mnyr = item.get('month', 0) + ' ' + item.get('year', 0)       

                tt_response = requests.post(getExamScheduleDetails_url, headers=headers, json={"notfn_title": notfn_title}) 
                if tt_response.status_code == 200:
                    tt_select = tt_response.json()
                else:
                    tt_select = [] 
                
                if not tt_select:
                    logger.error("No timetable data found for the given notification title.")
                    context = {
                        'notfn_title': notfn_title,
                        'tt_select': tt_select,
                        'print': '0',
                        'mnyr': mnyr,
                        'statistics': statistics,  
                    }
                    return render(request, 'result_statistics_pdf.html', context)

                if tt_select != []:
                    ttc_response = requests.post(getExamScheduleDetailsWithCourse_url, headers=headers, json={"notfn_title": notfn_title}) 
                    if ttc_response.status_code == 200:
                        ttc_select = ttc_response.json()
                    else:
                        ttc_select = [] 
                    context = {
                        'notfn_title': notfn_title,
                        'tt_select': tt_select,
                        'print': '1',
                        'mnyr': mnyr,
                        'ttc_select': ttc_select,
                        'statistics': statistics,  
                    } 
                    return render(request, 'result_statistics_pdf.html', context)  
                else:
                    context = {
                        'notfn_title': notfn_title,
                        'tt_select': tt_select,
                        'print': '0',
                        'mnyr': mnyr,
                        'statistics': statistics,  
                    }
                    return render(request, 'result_statistics_pdf.html', context)

            return result_statistics(request)

 
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

def result_date_view(request):
    try:
        et_select = getExamDetails(request)

        if request.method == 'POST':
            exam_title = request.POST.get('exam_title')

            if not exam_title:
                return JsonResponse({
                    "error": "Exam title is required.",
                    "data": []
                })

            try:
                payload = {"exam_title": exam_title}
                erd_response = getExamResultDate(payload) 
               
                if erd_response:
                    return JsonResponse({
                        "data": erd_response  
                    })
                else:
                    return JsonResponse({
                        "error": "No data found for the selected exam.",
                        "data": []
                    })
            except Exception as e:
                return JsonResponse({
                    "error": f"An error occurred: {str(e)}",
                    "data": []
                })

        return render(request, 'result_date_view.html', {"et_select": et_select})

    except Exception as e:
        logger.error(e, exc_info=True)
        return JsonResponse({
            "error": f"An error occurred: {str(e)}",
            "data": []
        })

def save_result_date(request):       
    try:       
        payload = json.loads(request.body.decode('utf-8'))   
        result_data = payload.get('result_data', [])
        
        results_data = []
        for item in result_data:
            exam_id = item.get('exam_code')         
            date = item.get('result_date')

            if not exam_id or not date:
                return JsonResponse({"status": "error", "message": "Missing exam_id or date"}, status=400)

            results_data.append({"exam_id": exam_id, "date": date})

        created_by_id = request.user.id 
        updated_by_id = request.user.id

        payload = {
            "results_data": results_data,
            "created_by_id": created_by_id,
            "updated_by_id": updated_by_id
        }

        log_select = addLog(request, created_by_id, 'Reports-Basket ', "comments-"+comments+", results_data-"+str(results_data)+
                                    ", created_by_id-"+str(created_by_id)+", updated_by_id-"+str(updated_by_id)) 
      
        api_response = saveExamResultDate(payload)
        return JsonResponse(api_response)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
    
def CaEsaDateExtn(request):
    try:
        et_select = getExamDetails(request)  
        cd_select = getColDisc(request) 
        disc_select = getColYrAdSemDisciplineAllotted4StaffWithValue(request, 0, 0, 0, 0, 1) 
        col_select = sorted(list({(i['col_id'], i['col_name'], i['col_cod']) for i in cd_select}), key=lambda x: x[1])
        prg_select = sorted(list({(i['id'], i['title'], i['code']) for i in cd_select}), key=lambda x: x[1])
              
        context = {
               'et_select':et_select,
               'cd_select':cd_select,
               'col_select':col_select,
               'prg_select':prg_select,
               'disc_select':disc_select,
        }  
        return render(request, 'ca_esa_Date_extension.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
            
def getexistingDetailsApi(request): 
    if request.method == "POST":
        try:
            data = json.loads(request.body)  # Parse the JSON body
            notfn_title = data.get('notfn_title') 
            prgm_id = data.get('prgm_id')  
            college_id = data.get('college_id')  
            course_id = data.get('course_id')  
            prgstud_id = data.get('prgstudId')
            regn_status = data.get('regn_status', [])  # Default to an empty list if not provided

            # Send request to external API
            rc_response = requests.post(getexistingDetailsApi_url, headers=headers, json={
                "notfn_title": notfn_title,
                "prgm_id": prgm_id,
                "college_id": college_id,
                "regn_status": regn_status,
                "prgstud_id": prgstud_id,
                "course_id": course_id
            })
            

            # Check if the API request was successful
            if rc_response.status_code == 200:
                rc_select = rc_response.json()  
            else:
                rc_select = []  # If response is not successful, return empty list
            
            # Add image URL to each item
            for item in rc_select:
                photo_url = item.get('photo_url', '')
                item['image_url'] = settings.BASE_FILE_PATH + 'media/photo' + photo_url if photo_url else ''

            return JsonResponse({'Data': rc_select})

        except json.JSONDecodeError as e: 
            return JsonResponse({'error': 'Invalid JSON format'}, status=400)
        except Exception as e: 
            return JsonResponse({'error': 'An unexpected error occurred'}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)

def addDateExtensionceese(request):
    
    if request.method == "POST":
        try:
            context = getuserdetails(request)
            data = json.loads(request.body)  # Parse the JSON body
            
            # Debug: Print the incoming data to verify
            
            
            # Get the data from the request with the correct keys
            notfn_title = data.get('notfn_title')
            prgm_id = data.get('prgm_id')  
            college_id = data.get('college_id')
            course_id = data.get('course_id')
            stud_id = data.get('stud_id')
            end_date = data.get('extension_date')  
            remarks = data.get('remarks')   
            updated_on = data.get('updated_on')  
            semester_id = data.get('semester_id')  
            
            
            # If updated_on is passed as 'NULL', set it as None (NULL in DB)
            if updated_on == 'NULL':
                updated_on = None

            # Ensure `created_by_id` comes from the context (user details)
            created_by_id = data.get('created_by_id')   

            log_select = addLog(request, created_by_id, 'Reports-Basket ', "comments-"+comments+", notfn_title-"+str(notfn_title)+
                                    ", prgm_id-"+str(prgm_id)+", college_id-"+str(college_id)+
                                    ", course_id-"+str(course_id)+", stud_id-"+str(stud_id)+
                                    ", end_date-"+str(end_date)+", remarks-"+str(remarks)+
                                    ", created_by_id-"+str(created_by_id)+", semester_id-"+str(semester_id))     

            # API call
            rc_response = requests.post(addDateExtensionCeEse_url, headers=headers, json={
                "notfn_title": notfn_title,
                "programme_id": prgm_id,
                "college_id": college_id,
                "course_id": course_id,
                "stud_id": stud_id,
                "end_date": end_date,
                "remarks": remarks,
                "created_by_id": created_by_id,
                "semester_id":semester_id,
            })
            

            # Check response and return status
            if rc_response.status_code == 200:
                return JsonResponse({'message': 'Data saved successfully'}, status=200)
            else:
                
                return JsonResponse({'error': 'Failed to save data', 'details': rc_response.text}, status=rc_response.status_code)

        except json.JSONDecodeError as e:
            
            return JsonResponse({'error': 'Invalid JSON format'}, status=400)
        except Exception as e:
            
            return JsonResponse({'error': 'Internal server error', 'details': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)

def handle_form_submission(request):
    if request.method == "POST":
        # Extracting values from the POST request
        notfn_title = request.POST.get('notfn_title')
        admnyr = request.POST.get('admnyr')
        sem = request.POST.get('sem')
        college_id = request.POST.get('college_id')
        prgm_id = request.POST.get('prgm_id')
        course = request.POST.get('course') 

        # Optionally, return a response
        return JsonResponse({"message": "Form submitted successfully!"})

    return JsonResponse({"error": "Invalid request method!"})

def RevaluationReports(request):
    try:
        et_select = getExamDetails(request)        
        context = {
               'et_select':et_select,              
        }  
        return render(request, 'revaluation_reports.html',context)
    except Exception as e:
        logger.error(e, exc_info=True)
        return pagination_response(
            False,
            INTERNAL_SERVER_ERROR,
            {},
            BAD_GATEWAY_ERROR_CODE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
def getRevlauationRegCandDet(request):
    if request.method == "POST":
        try:
            # Parse JSON data from request body
            data = json.loads(request.body)
            
            mod_value = int(data.get('mod_value', 0))  # Extract mod_value from data
            notfn_title = data.get('exam', '0')
            prgm_id = data.get('prgm_id', '0')
            college_id = data.get('college_id', '0')
            regn_status = data.get('regn_status', '0')
            prgstud_id = data.get('prgstudId', '0')
            course_id = data.get('course_id', '0')
            
            # Example URL and headers for your API request
           
            
            # Send API request
            response = requests.post(getRevaluation_Report_url, headers=headers,
                                     json={
                                         "mod_value": mod_value,
                                         "notfn_title": notfn_title,
                                         "prgm_id": prgm_id,
                                         "college_id": college_id,
                                         "regn_status": regn_status,
                                         "prgstud_id": prgstud_id,
                                         "course_id": course_id
                                     })
            
            # Check if the response was successful
            if response.status_code == 200:
                report_data = response.json()  # Assuming response is in JSON format
                
                # Return the response data
                return JsonResponse({
                    "mod_value": mod_value,
                    "report_data": report_data
                })
            else:
                return JsonResponse({"error": "Failed to fetch data from API"}, status=response.status_code)
        
        except json.JSONDecodeError as e:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    
    return JsonResponse({"error": "Invalid request method"}, status=405)