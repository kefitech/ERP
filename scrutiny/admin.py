from django.contrib import admin
from util.models import BundleCamp, CampMaster, RevaluationApplication,RevaluationCourse,BundleCandidateMapper,BundleMaster,RevaluationApplicationTypeMaster,ScrutinyMark
# Register your models here.
admin.site.register(RevaluationApplication)
admin.site.register(RevaluationCourse)
admin.site.register(BundleCandidateMapper)
admin.site.register(BundleCamp)
admin.site.register(CampMaster)
admin.site.register(BundleMaster)
admin.site.register(RevaluationApplicationTypeMaster)
admin.site.register(ScrutinyMark)