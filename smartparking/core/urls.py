from django.urls import path
from .views import *

urlpatterns = [
    path("user-dashboard/", user_dashboard, name="user_dashboard"),
    path('profile/', profile, name='profile'),
]
