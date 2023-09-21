from util.constants import *
from util.models import *
from .serializers import *
from rest_framework.views import APIView
from river.models import State

import logging,traceback
from logging import *
logger = logging.getLogger(__name__)

class NoticeBoardView(APIView):
    
    def get(self, request):
        try:
            user = request.user
            programmes = []
            if StaffBase.objects.filter(user=user).exists():
                staff_id = StaffBase.objects.get(user=user) # if university staff
                colg_staff_objs = CollegeStaff.objects.filter(staff=staff_id.id)
                
                for colg_staff_obj in colg_staff_objs:
                   
                    college = colg_staff_obj.college
                    clg_depts = CollegeDepartment.objects.filter(college=college)
                    for clg_dept in clg_depts:
                        colg_prgms = CollegeProgramme.objects.filter(college_department=clg_dept)   
                        for colg_prgm in colg_prgms:
                            programmes.append(colg_prgm.programme)
            elif TeacherBase.objects.filter(user=user).exists(): # if college teacher
                colg_teacher_obj = CollegeTeacher.objects.get(teacher=TeacherBase.objects.get(user=user))
                colg_prgms = CollegeProgramme.objects.filter(college_department=CollegeDepartment.objects.get(college=colg_teacher_obj.college,department=colg_teacher_obj.department))
                for colg_prgm in colg_prgms:
                    programmes.append(colg_prgm.programme)

           
            exams = []
            exam_prg_sem_objs=[]
            for programme in programmes:
                pgm_sem_obj=ProgrammeSemester.objects.filter(programme=programme).all()
                exam_prg_sem_objs = ExamProgrammeSemesterMapping.objects.filter(programme_semester__in=pgm_sem_obj).first() # change
                if exam_prg_sem_objs != None: 
                    exams.append(exam_prg_sem_objs.exam)
            data = []
            for exam in exams:
                exam_prg_sem_obj =  ExamProgrammeSemesterMapping.objects.filter(exam=exam)
                exam_dates = ExaminationDate.objects.filter(exam=exam)
                exam_dates_serializer = ExaminationDateSerializer(exam_dates,many=True)
                data.append({'programme': exam_prg_sem_objs.programme_semester.programme.name, 'semester': exam_prg_sem_objs.programme_semester.semester.title, 'scheme': exam_prg_sem_objs.scheme.name, 'exam_dates': exam_dates_serializer.data})
            return format_response(True,FETCH_SUCCESS_MSG,data=data,status_code=status.HTTP_200_OK, template_name='notice_board.html')

        except Exception as e:
            logger.error(e,exc_info=True)
            return format_response(False,FETCH_FAIL_MSG,{},status_code=status.HTTP_400_BAD_REQUEST, template_name='notice_board.html')
           
           