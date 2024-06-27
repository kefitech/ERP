import logging
import traceback
import json
from datetime import datetime
from django.utils import timezone
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse, JsonResponse
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from rest_framework.generics import ListAPIView
from rest_framework.exceptions import APIException
from django.contrib.auth.models import User
from django.db.models import Q

# Import other required models and constants
from util.models import *
from util.constants import *
from util.serializers import *
logger = logging.getLogger(__name__)

#Mark encryption function
def mark_encryption(mark):
    with open ("pvt_key_me.pem", "r") as privatefile:
        private_key = privatefile.read()
        f = Fernet(private_key.encode())
    encrypted_mark = f.encrypt(mark.encode())
    return encrypted_mark
    
# Encrypt function
def txt_encrypt(message):
    message = str(message)

    with open("public_key.pem", "rb") as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(), backend=default_backend()
        )
    msg_in_bytes = str.encode(message)  # string to byte conversion

    try:
        encrypted = public_key.encrypt(
            msg_in_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        txt_in_str = base64.b64encode(encrypted).decode(
            "utf-8"
        )  # byte to string & encode string using Base64
        return txt_in_str

    except Exception as e:
        print(e)
        logger.error(e, exc_info=True)

class ReadmissionStudentView(APIView):
    """Handles fetching of student details for re-admission"""

    def get(self, request):
        """Returns a re-admission template"""
        try:
            # Return the template for re-admission
            return format_response(
                success=True,
                message="success",
                status_code=status.HTTP_201_CREATED,
                template_name="re_admission.html",
            )
        except Exception as e:
            logger.error("Error fetching re-admission template",e)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    def post(self, request):
        """Fetch student details based on candidate code for re-admission"""
        try:
            candidate_code = request.data.get("candidate_code")
            if not candidate_code:
                return format_response(
                    success=False,
                    message="Candidate code is required",
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
            prg_code = candidate_code[0:3]


            # Fetch student details based on candidate code
            stud_detail = StudentDetail.objects.get(candidate_code=candidate_code)
            full_name = f"{stud_detail.student.user.first_name} {stud_detail.student.user.last_name}"
            admission_year = stud_detail.admission_year.admission_year
            candidate_details=[]
            candidate_details.append({ 'stud_name': full_name,'admission_year': admission_year,"candidate_code": candidate_code})
            # Fetch related college and program information
            student_sem_obj = StudentSemester.objects.filter(student_details=stud_detail.id).first()
            if not student_sem_obj:
                raise ObjectDoesNotExist("Student semester information not found")

            college_batch_prog_sem = CollegeBatchProgrammeSemester.objects.get(id=student_sem_obj.colg_batch_prgm_sem.id)
            college_batch_prog = CollegeBatchProgramme.objects.get(id=college_batch_prog_sem.college_batch_prgm.id)
            college_programme = CollegeProgramme.objects.get(id=college_batch_prog.college_programm.id)
            stud_prog_batch=Batch.objects.all()
            stude_prog_batch_list=[]
            for prog_batch in stud_prog_batch:
                stude_prog_batch_list.append(prog_batch.title)
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            # Fetch all semesters associated with the program
            prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id).all()
            stud_prog_sem_list=[]
            for prog_sem in prg_semid:
                stud_prog_sem_list.append(prog_sem.semester.code)

            candidate_details[0]["program"] = college_programme.programme.description
            candidate_details[0]["college_name"] = college_programme.college_department.college.name
            # Fetch all schemes associated with the given programme
            schm_objs = UniversityRegulationSchemeProgramme.objects.filter(
                programme=college_programme.programme.id
            )
            # Extract the scheme IDs
            scheme_ids = [scheme.scheme.id for scheme in schm_objs]

            # Fetch the names of the schemes
            scheme_objs = SchemeMaster.objects.filter(id__in=scheme_ids)
            scheme_names = [scheme.name for scheme in scheme_objs]
            readmitted_scheme_prog=scheme_names
            # Fetch all syllabuses for the given programme
            syllabus_objs = SyllabusMaster.objects.filter(
                programme=college_programme.programme.id
            )
            # Get all syllabus IDs
            syllabus_ids = [syllabus.id for syllabus in syllabus_objs]
            
            # Fetch the admission year ID from the student detail
            admission_year_id = stud_detail.admission_year.id
            
            # Initialize the default scheme
            default_scheme_name = "NA"
            try:
                # Fetch the appropriate Scheme-Syllabus relation for the admission year
                scheme_syllabus_obj = SchemeSyllabusYear.objects.get(
                    Q(admission_year=admission_year_id) & Q(syllabus__in=syllabus_ids)
                )
                
                # Get the scheme name from the fetched object
                scheme_name = scheme_syllabus_obj.scheme.name
                
                # Find the corresponding scheme in the list
                for schm_check in scheme_names:
                    if schm_check==scheme_name:
                        candidate_details[0]['Sceheme'] = scheme_name
            except ObjectDoesNotExist:
                if len(scheme_names) == 1:
                    scheme_to_assign=scheme_names[0]
                    candidate_details[0]['Sceheme'] = scheme_to_assign
                else:
                   candidate_details[0]['Sceheme'] = default_scheme_name
            return format_response(
                # Successful retrieval of candidate details
                success=True,
                message=STUDENT_FETCH_MSG,
                data={"candidate_details": candidate_details,"readmitted_scheme_prog":readmitted_scheme_prog,
                    "stude_prog_batch_list": stude_prog_batch_list,"stud_prog_sem_list":stud_prog_sem_list},
                status_code=status.HTTP_200_OK,
                template_name="re_admission.html",
            )
        except ObjectDoesNotExist:
            # Log and return a more appropriate message if the student detail doesn't exist
            logger.error(f"Student with candidate code {candidate_code} not found", exc_info=True)
            return format_response(
                success=False,
                message="Student details not found",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        except Exception as e:
            logger.error("Error fetching student details", exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_400_BAD_REQUEST,
            )
class ReadmissionStudentNoScehemeChange(APIView):
    """Handles students with no scheme change  for re-admission"""
    def post(self, request):
        try:
            candidate_code = request.data.get('candidate_code')
            college_name = request.data.get('college_name')
            re_admitted_batch = request.data.get('stud_readmitted_batch')
            # re_admitted_batch = f"Batch {stud_readmitted_batch}"
            # Fetch batch, admission year, and college objects
            batch_yr_obj = Batch.objects.get(display_name=re_admitted_batch)
            admission_yr_obj = AdmissionYearMaster.objects.get(id=batch_yr_obj.academic_year.id)
            # Check if student detail record already exists for re-admission
            stud_detail_record_exists = StudentDetail.objects.filter(
                Q(candidate_code=candidate_code) & 
                Q(comments='Readmitted-Student')
            ).exists()

            if stud_detail_record_exists:
                return format_response(
                    True,
                    "Student already readmitted",
                    data={
                        'user_alrt': "The student has already been readmitted.",
                        'swal_idntify': 'info'
                    },
                    status_code=status.HTTP_201_CREATED,
                    template_name="re_admission.html",
                )
            re_admitted_stud_detail = StudentDetail.objects.get(candidate_code=candidate_code)
            # Fetch additional related objects
            re_admitted_stud_colg = AffiliatedCollege.objects.get(name=college_name)
            re_admitted_stud_prog = Programme.objects.get(description=request.data['program'])
            stud_colg_dept = CollegeDepartment.objects.filter(college=re_admitted_stud_colg.id)
            stud_colg_dept_ids = [dept.id for dept in stud_colg_dept]

            # Fetch college program, batch program, and semester
            collg_prog_obj = CollegeProgramme.objects.get(
                college_department__in=stud_colg_dept_ids,
                programme=re_admitted_stud_prog.id
            )
            collg_batch_prog_obj = CollegeBatchProgramme.objects.get(
                college_programm=collg_prog_obj.id,
                batch=batch_yr_obj.id
            )
            stud_old_batch=Batch.objects.get(academic_year=re_admitted_stud_detail.admission_year)
            old_collg_batch_prog_obj = CollegeBatchProgramme.objects.get(
                college_programm_id=collg_prog_obj.id,
                batch_id=stud_old_batch.id
            )
            re_admitted_stud_sem = SemesterMaster.objects.get(
                title=request.data.get('stud_readmittedsemester')
            )
            stud_prog_sem = ProgrammeSemester.objects.get(
                programme=re_admitted_stud_prog.id,
                semester=re_admitted_stud_sem.id
            )
            collg_batch_prog_sem_obj = CollegeBatchProgrammeSemester.objects.get(
                college_batch_prgm=collg_batch_prog_obj.id,
                prgm_semester=stud_prog_sem.id
            )
            old_collg_batch_prog_sem_obj = CollegeBatchProgrammeSemester.objects.get(
                college_batch_prgm=old_collg_batch_prog_obj.id,
                prgm_semester=stud_prog_sem.id
            )

            # Check if StudentSemester record exists
            active_state = State.objects.get(id=ACTIVE_STATE)
            pending_state = State.objects.get(id=PENDING_STATE)

            student_semester_record_exists = StudentSemester.objects.filter(
                student_details=re_admitted_stud_detail,
                colg_batch_prgm_sem=collg_batch_prog_sem_obj,
                is_scribe_required=False,
                comments=f"Readmitted to {re_admitted_batch}",
                created_by=request.user,
                status=active_state
            ).exists()

            if not student_semester_record_exists:
                old_stud_semester=StudentSemester.objects.filter(colg_batch_prgm_sem=old_collg_batch_prog_sem_obj,student_details=re_admitted_stud_detail).first()
                redmitted_sem_registered_check=SemesterRegistrationStatus.objects.filter(student_semester=old_stud_semester).exists()
                if old_stud_semester:
                    if redmitted_sem_registered_check:
                        stud_sem_course_obj=StudentSemesterCourse.objects.filter(student_semester=old_stud_semester)
                        for stud_sem_course in stud_sem_course_obj:
                            stud_sem_course.no_of_attempts += 1
                            stud_sem_course.save()
                        StudentSemester.objects.filter(id=old_stud_semester.id).update(
                            student_details=re_admitted_stud_detail,colg_batch_prgm_sem=collg_batch_prog_sem_obj,
                            comments=f"Readmitted to {re_admitted_batch}",created_by=request.user,status=active_state
                        )
                    else:
                         StudentSemester.objects.filter(id=old_stud_semester.id).update(
                            student_details=re_admitted_stud_detail,colg_batch_prgm_sem=collg_batch_prog_sem_obj,
                            comments=f"Readmitted to {re_admitted_batch}",created_by=request.user,status=active_state
                        )
                else:
                    StudentSemester.objects.create(
                        student_details=re_admitted_stud_detail,
                        colg_batch_prgm_sem=collg_batch_prog_sem_obj,
                        is_scribe_required=False,
                        comments=f"Readmitted to {re_admitted_batch}",
                        created_by=request.user,
                        status=pending_state
                    )
                # Update existing student detail for re-admission
                StudentDetail.objects.filter(candidate_code=candidate_code).update(
                    admission_year=admission_yr_obj,
                    comments='Readmitted-Student'
                )
                readmitted_stude_sem=StudentSemester.objects.filter(colg_batch_prgm_sem=collg_batch_prog_sem_obj,student_details=re_admitted_stud_detail).first()
                studid_readmitted_sem = readmitted_stude_sem.colg_batch_prgm_sem.prgm_semester.semester.code
                colg_bach_stud_readmittion=readmitted_stude_sem.colg_batch_prgm_sem.id
                for stud_semester_detal in StudentSemester.objects.filter(student_details_id=re_admitted_stud_detail.id):
                    if studid_readmitted_sem <= stud_semester_detal.colg_batch_prgm_sem.prgm_semester.semester.code :
                        if colg_bach_stud_readmittion != stud_semester_detal.colg_batch_prgm_sem.id:
                            stud_semester_detal.status_id = CANCELLATION_DUE_TO_READMISSION
                            stud_semester_detal.comments = "Cancellation due to Readmissions"
                            stud_semester_detal.save()

            # Handle re-admission scheme details
            old_scheme_obj = SchemeMaster.objects.get(name=request.data.get('oldscheme'))
            try:
                new_scheme_obj = SchemeMaster.objects.get(name=request.data.get('stud_new_scheme'))
            except ObjectDoesNotExist:
                new_scheme_obj = old_scheme_obj  # Use old scheme if new scheme not found

            readmission_record_exists = ReadmissionStudDetail.objects.filter(
                re_admission_yr=admission_yr_obj,
                old_scheme=old_scheme_obj,
                re_admitted_scheme=new_scheme_obj,
                stud_detail_id=re_admitted_stud_detail,
                colg_batch_program_sem_id=collg_batch_prog_sem_obj
            ).exists()

            if not readmission_record_exists:
                ReadmissionStudDetail(
                    re_admission_yr=admission_yr_obj,
                    old_scheme=old_scheme_obj,
                    re_admitted_scheme=new_scheme_obj,
                    stud_detail_id=re_admitted_stud_detail,
                    colg_batch_program_sem_id=collg_batch_prog_sem_obj,
                    created_by=request.user
                ).save()
            else:
                return format_response(
                    True,
                    "Duplicate readmission record found",
                    data={
                        'user_alrt': "Duplicate record found! The student has already been readmitted.",
                        'swal_idntify': "stude_re_admitted"
                    },
                    status_code=status.HTTP_201_CREATED,
                    template_name="re_admission.html",
                )
            return format_response(
                True,
                "Readmission successful",
                data={
                    'user_alrt': "Readmitted the candidate successfully!",
                    'swal_idntify': "success"
                },
                status_code=status.HTTP_201_CREATED,
                template_name="re_admission.html",
            )
        except (Batch.DoesNotExist, AdmissionYearMaster.DoesNotExist, AffiliatedCollege.DoesNotExist, Programme.DoesNotExist, CollegeProgramme.DoesNotExist, CollegeBatchProgramme.DoesNotExist, SemesterMaster.DoesNotExist, ProgrammeSemester.DoesNotExist, StudentDetail.DoesNotExist) as e:
            logger.error(f"Missing data in readmission process: {e}")
            return format_response(
                False,
                "Missing or incorrect data",
                data={"error": str(e)},
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            logger.error(f"An error occurred during readmission: {e}", exc_info=True)
            return format_response(
                False,
                "An error occurred",
                data={"error": "Something went wrong, please try again later."},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        
class ReadmissionStudentSchemeChange(APIView):
    """Handle re-admissions for students with a scheme change."""

    def post(self, request):
        # Extract data from the request
        candidate_code = request.data.get('candidate_code')
        college_name = request.data.get('college_name')
        readmitted_batch_name = request.data.get('stud_readmitted_batch')
        # readmitted_batch_name = f"Batch {readmitted_batch_year}"
        old_scheme_name = request.data.get('oldscheme')
        new_scheme_name = request.data.get('stud_new_scheme')
        program_description = request.data.get('program')
        readmitted_semester_title = request.data.get('stud_readmittedsemester')

        # Fetch required objects
        try:
            student = StudentDetail.objects.get(candidate_code=candidate_code)
            readmitted_batch = Batch.objects.get(display_name=readmitted_batch_name)
            admission_year = AdmissionYearMaster.objects.get(id=readmitted_batch.academic_year.id)
            old_scheme = SchemeMaster.objects.get(name=old_scheme_name)
            new_scheme = SchemeMaster.objects.get(name=new_scheme_name)

            college = AffiliatedCollege.objects.get(name=college_name)
            program = Programme.objects.get(description=program_description)

            college_departments = CollegeDepartment.objects.filter(college=college.id)
            college_department_ids = [department.id for department in college_departments]

            college_program = CollegeProgramme.objects.get(
                college_department__in=college_department_ids,
                programme=program.id
            )

            college_batch_program = CollegeBatchProgramme.objects.get(
                college_programm=college_program.id,
                batch=readmitted_batch.id
            )

            semester = SemesterMaster.objects.get(title=readmitted_semester_title)
            program_semester = ProgrammeSemester.objects.get(
                programme=program.id,
                semester=semester.id
            )

            college_batch_program_semester = CollegeBatchProgrammeSemester.objects.get(
                college_batch_prgm=college_batch_program.id,
                prgm_semester=program_semester.id
            )

            # Try to get or create a new readmission record
            readmission_record, created = ReadmissionStudDetail.objects.get_or_create(
                re_admission_yr=admission_year,
                old_scheme=old_scheme,
                re_admitted_scheme=new_scheme,
                stud_detail_id=student,
                colg_batch_program_sem_id=college_batch_program_semester,
                defaults={"created_by": request.user}  # Used only if creating a new record
            )
            if created:
                return format_response(
                    True,
                    "Duplicate readmission record found",
                    data={
                        'user_alrt': "Data Saved Successfully",
                        'swal_idntify': "re_admitted_stud_sved"
                    },
                    status_code=status.HTTP_201_CREATED,
                    template_name="re_admission.html",
                )
            else:
                return format_response(
                    True,
                    "Duplicate readmission record found",
                    data={
                        'user_alrt': "Duplicate record found!",
                    },
                    status_code=status.HTTP_201_CREATED,
                    template_name="re_admission.html",
                )
        except Exception as e:
            logger.error(f"An error occurred during readmission scheme change: {e}", exc_info=True)
            return format_response(
                False,
                "An error occurred",
                data={"error": "Something went wrong, please try again later."},
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
class ReadmissionSemesterCancelation(APIView):
    
    def get(self, request):
        try:
            return format_response(
                True,
                PROGRAMME_CATEGORY_FETCH_SUCCESS_MSG,
                data={},
                status_code=status.HTTP_200_OK,
                template_name="paper_exam_sem_cancelation_re_admission",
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

    def post(self, request):
        try:
            examcode = request.POST.get("examcode")
            comments = request.POST.get("comment")
            candidatecode = request.POST.get("candcode")
            semester = request.POST.get("semester")
            created_by = request.user
            created_on = timezone.now()
            stud_detail_record_exists = StudentDetail.objects.filter(
                Q(candidate_code=candidatecode) & 
                Q(comments='Readmitted-Student')
            ).exists()
            if stud_detail_record_exists:
                return format_response(
                        True,
                        BUNDLE_FETCH_SUCCESS_MSG,
                        data={"name": 3, 'message': 'The student has already been readmitted.'},
                        status_code=status.HTTP_200_OK,
                        template_name='paper_exam_sem_cancelation_re_admission',
                    )
            studid = StudentDetail.objects.filter(candidate_code=str(candidatecode)).first()
            stud_chck_schm_chnge_or_not=ReadmissionStudDetail.objects.filter(stud_detail_id=studid).first()
            old_scheme=stud_chck_schm_chnge_or_not.old_scheme.id
            new_scheme=stud_chck_schm_chnge_or_not.re_admitted_scheme.id
            if stud_chck_schm_chnge_or_not is None:
                if old_scheme == new_scheme:
                    return format_response(
                        True,
                        BUNDLE_FETCH_SUCCESS_MSG,
                        data={"name": 3, 'message': 'Sorry Only The Scheme Change Students Can Do this Process!'},
                        status_code=status.HTTP_200_OK,
                        template_name='paper_exam_sem_cancelation_re_admission',
                    )
            
            if old_scheme != new_scheme:
                # Check if candidatecode and semester are provided, and examcode is empty
                if candidatecode and semester and not examcode:
                    prg_code = candidatecode[0:3]
                    college_code = candidatecode[5:8]

                    prg_id = Programme.objects.filter(code=str(prg_code)).first()
                    prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id, semester__code=semester).first()
                    candid = User.objects.filter(username=str(candidatecode)).first()
                    collid = AffiliatedCollege.objects.filter(code=str(college_code)).first()
                    colprgobj = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()

                    deptid = []
                    for colprg in colprgobj:
                        colldeptid = colprg.college_department_id
                        dept_id = CollegeDepartment.objects.filter(id=colldeptid, college_id=collid.id).first()
                        if dept_id:
                            deptid.append(dept_id.id)

                    colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
                    batchid = studid.admission_year_id
                    colbatchid = CollegeBatchProgramme.objects.filter(college_programm_id=colprgid.id, batch_id=batchid).first()

                    if colbatchid and prg_semid:
                        colbatchsemid = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm=colbatchid, prgm_semester=prg_semid).first()
                        stdcolprgsemid = StudentSemester.objects.filter(colg_batch_prgm_sem_id=colbatchsemid.id, student_details=studid).first()
                        studid_readmitted_sem = stdcolprgsemid.colg_batch_prgm_sem.prgm_semester.semester.code
                        
                        for stud_semester_detal in StudentSemester.objects.filter(student_details_id=studid.id):
                            if studid_readmitted_sem <= stud_semester_detal.colg_batch_prgm_sem.prgm_semester.semester.code:
                                stud_semester_detal.status_id = CANCELLATION_DUE_TO_READMISSION
                                stud_semester_detal.comments = comments
                                stud_semester_detal.save()

                                studsemregisterstatus = SemesterRegistrationStatus.objects.filter(student_semester=stud_semester_detal.id).first()
                                if studsemregisterstatus:
                                    studsemregisterstatus.status_id = CANCELLATION_DUE_TO_READMISSION
                                    studsemregisterstatus.comments = comments
                                    studsemregisterstatus.save()

                                    for stud_sem_course in StudentSemesterCourse.objects.filter(student_semester_id=stud_semester_detal.id):
                                        stud_sem_course.status_id = CANCELLATION_DUE_TO_READMISSION
                                        stud_sem_course.comments = comments
                                        stud_sem_course.save()
                        return format_response(
                            True,
                            BUNDLE_FETCH_SUCCESS_MSG,
                            data={"name": 1, 'message': 'Successfully cancelled the Semester'},
                            status_code=status.HTTP_200_OK,
                            template_name='paper_exam_sem_cancelation_re_admission',
                        )
                    else:
                        return format_response(
                            True,
                            BUNDLE_FETCH_SUCCESS_MSG,
                            data={"name": 1, 'message': 'Please Check The Semester!'},
                            status_code=status.HTTP_200_OK,
                            template_name='paper_exam_sem_cancelation_re_admission',
                        )
                # Check if candidatecode, examcode, and semester are all provided
                elif candidatecode and examcode and semester:
                    createdid = User.objects.filter(username=str(candidatecode)).first().id
                    examid = Examination.objects.filter(code=str(examcode)).first().id
                    examregid = ExamRegistration.objects.filter(exam_id=examid, created_by_id=createdid).first().id
                    examregcorsobj = ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid).all()

                    studsem = [examregcors.student_semester_course_id for examregcors in examregcorsobj]
                    studsemcorsemobj = StudentSemesterCourse.objects.filter(id__in=studsem).all()

                    stud_sem_course_id = [studsemcors.prgm_sem_course_id for studsemcors in studsemcorsemobj]
                    prgcorsobj = ProgrammeCourseSemester.objects.filter(id__in=stud_sem_course_id).all()

                    prog_course_sem_id = [progcourssem.course_id for progcourssem in prgcorsobj]
                    corsname = CourseMaster.objects.filter(id__in=prog_course_sem_id).all()

                    course_detail = CoursecodeSerializers(corsname, many=True).data
                    
                    return format_response(
                        True,
                        BUNDLE_FETCH_SUCCESS_MSG,
                        data={"cours": course_detail, "name": 2},
                        status_code=status.HTTP_200_OK,
                        template_name='paper_exam_sem_cancelation_re_admission',
                    )
                else:
                    print("No Credential is Passed")
            else:
                return format_response(
                            True,
                            BUNDLE_FETCH_SUCCESS_MSG,
                            data={"name": 3, 'message': 'Sorry Only The Scheme Change Students Can Do this Process!'},
                            status_code=status.HTTP_200_OK,
                            template_name='paper_exam_sem_cancelation_re_admission',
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
class ReadmissionPaperExamCancellation(APIView):
    def post(self, request):
        try:
            # Extract request data
            print("Request data:", request.data)
            candidatecode = request.data.get("candcode")
            comments = request.POST.get("comment")
            exam_cancel = request.data.get('actionname')
            examcode = request.data.get("examcode")
            created_by = request.user
            created_on = timezone.now
            course_codes_string = request.data.get('course_codes')
            
            if course_codes_string:
                # Split the comma-separated string into a list of course codes
                course_codes_list = [code.strip() for code in course_codes_string.split(',') if code.strip()]
                
                for coursecodes in course_codes_list:
                    # Logging information for debugging

                    # Extract necessary parts of the exam code
                    prg_code = examcode[0:3]
                    sem_id = examcode[5]
                    college_code = candidatecode[5:8]
                    
                    # Fetch necessary IDs and objects from the database
                    courseid = CourseMaster.objects.filter(id=coursecodes).first().id
                    prg_id = Programme.objects.filter(code=str(prg_code)).first()
                    prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id, semester_id=sem_id).first()
                    candid = User.objects.filter(username=str(candidatecode)).first()
                    prgcors_semid = ProgrammeCourseSemester.objects.filter(programme_semester_id=prg_semid.id, course_id=courseid).first()
                    collid = AffiliatedCollege.objects.filter(code=str(college_code)).first()
                    colprgobj = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()

                    # Extract college department IDs
                    deptid = [CollegeDepartment.objects.filter(id=colprg.college_department_id, college_id=collid.id).first().id
                              for colprg in colprgobj if CollegeDepartment.objects.filter(id=colprg.college_department_id, college_id=collid.id).first()]
                    
                    colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
                    studid = StudentDetail.objects.filter(candidate_code=str(candidatecode)).first()
                    batchid = studid.admission_year_id
                    colbatchid = CollegeBatchProgramme.objects.filter(college_programm_id=colprgid.id, batch_id=batchid).first()
                    colbatchsemid = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm_id=colbatchid.id, prgm_semester_id=prg_semid.id).first()
                    stdcolprgsemid = StudentSemester.objects.filter(colg_batch_prgm_sem_id=colbatchsemid.id, student_details=studid).first()
                    examid = Examination.objects.filter(code=str(examcode)).first()
                    examregid = ExamRegistration.objects.filter(exam_id=examid.id, created_by_id=candid.id).first()
                    stdcolprgsemcorsid = StudentSemesterCourse.objects.filter(student_semester_id=stdcolprgsemid.id, prgm_sem_course_id=prgcors_semid.id).first()
                    
                    # Update the status of the student semester course and internal marks
                    stdcolprgsemcorsid.status_id = DELETE_STATE
                    stdcolprgsemcorsid.save()
                    intmark = StudentSemesterCourseInternalMark.objects.filter(student_semester_course_id=stdcolprgsemcorsid.id).first()
                    
                    if intmark:
                        intmark.status_id = DELETE_STATE
                        intmark.save()
                    
                    # Update the status of the exam registration course mapper
                    examregcorsid = ExamRegistrationCourseMapper.objects.filter(exam_registration_id=examregid.id, student_semester_course_id=stdcolprgsemcorsid.id).first()
                    examregcorsid.status_id = CANCELLATION_DUE_TO_READMISSION
                    examregcorsid.save()
                    
                    # Handle digital false number
                    digino = DigitalFalseNumber.objects.filter(exam_registration_course_id=examregcorsid.id).first()
                    falsenum = digino.false_number
                    digino.status_id = DELETE_STATE
                    digino.save()
                    
                    # Create DFM deletion status if not exists
                    dfmdeleobj = DfmDeletionStatus.objects.filter(dfm_id=digino.id, candidate_code=candidatecode).first()
                    if not dfmdeleobj:
                        dfmdelestatus = DfmDeletionStatus(
                            created_by=created_by,
                            created_on=created_on,
                            comments=comments,
                            dfm_id=digino.id,
                            candidate_code=candidatecode,
                            false_number=falsenum,
                            course_id=courseid,
                            exam_id=examid.id,
                            programme_id=prg_id.id,
                            status_id=66,
                            college_id=collid.id,
                        )
                        dfmdelestatus.save()
                    
                    # Update the status of related mappings
                    bundid = BundleCandidateMapper.objects.filter(digital_false_no_id=digino, status_id=ACTIVE_STATE).last()
                    if bundid:
                        bundid.status_id = DELETE_STATE
                        bundid.save()
                        bunexaminer = ExaminerFalseNumber.objects.filter(digital_false_no=digino.id).all()
                        
                        for bunexam in bunexaminer:
                            bunexam.status_id = DELETE_STATE
                            bunexam.save()
                            exnmark = ExaminerFalseNumberMark.objects.filter(examiner_false_number_id=bunexam.id).first()
                            
                            if exnmark:
                                exnmark.status_id = DELETE_STATE
                                exnmark.save()
                                dfmark = FalseNumberMark.objects.filter(digital_false_no_id=digino.id).first()
                                dfmark.status_id = DELETE_STATE
                                dfmark.save()
                                plvfmark = PLVFMarkEntry.objects.filter(digital_false_no_id=digino.id).first()
                                
                                if plvfmark:
                                    plvfmark.status_id = DELETE_STATE
                                    plvfmark.save()
                                
                                # Update the result publish status
                                resultpublishcheckobj = ResultPublish.objects.filter(exam_id=examid.id).first()
                                if resultpublishcheckobj:
                                    SGPA.objects.filter(exam_reg_id=examregid).update(status_id=DELETE_STATE)
                                    GradeCard.objects.filter(digital_false_no_id=digino.id).update(status_id=DELETE_STATE)
                                
                                # Update the moderation status
                                modexdef = ModerationDefinition.objects.filter(exam_id=examid.id).first()
                                if modexdef:
                                    modertinapplycheckobj = ModerationStatus.objects.filter(moderation_definition_id=modexdef.id).first()
                                    if modertinapplycheckobj:
                                        StudentModerationMark.objects.filter(digital_false_no_id=digino.id).update(status_id=DELETE_STATE)
                                        StudentModerationMarkDeletedDataHistory.objects.filter(digital_false_no_id=digino.id).update(status_id=DELETE_STATE)
                
                # If exam cancellation is requested
                if exam_cancel:
                    examcancellation = ExamRegistration.objects.filter(exam=examid.id, created_by=candid.id).first()
                    examcancellation.status_id = DELETE_STATE
                    examcancellation.save()
                    return Response({'success': True, 'message': 'Exam(s) cancelled successfully'}, status=status.HTTP_200_OK)
                return Response({'success': True, 'message': 'Paper(s) cancelled successfully'}, status=status.HTTP_200_OK)
            else:
                return Response({'success': False, 'message': 'Incomplete request data'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print(e)
            logger.error(e, exc_info=True)
            return Response({'success': False, 'message': 'An error occurred'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class StudSemDetail(ListAPIView):
    def post(self, request):
        try:
            # Extract exam code from the request data
            candidatecode = request.data.get("code")
            # Extract program code from the exam code
            prg_code = candidatecode[0:3]
            # Fetch the program using the program code
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            # Fetch all semesters associated with the program
            prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id).all()
            # Collect semester codes into a list
            sem_code_list = [sem.semester.code for sem in prg_semid]
            # Prepare the response data
            data = {
                "sem_code": sem_code_list
            }
            # Return the formatted response
            return format_response(
                success=True,
                message=FETCH_SUCCESS_MSG,
                data=data,
                status_code=status.HTTP_200_OK,
                template_name='paper_exam_sem_cancelation_re_admission'
            )
        except Exception as e:
            # Log the exception and return an error response
            logger.error(e, exc_info=True)
            return format_response(
                success=False,
                message=BAD_GATEWAY,
                data={},
                error_code=BAD_GATEWAY_ERROR_CODE,
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                template_name='paper_exam_sem_cancelation_re_admission'
            )
#Finding the semester of the re_admitted student for semester registration and internal mark entry
class ReadmissionSemesterFetch(APIView):
    def get(self, request):
        """
        Handles GET requests to fetch initial data for re-admission semester registration.
        """
        print("Fetching initial data for re-admission semester registration.")
        
        return format_response(
            success=True,
            message=FETCH_SUCCESS_MSG,
            data={},
            status_code=status.HTTP_200_OK,
            template_name="re_admission_semester_registeration.html",
        )

    def post(self, request):
        """
        Handles POST requests to fetch semester codes based on the candidate ID.
        """
        try:
            # Extract candidate ID from the request data
            candid = request.data.get("candid")
            # Extract program code from the candidate ID
            prg_code = candid[0:3]
            # Fetch the program using the program code
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            # Fetch all semesters associated with the program
            prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id).all()
            # Collect semester codes into a list
            sem_code_list = [sem.semester.code for sem in prg_semid]

            stud_prog_batch=Batch.objects.all()
            stude_prog_batch_list=[]
            for prog_batch in stud_prog_batch:
                stude_prog_batch_list.append(prog_batch.title)
        except Exception as e:
            # Log the exception and prepare an error response
            logger.error(e, exc_info=True)
        # Return the formatted response with the collected semester codes
        return format_response(
            success=True,
            message=FETCH_SUCCESS_MSG,
            data={"sem_code": sem_code_list,"stude_prog_batch_list":stude_prog_batch_list},
            status_code=status.HTTP_200_OK,
            template_name="re_admission_semester_registeration.html"
        )
class ReadmissionBatchFetch(APIView):
    def post(self, request):
        try:
            candid = request.data.get("candid")
            sem = request.data.get("readmitted_sem")
            # Extract candidate ID from the request data
            candid = request.data.get("candid")
            # Extract program code from the candidate ID
            prg_code = candid[0:3]
            colg_code = candid[5:8]
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id,semester__code=sem).first()
            collid = AffiliatedCollege.objects.filter(code=str(colg_code)).first()
            colprgobj_batchfetch = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()
            # Extract college department IDs
            deptid = [CollegeDepartment.objects.filter(id=colprg.college_department_id, college_id=collid.id).first().id
            for colprg in colprgobj_batchfetch if CollegeDepartment.objects.filter(id=colprg.college_department_id, college_id=collid.id).first()]
                        
            colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
            # colbatchid = CollegeBatchProgramme.objects.filter(college_programm_id=colprgid.id, batch_id=batchid).first()
            colbatchsemid = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm__college_programm=colprgid, prgm_semester=prg_semid)
            stude_prog_batch_list=[]
            for i in colbatchsemid:
                stude_prog_batch_list.append(i.college_batch_prgm.batch.title)

        except Exception as e:
            # Log the exception and prepare an error response
            logger.error(e, exc_info=True)
        # Return the formatted response with the collected semester codes
        return format_response(
            success=True,
            message=FETCH_SUCCESS_MSG,
            data={"stude_prog_batch_list":stude_prog_batch_list},
            status_code=status.HTTP_200_OK,
            template_name="re_admission_semester_registeration.html"
        )
#Finding the  course for the re_admitted student of readmitted batch for semester registeration
class ReadmissionSemesterCoursesFetch(APIView):
    def post(self, request):
        try:
            # Extract candidate, semester, and readmission batch from request data
            candid = request.data.get("candid")
            sem = request.data.get("sem")
            re_admitted_batch = request.data.get("readbatch")
            # Extract program and college codes from candidate ID
            prg_code = candid[0:3]
            colg_code = candid[5:8]
            
            # Construct batch title and fetch the batch ID
            batch_id = Batch.objects.filter(title=re_admitted_batch).first().id
            
            # Fetch program and college objects using their codes
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            collid = AffiliatedCollege.objects.filter(code=str(colg_code)).first()
            
            # Fetch semester ID and program semester object
            sem_id = SemesterMaster.objects.filter(code=sem).first().id
            prg_semid = ProgrammeSemester.objects.filter(programme_id=prg_id.id, semester_id=sem_id).first()
            
            # Fetch student details and construct the student name
            stu_name = StudentDetail.objects.filter(candidate_code=candid).last()
            student_name = stu_name.student.user.first_name + ' ' + stu_name.student.user.last_name
            
            # Fetch college program objects and associated department IDs
            colprgobj = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()
            deptid = []
            for colprg in colprgobj:
                colldeptid = colprg.college_department_id
                dept_id = CollegeDepartment.objects.filter(id=colldeptid, college_id=collid.id).first()
                if dept_id:
                    deptid.append(dept_id.id)
            
            # Fetch college program ID and associated batch program semester objects
            colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
            colbatchid = CollegeBatchProgramme.objects.filter(college_programm_id=colprgid.id, batch_id=batch_id).first()
            colbatchsemid = CollegeBatchProgrammeSemester.objects.filter(college_batch_prgm_id=colbatchid.id, prgm_semester_id=prg_semid.id).first()
            
            # Fetch student semester object and associated courses
            stdcolprgsemobj = StudentSemester.objects.filter(colg_batch_prgm_sem_id=colbatchsemid.id).order_by('-id').first()
            stu_sem_crs = StudentSemesterCourse.objects.filter(student_semester=stdcolprgsemobj)
            
            # Collect program course IDs and fetch associated courses
            prog_crs_id = [prog_cors.prgm_sem_course.id for prog_cors in stu_sem_crs]
            crs = ProgrammeCourseSemester.objects.filter(id__in=prog_crs_id).order_by('id')
            
            # Construct a list of courses with their IDs, codes, and names
            crs_lis = [{'stusemcrsid': i.id, 'code': i.course.code, 'name': i.course.name} for i in crs]
            # print("Constructed Courses List:", crs_lis)
            
        except Exception as e:
            # Log the exception and prepare an error response
            logger.error(e, exc_info=True)
    
        # Return the formatted response with the student name and courses list
        return format_response(
            success=True,
            message=FETCH_SUCCESS_MSG,
            data={'studentname': student_name, 'course': crs_lis},
            status_code=status.HTTP_200_OK,
            template_name="re_admission_semester_registeration.html"
        )
#API for semester registration and semester course registration for readmittion
class ReadmissionSemesterRegistration(APIView):
    def post(self, request):
        try:
            # Extract data from the request
            candid = request.data.get('candid')
            sem = request.data.get('sem')
            semcourse = request.data.get('semestercourse')
            re_admitted_batch = request.data.get("readmttedbatch")

            msg = 0  # Initialize message for setting alert messages
            
            # -------> Registering semester <---------
            # Extract program and college codes from candidate ID
            prg_code = candid[0:3]
            colg_code = candid[5:8]
            
            # Construct batch title and fetch batch ID
            batch_id = Batch.objects.filter(title=re_admitted_batch).first()
            admission_yr_obj = AdmissionYearMaster.objects.get(id=batch_id.academic_year.id)

            # Fetching student details
            # studet = StudentDetail.objects.filter(candidate_code=candid).last()
            studdetail_check=StudentDetail.objects.filter(candidate_code=candid,
                admission_year=admission_yr_obj,
                comments='Readmitted-Student'
            ).exists()
            if not studdetail_check:
                StudentDetail.objects.filter(candidate_code=candid).update(
                    admission_year=admission_yr_obj,
                    comments='Readmitted-Student'
                )
            # Retrieve the updated  student detail object
            studet = StudentDetail.objects.get(candidate_code=candid)
            
            # Fetch program and college objects using their codes
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            collid = AffiliatedCollege.objects.filter(code=str(colg_code)).first()
            
            # Fetch semester ID and program semester object
            sem_id = SemesterMaster.objects.filter(code=sem).first().id
            pgmsem = ProgrammeSemester.objects.filter(programme_id=prg_id.id, semester_id=sem_id).first()
            
            # Fetch college program objects and associated department IDs
            colprgobj = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()
            deptid = []
            for colprg in colprgobj:
                colldeptid = colprg.college_department_id
                dept_id = CollegeDepartment.objects.filter(id=colldeptid, college_id=collid.id).first()
                if dept_id:
                    deptid.append(dept_id.id)
            
            # Fetch college program ID and associated batch program
            colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
            clg_bch_pgm = CollegeBatchProgramme.objects.get(batch=batch_id, college_programm=colprgid)
            
            # Fetch college batch program semester object
            cbps = CollegeBatchProgrammeSemester.objects.get(
                prgm_semester=pgmsem,
                college_batch_prgm=clg_bch_pgm                                   
            )
    
            # Update student semester status to active
            active_state = State.objects.get(id=ACTIVE_STATE)
            semreg = StudentSemester.objects.filter(
                student_details=studet,
                colg_batch_prgm_sem=cbps,
                is_scribe_required=False,
                comments=f"Readmitted to {re_admitted_batch}",
                status=active_state
            ).first()
            semregcheck = StudentSemester.objects.filter(
                student_details=studet,
                colg_batch_prgm_sem=cbps,
                is_scribe_required=False,
                comments=f"Readmitted to {re_admitted_batch}",
                status=active_state
            ).exists()
            if not semregcheck:
                semreg = StudentSemester.objects.create(
                    student_details=studet,
                    colg_batch_prgm_sem=cbps,
                    is_scribe_required=False,
                    comments=f"Readmitted to {re_admitted_batch}",
                    created_by=request.user,
                    status=active_state
                )
            
            # Fetch exam registration type (assuming ID 1 corresponds to a certain type)
            exm_typ = ExamRegistrationTypeMaster.objects.get(id=1)
            
            # Register semester courses
            for i in semcourse: 
                crs = ProgrammeCourseSemester.objects.get(id=i['courseid'])
                StudentSemesterCourse.objects.create(
                    student_semester=semreg,
                    prgm_sem_course=crs,
                    no_of_attempts=1,
                    status_id=PENDING_STATE,
                    exam_reg_typ=exm_typ,
                    created_on=timezone.now(),
                    created_by=request.user,
                )
            
            # Update semester registration status
            SemesterRegistrationStatus.objects.create(
                student_semester=semreg,
                description="Readmitted Student Registration Completed",
                status=active_state,
                created_by=request.user
            )
            msg = 1  # Set success message
        except Exception as e:
            logger.error(e, exc_info=True)
        
        # Return the formatted response with the registration status message
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'msg': msg},
            status_code=status.HTTP_200_OK,
            template_name="re_admission_semester_registeration.html"
        )
