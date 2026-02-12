

from django.urls import path
from . import views

urlpatterns = [
    path('', views.LoginView.as_view(), name="index"),
    path('homepage', views.homepage, name='homepage'),
    path('process_pdf', views.ProcessPDFView.as_view(), name='process_pdf')
]
