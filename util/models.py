from django.db import models
from django.contrib.auth.models import User,Group,Permission

from river.models.fields.state import StateField
from river.models import State
from base_util.models import Base,KuBase
from django.utils.text import slugify
from django.db.models.signals import pre_save
from simple_history.models import HistoricalRecords
from river.models.fields.state import StateField
from river.models import State
from ckeditor.fields import RichTextField
from ckeditor_uploader.fields import RichTextUploadingField
# from .sluggy import unique_slug_generator
from django.db.models.signals import pre_save,post_save
import threading


#=========================================================================#
#                       Dashboard start                                   #
#=========================================================================#
def post_save_fn(obj):
    post_save.send(obj.__class__, instance=obj, created=True) 


class CustomManager(models.Manager):
    def bulk_create(self, objs, **kwargs):
        #Your code here
        data_obj = super(CustomManager, self).bulk_create(objs,**kwargs)
        for i in data_obj:
            # t1 = threading.Thread(target=post_save_fn, args=(i,))
            # t1.start()
            post_save.send(i.__class__, instance=i, created=True) 
        return data_obj

class MenuType(Base):    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_menu_typ"

class Menu(Base):
    name = models.CharField(max_length=100)   
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    parent = models.ForeignKey("self",on_delete=models.CASCADE,null=True,blank=True)
    menu_type = models.ForeignKey(MenuType,on_delete=models.CASCADE,null=True,blank=True)
    redirect_url = models.CharField(max_length=100)
    icon = models.CharField(max_length=100)
    menu_order = models.IntegerField()
    description = models.CharField(max_length=500)     
   
    class Meta:
        db_table = "pgd_menu"

class MenuPermissionMapper(Base):
    menu = models.ForeignKey(Menu,on_delete=models.CASCADE)   
    auth_permission = models.ForeignKey(Permission,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=500)     
   
    class Meta:
        db_table = "pgd_menu_permision"

#=========================================================================#
#                       Dashboard ends                                    #
#=========================================================================#


#=========================================================================#
#                   Academics Section Start                               #
#=========================================================================#

class TeacherRemuneration(Base):
    campname = models.CharField(max_length=500)
    camprole = models.CharField(max_length=100)
    bundle_examiner= models.CharField(max_length=100)
    evaluated_papers = models.CharField(max_length=100)
    Amount = models.CharField(max_length=100)
    Name_of_examiner= models.CharField(max_length=100)

    class Meta:
        db_table = "pgd_tchr_pymnt"

class UniversityRegulationMaster(Base): # University Regulation Master(9)
    regulation_title = models.CharField(max_length=100)
    regulation_code = models.CharField(max_length=50,unique=True)
    regulation_description = models.CharField(max_length=500)
    regulation_year = models.IntegerField()
    regulation_order_number = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.regulation_title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_univ_reg_mstr"

class UniversityRegulationParamsGroups(Base):   
   
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    short_title = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
   
    class Meta:
        db_table = "pgd_univ_reg_param_grp"


class UniversityRegulationParamsType(Base):   
   
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    short_title = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
   
    class Meta:
        db_table = "pgd_univ_reg_param_typ"

class UniversityRegulationParams(Base): #University Regulation Param(99)
    group = models.ForeignKey(UniversityRegulationParamsGroups,on_delete=models.CASCADE,null=True,blank=True)
    type = models.ForeignKey(UniversityRegulationParamsType,on_delete=models.CASCADE,null=True,blank=True)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    short_title = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.regulation_title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_univ_reg_param"

class UniversityRegulationBase(Base): 
    
    
    parameter = models.ForeignKey(UniversityRegulationParams,on_delete=models.CASCADE)
    parameter_value = models.CharField(max_length=100)
    regulation = models.ForeignKey(UniversityRegulationMaster,on_delete=models.CASCADE)
     
    class Meta:
        db_table = "pgd_univ_reg_base"


class SchemeMaster(Base): #Scheme_master(10)
    
    
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_schm_mstr"

class ProgrammeClassMaster(Base): #Class_master(15)
    
    
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_prg_class_mstr"
    


 
class ProgrammeCategoryMaster(Base): #prgm_category_master(17)
   
    
    code =  models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_prg_cat_mstr"
    


class ProgrammeGroupMaster(Base): #prgm_group_master(14)
   
    
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_prg_group_mstr"
    

class ProgrammeDurationMaster(Base): #prgm_duration_master(16)
    
    code = models.IntegerField(unique=True)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)    
    class Meta:
        db_table = "pgd_prg_dur_mstr"
class ProgrammeTypeMaster(Base): #Prgm_type_master(14)
    
    
    code = models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=300)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_prg_typ_mstr"


class Programme(Base):#Program main(13)
    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100)
    short_description = models.CharField(max_length=60)
    description = models.CharField(max_length=500)
    programme_class = models.ForeignKey(ProgrammeClassMaster,on_delete=models.CASCADE) #from ProgrammeClassMaster
    programme_type = models.ForeignKey(ProgrammeTypeMaster,on_delete=models.CASCADE) #from ProgramTypeMaster
    programme_group = models.ForeignKey(ProgrammeGroupMaster,on_delete=models.CASCADE)# from ProgramGroupMaster
    programme_duration = models.ForeignKey(ProgrammeDurationMaster,on_delete=models.CASCADE)#ProgrammeDurationMaster
    programme_category = models.ForeignKey(ProgrammeCategoryMaster,on_delete=models.CASCADE)#
    programme_duration_count =models.IntegerField()
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_prg"



class UniversityRegulationSchemeProgramme(Base): # University Regulation Scheme Program(99)
    scheme = models.ForeignKey(SchemeMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    regulation = models.ForeignKey(UniversityRegulationMaster,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_univ_reg_schm_prg"


class UniversityRegulationSchemeProgrammeParams(Base): #University Regulation Scheme Program Param(99)
    parameter = models.ForeignKey(UniversityRegulationParams,on_delete=models.CASCADE)
    parameter_value =models.CharField(max_length=50)
    regulation_scheme_pgm =models.ForeignKey(UniversityRegulationSchemeProgramme,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_univ_reg_schm_prg_param"

class CourseTypeMaster(Base): #Course Type(22)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_cors_typ_mastr"

class SubCourseMaster(Base): 
    name = models.CharField(max_length=100)
    code =models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    course_type = models.ForeignKey(CourseTypeMaster,on_delete=models.CASCADE)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_crs_sub_mstr"


class CourseMaster(Base): #Course Master(20)
    name = models.CharField(max_length=500)
    code =models.CharField(max_length=50)
    title = models.CharField(max_length=500)
    description = models.CharField(max_length=500)
    course_type = models.ForeignKey(CourseTypeMaster,on_delete=models.CASCADE)
    slug = models.SlugField(max_length=500,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_cors_mstr"


class CourseParameters(Base): #Course Master(20)
    name = models.CharField(max_length=100)
    code =models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    # programme_type = models.ForeignKey(ProgrammeTypeMaster,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_cors_param"

class CourseParametersProgrammeType(Base): 
    course_parms = models.ForeignKey(CourseParameters,on_delete=models.CASCADE)
    programme_type = models.ForeignKey(ProgrammeTypeMaster,on_delete=models.CASCADE)    
    
    class Meta:
        db_table = "pgd_cors_param_prgm_type"

class SubCourseMapper(Base): 
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_crs_sub_map"

class SubCourseParamsValue(Base): # not needed
    course_parms = models.ForeignKey(CourseParameters,on_delete=models.CASCADE)
    course_parmas_value = models.CharField(max_length=100)
    sub_course_mapper = models.ForeignKey(SubCourseMapper,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)    
    
    class Meta:
        db_table = "pgd_crs_sub_parms"

class CourseParamsValue(Base): 

    course_parms_programme_type = models.ForeignKey(CourseParametersProgrammeType,on_delete=models.CASCADE,null=True,blank=True)
    course_parmas_value = models.CharField(max_length=100)
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=500)    
    
    class Meta:
        db_table = "pgd_cors_param_value"


class PassMinCreditType(Base):    
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_reg_pass_min_type"

class ProgrammeCompletionPassMin(Base):
    pass_min_credit_type = models.ForeignKey(PassMinCreditType,on_delete=models.CASCADE) 
    programme_class = models.ForeignKey(ProgrammeClassMaster,on_delete=models.CASCADE)   
    course_type = models.ForeignKey(CourseTypeMaster,on_delete=models.CASCADE)
    min_credit = models.CharField(max_length=100)
    max_credit = models.CharField(max_length=100)
    description = models.CharField(max_length=500,null=True)
    
    class Meta:
        db_table = "pgd_reg_pass_min_value"


class AdmissionTypeMaster(Base): #Admission_type_year_master(11)
    
    code = models.CharField(max_length=50,unique=True)
    name = models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100,unique=True)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_admis_typ_mstr"

class AdmissionYearMaster(Base): #Admission_year_master(11)
    
    code = models.CharField(max_length=50,unique=True)
    admission_year = models.IntegerField()
    academic_year = models.CharField(max_length=50)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.academic_year)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_admis_yr_mstr"

class CourseTermMaster(Base):

    code = models.CharField(max_length=50,unique=True)
    name = models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100,unique=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_cors_term_mstr"


class SemesterMaster(Base): #semester Master(30) semester changed to semester
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    
    class Meta:
        db_table = "pgd_sem_mstr"
        
class ProgrammeSemester(Base): #mapping sem and programme tables
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE,related_name="semester_list")
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE)
    course_list=models.ManyToManyField(CourseMaster,through='ProgrammeCourseSemester')
    prgm_scheme = models.ForeignKey(UniversityRegulationSchemeProgramme,on_delete=models.CASCADE,null=True,blank=True)
        
    class Meta:
        db_table = "pgd_prgm_sem_mapping"

class SemesterMinimumCumilativeCredit(Base): #Course semester(21)
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE)
    alloted_credit =  models.IntegerField()
    cumilative_credit = models.IntegerField()
    minimum_credit = models.IntegerField()
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE)
    admission_type = models.ForeignKey(AdmissionTypeMaster,on_delete=models.CASCADE)#doubt
    

    class Meta:
        db_table = "pgd_sem_min_cum_crd"


class ProgrammeCourseSemester(Base): #Course semester(21)
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE,related_name="prgm_cours")
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE,related_name="prgm_course_sem_id")
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    course_num =  models.CharField(max_length=20)
    course_order = models.IntegerField()
    scheme = models.ForeignKey(SchemeMaster,on_delete=models.CASCADE,blank=True,null=True)
   

    class Meta:
        db_table = "pgd_prg_cours_mstr"



class SyllabusMaster(Base): #Syllabus_master(31)
        
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    syllabus_pdf_path = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    prgm_course_semester = models.ManyToManyField(ProgrammeCourseSemester,through = "SyllabusDetails")

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_syllb_mstr"

        
     
class SchemeSyllabusYear(Base): # Scheme Syllabus Year(18)
    scheme = models.ForeignKey(SchemeMaster,on_delete=models.CASCADE,related_name="syllabus_list")
    syllabus = models.ForeignKey(SyllabusMaster,on_delete=models.CASCADE,related_name="syllabus_path")
    admission_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_schm_syllb_yr"
    

class IntegratedProgramme(Base): # Integrated Program(19)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    child_programme = models.ForeignKey(Programme,on_delete=models.CASCADE,related_name='scheme_child_program_set')
    child_program_sequence = models.IntegerField()
    

    class Meta:
        db_table = "pgd_intg_prg"


class CourseProgrammeClass(Base): #Course Program Class(23)
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    programme_class = models.ForeignKey(ProgrammeClassMaster,on_delete=models.CASCADE)
    

    class Meta:
        db_table = "pgd_cour_prg_class"


class CourseProgrammeGroup(Base): #Course Program Class(23)
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    programme_group = models.ForeignKey(ProgrammeGroupMaster,on_delete=models.CASCADE)
    

    class Meta:
        db_table = "pgd_cour_prg_grp"


class SyllabusDetails(Base): #Syllabus Detailes(32)
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    syllabus = models.ForeignKey(SyllabusMaster,on_delete=models.CASCADE,related_name='semlist')

    class Meta:
        db_table = "pgd_syllb_details"



class SyllabusUnit(Base): #Syllabus Unit(33)
    syllabus_details = models.ForeignKey(SyllabusDetails,on_delete=models.CASCADE)
    unit_name = models.CharField(max_length=100)
    unit = models.IntegerField()
    unit_description = models.CharField(max_length=100)
    
    class Meta:
        db_table = "pgd_syllb_unit"


class Country(Base):#country(90)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_country" 


class Province(Base):#State(91) 
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_province"
    

class District(Base): #District(92)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_district"
       

class AddressTypeMaster(Base):#Adress Type MAster(94)
    code = models.IntegerField()
    title = models.CharField(max_length=100,unique=True)
    description = models.CharField(max_length=500)    
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_addr_typ_mstr"

class UniversityMaster(Base):#University Master
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_univ_mstr"

    
class UniversityAddress(Base):#University Address
    univeristy  = models.ForeignKey(UniversityMaster,on_delete=models.CASCADE)
    address_type = models.ForeignKey(AddressTypeMaster,on_delete=models.CASCADE)
    address_line_1 =  models.CharField(max_length=500)
    address_line_2 =  models.CharField(max_length=500)
    address_line_3 =  models.CharField(max_length=500)
    district = models.ForeignKey(District,on_delete=models.CASCADE)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    zip_code =models.CharField(max_length=50)
    city_name = models.CharField(max_length=50)
    lattitude = models.CharField(max_length=30)
    longitude = models.CharField(max_length=30)
    email = models.EmailField(max_length=100)
    mobile_number = models.CharField(max_length=15)
    
    class Meta:
        db_table = "pgd_univ_addr_mstr"



class CollegeTypeMaster(Base): #College Type Master(41)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_collg_typ_mstr"


class CollegeCategoryMaster(Base): #College Category Master(42)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_collg_cat_mstr"
    
class CollegeClassificationMaster(Base): #College Clasification
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_colg_clasif"


class UniversityDepartmentMaster(Base): #University Department Master(45)
    code =models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100)
    short_description = models.CharField(max_length=300)
    description = models.CharField(max_length=500)
    district = models.ForeignKey(District,on_delete=models.CASCADE,null=True,blank=True)
    is_exam_centre = models.BooleanField()
    slug = models.SlugField(max_length=100,null=True,blank=True)
    
        
    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        ordering=('title',)
        db_table = "pgd_univ_dpt_mstr"

# class DepartmentMaster(Base): #College Department Master(44)
#     code = models.CharField(max_length=50,unique=True)
#     title = models.CharField(max_length=100)
#     short_description = models.CharField(max_length=500)
#     description = models.CharField(max_length=500)
#     slug = models.SlugField(max_length=100,null=True,blank=True)

#     def save(self, *args, **kwargs):
#             if not self.slug:
#                 self.slug = slugify(self.title)
#             return super().save(*args, **kwargs)

#     class Meta:
#         db_table = "pgd_dept_mstr"

   
class UniversitySchoolMaster(Base): #University School Master(46)
    code = models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100)
    short_description = models.CharField(max_length=100)
    description =models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_univ_schol_mstr"

class UniversityFacultyMaster(Base): #University Faculty Master(47)
    code = models.CharField(max_length=50,unique=True)
    title = models.CharField(max_length=100)
    short_description = models.CharField(max_length=100)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_univ_fclty_mste"
       

class UniversitySchoolDepartment(Base): #University School Department(49)
    school = models.ForeignKey(UniversitySchoolMaster,on_delete=models.CASCADE)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_univ_schol_dept"
    



class UniversityFacultyDepartment(Base): #University Faculty Department(48)
    faculty = models.ForeignKey(UniversityFacultyMaster,on_delete=models.CASCADE)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_univ_fclty_dept"
    


class UniversityDepartmentProgramme(Base): # University Department Program(51)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_univ_dept_prg"


