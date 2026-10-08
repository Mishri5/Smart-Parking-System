from django.urls import path
from .views import admin_payment_list

urlpatterns = [
    path('', admin_payment_list, name='admin_payment_list'),
]