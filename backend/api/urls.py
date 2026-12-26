from django.urls import path 
from . import views

urlpatterns = [
    path("auth/register/",views.register),
    path("auth/login/",views.login),
    path("auth/me/",views.me),
    path("notes/",views.note_list),
    path("notes/<int:pk>/",views.note_detail),
]