class FacultyProgramme(Base): 
    faculty = models.ForeignKey(UniversityFacultyMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_fclty_dept_prgm"

class SchoolProgramme(Base): 
    school = models.ForeignKey(UniversitySchoolMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_schl_prgm"

class AffiliatedCollege(Base): #College (40)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(max_length=100)#email
    mobile_number = models.CharField(max_length=15)
    college_classification = models.ForeignKey(CollegeClassificationMaster,on_delete=models.CASCADE)
    college_type = models.ForeignKey(CollegeTypeMaster,on_delete=models.CASCADE)
    college_category = models.ForeignKey(CollegeCategoryMaster,on_delete=models.CASCADE)
    district = models.ForeignKey(District,on_delete=models.CASCADE) 
    is_exam_centre = models.BooleanField()#true or false
    logo = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_collgs"

class CollegeAddress(Base): #Address(93)
    
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE)
    address_type = models.ForeignKey(AddressTypeMaster,on_delete=models.CASCADE)
    address_line_1 =  models.CharField(max_length=500,null=True,blank=True)
    address_line_2 =  models.CharField(max_length=500,null=True,blank=True)
    address_line_3 =  models.CharField(max_length=500,null=True,blank=True)
    district =  models.ForeignKey(District,on_delete=models.CASCADE)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    zip_code = models.CharField(max_length=50)
    city_name = models.CharField(max_length=50)
    lattitude = models.CharField(max_length=30,null=True,blank=True)
    longitude = models.CharField(max_length=30,null=True,blank=True)

    class Meta:
        db_table = "pgd_coll_addr"
    

class CollegeDepartment(Base):#College Department(43)
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,null=True,blank=True)
    class Meta:
        db_table = "pgd_coll_dept"
    
class CollegeProgramme(Base):
    college_department = models.ForeignKey(CollegeDepartment,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    class Meta:
        db_table = "pgd_colg_prgm"



class Batch(Base):
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    display_name =  models.CharField(max_length=50)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_batch"
    


class CollegeBatchProgramme(Base):
    batch = models.ForeignKey(Batch,on_delete=models.CASCADE)
    college_programm = models.ForeignKey(CollegeProgramme,on_delete=models.CASCADE)
    total_no_of_seats = models.IntegerField(null=True, blank=True) 
    class Meta:
        db_table = "pgd_colg_batch_prgm"

class CollegeBatchProgrammeSemester(Base):
    prgm_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE,related_name='college')
    college_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    class Meta:
        db_table = "pgd_colg_batch_prgm_sem"

class CollegeProgrammeCourse(Base):
    colg_batch_prgm_sem = models.ForeignKey(CollegeBatchProgrammeSemester,on_delete=models.CASCADE)
    prgm_cors_sem = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE) #doubt
    class Meta:
        db_table = "pgd_colg_prgm_cours"

class CommunityMaster(Base): #Student Base(60)

    name = models.CharField(max_length=50)
    code = models.CharField(max_length=30)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_community"

class StudentBase(Base): #Student Base(60)

    user = models.ForeignKey(User,on_delete=models.CASCADE)
    community = models.ForeignKey(CommunityMaster,on_delete=models.CASCADE,null=True,blank=True)
    student_num = models.CharField(max_length=30,null=True,blank=True)
    application_number = models.CharField(max_length=50,null=True,blank=True)
    pin_number = models.CharField(max_length=30,null=True,blank=True)
    fee_concession_status = models.BooleanField()
    blood_group = models.CharField(max_length=30,null=True,blank=True)
    guardian_name = models.CharField(max_length=50,null=True,blank=True)
    guardian_relation = models.CharField(max_length=50,null=True,blank=True)
    guardian_mobile_number = models.CharField(max_length=12,null=True,blank=True)

    class Meta:
        db_table = "pgd_stud_base"
    



class StudentDetail(Base):
    student=models.ForeignKey(StudentBase,on_delete=models.CASCADE)
    admission_year=models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    candidate_code=models.CharField(max_length=20)
    qr_code_url =models.CharField(max_length=5000,blank=True,null=True)
    date_of_join = models.DateField()
    date_of_relieve = models.DateField(null=True,blank=True)
    abc_portal_id=models.CharField(max_length=20,blank=True,null=True)
    class Meta:
        db_table = "pgd_stud_details"


class ExamRegistrationTypeMaster(Base):
    code = models.CharField(max_length=50,unique=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=300)
    
    class Meta:
        db_table = "pgd_exam_reg_typ_mstr"



class StudentSemester(Base):
    student_details = models.ForeignKey(StudentDetail,on_delete=models.CASCADE)
    colg_batch_prgm_sem = models.ForeignKey(CollegeBatchProgrammeSemester,on_delete=models.CASCADE,related_name="Stud_sem")
    is_scribe_required = models.BooleanField()

    class Meta:
        db_table = "pgd_stud_colg_prgm_sem"




class StudentSemesterCourse(Base):
    student_semester = models.ForeignKey(StudentSemester,on_delete=models.CASCADE)
    prgm_sem_course = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    no_of_attempts = models.IntegerField()
    exam_reg_typ =  models.ForeignKey(ExamRegistrationTypeMaster,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_stud_prgm_sem_cours"


class TeacherRankMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_techr_mstr"

class SalutationMaster(Base): 
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_usr_sal_mstr"

class EmploymentTypeMaster(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_usr_emplye_typ_mstr"

class TeacherBase(Base): #teacher 
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="teacher_user_id_set")
    beneficiary_id = models.CharField(max_length=50,null=True,blank=True,unique=True)
    rank = models.ForeignKey(TeacherRankMaster,on_delete=models.CASCADE,blank=True,null=True)
    salutation = models.ForeignKey(SalutationMaster,on_delete=models.CASCADE,blank=True,null=True)
    employment_type = models.ForeignKey(EmploymentTypeMaster,on_delete=models.CASCADE,blank=True,null=True)
    date_of_appointment = models.DateField(blank=True,null=True)
    date_of_relieve = models.DateField(blank=True,null=True)    
 
    class Meta:
        db_table = "pgd_tchr_base"


class ProgrammeMentor(Base):
    programme =  models.ForeignKey(Programme,on_delete=models.CASCADE)
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_mentor"

class CollegeTeacher(Base):
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,related_name='college_name')
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE,related_name='teacher_name')
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,blank=True,null=True)
    date_of_join = models.DateField(blank=True,null=True)
    date_of_relieve = models.DateField(blank=True,null=True)
    
    class Meta:
        db_table = "pgd_colg_tchr"

class CollegeTeacherBreakout(Base):
    college_teacher = models.ForeignKey(CollegeTeacher,on_delete=models.CASCADE)
    date_of_relieve = models.DateField(blank=True,null=True)
    date_of_retrun = models.DateField(blank=True,null=True)
    reason = models.CharField(max_length=1000)

    class Meta:
        db_table = "pgd_colg_tchr_brkout"
        
class CollegeTeacherProgramme(Base):
    college_teacher = models.ForeignKey(CollegeTeacher,on_delete=models.CASCADE)
    college_programm =models.ForeignKey(CollegeProgramme,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_colg_tchr_prgm"

class CollegeTeacherRole(Base):
    teacher_prgm = models.ForeignKey(CollegeTeacherProgramme,on_delete=models.CASCADE,null=True,blank=True)
    group =models.ForeignKey(Group,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_colg_tchr_prgm_role"

class TeacherServiceHistory(Base):
    programme_group = models.ForeignKey(ProgrammeGroupMaster,on_delete=models.CASCADE)
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)
    date_of_join = models.DateField(blank=True,null=True)
    date_of_relieve = models.DateField(blank=True,null=True)
    service_years = models.CharField(max_length=50)
    service_month = models.CharField(max_length=50)
    class Meta:
        db_table = "pgd_tchr_service"

class TeachersKinsfolk(Base):
    
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    programme_sem = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE)
    candidate_code = models.CharField(max_length=100)
    student_name = models.CharField(max_length=100)
    
    class Meta:
        db_table = "pgd_tchr_kinsfolk"

        
class CollegeProgrammeCourseTeacher(Base):
    colg_batch_cors = models.ForeignKey(CollegeProgrammeCourse,on_delete=models.CASCADE)
    teacher_prgm = models.ForeignKey(CollegeTeacherProgramme,on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE,blank=True, null=True)

    class Meta:
        db_table = "pgd_colg_prgm_cors_tchr"

class SemesterRegistration(Base):    
    admission_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    class Meta:
        db_table = "pgd_sem_reg"


class SubjectCategory(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_sub_cat_mstr"

class TeacherIndexCardStatus(Base):
    date_of_join = models.DateField(null=True, blank=True)
    date_of_relieve = models.DateField(null=True, blank=True)    
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)
    subject_category = models.ForeignKey(SubjectCategory, on_delete=models.CASCADE,null=True, blank=True)
     
    class Meta:
        db_table = "pgd_tcr_index_status"

class TeacherIndexQuestionsMaster(Base):    
    question = models.CharField(max_length=500)
    code = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_tchr_index_ques"

class TeacherIndexQuestionsRespone(Base):    
    question = models.ForeignKey(TeacherIndexQuestionsMaster,on_delete=models.CASCADE) 
    answer = models.BooleanField()
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_tchr_index_ques_resp"

class TeacherSemesterRegistrationStatus(Base):    
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE) 
    term = models.CharField(max_length=50) # 01 for first, 02 for second
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_tchr_sem_reg_status"

class TeacherSemesterRegistrationLastDate(Base):    
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.CharField(max_length=500)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE,null=True,blank=True)
    term = models.ForeignKey(CourseTermMaster,on_delete=models.CASCADE,null=True,blank=True)
    
    class Meta:
        db_table = "pgd_tchr_sem_reg_date"

class SemesterRegistrationStatus(Base):    
    student_semester = models.ForeignKey(StudentSemester,on_delete=models.CASCADE) 
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_sem_reg_status"

class StudentTransferRequest(Base):
    stud_base = models.ForeignKey(StudentBase,on_delete=models.CASCADE)
    par_clg_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    par_candidate_code = models.CharField(max_length=100)
    tr_clg_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE,related_name='transfer_clg_batch_prgm_set')
    upd_candidate_code = models.CharField(max_length=100,null=True)

    class Meta:
        db_table = "pgd_std_tsfr_req"

class TeacherTransferRequest(Base):
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE)
    par_clg = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True)
    tr_clg = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True,related_name='tchr_tsfr_set')

    class Meta:
        db_table = "pgd_tchr_tsfr_req"

#=========================================================================#
#                       Academics Module end                              #
#=========================================================================#




#=========================================================================#
#                   User Management Module Start                          #
#=========================================================================#

class UserReligionMaster(Base): #User Religion
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_religion_mstr"

class UserCasteMaster(Base): #User Caste Master
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50)
    religion = models.ForeignKey(UserReligionMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_caste_mstr"

class UserSubcasteMaster(Base): #User Sub-Caste
    name= models.CharField(max_length=500)
    code = models.CharField(max_length=50)
    caste = models.ForeignKey(UserCasteMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_scast_mstr"
    


class UserGenderMaster(Base): #User Gender
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_gend_mstr"



class  UserQualificationLevelMaster(Base): # User Qualification Level Master
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_qual_lvl_master"




class UserIdentityProofMaster(Base): #User Identity Master
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_idnty_prf_master"
    

class UserProfiles(Base): # User Profile
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='student_image')
    full_name = models.CharField(max_length=50)
    id_proof_type = models.ForeignKey(UserIdentityProofMaster,on_delete=models.CASCADE,blank=True,null=True)
    id_proof_details = models.CharField(max_length=50,blank=True,null=True)
    photo_url =models.CharField(max_length=5000,blank=True,null=True)
    signature_url = models.CharField(max_length=5000,blank=True,null=True)
    mobile_number = models.CharField(max_length=15)
    land_number = models.CharField(max_length=15,blank=True,null=True)
    gender = models.ForeignKey(UserGenderMaster,on_delete=models.CASCADE,blank=True,null=True)
    date_of_birth = models.DateField(blank=True,null=True)
    caste = models.ForeignKey(UserCasteMaster,on_delete=models.CASCADE,blank=True,null=True)
    sub_caste = models.ForeignKey(UserSubcasteMaster,on_delete=models.CASCADE,blank=True,null=True)
    profile_pic = models.BinaryField(null=True)
    sign = models.BinaryField(null=True)   

    class Meta:
        db_table = "pgd_profl"


class UserAddress(Base): #User Address
    user_profile = models.ForeignKey(UserProfiles,on_delete=models.CASCADE)
    address_type = models.ForeignKey(AddressTypeMaster,on_delete=models.CASCADE)
    address_line_1 =  models.CharField(max_length=500)
    address_line_2 =  models.CharField(max_length=500,null=True,blank=True)
    address_line_3 =  models.CharField(max_length=500,null=True,blank=True)
    zip_code =models.CharField(max_length=50)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    district = models.ForeignKey(District,on_delete=models.CASCADE)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    city_name = models.CharField(max_length=50,null=True,blank=True)
    secondary_phone_number = models.CharField(max_length=15,null=True,blank=True)

    class Meta:
        db_table = "pgd_addr"

class UserQualificationMaster(Base):
    qual_lvl_mastr = models.ForeignKey(UserQualificationLevelMaster,on_delete=models.CASCADE,blank=True,null=True)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    class Meta:
        db_table = "pgd_qual_master"
    

class UserQualificationIssueAuthority(Base): #User Qualification Issue Authority
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_qual_isue_authority"

class UserQualificationStreamMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    class Meta:
        db_table = "pgd_qual_strm_master"

class UserQualificationResultClassification(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    class Meta:
        db_table = "pgd_qual_rslt_clasif"

class  UserQualificationSubjectMaster(Base): #User Qualfication
    user_qulif_mstr = models.ForeignKey(UserQualificationMaster,on_delete=models.CASCADE,blank=True,null=True)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_qal_sbjt_mstr"

class  UserQualifications(Base): #User Qualification
    user_profile = models.ForeignKey(UserProfiles,on_delete=models.CASCADE)
    user_qulif_subject = models.ForeignKey(UserQualificationSubjectMaster,on_delete=models.CASCADE)
    authority= models.ForeignKey(UserQualificationIssueAuthority,on_delete=models.CASCADE,null=True,blank=True)
    stream = models.ForeignKey(UserQualificationStreamMaster,on_delete=models.CASCADE,null=True,blank=True)
    result_clasif = models.ForeignKey(UserQualificationResultClassification,on_delete=models.CASCADE,null=True,blank=True)
    percentage = models.CharField(max_length=30,null=True,blank=True)
    grade = models.CharField(max_length=50,null=True,blank=True)
    month_and_year = models.CharField(max_length=100,null=True,blank=True)
    register_number = models.CharField(max_length=100,null=True,blank=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    
    class Meta:
        db_table = "pgd_qual"



class StaffBase(Base):
    user =  models.ForeignKey(User,on_delete=models.CASCADE)
    salutation = models.ForeignKey(SalutationMaster,on_delete=models.CASCADE,blank=True,null=True)
    employment_type = models.ForeignKey(EmploymentTypeMaster,on_delete=models.CASCADE,blank=True,null=True)
    employee_code = models.CharField(max_length=50,unique=True,null=True)
    date_of_appointment = models.DateField(blank=True,null=True)
    date_of_relieve = models.DateField(blank=True,null=True)
    class Meta:
        db_table = "pgd_staff_base"

class DesignationHierarchy(Base):
    group=models.ForeignKey(Group,on_delete=models.CASCADE,null=True,blank=True,related_name= "desig_hierarchy")
    parent=models.ForeignKey("self",on_delete=models.CASCADE,null=True,blank=True)
 
    class Meta:
        db_table = "pgd_desig_hierarchy"


class DebarredUsers(Base):
   user = models.ForeignKey(User,on_delete=models.CASCADE)
   debarred_form = models.DateField()
   debarred_to = models.DateField()
   reason = models.CharField(max_length=1000)
   class Meta:
        db_table = "pgd_debrd_usr"

class UserBankDetails(Base):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    bank_code = models.CharField(max_length=50)
    bank_name = models.CharField(max_length=100)
    bank_branch = models.CharField(max_length=100)
    account_number = models.CharField(max_length=70,unique=True)
    ifsc_code = models.CharField(max_length=50)
    pan_card = models.CharField(max_length=50,null=True,blank=True,unique=True)
    pan_name = models.CharField(max_length=250,null=True,blank=True)

    class Meta:
        db_table = "pgd_usr_bank_detls"

class SectionTypeMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=300)

    class Meta:
        db_table = "pgd_sect_typ_mstr"


class SectionMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=300)
    section_type =  models.ForeignKey(SectionTypeMaster,on_delete=models.CASCADE,null=True,blank=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_sect_mstr"

class SubsectionMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    section =  models.ForeignKey(SectionMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=300)

    class Meta:
        db_table = "pgd_subsect_mstr"


class SubsectionProgramme(Base):
    sub_section =  models.ForeignKey(SubsectionMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_subsect_prgm"

class SubsectionCollege(Base):
    sub_section =  models.ForeignKey(SubsectionMaster,on_delete=models.CASCADE)
    College = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_subsect_colg"

class StaffSection(Base):
    sub_section =  models.ForeignKey(SubsectionMaster,on_delete=models.CASCADE)
    staff = models.ForeignKey(StaffBase,on_delete=models.CASCADE,related_name='staffsection')
    
    class Meta:
        db_table = "pgd_staff_sect"


class CollegeStaff(Base):
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,blank=True,null=True,related_name='college')
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,blank=True,null=True)
    staff = models.ForeignKey(StaffBase,on_delete=models.CASCADE,related_name='college_staff')
    sub_section =  models.ForeignKey(SubsectionMaster,on_delete=models.CASCADE,blank=True,null=True)

    class Meta:
        db_table = "pgd_colg_stf"


class StaffAppointmentTypeMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=300)
    class Meta:
        db_table = "pgd_apnt_type"
