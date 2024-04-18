import json
from re import template
from django.db.models import  Q
from rest_framework import status  # basically sent back status
from rest_framework.generics import ListAPIView
from util.constants import *
from util.models import *
from util.pagination import *
from util.serializers import *
from .serializers import *



class Exam_code(ListAPIView):
    def get(self, request):
        try:
            return format_response(
                True,
                "success",
                status_code=status.HTTP_201_CREATED,
                template_name="exam_code.html",
            )
        except Exception as e:
            return format_response(
                False,
                BAD_GATEWAY,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    def post(self,request):
        try:
            exam_code = request.data['examcode']
            exam_obj=Examination.objects.get(code=exam_code)
            exam_id=exam_obj.id
            exam_reg=ExamRegistration.objects.filter(exam=exam_id).all()
            exam_list=[]
            for i in exam_reg:
                exam_list.append(i.id)
            exam_course_mapper = ExamRegistrationCourseMapper.objects.filter(exam_registration__in=exam_list).all()
            exam_course_list=[]
            for i in exam_course_mapper:
                exam_course_list.append(i.student_semester_course.id)
            stud_sem_course=StudentSemesterCourse.objects.filter(id__in=exam_course_list).all()
            student_sem_list=[]
            for i in stud_sem_course:
                student_sem_list.append(i.student_semester.id)
            stud_semester=StudentSemester.objects.filter(id__in=student_sem_list).all()
            stud_semester_list=[]
            for i in stud_semester:
                stud_semester_list.append(i.colg_batch_prgm_sem.id)
            coll_batch_prog=CollegeBatchProgrammeSemester.objects.filter(id__in=stud_semester_list).all()
            coll_batch_list=[]
            for i  in coll_batch_prog:
                coll_batch_list.append(i.college_batch_prgm.id)
            coll_batch_prog=CollegeBatchProgramme.objects.filter(id__in=coll_batch_list).all()
            coll_batch_list=[]
            for i in coll_batch_prog:
                coll_batch_list.append(i.college_programm.id)
            coll_prog=CollegeProgramme.objects.filter(id__in=coll_batch_list).all()
            coll_prog_list=[]
            for i in coll_prog:
                coll_prog_list.append(i.college_department.id)
            colg_dept=CollegeDepartment.objects.filter(id__in=coll_prog_list).all()
            colg_dept_list=[]
            for i in colg_dept:
                colg_dept_list.append(i.college.id)
            colg=AffiliatedCollege.objects.filter(id__in=colg_dept_list).all()
            college_info = []
            for college in colg:
                college_info.append({
                    'college_name': college.name,
                    'college_code': college.code,
            })
            collg_code_list=[]
            for i in colg:
                collg_code_list.append(i.code)
            college_filters = [Q(slip_data__contains='"college_code": "{}"'.format(code)) for code in collg_code_list]
            bundlecode_filt = BundleSlip.objects.filter(
                Q(slip_data__contains='"exam_code": "{}"'.format(exam_code)) &
                reduce(lambda x, y: (x | y), college_filters)  # Use reduce to combine filters
            )
            bundle_data_list = []
            for bundle in bundlecode_filt:
                bundle_data=bundle.slip_data
                bundle_dict = json.loads(bundle_data)
                bundle_code_filt=bundle_dict['bundle_code']
                bundlemaster_queryset=BundleMaster.objects.filter(bundle_code=bundle_code_filt)
                for bundle_obj in bundlemaster_queryset:
                    bundle_data = {
                        'bundle_code':bundle_dict['bundle_code'],
                        'college_code':bundle_dict['college_code'],
                        'course_name':bundle_obj.programme_course_semester.course.name,
                        'total_count': bundle_obj.total_count
                    }
                    bundle_data_list.append(bundle_data) 
            data = {
                'bundledata': bundle_data_list,
                'collegedetail': college_info,
            }
            return format_response(
                True,
                BUNDLE_FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name=None
            )
        except Exception as e:
            logger.error(e, exc_info=True)  # Log the error
            return format_response(
                False,
                BAD_GATEWAY,
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

      
      
      

        