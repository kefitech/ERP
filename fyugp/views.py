from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.http import HttpResponseNotFound
from django.template.loader import get_template
from util.models import *
from util.serializers import * 
import requests, socket, paramiko, os 
from datetime import datetime

######################################################################################################

comments = "FYUGP"
headers = {"Content-Type": "application/json",}
URL='http://localhost:5000'
# URL="http://10.20.20.91" 
#-----------------------------------------------------

addUserActivityLog_url = URL+"/addUserActivityLog"
# getcoldisc_url = URL+"/getColDisc"
# getdisc_url = URL+"/getColDisc4StfMap"
# getstaff_url = URL+"/getColStf4DiscMap"
# getstfdisccomb_url = URL+"/getColStfDiscDetCombined"
# delstfdisc_url = URL+"/delColStfDiscMap"
# chkInstnPlanOpen_url = URL+"/chkInstnPlanOpen"
getColYrofadmn_url = URL+"/getColYrofadmn"
getColYrAdSem_url = URL+"/getColYrAdSem"
# getColYrAdSemstfdisc_url = URL+"/getColYrAdSemStfDiscDet"
# getcrscat_url = URL+"/getCourseCategory"
# getColYrAdSemDisCourse_url = URL+"/getColYrAdSemDisCourse"
# addColDiscCourseMap_url = URL+"/addColDiscCourseMap"
# delColDiscCourseMap_url = URL+"/delColDiscCourseMap"
# getInstitutionPlanLastDate_url = URL+"/getInstitutionPlanLastDate"
# getBasketPrint_url = URL+"/getBasketPrint"
# getCrsGroup_url = URL+"/getCrsGroup"
# getColStf_url = URL+"/getColStf"
# addColRoomCapacity_url = URL + "/addColRoomCapacity"
# delColRoomCapacity_url = URL + "/delColRoomCapacity"
# getTimeTable_url = URL + "/getTimeTable"
# getCourseDistribution_url = URL + "/getCourseDistribution"
# chkSemRegnOpen_url = URL + "/chkSemRegnOpen"
# getColYrofadmn4SemRegn_url = URL+"/getColYrofadmn4SemRegn"
# getColYrAdSem4SemRegn_url = URL+"/getColYrAdSem4SemRegn"
# getColYrAdSemDisc4SemRegn_url = URL+"/getColYrAdSemDisc4SemRegn"
# getColYrAdSemDiscStud4SemRegn_url = URL+"/getColYrAdSemDiscStud4SemRegn"
# delSemRegn_url = URL+"/delSemRegn"
# addSemRegn_url = URL+"/addSemRegn"
# editSemRegnStatus_url = URL+"/editSemRegnStatus"
# getStudentSemRegCors_url = URL+"/getStudentSemRegCors"
# getStudentSemester_url = URL+"/getStudentSemester"
# getStudentSemesterSubmit_url = URL+"/getStudentSemesterSubmit"
getAllCollege_url = URL+"/getAllCollege"
# getCourseRegdCandidates_url = URL+"/getCourseRegdCandidates"
# getStudentCredit_url = URL+"/getStudentCredit"

addDateExtension_url = URL+"/addDateExtension"
delDateExtension_url = URL+"/delDateExtension"
getInstitutionPlanDetails_url = URL + "/getInstitutionPlanDetails"


######################################################################################################

def getuserdetails(request):   
    user = request.user    
    userid = UserProfiles.objects.get(user = user).id   

    context={
        'userid':userid,
    }
    return context

def addLog(request,created_by_id, event_name, description):
    ip_address = socket.gethostbyname(socket.gethostname())
    log_response = requests.post(addUserActivityLog_url, headers=headers, json={
                                                            "created_by_id":created_by_id, 
                                                            "event_name":event_name, 
                                                            "description":description, 
                                                            "ip_address":ip_address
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

def getInstitutionPlanDetails(request):
    ip_response = requests.post(getInstitutionPlanDetails_url, headers=headers) 
    if ip_response.status_code == 200:
        ip_select = ip_response.json() 
    else:
        ip_select = []
    return ip_select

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
                date_obj = datetime.strptime(item['activefrom'], '%a, %d %b %Y %H:%M:%S %Z')
                item['activefrom'] = date_obj.strftime('%d %b %Y')
                date_obj = datetime.strptime(item['activeto'], '%a, %d %b %Y %H:%M:%S %Z')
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
                    print('save',comments, sem, yrofadmn, programme_id, college_id, date_from, date_to, created_by_id, group)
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
                print('del',comments, batch_id, programme_id, college_id, active_from, active_to, created_by_id, group_id)

                log_select = addLog(request, created_by_id, 'DateExtnClgBasketDelete',"comments-"+comments+", batch_id-"+str(batch_id)+", programme_id-"+str(programme_id)+", college_id-"+str(college_id)+", active_from-"+str(active_from)+", active_to-"+str(active_to)+", group_id-"+str(group_id))  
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
 