class UserDocuments(Base):
    user_profile = models.ForeignKey(UserProfiles,on_delete=models.CASCADE,null=True,blank=True)
    document_url = models.CharField(max_length=5000,null=True,blank=True)
    description = models.CharField(max_length=300)
    
    class Meta:
        db_table = "pgd_usr_doc"
class PrincipalAppointment(Base):
    College = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,null=True,blank=True)
    college_teacher = models.ForeignKey(CollegeTeacher,on_delete=models.CASCADE)
    appointment_type = models.ForeignKey(StaffAppointmentTypeMaster,on_delete=models.CASCADE,null=True,blank=True)
    action = models.ForeignKey(State,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=300)
    class Meta:
        db_table = "pgd_princ_apnt"
#=========================================================================#
#                    User Management Module end                           #
#=========================================================================#




#=========================================================================#
#                    Student Service  Module start                        #
#=========================================================================#


class Notification(Base): 
 
    sms_content = models.CharField(max_length=100)
    email_subject = models.CharField(max_length=100)
    email_content = RichTextField(blank=True,null=True)
    web_push_content = models.CharField(max_length=100)
    mobile_push_content = models.CharField(max_length=100)
    
    class Meta:
        db_table = "pgd_notif"
 
 
class UserNotificationMap(Base):
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="noti_user_set")
    notification = models.ForeignKey(Notification,on_delete=models.CASCADE) 
    
    class Meta:
        db_table = "pgd_usr_notif_map"


#=========================================================================#
#                      Student Service  Module end                        #
#=========================================================================#

#=========================================================================#
#                        Pre-Exam Module Start                            #
#=========================================================================#


class ExaminationTypeMaster(Base):#Examinaton Type Master(999)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_exam_typ_mstr"
    

class ExaminationSeasonMaster(Base): #Examination Season Master(999)
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    short_title = models.CharField(max_length=200)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_exam_seas_mstr"
    


class ExaminationPurposeMaster(Base): #Examination Purpose Master(999)
    name =  models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    is_required = models.BooleanField(default=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.purpose_name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_exam_pup_mstr"

class ExaminationQuestionPaperDeliveryMaster(Base): #Examination Question Paper MAster(999)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.questionpaper_delivery_name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_exam_qp_delivery_mstr"


class ExaminationCalendarActivityMaster(Base):#Exam Calendar Activity(61)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    priority =models.CharField(max_length=30)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_exam_cal_act_master"


class ExaminationCalendar(Base):#Exam Calendar(62)
    name = models.CharField(max_length=100,unique=True)
    code = models.CharField(max_length=50)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
   

    class Meta:
        db_table = "pgd_exam_cal" 
        
class ExaminationCalendarProgramme(Base):
    exam_calendar = models.ForeignKey(ExaminationCalendar,related_name="calendar_programme",on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE,related_name="semester_data")
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE)


    class Meta:
        db_table = "pgd_exam_cal_prgm"

class ExaminationCalendarProgrammeActivity(Base):
    calendar_programme = models.ForeignKey(ExaminationCalendarProgramme,related_name="activity_list",on_delete=models.CASCADE)
    calendar_activity = models.ForeignKey(ExaminationCalendarActivityMaster,on_delete=models.CASCADE)
    date = models.DateField()

    class Meta:
        db_table = "pgd_cal_prgm_act"
 

class Examination(Base): #Examination (999)
    title = models.CharField(max_length=5000)
    code = models.CharField(max_length=50,unique=True)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    question_paper_delivery_type = models.ForeignKey(ExaminationQuestionPaperDeliveryMaster,on_delete=models.CASCADE)
    season = models.ForeignKey(ExaminationSeasonMaster,on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    year = models.CharField(max_length=20)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=5000,null=True,blank=True)
    admission_year=models.ManyToManyField(AdmissionYearMaster,through='ExaminationAdmissionYear',blank=True)
    prgm_sem=models.ManyToManyField(ProgrammeSemester,through='ExamProgrammeSemesterMapping',blank=True)
    purpose=models.ManyToManyField(ExaminationPurposeMaster,through='ExaminationDate',blank=True)
    programme_semester_course=models.ManyToManyField(ProgrammeCourseSemester,through='ExaminationSchedule',blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_exam"


    

class ExaminationAdmissionYear(Base): #Examination Admission Year(999)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,related_name="admission_yr")
    admission_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    improvement=models.BooleanField(null=True,blank=True)
    Regular=models.BooleanField(null=True,blank=True)

    # objects = CustomManager()
    class Meta:
        db_table = "pgd_exam_admi_yr"

class ExamProgrammeSemesterMapping(Base): 
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,related_name="prgm_details")
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE)
    scheme = models.ForeignKey(SchemeMaster,on_delete=models.CASCADE,null=True,blank=True)
    # objects = CustomManager()
    class Meta:
        db_table = "pgd_exam_prgm_sem"

    

class ExaminationDate(Base): #Examination Date(999)
    purpose = models.ForeignKey(ExaminationPurposeMaster,on_delete=models.CASCADE)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,related_name="purpose_list")
    start_date = models.DateField()
    end_date = models.DateField()
    # objects = CustomManager()

    class Meta:
        db_table = "pgd_exam_dat"
    

class ExaminationSchedule(Base): #Examination Shedule(999)
    
    programme_semester_course = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE,related_name="schedule")
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,related_name="schedule_list")
    start_date = models.DateField()
    end_date = models.DateField()
    time_display_name = models.CharField(max_length=100)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    start_time = models.CharField(max_length=50)
    end_time = models.CharField(max_length=50)
    # objects = CustomManager()
    class Meta:
        db_table = "pgd_exam_schdl"

class ExaminationNotification(Base): #Exam Notification(65)
    title =models.CharField(max_length=1000)
    date = models.DateField()
    order_number = models.CharField(max_length=100)
    notification_url =models.BinaryField()
    exam_start_date = models.DateField(null=True)
    attendance_upload_end_date = models.DateField(null=True)
    ca_mark_entry_last_date = models.DateTimeField(null=True)
    reg_approval_last_date = models.DateTimeField(null=True)
    exam_prgm_sem = models.ForeignKey(ExamProgrammeSemesterMapping,on_delete=models.CASCADE,null=True,blank=True,related_name='notif_prgm_sem')
    slug = models.SlugField(max_length=1000,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_exam_noti"
   


class ExaminationNotificationProgrammeMapper(Base):#Exam notification program mapper
    notification =models.ForeignKey(ExaminationNotification,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    
    class Meta:
        db_table="pgd_exam_notif_prg_mapper"

class PanelTypeMaster(Base):  
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_panel_type_mstr"


class PanelMaster(Base): 
    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    panel_type = models.ForeignKey(PanelTypeMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=500)
    heighest_desig_id=models.ForeignKey(Group,on_delete=models.CASCADE,null=True,blank=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    prg = models.ManyToManyField(Examination,through = "PanelExamination")
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_panel_mstr"
        
        
class PanelDesignation(Base):
    panel = models.ForeignKey(PanelMaster,on_delete=models.CASCADE,related_name="panel_designation")# from PanelMaster
    group=models.ForeignKey(Group,on_delete=models.CASCADE,null=True,blank=True,related_name= "pnl_desig")
    order =  models.IntegerField()
    no_of_members = models.IntegerField()
       
    class Meta:
        db_table = "pgd_panel_desig"

class PanelExamination(Base):
    panel = models.ForeignKey(PanelMaster,on_delete=models.CASCADE,related_name= "panel_examination")# from PanelMaster
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
       
    class Meta:
        db_table = "pgd_panel_exam"

class PanelMember(Base):
    panel_exam = models.ForeignKey(PanelExamination,on_delete=models.CASCADE,null=True,blank=True)# from PanelExamination
    panel_desig = models.ForeignKey(PanelDesignation,on_delete=models.CASCADE,related_name= "panel_member")
    user = models.ForeignKey(User,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_panel_membr"

    

class ExaminationCenter(Base):
    name =models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    College = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,null=True,blank=True)
    panel_membr_list=models.ManyToManyField(PanelMember,through='PanelMemberExamCentre')

    
    class Meta:
        db_table = "pgd_exam_cntr"

class ExaminationCenterExamMapping(Base):
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_cntr_exam_mapping"
 

 


class ExamRegistration(Base):
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,related_name="exam_register")
    student_semester = models.ForeignKey(StudentSemester,on_delete=models.CASCADE,related_name='exam_details')
    
    class Meta:
        db_table = "pgd_exam_reg"




class ExamRegistrationCourseMapper(Base):
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE,related_name="registered_courses")
    exam_type = models.ForeignKey(ExamRegistrationTypeMaster,on_delete=models.CASCADE)#defines supplimentary or regular
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_exam_reg_cors_mapping"
        
class ExamRegistrationCentreMapper(Base):
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE,related_name='exam_center_id')
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)
    priority = models.CharField(max_length=50)

    class Meta:
        db_table = "pgd_exam_reg_cntr_mapping"

class ChiefSuperintendentAllocation(Base):    
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)
    group = models.ForeignKey(Group,on_delete=models.CASCADE,null=True,blank=True)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    relieve_date = models.DateField(null=True)

    class Meta:
        db_table = "pgd_chief_supt_allotn"

class AbsenteeStatementReport(Base): 
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_absnte_stmt"



class NominalRolePrintStatus(Base):    
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)
    exam_schedule = models.ForeignKey(ExaminationSchedule,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_nominal_role_prnt_status"


#=========================================================================#
#                       Pre-Exam Module end                               #
#=========================================================================#

#=========================================================================#
#                     Attendance Module start                             #
#=========================================================================#

class AttendanceUpload(Base):
    notification =models.ForeignKey(ExaminationNotification,on_delete=models.CASCADE,null=True,blank=True)
    colg_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    prgm_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE,blank=True,null=True)
    start_date = models.DateField(blank=True,null=True)
    end_date = models.DateField(blank=True,null=True)
    class Meta:
        db_table = "pgd_attds_upld"

class AttendanceCollegeWorkingDays(Base):
    attendance = models.ForeignKey(AttendanceUpload,on_delete=models.CASCADE)
    total_no_of_working_days = models.IntegerField()

    class Meta:
        db_table = "pgd_attds_colg_wrkg_days"

class AttendanceStudents(Base):
    attendance_colg_working_day = models.ForeignKey(AttendanceCollegeWorkingDays,on_delete=models.CASCADE)
    student = models.ForeignKey(StudentBase,on_delete=models.CASCADE,blank=True,null=True)
    no_of_days_present = models.IntegerField(blank=True,null=True)
    percentage = models.CharField(max_length=100,blank=True,null=True)
    stud_att_grade = models.CharField(max_length=100,blank=True,null=True)
    class Meta:
        db_table = "pgd_attds_stud"

class AttendanceCondonationStudents(Base):
    student_attendance = models.ForeignKey(AttendanceStudents,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_attds_condon_std"



#=========================================================================#
#                         Attendance Module end                           #
#=========================================================================#

#=========================================================================#
#                   Question-Bank Module start                            #
#=========================================================================#


 
class QuestionContributor(Base):
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="user_id")
   
    
    class Meta:
        db_table = "pgd_qus_contrib"
 
class QuestionContributorProgramme(Base):
    qus_contributor = models.ForeignKey(QuestionContributor,on_delete= models.CASCADE,related_name= "contributor_programmes")
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
 
    class  Meta:
        db_table = "pgd_qus_contrib_pgm"


class QuestionContributorCourse(Base):
    qus_contributor_prgm = models.ForeignKey(Programme,on_delete=models.CASCADE)
    course   = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE,null=True,blank=True)

    class  Meta:
        db_table = "pgd_qus_contrib_cours"


class QuestionLevelMaster(Base):
    name=models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta: 
        db_table = "pgd_qst_lvl_mstr"
 
class QuestionDifficultyLevelMaster(Base):
    name=models.CharField(max_length=20)
    code=models.CharField(max_length=20)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_qst_diff_lvl_mstr"
 
class QuestionTypeMaster(Base):
 
    name=models.CharField(max_length=20)
    code=models.CharField(max_length=20)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.title)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_qst_typ_mstr"
    
 
class QuestionBank(Base):     
    question=RichTextUploadingField()
    question_img = models.CharField(max_length=500,null=True)# mention the static folder for uploading images
    question_bnk_img = models.BinaryField(null=True)
    course = models.ForeignKey(CourseMaster, on_delete=models.CASCADE)
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    mark = models.CharField(max_length=100)
    question_level = models.ForeignKey(QuestionLevelMaster, on_delete=models.CASCADE)
    diff_level = models.ForeignKey(QuestionDifficultyLevelMaster,on_delete=models.CASCADE)
    is_option_img = models.BooleanField(default=False)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    question_type = models.ForeignKey(QuestionTypeMaster, on_delete=models.CASCADE)
    negative_mark = models.CharField(max_length=20,blank=True,null=True)
    answer_explanation = models.CharField(max_length=500,blank=True,null=True)
    audio_file=models.CharField(max_length=500,blank=True,null=True)
    audio_file_url = models.BinaryField(null=True)
    video_file = models.CharField(max_length=500,blank=True,null=True)
    video_file_url = models.BinaryField(null=True)
    duration = models.CharField(max_length=20,blank=True,null=True) 
    class Meta:
        db_table = "pgd_qst_bnk"
 
class QuestionOption(Base):
 question = models.ForeignKey(QuestionBank,on_delete=models.CASCADE,related_name="optionlist")
 option = models.CharField(max_length=2000)
 answer = models.BooleanField(default=False)
 
 class Meta:
    db_table = "pgd_qst_opt"
 
class QuestionScheme(Base):
 scheme = models.ForeignKey(SchemeMaster, on_delete=models.CASCADE)
 question = models.ForeignKey(QuestionBank,on_delete=models.CASCADE)
 unit = models.IntegerField()
 
 class Meta:
    db_table="pgd_qst_sch_mapping"


#=========================================================================#
#                  Question Bank Module  end                              #
#=========================================================================#





#=========================================================================#
#                  Camp-Management Module  start                          #
#=========================================================================#




class CampTypeMaster(Base):
    name=models.CharField(max_length=200)
    code=models.CharField(max_length=20)

    class Meta:
        db_table = "pgd_camp_type_master"
    
 
class CampMaster(Base):
    camp_name =models.CharField(max_length=200)
    camp_code =models.CharField(max_length=20)
    camp_disp_name =models.CharField(max_length=200)
    camp_district =models.ForeignKey(District,on_delete=models.CASCADE)
    camp_landmark =models.CharField(max_length=500,null=True,blank=True)
    camp_type =models.ForeignKey(CampTypeMaster,on_delete=models.CASCADE)
 
    class Meta:
        db_table = "pgd_camp_master"

class SubCampMaster(Base):
    name=models.CharField(max_length=200)
    camp=models.ForeignKey(CampMaster,on_delete=models.CASCADE)
    code=models.CharField(max_length=20)
    display_name=models.CharField(max_length=100)
    district = models.ForeignKey(District,on_delete=models.CASCADE)
    land_mark = models.CharField(max_length=400,null=True,blank=True)
    camp_closure=models.CharField(max_length=100,null=True,blank=True)

    class Meta:
        db_table = "pgd_camp_sub_mstr"

