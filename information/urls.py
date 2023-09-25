from django.urls import include, path
from .information_portal import *

urlpatterns = [

    path('infonews',News.as_view(),name='infonews'),
   

]