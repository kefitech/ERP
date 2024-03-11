from django.urls import path,include
from django.views.decorators.csrf import csrf_exempt

from .import sem_reg_api

urlpatterns = [
    path('api/v1/admyear-sem-reg-count', csrf_exempt(sem_reg_api.SemwiseAdmyearwiseSemesterRegistrationCount.as_view()),name='admyear-sem-reg-count'),
    path('api/v1/admyear-sem-reg-schedule', csrf_exempt(sem_reg_api.SemwiseAdmyearwiseSemesterRegistrationSchedule.as_view()),name='admyear-sem-reg-schedule'),
    path('api/v1/active-sem-reg-list', csrf_exempt(sem_reg_api.ActiveSemesterRegistrationSchedule.as_view()),name='active-sem-reg-list'),
    path('api/v1/sem-reg-approved-count', csrf_exempt(sem_reg_api.SemesterRegistrationApprovedCount.as_view()),name='sem-reg-approved-count'),

]