class CampMasterAddress(Base):
    camp=models.ForeignKey(CampMaster,on_delete=models.CASCADE)
    address_type = models.ForeignKey(AddressTypeMaster,on_delete=models.CASCADE)
    address_line_1 =  models.CharField(max_length=500)
    address_line_2 =  models.CharField(max_length=500)
    address_line_3 =  models.CharField(max_length=500)
    district = models.ForeignKey(District,on_delete=models.CASCADE)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    zip_code =models.CharField(max_length=50)
    city_name = models.CharField(max_length=50)
    lattitude = models.CharField(max_length=30,null=True,blank=True)
    longitude = models.CharField(max_length=30,null=True,blank=True)
    description = models.CharField(max_length=500,null=True,blank=True)

    class Meta:
        db_table = "pgd_camp_mstr_addr"


class SubCampMasterAddress(Base):
    sub_camp=models.ForeignKey(SubCampMaster,on_delete=models.CASCADE)
    address_type = models.ForeignKey(AddressTypeMaster,on_delete=models.CASCADE)
    address_line_1 =  models.CharField(max_length=500)
    address_line_2 =  models.CharField(max_length=500)
    address_line_3 =  models.CharField(max_length=500)
    district = models.ForeignKey(District,on_delete=models.CASCADE)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    zip_code =models.CharField(max_length=50)
    city_name = models.CharField(max_length=50)
    lattitude = models.CharField(max_length=30,null=True,blank=True)
    longitude = models.CharField(max_length=30,null=True,blank=True)
    description = models.CharField(max_length=500,null=True,blank=True)

    class Meta:
        db_table = "pgd_camp_sub_addr"
 
class CampSchedule(Base):
    camp_display_name=models.CharField(max_length=200)
    sub_camp=models.ForeignKey(SubCampMaster,on_delete=models.CASCADE)
    start_date=models.DateField()
    end_date=models.DateField()
    month=models.CharField(max_length=20,null=True,blank=True)
    year=models.CharField(max_length=20,null=True,blank=True)
    # course_list=models.ManyToManyField(CourseMaster,through='CampScheduleCourse')
    program_list=models.ManyToManyField(Programme,through='CampScheduleProgramme')
  
    class Meta:
        db_table = "pgd_camp_schedule"
    
        
class CampScheduleCourse(Base):
    camp_schedule=models.ForeignKey(CampSchedule,on_delete=models.CASCADE)
    # course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    exam_schedule = models.ForeignKey(ExaminationSchedule,on_delete=models.CASCADE,null=True,blank=True)
 
    class Meta:
        db_table="pgd_camp_schedule_course" 
        
class CampScheduleProgramme(Base):
    camp_schedule=models.ForeignKey(CampSchedule,on_delete=models.CASCADE)
    program=models.ForeignKey(Programme,on_delete=models.CASCADE)
 
    class Meta:
        db_table="pgd_camp_schedule_programmapping"
        
class CampRoleAllocation(Base):
    camp_schedule=models.ForeignKey(CampSchedule,on_delete=models.CASCADE,null=True,blank=True)
    camp_user = models.ForeignKey(User,on_delete=models.CASCADE)
    camp_group=models.ForeignKey(DesignationHierarchy,on_delete=models.CASCADE)
    camp_course=models.ForeignKey(CampScheduleCourse,on_delete=models.CASCADE,null=True,blank=True)
    parent=models.ForeignKey("self",on_delete=models.CASCADE,null=True,blank=True)
    # camp_program=models.ForeignKey(Programme,on_delete=models.CASCADE,null=True,blank=True)
    # camp_assigned_date=models.DateTimeField() -----take from created_on(Base model)
   
    class Meta:
        db_table = "pgd_camp_role_allocation"

class TeacherCampPreference(Base):
    college_teacher = models.ForeignKey(CollegeTeacher,on_delete=models.CASCADE)
    camp = models.ForeignKey(CampMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_techr_camp_pref"

#=========================================================================#
#                       Camp-Management module end                        #
#=========================================================================#


#=========================================================================#
#                       Panel-Configuration start                         #
#=========================================================================#

        
class PanelExaminationCourse(Base):
    panel_exam = models.ForeignKey(PanelExamination,on_delete=models.CASCADE,related_name= "panel_exam_course")# from PanelMaster
    course   = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
       
    class Meta:
        db_table = "pgd_panel_exam_cors"



class PanelMemberExamCentre(Base):
    panel_membr = models.ForeignKey(PanelMember,on_delete=models.CASCADE,related_name="panel_member_exm_center")# from PanelMember
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE,related_name="panel_membr_exam_center")
    inspection_start_date=models.DateField()
    inspection_end_date=models.DateField()

    class Meta:
        db_table = "pgd_panel_membr_exam_cntr"
        # unique_together=('panel_membr','exam_center','inspection_start_date','inspection_end_date')  
    
#=========================================================================#
#                       Panel-Configuration end                           #
#=========================================================================#

#=========================================================================#
#                       Fleet Management start                            #
#=========================================================================#

class VehicleMaster(Base):
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    vehicle_type = models.IntegerField()
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)    
       
    class Meta:
        db_table = "pgd_vehicle_mstr"

#=========================================================================#
#                       Fleet Management end                              #
#=========================================================================#

#=========================================================================#
#                   Collection and Distribution start                     #
#=========================================================================#
class EvaluationType(Base):
    name=models.CharField(max_length=200)
    code=models.CharField(max_length=20)
    order=models.IntegerField(null=True)

    class Meta:
        db_table = "pgd_mrk_evl_type"

class DigitalFalseNumber(Base):
    exam_registration_course = models.ForeignKey(ExamRegistrationCourseMapper,on_delete=models.CASCADE)
    false_number = models.CharField(max_length=1000)
    description = models.CharField(max_length=500)
  
    class Meta:
        db_table="pgd_digital_false_no" 
      
class ArticleUnitMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_art_unit_mstr"

class ArticleMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    unit = models.ForeignKey(ArticleUnitMaster,on_delete=models.CASCADE)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)    
       
    class Meta:
        db_table = "pgd_art_mstr"

class ArticleRequestCollege(Base):
    order_number = models.CharField(max_length=500)
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True,blank=True)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,null=True,blank=True)  
       
    class Meta:
        db_table = "pgd_art_clg_req"

class PriorityMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
       
    class Meta:
        db_table = "pgd_priority_mstr"

class ArticleRequestCollegeList(Base):
    article_request = models.ForeignKey(ArticleRequestCollege,on_delete=models.CASCADE)
    article = models.ForeignKey(ArticleMaster,on_delete=models.CASCADE)  
    priority = models.ForeignKey(PriorityMaster,on_delete=models.CASCADE)
    count =  models.IntegerField()
    expected_date = models.DateField()
       
    class Meta:
        db_table = "pgd_art_clg_req_lst"

class BundlePurposeTypeMasterclass(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=100,unique=True)
    description = models.CharField(max_length=500)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
            
    class Meta:
        db_table = "pgd_art_bndl_mstr"


class ArticleBundle(Base):
    bundle_code = models.IntegerField()
    article = models.ForeignKey(ArticleMaster,on_delete=models.CASCADE)
    bundle_purpose_type = models.ForeignKey(BundlePurposeTypeMasterclass,on_delete=models.CASCADE)
    total_count =  models.IntegerField()
    start_range = models.CharField(max_length=50)
    end_range = models.CharField(max_length=50)
    class Meta:
        db_table = "pgd_art_bndle"

class RouteMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_mstr"

class ArticleBundleCollege(Base):
    article_bundle = models.ForeignKey(ArticleBundle,on_delete=models.CASCADE)
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_bndl_clg"

class RouteCollege(Base):
    route = models.ForeignKey(RouteMaster,on_delete=models.CASCADE)
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_clg"


class RouteSchedule(Base):
    route=models.ForeignKey(RouteMaster,on_delete=models.CASCADE,null=True,blank=True)
    date_of_travel = models.DateField()
    vehicle = models.ForeignKey(VehicleMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_schd"

class RouteScheduleCollege(Base):
    route_schedule = models.ForeignKey(RouteSchedule,on_delete=models.CASCADE)
    route_college = models.ForeignKey(RouteCollege,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_schd_clg"

class RouteScheduleOfficer(Base):
    route_schedule = models.ForeignKey(RouteSchedule,on_delete=models.CASCADE)
    group = models.ForeignKey(Group,on_delete=models.CASCADE,null=True,blank=True)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_offcr"

class RouteScheduleBundle(Base):
    route_schedule = models.ForeignKey(RouteSchedule,on_delete=models.CASCADE)
    bundle = models.ForeignKey(ArticleBundle,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_bndl"

class RouteCamp(Base):
    route= models.ForeignKey(RouteMaster,on_delete=models.CASCADE,null=True,blank=True)
    sub_camp= models.ForeignKey(SubCampMaster,on_delete=models.CASCADE,null=True,blank=True)
    description=models.CharField(max_length=500)
   
    class Meta:
        db_table = "pgd_art_route_camp"

class RouteScheduleCamp(Base):  
    route_schedule= models.ForeignKey(RouteSchedule,on_delete=models.CASCADE,null=True,blank=True)
    route_camp=models.ForeignKey(RouteCamp,on_delete=models.CASCADE,null=True,blank=True)
    description=models.CharField(max_length=500)
    class Meta:
        db_table = "pgd_art_route_schd_camp"

class RejectionMessageMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)   
       
    class Meta:
        db_table = "pgd_art_route_rej"

class StorageMaster(Base):
    name=models.CharField(max_length=100)
    title=models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    lattitude =models.CharField(max_length=100)
    longitude =models.CharField(max_length=100)
    land_mark = models.CharField(max_length=500)
    class Meta:
        db_table = "pgd_storage"

class StorageMasterAddress(Base):
    storage=models.ForeignKey(StorageMaster,on_delete=models.CASCADE)
    address_type = models.ForeignKey(AddressTypeMaster,on_delete=models.CASCADE)
    address_line_1 =  models.CharField(max_length=500)
    address_line_2 =  models.CharField(max_length=500)
    address_line_3 =  models.CharField(max_length=500)
    district = models.ForeignKey(District,on_delete=models.CASCADE)
    province = models.ForeignKey(Province,on_delete=models.CASCADE)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    zip_code =models.CharField(max_length=50)
    city_name = models.CharField(max_length=50)
    lattitude = models.CharField(max_length=30)
    longitude = models.CharField(max_length=30)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_strg_mstr_addr"   



class CampStorage(Base):
    storage=models.ForeignKey(StorageMaster,on_delete=models.CASCADE)
    sub_camp_master=models.ForeignKey(SubCampMaster,on_delete=models.CASCADE)
      
    class Meta:
        db_table = "pgd_camp_storage"

class RouteScheduleCampStorage(Base):
    route_schedule=models.ForeignKey(RouteSchedule,on_delete=models.CASCADE)
    camp_storage=models.ForeignKey(CampStorage,on_delete=models.CASCADE)
    description=models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_art_route_schd_camp_storage"


class DestinationMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=100,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_bund_dest_mstr"

class BundleMaster(Base):
    bundle_name = models.CharField(max_length=200)
    bundle_code = models.CharField(max_length=200,unique=True)
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE,null=True,blank=True)
    total_count = models.IntegerField()
    c_code_start_range=models.CharField(max_length=100)
    c_code_end_range=models.CharField(max_length=100)
    hall_details=models.CharField(max_length=200)
    qp_code = models.CharField(max_length=100)
    qr_data = models.CharField(max_length=25000)
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    is_direct_bundle = models.BooleanField(default=False)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.bundle_name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_bund_mstr"
  
class BundleSlip(Base):
    bundle=models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    slip_data= models.CharField(max_length=10000)
    description= models.CharField(max_length=500)
    class Meta:
        db_table = "pgd_bund_slip"

class BundleDistributionType(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=100,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
            
    class Meta:
        db_table = "pgd_bund_dst_type"

class BundleCandidateMapper(Base):
    bundle = models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    sequence_no = models.CharField(max_length=500,null=True,blank=True)  
            
    class Meta:
        db_table = "pgd_bndl_cand_map"

class BundleCamp(Base):
    bundle = models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    camp = models.ForeignKey(CampMaster,on_delete=models.CASCADE)
    sub_camp = models.ForeignKey(SubCampMaster,on_delete=models.CASCADE,null=True,blank=True)   
            
    class Meta:
        db_table = "pgd_bndl_camp"

class BundleExaminer(Base):
    bundle_camp = models.ForeignKey(BundleCamp,on_delete=models.CASCADE)
    camp_rol_allo = models.ForeignKey(CampRoleAllocation,on_delete=models.CASCADE)
    bundle_distribution_type = models.ForeignKey(BundleDistributionType,on_delete=models.CASCADE)
    evaluation_type = models.ForeignKey(EvaluationType,on_delete=models.CASCADE,null=True,blank=True)
            
    class Meta:
        db_table = "pgd_bund_examiner"

class BundleStorage(Base):
    bundle = models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    rfid = models.CharField(max_length=50)
    camp_location = models.ForeignKey(CampStorage,on_delete=models.CASCADE)
            
    class Meta:
        db_table = "pgd_bund_strg"

class BundleDestination(Base):
    bundle = models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    destination = models.ForeignKey(DestinationMaster,on_delete=models.CASCADE)
            
    class Meta:
        db_table = "pgd_bund_dest"

class ParentBundleDetails(Base):
    parent = models.ForeignKey(BundleMaster,on_delete=models.CASCADE,related_name="parent_bundle")
    child = models.ForeignKey(BundleMaster,on_delete=models.CASCADE,related_name="child_bundle")
    description = models.CharField(max_length=500)
            
    class Meta:
        db_table = "pgd_bund_prnt_chld"

class ParentBundleCandidateMapper(Base):
    bund_prnt_chld = models.ForeignKey(ParentBundleDetails,on_delete=models.CASCADE)
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    description = models.CharField(max_length=500)
            
    class Meta:
        db_table = "pgd_bund_prnt_chld_cnd"

class BundleReturnTypeMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
            
    class Meta:
        db_table = "pgd_bund_return_type"

class BundleReturnStatement(Base):
    bundle_examiner = models.ForeignKey(BundleExaminer,on_delete=models.CASCADE)
    no_of_as_return = models.IntegerField()
    return_type = models.ForeignKey(BundleReturnTypeMaster,on_delete=models.CASCADE)
            
    class Meta:
        db_table = "pgd_bund_return_stmt"

class BundleSlipPrintStatus(Base):
    bundle = models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    print_count = models.IntegerField()

    class Meta:
        db_table = "pgd_bund_stmt_prnt"

class FacingSheetPrintStatus(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    camp_schedule = models.ForeignKey(CampSchedule,on_delete=models.CASCADE)
    evaluation_type = models.ForeignKey(EvaluationType,on_delete=models.CASCADE)
    sl_no = models.CharField(max_length=100,null=True)
    total_pages = models.IntegerField(null=True)
    count = models.IntegerField()
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_dfm_fs_prnt_sts"

class CampMarkApproval(Base):
    camp_schedule = models.ForeignKey(CampSchedule,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_dfm_mrk_apprvl"

class CampMarkApprovalPerson(Base):
    camp_mrk_approval = models.ForeignKey(CampMarkApproval,on_delete=models.CASCADE)
    camp_rol_allo = models.ForeignKey(CampRoleAllocation,on_delete=models.CASCADE)
    camp_course=models.ForeignKey(CampScheduleCourse,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_dfm_mrk_apprvl_person"

class PLVFMarkEntryStatus(Base):
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    colg_batch_prgm_sem = models.ForeignKey(CollegeBatchProgrammeSemester,on_delete=models.CASCADE)
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_plvf_dfm_mrk_status"


#=========================================================================#
#                   Collection and Distribution end                       #
#=========================================================================#

#=========================================================================#
#                       Question paper starts                             #
#=========================================================================#

class QuestionPaperBluePrintMaster(Base):
    pattern_name = models.CharField(max_length=100)
    pattern_code = models.CharField(max_length=50)
    regulation = models.ForeignKey(UniversityRegulationMaster,on_delete=models.CASCADE)
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    scheme = models.ForeignKey(SchemeMaster,on_delete=models.CASCADE,null=True,blank=True)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    maximum_mark =  models.CharField(max_length=50)
    exam_duration =  models.CharField(max_length=50)

    class Meta:
        db_table="pgd_qp_pattern_mstr"

class QuestionPaperBluePrintPart(Base):
    qp_pattern = models.ForeignKey(QuestionPaperBluePrintMaster,on_delete=models.CASCADE,related_name="qp_part")
    part_name = models.CharField(max_length=100)
    part_code = models.CharField(max_length=50)
    description = models.CharField(max_length=500)
    mark =  models.CharField(max_length=50)
    maximum_questions =  models.IntegerField()
    mandatory_questions = models.IntegerField()
    
    class Meta:
        db_table="pgd_qp_pattern_part"

class QuestionPaperBluePrintLevel(Base):
    pattern_part = models.ForeignKey(QuestionPaperBluePrintPart,on_delete=models.CASCADE,related_name="qp_level")
    question_level = models.ForeignKey(QuestionLevelMaster, on_delete=models.CASCADE)
    diff_level = models.ForeignKey(QuestionDifficultyLevelMaster,on_delete=models.CASCADE)
    maximum_questions =  models.IntegerField()
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table="pgd_qp_pattern_level"

class QuestionPaperUpload(Base):
    qp_pattern = models.ForeignKey(QuestionPaperBluePrintMaster,on_delete=models.CASCADE)
    syllabus = models.ForeignKey(SyllabusMaster,on_delete=models.CASCADE,null=True,blank=True)
    question_paper_url = models.CharField(max_length=5000,null=True)
    question_paper = models.BinaryField(null=True)
    answer_key_url = models.CharField(max_length=5000,null=True)
    answer_key = models.BinaryField(null=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table="pgd_qp_upload"

class QuestionPaperGeneration(Base):
        qp_name = models.CharField(max_length=100)

        class Meta:
            db_table="pgd_qp_gen"

class QuestionPaper(Base):
    qp_generated = models.ForeignKey(QuestionPaperGeneration,on_delete=models.CASCADE,blank=True,null=True)
    qp_uploaded = models.ForeignKey(QuestionPaperUpload,on_delete=models.CASCADE,blank=True,null=True)
    qp_code = models.CharField(max_length=50)
    qp_pattern = models.ForeignKey(QuestionPaperBluePrintMaster,on_delete=models.CASCADE)
    question_paper_url = models.CharField(max_length=500,null=True)
    question_paper = models.BinaryField(null=True)
    answer_key_url = models.CharField(max_length=500,null=True)
    answer_key = models.BinaryField(null=True)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table="pgd_qp"

class QuestionPaperExamMapper(Base):
    qp = models.ForeignKey(QuestionPaper,on_delete=models.CASCADE)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    
    class Meta:
        db_table="pgd_qp_exam"   

class QuestionPaperPalette(Base):
    qp = models.ForeignKey(QuestionPaper,on_delete=models.CASCADE)
    ans_form = models.CharField(max_length=500)

    class Meta:
        db_table ="pgd_qp_palette"

    
    
#=========================================================================#
#                        Question paper ends                              #
#=========================================================================#

#=========================================================================#
#                        Halltickets starts                              #
#=========================================================================#


class HallTicketInstructionMaster(Base):
    instruction = models.CharField(max_length=500)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    code = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
  
    class Meta:
        db_table="pgd_hallticket_inst_mstr" 

class ProgrammeSpecificInstructionMaster(Base):
    instruction = models.CharField(max_length=500)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    code = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
  
    class Meta:
        db_table="pgd_prgm_inst_mstr" 

class HallticketTemplate(Base):
    instruction_exclude_list = models.CharField(max_length=500)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
  
    class Meta:
        db_table="pgd_hallticket_tem" 

class HallTicket(Base):
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
  
    class Meta:
        db_table="pgd_hallticket" 

#=========================================================================#
#                        Halltickets ends                                 #
#=========================================================================#

#=========================================================================#
#                       SMP Module start                                  #
#=========================================================================#

class SmpReportType(Base): 
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_smp_rprt_type"

class SmpReasonMaster(Base): #SMP Reason Master
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=2000)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_smp_reason_mstr"
        
class SmpReport(Base):
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True)
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE,null=True)  
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)  
    report_type = models.ForeignKey(SmpReportType,on_delete=models.CASCADE)  
    smp_reason = models.CharField(max_length=2000,null=True)
    final_decision = models.CharField(max_length=500,null=True)
    class Meta:
        db_table = "pgd_smp_rprt"

class SmpEvidence(Base):
    smp_report = models.ForeignKey(SmpReport,on_delete=models.CASCADE)
    image_url = models.CharField(max_length=5000,null=True)
    smp_image = models.BinaryField(null=True)

    class Meta:
        db_table = "pgd_smp_evdnc"

class SmpHearingDates(Base):
    smp_rprt = models.ForeignKey(SmpReport,on_delete=models.CASCADE)
    date_of_hearing = models.DateField()
    description = models.CharField(max_length=2000)
    decision = models.CharField(max_length=2000)

    class Meta:
        db_table = "pgd_smp_hearg_dates"

#=========================================================================#
#                       SMP Module ends                                   #
#=========================================================================#
#=========================================================================#
#                       Hall Management module starts                     #
#=========================================================================#
class ExamHall(Base): 
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)
    landmark = models.CharField(max_length=500)
    lattitude =models.CharField(max_length=100)
    longitude =models.CharField(max_length=100)
    no_of_seats =models.IntegerField()
    reserved_seats =models.IntegerField()
    exam_type = models.ForeignKey(ExaminationTypeMaster,on_delete=models.CASCADE)
    exam_center = models.ForeignKey(ExaminationCenter,on_delete=models.CASCADE)    

    class Meta:
        db_table = "pgd_exam_hall"

class ExamHallAllotment(Base):     
    exam_hall = models.ForeignKey(ExamHall,on_delete=models.CASCADE)
    exam_date = models.DateField(null=True)
    start_time = models.CharField(max_length=100)
    end_time = models.CharField(max_length=100)  
    time_display_name = models.CharField(max_length=100)

    class Meta:
        db_table = "pgd_exam_hal_alotmnt"

class ExamHallAllotmentCourse(Base):     
    exam_hal_alotmnt = models.ForeignKey(ExamHallAllotment,on_delete=models.CASCADE)
    exam_schedule = models.ForeignKey(ExaminationSchedule,on_delete=models.CASCADE) 
     
    class Meta:
        db_table = "pgd_exam_hal_alotmnt_cors"

class ExamHallAllotmentCourseTeacher(Base):     
    exam_hal_alotmnt_cors = models.ForeignKey(ExamHallAllotmentCourse,on_delete=models.CASCADE)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    group=models.ForeignKey(Group,on_delete=models.CASCADE)
     
    class Meta:
        db_table = "pgd_exam_hal_alotmnt_cors_tchr"

class ExamHallAllotmentStudent(Base):     
    exam_hal_alotmnt_cors_tchr = models.ForeignKey(ExamHallAllotmentCourseTeacher,on_delete=models.CASCADE)
    student_details = models.ForeignKey(StudentDetail,on_delete=models.CASCADE)
    
     
    class Meta:
        db_table = "pgd_exam_hal_alotmnt_stdnt"


#=========================================================================#
#                       Hall Management module ends                       #
#=========================================================================#
    
#=========================================================================#
#                       Payment Module Starts                             #
#=========================================================================#

class FeeCategory(Base): #Fee Category(34)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_fee_cat"

class PaymentPurposeMaster(Base): 
    name = models.CharField(max_length=100)
    display_name = models.CharField(max_length=50)
    code = models.CharField(max_length=50,unique=True)    
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_pymt_purpose_mstr"
    

class FeeParameters(Base): #Fee Parameter(35)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    payment_purpose = models.ForeignKey(PaymentPurposeMaster,on_delete=models.CASCADE,blank=True,null=True)
    description = models.CharField(max_length=500)
    

    class Meta:
        db_table = "pgd_fee_param"


class FeeDefinition(Base): # Fee Definition(36)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    region_code = models.CharField(max_length=50)
    fee_parameter = models.ForeignKey(FeeParameters,on_delete=models.CASCADE,related_name="fee_param")
    fee_category = models.ForeignKey(FeeCategory,on_delete=models.CASCADE,related_name="fee_cat")
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE,related_name="fee_list")
    amount = models.IntegerField()
    base_currency = models.CharField(max_length=30)
    description = models.CharField(max_length=500)
    fee_concession_amount = models.CharField(max_length=500)
    

    class Meta:
        db_table = "pgd_fee_def"
    
