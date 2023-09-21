from django.contrib import admin
from django.urls import path,include

from django.urls import path,include

from academic import univ_dept,univ_faculty,univ_school
#from .import views
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
# import debug_toolbar
from django.conf.urls.static import static
from django.conf import settings


schema_view = get_schema_view(
   openapi.Info(
      title="Kerala University",
      default_version='v1',
      description="Test description",
      terms_of_service="https://www.google.com/policies/terms/",
      contact=openapi.Contact(email="abc@gmail.com"),
      license=openapi.License(name="Test License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('util.urls')),
    path('',include('scrutiny.urls')),
    path('fee-management/',include('fee_mngnt.urls')),
   #  path('__debug__/', include(debug_toolbar.urls)),
    
  
]

if settings.DEBUG:

   urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

