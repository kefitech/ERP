from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework import status
from util.models import *
from util.constants import *
from util.serializers import *
from .serializers import *

import base64


class BundleRecive(ListAPIView):
    def get(self, request):
        gen_state = State.objects.get(label="GENERATED")
        dist_state = State.objects.get(label="DISTRIBUTED")

        # print(request.user.id)
        # state = State.objects.all()
        # next_state = State.objects.get(label="DELIVERED UNIVERSITY")
        # gen_state = State.objects.get(label="GENERATED")
        # col_state = State.objects.get(label="COLLECTED")
        # print(next_state,gen_state,col_state)
        # for i in state:
        #     print(i.label)
        # bundlecode=request.GET.get('bundlecode')
        # bundleobj=BundleMaster.objects.filter(bundle_code=bundlecode).first()
        # print(bundleobj)
        # bundle_lists=[]
        # bundle_acknowledgement_serializer=BundleAcknowledgementSerializer(bundleobj)
        # bundle_lists.append(bundle_acknowledgement_serializer.data)
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={},
            status_code=status.HTTP_200_OK,
            template_name="bundle_recive/bundle_recieve.html",
        )


class DecryptedBundleRecive(ListAPIView):
    def post(self, request):
        gen_state = State.objects.get(label="GENERATED")
        # col_state = State.objects.get(label="COLLECTED")
        dist_state = State.objects.get(label="DISTRIBUTED")
        # try:
        bundleidval = request.POST.get("bundleid")

        bundlecd = request.POST.get("bcode")
        # bundleidval = int(bundleidval)
        # with open ("pbl_bnd_key.pem", "r") as hfile:
        # with open ("public_key_bundle.pem", "r") as hfile:

        if bundlecd == "SA":
            # for exams from nov 22 using pbl_bnd_key
            # with open ("public_key_bundle.pem", "r") as privatefile:
            with open("pbl_bnd_key.pem", "r") as privatefile:
                private_key = privatefile.read()
            f = Fernet(private_key)
            lenth = len(bundleidval) - 1
            myStr = bundleidval[2:lenth]
            decrypted_message = f.decrypt((str(myStr).encode()))
            bundleid = decrypted_message.decode()
            print(bundleid)
            # with open ("pbl_bnd_key.pem", "r") as privatefile:
            #         private_key = privatefile.read()
            #         f = Fernet(private_key.encode())
            #         encrypted_message = f.encrypt(str(bundleidval).encode())

            bundleobj = BundleMaster.objects.filter(id=bundleid).first()

        if bundlecd == "CA":
            bundleobj = BundleMaster.objects.filter(
                bundle_code=bundleidval
            ).first()

        if bundleobj.status == gen_state or bundleobj.status == dist_state:

            bundleobj.status = State.objects.get(label="COLLECTED")
            bundleobj.save()
        bundle_lists = []
        try:
            examinationcenter = ExaminationCenterExamMapping.objects.filter(
                exam_center=bundleobj.exam_center
            ).first()
            
            # exmcntr = Examination.objects.filter()
            # examname = examinationcenter.exam.title,
            # examcode = examinationcenter.exam.code
            programme_course_semester = bundleobj.programme_course_semester.id
            examscheduleobj = ExaminationSchedule.objects.filter(
                programme_semester_course_id=programme_course_semester,
                status_id=1,
            ).last()
            
            examname = examscheduleobj.exam.title
            examcode = examscheduleobj.exam.code

        except:
            examname = "NA"
            examcode = "NA"
        try:

            bundlecamp = BundleCamp.objects.filter(bundle=bundleobj).first()
            cmp = bundlecamp.camp.camp_name
            collegename = "NA"
            collegecode = "NA"
        except:
            cmp = "NA"
            collegename = bundleobj.exam_center.College.name
            collegecode = bundleobj.exam_center.College.code

        try:
            collegename = bundleobj.exam_center.College.name
            collegecode = bundleobj.exam_center.College.code
            collegedet = collegename + "(" + collegecode + ")"

        except:
            collegedet = "NA"

        try:
            subcamp = BundleCamp.objects.filter(bundle=bundleobj).first()
            subcmp = bundlecamp.sub_camp.name
            collegename = "NA"
            collegecode = "NA"

        except:
            subcmp = "NA"
            collegename = bundleobj.exam_center.College.name
            collegecode = bundleobj.exam_center.College.code

        # bundleobj=BundleMaster.objects.filter(id=int(bundleid)).first()
        # try:
        try:
            # examdate = ExaminationDate.objects.filter(exam_id = examscheduleobj.exam.id).first()
            # dateofexam = examdate.start_date
            dateofexam = examscheduleobj.start_date
            dateofexamination = dateofexam.strftime("%d-%m-%Y")

        except:

            dateofexamination = "NA"

        try:
            subcourse = ProgrammeCourseSemester.objects.filter(
                course_id=bundleobj.programme_course_semester.course.id
            ).first()
            subcoursenm = subcourse.sub_course.course.name
            # print("prgcrssem",subcourse.id)
            # print(subcoursename)
            subcoursename = "(" + subcoursenm + ")"

        except:
            subcoursename = ""
        programmename = (
            bundleobj.programme_course_semester.programme_semester.programme.programme_class.title
            + " "
            + bundleobj.programme_course_semester.programme_semester.programme.name
            + "("
            + bundleobj.programme_course_semester.programme_semester.programme.code
            + ")"
        )

        

        try:
            district = bundleobj.exam_center.College.district.title
        except:
            district = "NA"

        bundle_data = {
            "bid": bundleobj.id,
            "bundle_code": bundleobj.bundle_code,
            "examination": examname,
            "examinationcode": examcode,
            "programme": programmename,
            "programmecode": bundleobj.programme_course_semester.programme_semester.programme.code,
            "course": bundleobj.programme_course_semester.course.name,
            "coursecode": bundleobj.programme_course_semester.course.code,
            "qpcode": bundleobj.qp_code,
            "college": collegedet,
            "collegecode": collegecode,
            "total_answer_sheet": bundleobj.total_count,
            # "qr_code":str(encrypted_message),
            "status": bundleobj.status.label,
            "camp": cmp,
            "subcamp": subcmp,
            "subcourse": subcoursename,
            "dateofexamination": dateofexamination,
            "district": district,
        }
        # bundle_acknowledgement_serializer=BundleAcknowledgementSerializer(bundleobj)
        bundle_lists.append(bundle_data)

        return format_response(
            True,
            BUNDLE_FETCH_SUCCESS_MSG,
            data={"bundle_lists": bundle_lists},
            status_code=status.HTTP_200_OK,
            template_name="bundle_recive/bundle_recieve.html",
        )
        # except Exception as e:
        #     logger.error(e,exc_info=True)
        #     return format_response(False,BAD_GATEWAY,{},BAD_GATEWAY_ERROR_CODE,status_code=status.HTTP_400_BAD_REQUEST)