class PaymentTypeMaster(Base): 
    name = models.CharField(max_length=100)
    display_name = models.CharField(max_length=50)
    code = models.CharField(max_length=50,unique=True)    
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_pymt_type_mstr"



class PaymentExamination(Base): 
    name = models.CharField(max_length=100)    
    code = models.CharField(max_length=50)
    programme_class = models.ForeignKey(ProgrammeClassMaster,on_delete=models.CASCADE)
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE)    
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_pymt_exam"

class PaymentExaminationPurposeCode(Base): 
    code = models.CharField(max_length=50)
    payment_exam = models.ForeignKey(PaymentExamination,on_delete=models.CASCADE)
    payment_purpose = models.ForeignKey(PaymentPurposeMaster,on_delete=models.CASCADE,blank=True,null=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_pymt_exam_purpose"

class ExamRegistrationPaymentType(Base): 
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)
    payment_type = models.ForeignKey(PaymentTypeMaster,on_delete=models.CASCADE)
    amount_to_paid = models.DecimalField(max_digits=10,decimal_places=2)
    amount_to_pay = models.DecimalField(max_digits=10,decimal_places=2,null=True,blank=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            # Use payment_type to generate slug (example)
            if self.payment_type:
                self.slug = slugify(self.payment_type.name)  # Assuming PaymentTypeMaster has a 'name' attribute
            else:
                # Fallback to generating slug from exam_registration
                self.slug = slugify(self.exam_registration.name)  # Assuming ExamRegistration has a 'name' attribute

        return super().save(*args, **kwargs)


    class Meta:
        db_table = "pgd_pymt_exam_reg"

class RevaluationApplicationTypeMaster(Base): 
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)    
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_rev_appln_type"

class RevaluationApplication(Base):    
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)
    revaluation_application_type = models.ForeignKey(RevaluationApplicationTypeMaster,on_delete=models.CASCADE)
    result_publish_date = models.DateField(null=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_rev_appln"

class tbl_payment_details(KuBase):
    system_unique_id = models.CharField(max_length=50, primary_key=True)
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE,null=True,blank=True)
    bank_ref_no = models.CharField(max_length=50,null=True,blank=True)
    receipt_no = models.CharField(max_length=200,null=True,blank=True)
    txn_id = models.CharField(max_length=50,null=True,blank=True)
    amount = models.DecimalField(max_digits=10,decimal_places=2,null=True)
    status = models.CharField(max_length=50,null=True,blank=True)
    status_desc = models.CharField(max_length=250,null=True,blank=True)
    txn_date = models.DateTimeField(null=True)
    refund_status = models.CharField(max_length=200,null=True,blank=True)
    response_input = models.CharField(max_length=200,null=True,blank=True)
    created_time = models.DateTimeField(null=True)
    last_updated_time = models.DateTimeField(null=True)
    remarks = models.CharField(max_length=500,null=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    # def save(self, *args, **kwargs):
    #         if not self.slug:
    #             self.slug = slugify(self.receipt_no)
    #         return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_payment_history"

class kucash_receipt_master(KuBase):
    rcpt_num = models.CharField(max_length=50, primary_key=True)
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE,null=True,blank=True)
    revaluation_application = models.ForeignKey(RevaluationApplication,on_delete=models.CASCADE,null=True,blank=True)
    rcpt_date_time = models.DateTimeField(null=True)
    pay_nums = models.IntegerField()
    rcpt_type = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10,decimal_places=2)
    candidate_code = models.CharField(max_length=20,null=True,blank=True)
    source = models.CharField(max_length=200)
    dateofinsertion = models.DateTimeField(null=True)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    # def save(self, *args, **kwargs):
    #         if not self.slug:
    #             self.slug = slugify(self. )
    #         return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_kucash_payment_history"

  
class tbl_paylog_details(KuBase):
    system_unique_id = models.CharField(max_length=200)
    response_type = models.CharField(max_length=200)
    request = models.CharField(max_length=5000)
    response =models.CharField(max_length=5000) 

    class Meta:
        db_table = "pgd_payment_log"

#=========================================================================#
#                       Payment Module Ends                               #
#=========================================================================#

#=========================================================================#
#                       Mark Entry Module Starts                          #
#=========================================================================#
class StudentSemesterCourseInternalMark(Base): 
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE)
    internal_mark = models.CharField(max_length=500)  
    is_locked=models.BooleanField(default=False)
    old_internal = models.CharField(max_length=500,null=True,blank=True)
    internal_mark_type = models.ForeignKey(ExamRegistrationTypeMaster,on_delete=models.CASCADE,null=True,blank=True)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_std_int_mark"

class CoursewiseInternalMarkPublish(Base): 
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    college_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)    

    class Meta:
        db_table = "pgd_std_int_mark_crs"

class CollegewiseCourseInternalMarkPublish(Base): 
    colg_batch_prgm_sem = models.ForeignKey(CollegeBatchProgrammeSemester,on_delete=models.CASCADE)    

    class Meta:
        db_table = "pgd_std_int_mark_clg"




#=========================================================================#
#                       Mark Entry Module Ends                            #
#=========================================================================#

#=========================================================================#
#                       Camp Module Starts                               #
#=========================================================================#

