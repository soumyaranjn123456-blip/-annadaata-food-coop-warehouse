from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.sell, name='sell'),
    re_path(r'^(?P<slug>[-\w\d]+)/$', views.open_pdf, name='open_pdf'),
]