#Finding student is registered the semester or not
class ReadmittionSemesterRegisterCheck(APIView):
    def post(self, request):
        try:
            # Extract data from the request
            candid = request.data.get("candid")
            re_admitted_batch = request.data.get("readmttedbatch")
            sem = request.data.get('sem')
            
            # Fetching student details
            studet = StudentDetail.objects.filter(candidate_code=candid).last()
            stud_chck_schm_chnge_or_not=ReadmissionStudDetail.objects.filter(stud_detail_id=studet).first()
            if not stud_chck_schm_chnge_or_not:
                msg="Some Error"
                flag="readmissionnotdata"
                return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'msg': msg, 'flag': flag},
                status_code=status.HTTP_200_OK,
                template_name="re_admission_semester_registeration.html"
            )
            old_scheme=stud_chck_schm_chnge_or_not.old_scheme.id
            new_scheme=stud_chck_schm_chnge_or_not.re_admitted_scheme.id
            # if old_scheme != new_scheme:
            # Extract program and college codes from candidate ID
            prg_code = candid[0:3]
            colg_code = candid[5:8]
                
            # Fetch batch ID
            batch_id = Batch.objects.filter(title=re_admitted_batch).first().id
                
            # Fetch program, college, and semester IDs
            prg_id = Programme.objects.filter(code=str(prg_code)).first()
            collid = AffiliatedCollege.objects.filter(code=str(colg_code)).first()
            sem_id = SemesterMaster.objects.filter(code=sem).first().id
                
            # Fetch program semester object
            pgmsem = ProgrammeSemester.objects.filter(programme_id=prg_id.id, semester_id=sem_id).first()
                
            # Fetch college program ID and associated batch program
            colprgobj = CollegeProgramme.objects.filter(programme_id=prg_id.id).all()
            deptid = []
            for colprg in colprgobj:
                colldeptid = colprg.college_department_id
                dept_id = CollegeDepartment.objects.filter(id=colldeptid, college_id=collid.id).first()
                if dept_id:
                    deptid.append(dept_id.id)
            colprgid = CollegeProgramme.objects.filter(college_department_id__in=deptid, programme_id=prg_id.id).first()
            clg_bch_pgm = CollegeBatchProgramme.objects.get(batch=batch_id, college_programm=colprgid)
                
            # Fetch college batch program semester object
            try: 
                cbps = CollegeBatchProgrammeSemester.objects.filter(
                    prgm_semester=pgmsem,
                    college_batch_prgm=clg_bch_pgm                                   
                ).first()
                flag=None
            except ObjectDoesNotExist:
                flag = "warning"
                msg = "Please check the semester"
            if flag != "warning":
                # Check if the semester is already registered for the student
                stussemobj = StudentSemester.objects.filter(colg_batch_prgm_sem=cbps, student_details=studet, status_id=ACTIVE_STATE).first()
                if stussemobj:
                    if  old_scheme != new_scheme:
                        try:
                            semstudregisterstatus = SemesterRegistrationStatus.objects.filter(student_semester_id=stussemobj.id).first()
                            if semstudregisterstatus:
                                flag = "semreg"
                                msg = 'Semester already registered'
                            else:
                                flag = "semnotreg"
                                msg = 'Semester not registered'
                        except SemesterRegistrationStatus.DoesNotExist:
                            flag = "semnotreg"
                            msg = 'Semester not registered'
                    if  old_scheme == new_scheme:
                        try:
                            semstudregisterstatussamescheme = SemesterRegistrationStatus.objects.filter(student_semester_id=stussemobj.id).first()
                            if semstudregisterstatussamescheme:
                                flag = "semregsamescheme"
                                msg = 'Semester already registered'
                            else:
                                flag = "semnotregsamescheme"
                                msg = 'Semester not registered'
                        except SemesterRegistrationStatus.DoesNotExist:
                            flag = "semnotregsamescheme"
                            msg = 'Semester not registered'
                else:
                    flag = "semnotreg"
                    msg = 'Semester not registered'
        except Exception as e:
                logger.error(e, exc_info=True)
        # Return the formatted response with the registration status message
        return format_response(
                True,
                FETCH_SUCCESS_MSG,
                data={'msg': msg, 'flag': flag},
                status_code=status.HTTP_200_OK,
                template_name="re_admission_semester_registeration.html"
            )