class ExaminerFalseNumber(Base):
    evaluation_type = models.ForeignKey(EvaluationType,on_delete=models.CASCADE)
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    camp_rol_allo = models.ForeignKey(CampRoleAllocation,on_delete=models.CASCADE)
    bundle_distribution_type = models.ForeignKey(BundleDistributionType,on_delete=models.CASCADE)
    bundle_examiner = models.ForeignKey(BundleExaminer,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_mrk_exr_dfm"


class ExaminerFalseNumberMark(Base):
    examiner_false_number = models.ForeignKey(ExaminerFalseNumber,on_delete=models.CASCADE)
    mark = models.CharField(max_length=500)
    is_locked=models.BooleanField(default=False)


    class Meta:
        db_table = "pgd_mrk_exr_dfm_mark"

class FalseNumberMark(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    pass_min_diff = models.CharField(max_length=500,null=True,blank=True)
    qp_code = models.CharField(max_length=50)
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField()
    is_locked=models.BooleanField(default=False)

    class Meta:
        db_table = "pgd_dfm_mrk"


class OldFalseNumberMarkCopy(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    pass_min_diff = models.CharField(max_length=500,null=True,blank=True)
    qp_code = models.CharField(max_length=50) 
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField()
    student_semester_course = models.CharField(max_length=500,null=True,blank=True)
    is_locked=models.BooleanField(default=False)

    class Meta:
        db_table = "pgd_dfm_mrk_old_copy"

class NextLevelEvaluationEligibleFalseNumber(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    evaluation_type = models.ForeignKey(EvaluationType,on_delete=models.CASCADE)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)    
    qp_code = models.CharField(max_length=50)
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField()
    
    class Meta:
        db_table = "pgd_mrk_nxt_eval"

class PLVFMarkEntry(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    result_status = models.BooleanField(null=True)
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE) 
    mark = models.CharField(max_length=500)
    is_locked=models.BooleanField(default=False)

    class Meta:
        db_table = "pgd_plvf_dfm_mrk"

class PLVFAddtioanMarkType(Base):
    name = models.CharField(max_length=300)
    code = models.CharField(max_length=300)

    class Meta:
        db_table = "pgd_plvf_addtnl_type"

class PLVFAdditionalMarkEntry(Base):

    plvf_dfm_mrk = models.ForeignKey(PLVFMarkEntry,on_delete=models.CASCADE)
    plvf_addtnl_type = models.ForeignKey(PLVFAddtioanMarkType,on_delete=models.CASCADE)
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField(null=True)
    
    class Meta:
        db_table = "pgd_plvf_addtnl_mrk"

class MarkUploadLog(Base):
    request = models.CharField(max_length=50000)
    response = models.CharField(max_length=50000)

    class Meta:
        db_table = "pgd_mrk_dfm_upload_log"

class ExaminersPool(Base):
    exam_schedule = models.ForeignKey(ExaminationSchedule,on_delete=models.CASCADE)
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE) 
    teacher_type = models.IntegerField() # 1 internal 2 external
    prefered_camp = models.ForeignKey(CampMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_exam_pool"

class DissertationUploadStatus(Base):
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)
    exam_registration_course = models.ForeignKey(ExamRegistrationCourseMapper,on_delete=models.CASCADE,blank=True,null=True)
    file_url = models.CharField(max_length=5000,blank=True,null=True)    

    class Meta:
        db_table = "pgd_diss_upload_status"

#=========================================================================#
#                       Camp Module Ends                                  #
#=========================================================================#
#=========================================================================#
#                       Revaluation Module Starts                         #
#=========================================================================#

class RevaluationExaminerFalseNumber(Base):
    evaluation_type = models.ForeignKey(EvaluationType,on_delete=models.CASCADE)
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    camp_rol_allo = models.ForeignKey(CampRoleAllocation,on_delete=models.CASCADE)
    bundle_distribution_type = models.ForeignKey(BundleDistributionType,on_delete=models.CASCADE)
    bundle_examiner = models.ForeignKey(BundleExaminer,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_rev_mrk_exr_dfm"


class RevaluationExaminerFalseNumberMark(Base):
    examiner_false_number = models.ForeignKey(RevaluationExaminerFalseNumber,on_delete=models.CASCADE,null=True,blank=True)
    mark = models.CharField(max_length=500)
    is_locked=models.BooleanField(default=False)


    class Meta:
        db_table = "pgd_rev_mrk_exr_dfm_mark"

class RevaluationFalseNumberMark(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    pass_min_diff = models.CharField(max_length=500,null=True,blank=True)
    qp_code = models.CharField(max_length=50)
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField()
    is_locked=models.BooleanField(default=False)

    class Meta:
        db_table = "pgd_rev_dfm_mrk"


class RevaluationNextLevelEvaluationEligibleFalseNumber(Base):
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    evaluation_type = models.ForeignKey(EvaluationType,on_delete=models.CASCADE)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)    
    qp_code = models.CharField(max_length=50)
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField()
    
    class Meta:
        db_table = "pgd_rev_mrk_nxt_eval"


#=========================================================================#
#                       Revaluation Module Ends                           #
#=========================================================================#



class UserOTP(Base):
    user =  models.ForeignKey(User,on_delete=models.CASCADE)
    email = models.EmailField(max_length=100)
    otp = models.CharField(max_length=50,unique=True)
    expire_time = models.DateTimeField()
    class Meta:
        db_table = "pgd_usr_otp"

#=========================================================================#
#                       Moderation Module Starts                          #
#=========================================================================#

class GraceTypeMaster(Base):    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,null=True, blank=True) 
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_std_grace_type"

class GraceTypeRegulationSchemeMaster(Base):
    grace_type = models.ForeignKey(GraceTypeMaster,on_delete=models.CASCADE) 
    univ_reg_schm_prg = models.ForeignKey(UniversityRegulationSchemeProgramme,on_delete=models.CASCADE)
    adm_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_std_grace_prgm_reg_scheme"

class ModerationTypeMaster(Base):    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50) 
    level = models.IntegerField()
    order = models.IntegerField()
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_mod_type_mstr"

class ModerationDefinition(Base):    
    name = models.CharField(max_length=100)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_mod_exam_def"

class ModerationCourseMapper(Base):    
    moderation_definition = models.ForeignKey(ModerationDefinition,on_delete=models.CASCADE,related_name="course_mapper")
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_mod_crs"

class ModerationCourseMark(Base):    
    moderation_course = models.ForeignKey(ModerationCourseMapper,on_delete=models.CASCADE)
    moderation_type = models.ForeignKey(ModerationTypeMaster,on_delete=models.CASCADE)
    max_mark = models.CharField(max_length=500)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_mod_crs_mark"

class ModerationCourseMarkRule(Base):    
    moderation_course = models.ForeignKey(ModerationCourseMapper,on_delete=models.CASCADE)
    is_both_applicable = models.BooleanField()
    is_common = models.BooleanField()
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_mod_crs_mark_comb"

class ModerationProgrammeMark(Base):    
    moderation_definition = models.ForeignKey(ModerationDefinition,on_delete=models.CASCADE)
    moderation_type = models.ForeignKey(ModerationTypeMaster,on_delete=models.CASCADE)
    max_mark = models.CharField(max_length=500)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_mod_prgm_mark"

class ModerationStatus(Base):    
    moderation_definition = models.ForeignKey(ModerationDefinition,on_delete=models.CASCADE,related_name="moderation_status")
    code = models.CharField(max_length=50,null=True) # 01-Regular 02 Rev 03 Scrutny 04 Grace
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_mod_status"

class ModerationDocument(Base):    
    moderation_definition = models.ForeignKey(ModerationDefinition,on_delete=models.CASCADE)
    order_number = models.CharField(max_length=100)
    moderation_url =models.BinaryField()
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_mod_doc"

class StudentModerationMark(Base):    
    moderation_type = models.ForeignKey(ModerationTypeMaster,on_delete=models.CASCADE)
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    mark = models.CharField(max_length=500)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_mod_std_mrk"

class StudentModerationMarkDeletedDataHistory(Base):
    moderation_type = models.ForeignKey(
        ModerationTypeMaster, on_delete=models.CASCADE
    )
    digital_false_no = models.ForeignKey(
        DigitalFalseNumber, on_delete=models.CASCADE
    )
    mark = models.CharField(max_length=500)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_mod_std_mrk_dltd_data_hstry"

class StudentExamMapper(Base):    
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)
    student = models.ForeignKey(StudentBase,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_stud_exam_mapper"

class StudentGraceMark(Base):    
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    grace_type = models.ForeignKey(GraceTypeMaster ,on_delete=models.CASCADE,null=True, blank=True)
    mark = models.CharField(max_length=500)
    description = models.CharField(max_length=500)
    student_exam = models.ForeignKey(StudentExamMapper ,on_delete=models.CASCADE,null=True, blank=True)

    class Meta:
        db_table = "pgd_mod_std_grace_mrk"

class ResultGenerationStatus(Base):    
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    code = models.CharField(max_length=50,null=True) # 01-Regular 02 Rev 03 Scrutny 04 Grace
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_res_gen_status"

class WithHeldStudents(Base):    
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_res_wh"

class WithHeldStudentsCourse(Base):    
    with_held = models.ForeignKey(WithHeldStudents,on_delete=models.CASCADE)
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_res_wh_cours"

class ResultPublish(Base):    
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    date = models.DateField()
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_res_publish"

class GradeSchemeMaster(Base):    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    min_mark = models.CharField(max_length=500)
    max_mark = models.CharField(max_length=500)
    letter_grade = models.CharField(max_length=100)
    grade_point = models.CharField(max_length=100)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_res_grade_master"

class ProgrammeGradeMapper(Base):    
    grade_master = models.ForeignKey(GradeSchemeMaster,on_delete=models.CASCADE)
    regulation_scheme_pgm =models.ForeignKey(UniversityRegulationSchemeProgramme,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_res_prg_grade"

class GradeCard(Base):    
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE,db_index=True,null=True)
    credit_point = models.CharField(max_length=5000,null=True)
    grade_point = models.CharField(max_length=500,null=True)
    grade = models.CharField(max_length=500,null=True)
    gpa = models.CharField(max_length=500,null=True)
    description = models.CharField(max_length=500)
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE,db_index=True,null=True)

    class Meta:
        db_table = "pgd_res_std_grade_card"


class GradeCardExtention(Base):
    grade_card = models.ForeignKey(GradeCard,on_delete=models.CASCADE,db_index=True)
    ca_mrk = models.CharField(max_length=500,null=True)
    ca_mrk_old = models.CharField(max_length=500,null=True)
    esa_mrk = models.CharField(max_length=500,null=True)
    moderation_mrk = models.CharField(max_length=500,null=True)
    grace_mrk = models.CharField(max_length=500,null=True)
    exam_attendee_status = StateField()
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE,null=True,blank=True)
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE,null=True,blank=True)
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE,null=True,blank=True)
    revaluation_mark = models.CharField(max_length=500,null=True)
    scrunity_mark = models.CharField(max_length=500,null=True)
    total_mark = models.CharField(max_length=500,null=True)
    cp=models.CharField(max_length=5000,null=True)
    gp=models.CharField(max_length=500,null=True)
    grade=models.CharField(max_length=500,null=True)
    internal_mark_type_id=models.ForeignKey(ExamRegistrationTypeMaster,on_delete=models.CASCADE,null=True,blank=True)
    class Meta:
        db_table = "pgd_res_std_grade_card_extn"


class GradeCardDeletedDataHistory(Base):    
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    credit_point = models.CharField(max_length=5000,null=True)
    grade_point = models.CharField(max_length=500,null=True)
    grade = models.CharField(max_length=500,null=True)
    gpa = models.CharField(max_length=500,null=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_res_std_grade_card_aftr_del"

class SGPA(Base):    
    student_semester = models.ForeignKey(StudentSemester,on_delete=models.CASCADE)
    sgpa = models.CharField(max_length=5000,null=True)
    core_credits_earned = models.CharField(max_length=5000,null=True)
    elective_credits_earned = models.CharField(max_length=5000,null=True)
    total_cp = models.CharField(max_length=5000, null=True)
    grade = models.CharField(max_length=500,null=True)
    total_mark = models.CharField(max_length=5000,null=True)
    exam_reg = models.ForeignKey(ExamRegistration, on_delete=models.CASCADE, null=True, blank=True)
    description = models.CharField(max_length=500)
    total_credits = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        db_table = "pgd_res_std_sgpa"

class SGPADeletedDataHistory(Base):    
    student_semester = models.ForeignKey(StudentSemester,on_delete=models.CASCADE)
    sgpa = models.CharField(max_length=5000,null=True)
    grade = models.CharField(max_length=500,null=True)
    total_mark = models.CharField(max_length=5000,null=True)
    exam_reg = models.ForeignKey(ExamRegistration, on_delete=models.CASCADE, null=True, blank=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_res_std_sgpa_aftr_del"


#=========================================================================#
#                       Moderation Module Ends                            #
#=========================================================================#

#=========================================================================#
#                       Report  Module Starts                             #
#=========================================================================#

class ReportTypeMaster(Base):    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50) 
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)    
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
            if not self.slug:
                self.slug = slugify(self.name)
            return super().save(*args, **kwargs)
    class Meta:
        db_table = "pgd_rpt_type_mstr"

