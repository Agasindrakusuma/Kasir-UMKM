from django.shortcuts import render, redirect
from django.conf.urls import url

from django.views import View

class KasirView(View):
    def get(self, request):
        return render(request, 'admin/index.html')
        