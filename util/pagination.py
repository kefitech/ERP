from rest_framework import pagination
from rest_framework.response import Response
from collections import OrderedDict
from .constants import *


class LimitPagination(pagination.LimitOffsetPagination):
    # page_size = 100

    def get_paginated_response(self,data):
        # print(a)
        data={"next":self.get_next_link(),"previous":self.get_previous_link(),"data":data}
        
        return data
class RecordPagination(pagination.CursorPagination):
    page_size = 1
    ordering="-created_on"