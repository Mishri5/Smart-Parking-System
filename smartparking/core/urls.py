from django.shortcuts import redirect
from django.urls import path
from .views import home, admin_dashboard, logout_view, admin_profile, reports_analytics, user_dashboard, profile
from django.contrib.auth import logout

urlpatterns = [
   path('', lambda request: redirect('register'), name='home'),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('logout/', logout_view, name='logout'),
    path('profile/',admin_profile, name='admin_profile'),
    path('reports-analytics/', reports_analytics, name='reports_analytics'),
    path('user-dashboard/', user_dashboard, name='user_dashboard'),
    path('user-profile/', profile, name='profile'),
]
