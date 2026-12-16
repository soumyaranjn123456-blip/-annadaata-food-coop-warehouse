from django.urls import path
from . import views

urlpatterns = [
    path('', views.buy, name='buy'),
    path('save/', views.write_pdf, name='write_pdf'),
]
