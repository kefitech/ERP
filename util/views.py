from django.shortcuts import render
import os
from django.http.response import HttpResponse


def sampleSheetDownload(request, path):
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filename = path
    filepath = BASE_DIR + '/pegado/static/sample_sheets/' + filename
    path = open(filepath, 'rb')
    response = HttpResponse(path, content_type="application/ms-excel")
    response['Content-Disposition'] = "attachment; filename=%s" % filename
    return response