#taking the maximum mark of  ca mark of the readmitted student
class StudCoursesCaMarkFetch(APIView):
    def post(self, request):
        try:
            # Extracting data from the request
            candid = request.data.get("candid")
            sem = request.data.get("sem")
            prg_code = candid[0:3]
    

            # Fetching student name
            stu_name = StudentDetail.objects.filter(candidate_code=candid).last()
            student_name = stu_name.student.user.first_name + ' ' + stu_name.student.user.last_name

            # Fetching course details
            crs = StudentSemesterCourse.objects.filter(
                student_semester__student_details__candidate_code=candid,
                student_semester__status_id=ACTIVE_STATE,
                prgm_sem_course__programme_semester__semester__title=sem
            ).order_by('id')
            crs_lis = [{'stusemcrsid': i.id, 'code': i.prgm_sem_course.course.code, 'name': i.prgm_sem_course.course.name} for i in crs]

            # Fetching maximum limit values for internal marks
            sel_mark = [i.prgm_sem_course.course for i in crs]
            prg_code = Programme.objects.filter(code=prg_code).first()
            prog_type_mster_id = ProgrammeTypeMaster.objects.filter(id=prg_code.programme_type.id).first().id
            max_mark = []
            for i in sel_mark:
                get_mark = CourseParamsValue.objects.filter(course=i, course_parms_programme_type__course_parms__name='Internal Marks', course_parms_programme_type__programme_type__id=prog_type_mster_id)
                max_mark.append([i.course_parmas_value for i in get_mark])
        except Exception as e:
            logger.error(e, exc_info=True)

        # Returning formatted response
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'studentname': student_name, 'courses': crs_lis, 'maxmark': max_mark},
            status_code=status.HTTP_200_OK,
            template_name="re_admission_semester_registeration.html"
        )

#Taking internal marks for readmitted student ,encrypting the marks & registering encrypted marks and studentcourseid
class ReadmissionCaMarkEntry(APIView):
    def post(self,request):
        try:
            crsidmark = request.data.get('crsidmark')
            msg=0 #for setting alert message
            
            #encrypting marks & saving it both, in model and historicalmodel together
            regcmark=[]
            for i in crsidmark:
                reg_cmark=StudentSemesterCourseInternalMark(
                    student_semester_course_id=i['courseid'],
                    internal_mark=mark_encryption(i['cmark']),
                    created_on=timezone.now(),
                    created_by=request.user)
                regcmark.append(reg_cmark)
            # print('regcmark',regcmark)
            regcmarkbulk= bulk_create_with_history(regcmark, StudentSemesterCourseInternalMark , batch_size=500)
            msg=1
        except Exception as e:
            logger.error(e,exc_info=True)
        return format_response(
            True,
            FETCH_SUCCESS_MSG,
            data={'msg':msg},
            status_code=status.HTTP_200_OK,
            template_name='re_admission_semester_registeration.html',
        )


       
       

    
      
      
      

        



    
      
      
      

        