class AcceptBundles(ListAPIView):
    def post(self, request):
        try:
            approved_by = request.user
            bundles = request.data.get("bundlecode")

            bundle = bundles.split(",")

            for i in bundle:
                bundleobj = BundleMaster.objects.filter(pk=int(i))

                bundleobj.status = State.objects.get(label="COLLECTED")
                bundleobj.save()

            return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name="scrutiny_mark_approval.html",
            )
        except Exception as e:
            logger.error(e, exc_info=True)
            return format_response(
                False,
                BAD_GATEWAY,
                {},
                BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name="scrutiny_mark_approval.html",
            )


class BundleFetch(ListAPIView):
    def post(self, request):
        gen_state = State.objects.get(label="GENERATED")
        # col_state = State.objects.get(label="COLLECTED")
        dist_state = State.objects.get(label="DISTRIBUTED")
        # try:
        bundlecode = request.POST.get("bundlecode")
        print(bundlecode)

        bundleobj = BundleMaster.objects.filter(bundle_code=bundlecode).first()
        print(bundleobj)

        if bundleobj.status == gen_state or bundleobj.status == dist_state:

            bundleobj.status = State.objects.get(label="COLLECTED")
            bundleobj.save()
        bundle_lists = []
        try:
            examinationcenter = ExaminationCenterExamMapping.objects.filter(
                exam_center=bundleobj.exam_center
            ).first()
            examname = (examinationcenter.exam.title,)
            examcode = examinationcenter.exam.code
        except:
            examname = "NA"
            examcode = "NA"

        try:
            bundlecamp = BundleCamp.objects.filter(bundle=bundleobj).first()
            cmp = bundlecamp.camp.camp_name
            collegename = "NA"
            collegecode = "NA"
        except:
            cmp = "NA"
            collegename = bundleobj.exam_center.College.name
            collegecode = bundleobj.exam_center.College.code

        try:
            subcamp = BundleCamp.objects.filter(bundle=bundleobj).first()
            subcmp = bundlecamp.sub_camp.name
            collegename = "NA"
        except:
            subcmp = "NA"
            collegename = bundleobj.exam_center.College.name
            collegecode = bundleobj.exam_center.College.code

        # bundleobj=BundleMaster.objects.filter(id=int(bundleid)).first()
        # try:
        try:
            examdate = ExaminationDate.objects.filter(
                exam_id=examinationcenter.exam.id
            ).first()
            dateofexam = examdate.start_date
            dateofexamination = dateofexam.strftime("%d-%m-%Y")
        except:
            dateofexamination = "NA"

        try:
            subcourse = SubCourseMapper.objects.filter(
                course_id=bundleobj.programme_course_semester.course.id
            ).first()
            subcoursename = subcourse.course.name
        except:
            subcoursename = "NA"
        print(subcoursename)
        # except:
        # dateofexam = 'NA'

        bundle_data = {
            "bid": bundleobj.id,
            "bundle_code": bundleobj.bundle_code,
            "examination": examname,
            "examinationcode": examcode,
            "programme": bundleobj.programme_course_semester.programme_semester.programme.name,
            "programmecode": bundleobj.programme_course_semester.programme_semester.programme.code,
            "course": bundleobj.programme_course_semester.course.name,
            "coursecode": bundleobj.programme_course_semester.course.code,
            "qpcode": bundleobj.qp_code,
            "college": collegename,
            "collegecode": collegecode,
            "total_answer_sheet": bundleobj.total_count,
            "status": bundleobj.status.label,
            "camp": cmp,
            "subcamp": subcmp,
            "subcourse": subcoursename,
            "dateofexamination": dateofexamination,
            
        }
        # bundle_acknowledgement_serializer=BundleAcknowledgementSerializer(bundleobj)
        bundle_lists.append(bundle_data)

        return format_response(
            True,
            BUNDLE_FETCH_SUCCESS_MSG,
            data={"bundle_lists": bundle_lists},
            status_code=status.HTTP_200_OK,
            template_name="bundle_recive/bundle_recieve.html",
        )
