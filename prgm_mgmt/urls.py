from django.urls import path,include
from .import prgm_mgmt
urlpatterns=[

    path('programme-management', prgm_mgmt.ProgrammeClassList.as_view(), name='prg-mgmt-list'),
    path('prg-class-list', prgm_mgmt.ProgrammeGroup.as_view(), name='prg-class-list'),
    path('programme-list', prgm_mgmt.ProgrammeList.as_view(), name='programme-list'),
]