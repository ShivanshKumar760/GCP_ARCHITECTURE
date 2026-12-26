from django.urls import path , include
from api import views

urlpatterns = [
    path("health/",views.health),
    path("api/",include("api.urls")),
]