class ReportLog(Base):    
    report = models.ForeignKey(ReportTypeMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_rpt_log"

#=========================================================================#
#                       Report  Module Ends                               #
#=========================================================================#

#=========================================================================#
#                       Revaluation Module Starts                         #
#=========================================================================#




class RevaluationCourse(Base):    
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    revaluation_application = models.ForeignKey(RevaluationApplication,on_delete=models.CASCADE)
    actual_mark = models.CharField(max_length=500,null=True)
    new_mark = models.CharField(max_length=500,null=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_rev_appln_crs"

class RevaluationPaymentStatus(Base):    
    revaluation_application = models.ForeignKey(RevaluationApplication,on_delete=models.CASCADE)
    system_unique_id = models.CharField(max_length=200)
    payment_type = models.ForeignKey(PaymentTypeMaster,on_delete=models.CASCADE)
    amount_to_paid = models.DecimalField(max_digits=10,decimal_places=2)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_rev_pymt_status"

class RevaluationBundle(Base):    
    bundle = models.ForeignKey(BundleMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_rev_bundle"

class ScrutinyMark(Base):    
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    mark = models.CharField(max_length=500)
    result_status = models.BooleanField()
    is_locked = models.BooleanField()
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_scr_mark"

class ScrutinyLevelWiseMark(Base):    
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)
    level1_mark = models.CharField(max_length=500,default='NA')
    level2_mark = models.CharField(max_length=500,default='NA')
    level3_mark = models.CharField(max_length=500,default='NA')
    description = models.CharField(max_length=500)
    scrutiny_mark = models.ForeignKey(ScrutinyMark,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_scr_mark_lvl_wise"



#=========================================================================#
#                       Revaluation Module Ends                           #
#=========================================================================#
#=========================================================================#
#                       Onscreen Evaluation Module Starts                   #
#=========================================================================#
class ScannedAnswersheet(Base):
    exam_schedule = models.ForeignKey(ExaminationSchedule,on_delete=models.CASCADE)
    dfm = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE,null=True,blank=True)
    answersheet_url = models.FileField()
    bundle=models.ForeignKey(BundleMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_on_val_scn_as"

class ExaminerScannedAnswersheet(Base):
    answersheet = models.ForeignKey(ScannedAnswersheet,on_delete=models.CASCADE)
    examiner = models.ForeignKey(CampRoleAllocation,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_on_val_exr_scn_as"

class ScannedAnswersheetMark(Base):
    exr_as = models.ForeignKey(ExaminerScannedAnswersheet,on_delete=models.CASCADE)
    mark = models.CharField(max_length=5000)
    response = models.CharField(max_length=20000)
    eval_ans_file_url = models.BinaryField(null=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_on_val_as_mark"


class OnscreenValuationMarkUploadLog(Base):    
    request = models.CharField(max_length=20000)
    response = models.CharField(max_length=5000)
    
    class Meta:
        db_table = "pgd_on_val_upload_log"

class ScrutinyExaminerScannedAnswersheet(Base):
    answersheet = models.ForeignKey(ScannedAnswersheet,on_delete=models.CASCADE)
    examiner = models.ForeignKey(CampRoleAllocation,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    class Meta:
        db_table = "pgd_on_val_exr_scr_ans"

class ScrutinyScannedAnswersheetMark(Base):
    exr_as_id = models.ForeignKey(ScrutinyExaminerScannedAnswersheet,on_delete=models.CASCADE)
    mark = models.CharField(max_length=5000)
    response = models.CharField(max_length=5000)
    eval_ans_url = models.FileField(null=True,blank=True)

    description = models.CharField(max_length=500)
    slug = models.SlugField(max_length=100,null=True,blank=True)
    class Meta:
        db_table = "pgd_on_val_scr_mark"


#=========================================================================#
#                     Onscreen Evaluation Module Starts                     #
#=========================================================================#
#=========================================================================#
#                     Enrollment Module Starts                            #
#=========================================================================#

class EnrollmentSchedule(Base):
    schedule_name = models.CharField(max_length=500)
    prgm_class = models.ForeignKey(ProgrammeClassMaster,on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_enr_sch"

class EnrollmentScheduleDate(Base):
    enrolmnt_sch = models.ForeignKey(EnrollmentSchedule,on_delete=models.CASCADE)
    clg_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    
    class Meta:
        db_table = "pgd_enr_sch_date"

class AddlOrder(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=100,unique=True)
    order = models.IntegerField()
    
    class Meta:
        db_table = "pgd_enr_adl_odr"

class AddlCourseMap(Base):
    addl_order = models.ForeignKey(AddlOrder,on_delete=models.CASCADE)
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_enr_adl_crs"


class CandidateCodeGenSchedule(Base):
    schedule_name = models.CharField(max_length=500)
    prgm_class = models.ForeignKey(ProgrammeClassMaster,on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_enr_cnd_gen_sch"

class CandidateCodeGenScheduleDate(Base):
    cnd_gen_sch = models.ForeignKey(CandidateCodeGenSchedule,on_delete=models.CASCADE)
    colg_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    
    class Meta:
        db_table = "pgd_enr_cnd_gen_sch_date"

class CandidateCodeGenStatus(Base):
    colg_batch_prgm = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_enr_cnd_gen_sts"


#=========================================================================#
#                     Enrollment Module Ends                              #
#=========================================================================#


#=========================================================================#
#                     Student Services Module Starts                      #
#=========================================================================#

class StudentServicePurpose(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    p_code = models.CharField(max_length=50)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_std_service_pur"

class MemoTypeMaster(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    purpose = models.ForeignKey(StudentServicePurpose,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_memo_type"

class MemoTemplateMaster(Base):
    ### !!!NOTE: Comments currently store section details ###
    memo_type = models.ForeignKey(MemoTypeMaster,on_delete=models.CASCADE)
    start_date = models.DateField(null=True,blank=True)
    end_date = models.DateField(null=True,blank=True)
    subject = models.CharField(max_length=500)
    content = models.CharField(max_length=1000)
    
    class Meta:
        db_table = "pgd_memo_temp_mstr"

class MemoGenerationStatus(Base):
    memo_template = models.ForeignKey(MemoTemplateMaster,on_delete=models.CASCADE,default=None)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    revaluation_course = models.ForeignKey(RevaluationCourse,on_delete=models.CASCADE,null=True, blank=True)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_memo_gen_status"

class StudentService(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    purpose = models.ForeignKey(StudentServicePurpose,on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_std_service"

class StudentServiceRequest(Base):
    student_details = models.ForeignKey(StudentDetail,on_delete=models.CASCADE)
    student_service = models.ForeignKey(StudentService,on_delete=models.CASCADE)
    purpose = models.ForeignKey(StudentServicePurpose,on_delete=models.CASCADE)
    code = models.CharField(max_length=50,unique=True)#application number-416204040010101
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=1000,null=True,blank=True)
    
    class Meta:
        db_table = "pgd_std_service_req"

class StudentServiceRequestPaymentStatus(Base): 
    student_service_request = models.ForeignKey(StudentServiceRequest,on_delete=models.CASCADE)
    system_unique_id = models.CharField(max_length=200)
    payment_type = models.ForeignKey(PaymentTypeMaster,on_delete=models.CASCADE)
    amount_to_paid = models.DecimalField(max_digits=10,decimal_places=2)
    candidate_code = models.CharField(max_length=200,null=True,blank=True)
    description = models.CharField(max_length=500)    

    class Meta:
        db_table = "pgd_std_service_pymt_status"

class StudentServiceRequestDocument(Base): 
    student_service_request = models.ForeignKey(StudentServiceRequest,on_delete=models.CASCADE)
    document_url = models.CharField(max_length=5000)  
    document_pic = models.BinaryField(null=True)

    class Meta:
        db_table = "pgd_std_service_req_doc"

class CondonationApplication(Base):
    student_attendance = models.ForeignKey(AttendanceStudents,on_delete=models.CASCADE)
    att_shortage = models.IntegerField(blank=True,null=True)
    reason = models.CharField(max_length=1000,blank=True,null=True)
    recommented_by = models.ForeignKey(User,on_delete=models.CASCADE,blank=True,null=True)
    rec_reason = models.CharField(max_length=1000,blank=True,null=True)

    class Meta:
        db_table = "pgd_att_cond_req"

class CondonationApplicationPaymentStatus(Base): 
    condonation_application = models.ForeignKey(CondonationApplication,on_delete=models.CASCADE)
    system_unique_id = models.CharField(max_length=200)
    payment_type = models.ForeignKey(PaymentTypeMaster,on_delete=models.CASCADE)
    amount_to_paid = models.DecimalField(max_digits=10,decimal_places=2)
    candidate_code = models.CharField(max_length=200,null=True,blank=True)
    description = models.CharField(max_length=500)    

    class Meta:
        db_table = "pgd_att_cond_pymt_status"

class CondonationApplicationRequestDocument(Base): 
    student_attendance = models.ForeignKey(AttendanceStudents,on_delete=models.CASCADE)
    document_url = models.CharField(max_length=5000)  
    document_pic = models.BinaryField(null=True)

    class Meta:
        db_table = "pgd_att_cond_req_doc"

class AnswerSheetGenType(Base):
    title = models.CharField(max_length=500)
    code = models.CharField(max_length=500)
    programme_group = models.ForeignKey(ProgrammeGroupMaster,on_delete=models.CASCADE,null=True)
    template_file_url = models.CharField(max_length=500,null=True)

    class Meta:
        db_table = "pgd_as_gen_type"

class AnswerSheetGeneration(Base): 
    order_id = models.CharField(max_length=500,null=True)
    bundle_size = models.IntegerField(null=True)
    start = models.CharField(max_length=500) 
    end = models.CharField(max_length=500)
    total_count = models.IntegerField()
    answer_sheet_type = models.ForeignKey(AnswerSheetGenType,on_delete=models.CASCADE,null=True)

    class Meta:
        db_table = "pgd_as_gen"

class AnswerSheetSerialNumber(Base): 
    as_gen = models.ForeignKey(AnswerSheetGeneration,on_delete=models.CASCADE) 
    serial_num = models.CharField(max_length=500) 
    endorsement_number = models.CharField(max_length=500,null=True,unique=True)
    false_number = models.CharField(max_length=1000,null=True,db_index=True) 
    
    class Meta:
        db_table = "pgd_as_gen_ser_num"

class AnswerSheetDfmMapper(Base): 
    digital_false_no = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE) 
    answer_sheet = models.ForeignKey(AnswerSheetSerialNumber,on_delete=models.CASCADE)    
    qp = models.ForeignKey(QuestionPaper, on_delete=models.CASCADE,default=None)
    
    class Meta:
        db_table = "pgd_digital_false_no_as_mapper"

class AnswerSheetBundleVerification(Base): 
    as_gen = models.ForeignKey(AnswerSheetGeneration,on_delete=models.CASCADE) 
    start = models.CharField(max_length=500)
    end = models.CharField(max_length=500)
    endorsement_number = models.CharField(max_length=500)
    total_number = models.IntegerField()
    
    class Meta:
        db_table = "pgd_as_gen_ver_status"

class AnswerSheetPrintStatus(Base): 
    as_gen = models.ForeignKey(AnswerSheetGeneration,on_delete=models.CASCADE) 
    start = models.CharField(max_length=500)
    end = models.CharField(max_length=500)
    order_id = models.CharField(max_length=500)
    print_count = models.IntegerField()
    
    class Meta:
        db_table = "pgd_as_gen_print_status"

class AnswerSheetRePrint(Base): 
    endorsement_number = models.CharField(max_length=500)
    order_id = models.CharField(max_length=500)
    serial_number = models.IntegerField()
    
    class Meta:
        db_table = "pgd_as_gen_re_print"

class StudentServicePaymentPurpose(Base): 
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)  
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_std_service_pymt_pur"

class StudentServicePaymentSubPurpose(Base): 
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)  
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_std_service_pymt_sub_pur"


class StudentServicePayment(Base): 
    std_service = models.ForeignKey(StudentService,on_delete=models.CASCADE)
    purpose = models.ForeignKey(StudentServicePaymentPurpose,on_delete=models.CASCADE)
    sub_purpose = models.ForeignKey(StudentServicePaymentSubPurpose,on_delete=models.CASCADE) 

    class Meta:
        db_table = "pgd_std_service_pymt"


class StudentServiceFeeDefinition(Base): 
    std_service_payment = models.ForeignKey(StudentServicePayment,on_delete=models.CASCADE)
    country = models.ForeignKey(Country,on_delete=models.CASCADE)
    region_code = models.ForeignKey(StudentServicePaymentSubPurpose,on_delete=models.CASCADE) 
    fee_parameter = models.ForeignKey(FeeParameters,on_delete=models.CASCADE)
    fee_category = models.ForeignKey(FeeCategory,on_delete=models.CASCADE)
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE)
    amount = models.IntegerField()
    base_currency = models.CharField(max_length=30)    
    fee_concession_amount = models.CharField(max_length=500)
    financial_year =  models.CharField(max_length=100)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_service_fee_def"

class StudentServicePaymentProgramme(Base): 
    std_service_pymt = models.ForeignKey(StudentServicePayment,on_delete=models.CASCADE)
    regulation_scheme_pgm =models.ForeignKey(UniversityRegulationSchemeProgramme,on_delete=models.CASCADE)
    admission_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_std_service_pymt_prgm"


#=========================================================================#
#                    Marklist and Certificates module starts              #
#=========================================================================#

class MarkListTypeMaster(Base): 
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)  
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_std_mrk_list_type_mstr"

class StudentMarkList(Base): 
    serial_num = models.CharField(max_length=250)
    ref_num = models.CharField(max_length=250) 
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)
    mark_list_type = models.ForeignKey(MarkListTypeMaster,on_delete=models.CASCADE,null=True,blank=True)
    is_consolidated = models.BooleanField(default=False)
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_std_mrk_list"

class StudentMarkListPrintStatus(Base): 
    stud_mark_list = models.ForeignKey(StudentMarkList,on_delete=models.CASCADE)
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_std_mrk_list_prnt_sts"

class StudentCertificateTypeMaster(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_cert_type_mstr"

class StudentCertificate(Base):
    serial_num = models.CharField(max_length=250,null=True,blank=True)
    ref_num = models.CharField(max_length=250,null=True,blank=True)
    stud_detail = models.ForeignKey(StudentDetail, on_delete=models.CASCADE)
    std_cert_type = models.ForeignKey(StudentCertificateTypeMaster, on_delete=models.CASCADE)
    mark_list_type = models.ForeignKey(MarkListTypeMaster, on_delete=models.CASCADE,null=True,blank=True)
    valid_from = models.DateField(null=True)
    valid_to = models.DateField(null=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_cert"

class StudentCertificatePrintStatus(Base):
    stud_cert = models.ForeignKey(StudentCertificate, on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_cert_prnt_sts"

class StudentCertificateApproval(Base):
    programme = models.ForeignKey(Programme, on_delete=models.CASCADE)
    mark_list_type = models.ForeignKey(MarkListTypeMaster, on_delete=models.CASCADE,null=True,blank=True)
    std_cert_type = models.ForeignKey(StudentCertificateTypeMaster, on_delete=models.CASCADE,null=True)
    admission_year = models.ForeignKey(AdmissionYearMaster, on_delete=models.CASCADE)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_cert_appr"



class StudentCertificateApprovalHeirarchy(Base):
    title = models.CharField(max_length=500)
    code = models.CharField(max_length=250)
    level = models.IntegerField()
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    std_cert_appr = models.ForeignKey(StudentCertificateApproval, on_delete=models.CASCADE)    
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_cert_appr_herirarchy"

class StudentCertificateApprovalDetails(Base):
    stud_cert= models.ForeignKey(StudentCertificate, on_delete=models.CASCADE,null=True,blank=True)
    stud_mark_list = models.ForeignKey(StudentMarkList, on_delete=models.CASCADE,null=True,blank=True)
    appr_auth = models.ForeignKey(StudentCertificateApprovalHeirarchy, on_delete=models.CASCADE)
    appr_auth_sign = models.BinaryField(null=True,blank=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_cert_appr_details"


class DegreeCertificateCopy(Base):

    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)
    description = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_std_degree_cert_copy_mstr"




class StudentCertificateApplication(Base):
    stud_base= models.ForeignKey(StudentBase, on_delete=models.CASCADE)
    certificate_type = models.ForeignKey(StudentCertificateTypeMaster, on_delete=models.CASCADE)
    application_number = models.CharField(max_length=100,null=True,blank=True)
    application_date = models.DateField()
    folio_number = models.CharField(max_length=255,null=True,blank=True)
    degree_cert_type=models.ForeignKey(DegreeCertificateCopy, on_delete=models.CASCADE,null=True)

    class Meta:
        db_table = "pgd_std_cert_appln"


#=========================================================================#
#                    Marklist and Certificates module ends                #
#=========================================================================#

#=========================================================================#
#                    Examiner Allocation module starts                    #
#=========================================================================#

class CourseGroupMaster(Base): 
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50,unique=True)  
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_cgrp_mstr"

class CourseGroupCourseMapper(Base): 
    course_group = models.ForeignKey(CourseGroupMaster,on_delete=models.CASCADE) 
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    sub_course = models.ForeignKey(SubCourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_cgrp_crs"

class CourseGroupDepartment(Base): 
    course_group = models.ForeignKey(CourseGroupMaster,on_delete=models.CASCADE) 
    department = models.ForeignKey(UniversityDepartmentMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_cgrp_dept"

class CourseGroupAcademicYear(Base): 
    course_group = models.ForeignKey(CourseGroupMaster,on_delete=models.CASCADE) 
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)
    description = models.CharField(max_length=500) 

    class Meta:
        db_table = "pgd_cgrp_admyr"

#=========================================================================#
#                    Examiner Allocation module ends                      #
#=========================================================================#

#=========================================================================#
#                    Open Course module starts                            #
#=========================================================================#

class OpenCourseMarkEntrySchedule(Base): 
    schedule_name = models.CharField(max_length=5000)
    programme_semester = models.ForeignKey(ProgrammeSemester,on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)  

    class Meta:
        db_table = "pgd_open_crs_sch"


class OpenCourseMarkEntryScheduleDate(Base): 
    open_crs_sch = models.ForeignKey(OpenCourseMarkEntrySchedule,on_delete=models.CASCADE)
    colg_batch_cors = models.ForeignKey(CollegeProgrammeCourse,on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()  

    class Meta:
        db_table = "pgd_open_crs_sch_date"

class OpenCourseMarkEntryStatus(Base): 
    open_crs_sch_date = models.ForeignKey(OpenCourseMarkEntryScheduleDate,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_open_crs_entry_sts"

class StudentOpenCourseMark(Base): 
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE)
    mark = models.CharField(max_length=5000)
    result_status = models.BooleanField()
    is_locked=models.BooleanField(default=False)
    
    class Meta:
        db_table = "pgd_open_crs_std_mark"


class OpenCourseMarkStudentConcern(Base): 
    std_open_course_mark = models.ForeignKey(StudentOpenCourseMark,on_delete=models.CASCADE)
    concern = models.CharField(max_length=5000)
        
    class Meta:
        db_table = "pgd_open_crs_std_crn"

class StudentSemesterCourseInternalMarkConcern(Base): 
    std_semester_course_int_mark = models.ForeignKey(StudentSemesterCourseInternalMark,on_delete=models.CASCADE)
    concern = models.CharField(max_length=5000)
        
    class Meta:
        db_table = "pgd_std_int_mrk_crn"

class InternalMarkImprovementSchedule(Base): 
    schedule_name = models.CharField(max_length=1000)
    start_date = models.DateField()
    end_date = models.DateField()
    notification_order_num = models.CharField(max_length=1000)
    date_of_notification = models.DateField()
    notification_url = models.BinaryField()  
    
    class Meta:
        db_table = "pgd_int_mrk_imp_sch"

class InternalMarkImprovementScheduleAdmissionYear(Base): 
    schedule = models.ForeignKey(InternalMarkImprovementSchedule,on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE)  
    
    class Meta:
        db_table = "pgd_int_mrk_imp_sch_admyr"

class InternalMarkImprovementScheduleProgramme(Base): 
    schedule = models.ForeignKey(InternalMarkImprovementSchedule,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE) 
    
    class Meta:
        db_table = "pgd_int_mrk_imp_sch_prg"

class InternalMarkImprovementScheduleProgrammeSemester(Base): 
    schedule_programme = models.ForeignKey(InternalMarkImprovementScheduleProgramme,on_delete=models.CASCADE)
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE) 
    
    class Meta:
        db_table = "pgd_int_mrk_imp_sch_prg_sem"

class InternalImprovementApplication(Base): 
    student_semester = models.ForeignKey(StudentSemester,on_delete=models.CASCADE)
    description = models.CharField(max_length=500) 
    
    class Meta:
        db_table = "pgd_int_imp_appln"

class InternalImprovementCourse(Base): 
    student_semester_course = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE)
    internal_imp_application = models.ForeignKey(InternalImprovementApplication,on_delete=models.CASCADE) 
    obtained_mark = models.CharField(max_length=5000) 
    
    class Meta:
        db_table = "pgd_int_imp_appln_crs"

class InternalImprovementMarkList(Base): 
    internal_imp_application = models.ForeignKey(InternalImprovementApplication,on_delete=models.CASCADE) 
    document_url = models.BinaryField()  
    description = models.CharField(max_length=500) 
    
    class Meta:
        db_table = "pgd_int_imp_appln_mrk_list"

class InternalImprovementCompletedExams(Base): 
    internal_imp_application = models.ForeignKey(InternalImprovementApplication,on_delete=models.CASCADE) 
    exam_registration = models.ForeignKey(ExamRegistration,on_delete=models.CASCADE)   
    
    class Meta:
        db_table = "pgd_int_imp_appln_exam_list"


class ProgrammeSemesterCourseType(Base):
    programme_course_semester = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE)
    course_type = models.ForeignKey(CourseTypeMaster,on_delete=models.CASCADE)

    class Meta:
        db_table = "pgd_prg_sem_crs_type"

class InternalImprovementApplicationPaymentStatus(Base): 
    internal_imp_application = models.ForeignKey(InternalImprovementApplication,on_delete=models.CASCADE)
    system_unique_id = models.CharField(max_length=200)
    payment_type = models.ForeignKey(PaymentTypeMaster,on_delete=models.CASCADE)
    amount_to_paid = models.DecimalField(max_digits=10,decimal_places=2)
    description = models.CharField(max_length=500)
    
    class Meta:
        db_table = "pgd_int_imp_appln_pymt_status"

#=========================================================================#
#                    Open Course module ends                              #
#=========================================================================#

# =========================================================================#
#                    Student Grievance Redressal module starts             #
# =========================================================================#


class GrievanceCategoryTypeMaster(Base):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=400)

    class Meta:
        db_table = "pgd_grievance_cat_typ_mstr"

class StudentGrievanceMaster(Base):
    title = models.CharField(max_length=400)
    grievance_category = models.ForeignKey(GrievanceCategoryTypeMaster, on_delete=models.CASCADE,blank=True,null=True)
    description = models.CharField(max_length=900)
    token = models.CharField(max_length=200)

    class Meta:
        db_table = "pgd_grievance_stud_mstr"

class GrievanceFileAttchmentMaster(Base):
    student_grievance = models.ForeignKey(StudentGrievanceMaster, on_delete=models.CASCADE,blank=True,null=True)
    attchment = models.CharField(max_length=400)
   
    class Meta:
        db_table = "pgd_grievance_file_mstr"
        
# =========================================================================#
#                    Student Grievance Redressal module module ends        #
# =========================================================================#

#=========================================================================#
#                   Stationery Items Request                              #
#=========================================================================#

class StationeryItemMaster(Base):
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=50)
    unit = models.CharField(max_length=500)
    quantity = models.IntegerField(blank=True, null=True)
    description = models.CharField(max_length=500)

    def save(self, *args, **kwargs):
        return super().save(*args, **kwargs)

    class Meta:
        db_table = "pgd_stationery_item_mstr"



class StationeryCollegeRequest(Base):
    college = models.ForeignKey(AffiliatedCollege, on_delete=models.CASCADE)
    request_date = models.DateField()


    class Meta:
        db_table = "pgd_stationery_clg_rqst"


class StationeryRequestItem(Base):
    stationery_item = models.ForeignKey(StationeryItemMaster, on_delete=models.CASCADE)
    stationery_request = models.ForeignKey(StationeryCollegeRequest, on_delete=models.CASCADE)
    quantity = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = "pgd_stationery_rqst_item"

#=========================================================================#
#                   Stationery Items Request  Module Ends                 #
#=========================================================================#

#=========================================================================#
#                    Information module starts                            #
#=========================================================================#
class InformationTypeMaster(Base):
    title = models.CharField(max_length=255)  # Add any other fields you need
    name = models.CharField(max_length=200)

    class Meta:
        db_table = "pgd_info_type_mstr"

    
class Information(Base):   
    informationtype = models.ForeignKey(InformationTypeMaster,on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=100)
    content = models.CharField(max_length=500)
    start_date = models.DateField(null=True,blank=True)
    end_date = models.DateField(null=True,blank=True)

    class Meta:
        db_table = "pgd_information"

class InformationUpload(Base):
    information_id = models.ForeignKey(Information,on_delete=models.CASCADE, null=True, blank=True)  # Add any other fields you need
    info_pdf_path = models.CharField(max_length=500)

    class Meta:
        db_table = "pgd_info_upload"


class RacknoStorage(Base):
    
    bundle_code = models.CharField(max_length=200,unique=True)
    racknumber = models.CharField(max_length=200)
    total_count = models.IntegerField()
   
    class Meta:
        db_table = "pgd_rack_storage"

#=========================================================================#
#                    Information module ends                            #
#=========================================================================#



#=========================================================================#
#                   Question Paper Module starts                          #
#=========================================================================#

class QuestionPaperEnabled(Base): 
    qp_pattern = models.ForeignKey(QuestionPaperBluePrintMaster,on_delete=models.CASCADE)
    question_paper_pdf_url = models.CharField(max_length=5000,null=True)
    start_time = models.CharField(max_length=50)
    end_time = models.CharField(max_length=50)    
    syllabus = models.ForeignKey(SyllabusMaster,on_delete=models.CASCADE)
    exam_schedule = models.ForeignKey(ExaminationSchedule,on_delete=models.CASCADE)
    
    class Meta:
        db_table = "pgd_qp_enabled"

class QuestionPaperEnabledCollege(Base): 
    colg_batch_prgm_sem = models.ForeignKey(CollegeBatchProgrammeSemester,on_delete=models.CASCADE)
    programme_semester_course=models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE,blank=True)
    question_paper_enabled = models.ForeignKey(QuestionPaperEnabled,on_delete=models.CASCADE)

    
    class Meta:
        db_table = "pgd_qp_enabled_collg"

#=========================================================================#
#                   Question Paper Module end                             #
#=========================================================================#


# =========================================================================#
#                  Recognition module starts                               #
# =========================================================================#

class DocumentTypeMaster(Base):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=400)


    class Meta:
        db_table = "pgd_std_document_typ_mstr"

class StudentRecognitionApplication(Base):
    student_id  = models.ForeignKey(StudentBase, on_delete=models.CASCADE)
    application_no = models.CharField(max_length=50, unique=True)
    college_batch_prgm_id = models.ForeignKey(CollegeBatchProgramme,on_delete=models.CASCADE)
    date_of_application = models.DateField(blank=True, null=True)
    

    class Meta:
        db_table = "pgd_std_recog_stud_mstr"

class RecognitionFileDocument(Base):
    document_type = models.ForeignKey(DocumentTypeMaster,on_delete=models.CASCADE)
    recognition_id = models.ForeignKey(StudentRecognitionApplication, on_delete=models.CASCADE,blank=True,null=True)
    documents_url = models.CharField(max_length=400)
   
    class Meta:
        db_table = "pgd_std_recog_doc"


        
# =========================================================================#
#                  Recognition module ends                                 #
# =========================================================================#

# =========================================================================#
#                  Project Reject                               #
# =========================================================================#

class ProjectRejection(Base):
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,related_name="proj_rejection")  
    start_date = models.DateField()
    end_date = models.DateField()
   
    class Meta:
        db_table = "pgd_proj_rej"




# =========================================================================#
        
#                  Project Reject Ends                               #
# =========================================================================#
        
class ExtTeacherAllocation(Base):
    
    prgm_cors_sem_id = models.CharField(max_length=200,blank=True, null=True)
    collegebatch_prgm_sem_id = models.CharField(max_length=200,blank=True, null=True)
    user_id = models.IntegerField()
    college_id=models.IntegerField(blank=True, null=True)
    parent_id=models.IntegerField(blank=True, null=True)
    
    class Meta:
        db_table = "pgd_ext_tchr_allocation"


#=========================================================================#

# DFM id deletion status Starts #

#=========================================================================#


# this table is only used for dfm id deletion related pop-up messages

# ie, Course cancellation , exam cancellation , Student Malpractice etc.

class DfmDeletionStatus(Base): 

    # dfm = models.ForeignKey(DigitalFalseNumber,on_delete=models.CASCADE)





    dfm_id = models.IntegerField(unique=True)
    candidate_code=models.CharField(max_length=20)
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE)
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE)
    college = models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE)
    false_number = models.CharField(max_length=1000)

    class Meta:

        db_table = "pgd_dfm_deletion_status"

