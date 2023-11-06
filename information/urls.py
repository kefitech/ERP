from django.urls import include, path
from .information_portal import *

urlpatterns = [

    path('infonews',News.as_view(),name='infonews'),
    path('infoevents',Events.as_view(),name='infoevents'),
    path('infonotifications',Notifications.as_view(),name='infonotifications'),
    path('infoforms',Forms.as_view(),name='infoforms'),
    path('infopressreleases',Pressreleases.as_view(),name='infopressreleases'),
   

]