#=========================================================================#

# DFM id deletion status Ends #

#=========================================================================#
class Dcbhistory(Base):
    
    candidate_code = models.CharField(max_length=200)
    examreg_id = models.CharField(max_length=200,unique=True)
    opnumber = models.CharField(max_length=200,unique=True)

    amount = models.IntegerField()
    class Meta:
        db_table = "pgd_dcb_history_updation"

class Smpstatushistory(Base):
    
    candidate_code = models.CharField(max_length=200)
    url = models.CharField(max_length=500,unique=True,null=True,blank=True)
    comments= models.CharField(max_length=500)
    bundle_code = models.CharField(max_length=200,null=True,blank=True)
    campname = models.CharField(max_length=200,null=True,blank=True)
    exam_reg_id=models.CharField(max_length=200,null=True)
    digital_false_no= models.CharField(max_length=200,unique=True,null=True)


    class Meta:
        db_table = "pgd_smp_history_updation"

 ## =========================================================================#
##                readmission start                      #
## =========================================================================#
class ReadmissionStudDetail(Base):
    re_admission_yr =models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE, related_name = "re_admitted_year")
    old_admission_yr=models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE, null=True,blank=True, related_name = "old_admitted_year")
    old_scheme=models.ForeignKey(SchemeMaster,on_delete=models.CASCADE,related_name="%(app_label)s_%(class)s_oldscheme_set",null=True,blank=True)
    re_admitted_scheme=models.ForeignKey(SchemeMaster,on_delete=models.CASCADE,related_name="%(app_label)s_%(class)s_re_admitted_scheme_set",null=True,blank=True)
    stud_detail_id=models.ForeignKey(StudentDetail,on_delete=models.CASCADE,null=True,blank=True)
    colg_batch_program_sem_id=models.ForeignKey(CollegeBatchProgrammeSemester,on_delete=models.CASCADE,null=True,blank=True)
    class Meta:
        db_table = "pgd_readmission_stud_detail"
## =========================================================================#
##                  readmission end                               #
## =========================================================================#
class CadateExtension(Base):
    
    colgbatch_semid = models.CharField(max_length=200)
   
    end_date = models.CharField(max_length=200,null=True,blank=True)
    

    class Meta:
        db_table = "pgd_ca_date_extension"

class CadateExtension(Base):
    
    colgbatch_semid = models.CharField(max_length=200)
   
    end_date = models.CharField(max_length=200,null=True,blank=True)
    

    class Meta:
        db_table = "pgd_ca_date_extension"

class Dummyfalsenumber(Base):
    error = models.CharField(max_length=5000,null=True,blank=True)
    reason = models.CharField(max_length=200,null=True,blank=True)

    class Meta:
        db_table = "pgd_dummy_falseno"  

class CommissionMark(Base):
    
    student_semester_course_id = models.ForeignKey(StudentSemesterCourse,on_delete=models.CASCADE,null=True,blank=True)
    programme_course_semester_id=models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE,null=True,blank=True)
    ca_mark =  models.CharField(max_length=500,null=True,blank=True)
    commission_mark= models.CharField(max_length=500,null=True,blank=True)
    final_mark=models.CharField(max_length=500,null=True,blank=True)
    class Meta:
        db_table = "pgd_commission_dfm_mark"
class Commissioncors(Base):
    
    prgm_cors_sem_id = models.ForeignKey(ProgrammeCourseSemester,on_delete=models.CASCADE,null=True,blank=True)
    cors_id = models.ForeignKey(CourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    
    class Meta:
        db_table = "pgd_commission_crs"

class ControllerApprovedTeacherList(Base):
    
    teacher = models.ForeignKey(TeacherBase,on_delete=models.CASCADE,null=True,blank=True)
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE,null=True,blank=True)
    course_allocated = models.ForeignKey(CourseMaster,on_delete=models.CASCADE,null=True,blank=True)
    semester = models.ForeignKey(SemesterMaster,on_delete=models.CASCADE,null=True,blank=True)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE,null=True,blank=True)

    class Meta:
        db_table = "pgd_ce_tcr_approve_list"

class AnswerSheetList(Base):

    name= models.CharField(max_length=200,unique=True,blank=False,null=False)
    count = models.IntegerField(null=False,blank=False)
    code = models.CharField(max_length=200,unique=True,null=False,blank=False)
    paper_type = models.CharField(max_length=200,null=False,blank=False,default="NA")
    description = models.CharField(max_length=400)

    class Meta:
        db_table = "pgd_ans_sheet_lst"

class AnswerSheetRequest(Base):
    college=models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,blank=False,null=False)
    answer_sheet=models.ForeignKey(AnswerSheetList,on_delete=models.CASCADE,blank=False,null=False)
    bundle_count=models.IntegerField(null=False,blank=False)

    class Meta:
        db_table = "pgd_ans_sheet_req"

class AnswerSheetAllocate(Base):
    
    answer_sheet_req=models.ForeignKey(AnswerSheetRequest,on_delete=models.CASCADE,blank=False,null=False)
    bundle_allocated=models.IntegerField(null=False,blank=False)
    bundle_code=models.CharField(max_length=200,null=False,blank=False)

    class Meta:
        db_table = "pgd_ans_sheet_allocate"


class TeacherProfileUpdatePeriod(Base):
    term = models.ForeignKey(CourseTermMaster,on_delete=models.CASCADE,blank=False,null=False)
    start_date = models.DateField()
    end_date = models.DateField()
    academic_year = models.ForeignKey(AdmissionYearMaster,on_delete=models.CASCADE,blank=True,null=True)

    class Meta:
        db_table = "pgd_tchr_prof_update_period"    

class AnswerSheetDamage(Base):
    answer_sheet_allocate=models.ForeignKey(AnswerSheetAllocate,on_delete=models.CASCADE,null=True,blank=True)
    answer_sheet_lst=models.ForeignKey(AnswerSheetList,on_delete=models.CASCADE,null=True,blank=True)
    college=models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,null=True)
    sheets_damaged=models.IntegerField(null=True,blank=True)
    sheets_missing=models.IntegerField(null=True,blank=True)

    class Meta:
        db_table = "pgd_ans_sheet_damage" 

class AnswerSheetUsed(Base):
    college=models.ForeignKey(AffiliatedCollege,on_delete=models.CASCADE,blank=False,null=False)
    answer_sheet=models.ForeignKey(AnswerSheetList,on_delete=models.CASCADE,blank=False,null=False)
    sheets_used=models.IntegerField(null=False,blank=False)

    class Meta:
        db_table = "pgd_ans_sheet_used"

class ProvisionalRankGenerateStatus(Base):
    exam = models.ForeignKey(Examination,on_delete=models.CASCADE,blank=False,null=False)

    class Meta:
        db_table = "pgd_prov_rank_gen_status"

class ProvisionalRankList(Base):
    prov_rank_gen = models.ForeignKey(ProvisionalRankGenerateStatus,on_delete=models.CASCADE,blank=False,null=False)
    candidate_code = models.CharField(max_length=200,null=False,blank=False)
    rank = models.CharField(max_length=5,null=False,blank=False)
    final_class = models.CharField(max_length=200,null=False,blank=False)
    earned_total = models.CharField(max_length=200,null=False,blank=False)
    agg_total = models.CharField(max_length=200,null=False,blank=False)

    class Meta:
        db_table = "pgd_prov_rank_list"

class QualificationCertificate(Base):
    student_details = models.ForeignKey(StudentDetail,on_delete=models.CASCADE,blank=False,null=False)
    university = models.CharField(max_length=100,null=False,blank=False)
    prerequisite = models.CharField(max_length=100,null=False,blank=False)
    certificate_type = models.CharField(max_length=100,null=False,blank=False)
    details = models.CharField(max_length=500,null=False,blank=False)

    class Meta:
        db_table = "pgd_qc_cert"

class MigrationVerification(Base):
    student_details = models.ForeignKey(StudentDetail,on_delete=models.CASCADE,blank=False,null=False)
    is_verified = models.BooleanField()
    verified_date = models.DateField()

    class Meta:
        db_table = "pgd_mig_verify"

class GenuinesVerification(Base):
    student_details = models.ForeignKey(StudentDetail,on_delete=models.CASCADE,blank=False,null=False)
    is_verified = models.BooleanField()
    verified_date = models.DateField()

    class Meta:
        db_table = "pgd_genu_verify"

class UserLoginLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ip_address = models.GenericIPAddressField()
    login_time = models.DateTimeField(auto_now_add=True)
    user_agent = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'user_login_logs'

#================================= MOOC ==============================================#

class CourseOnline(Base):
    course = models.ForeignKey(CourseMaster,on_delete=models.CASCADE,blank=False,null=False)
    programme = models.ForeignKey(Programme,on_delete=models.CASCADE,null=True,blank=True)
    mark = models.IntegerField(null=True,blank=True)
    credit = models.IntegerField(null=True,blank=True)
    class Meta:
        db_table = "pgd_online_course"




class CoursewiseOnlineMarkPublish(Base):
    programme_course_semester = models.ForeignKey(
        ProgrammeCourseSemester, on_delete=models.CASCADE
    )
    college_batch_prgm = models.ForeignKey(
        CollegeBatchProgramme, on_delete=models.CASCADE
    )


    class Meta:
        db_table = "pgd_std_online_mark_crs"

class StudentSemesterCourseOnlineMark(Base):
    student_semester_course = models.ForeignKey(
        StudentSemesterCourse, on_delete=models.CASCADE,unique=True
    )
    online_course =models.ForeignKey(CourseOnline ,on_delete=models.CASCADE)
    mark = models.CharField(max_length=500, null=True, blank=True)
    credit = models.CharField(max_length=500, null=True, blank=True)
    online_course_name = models.CharField(max_length=100)
    is_locked = models.BooleanField(default=False)


    class Meta:
        db_table = "pgd_std_online_mark"

class CollegewiseCourseOnlineMarkPublish(Base):
    colg_batch_prgm_sem = models.ForeignKey(
        CollegeBatchProgrammeSemester, on_delete=models.CASCADE
    )

    class Meta:
        db_table = "pgd_std_online_mark_clg"