from django.urls import path
from .views import admin_payment_list,  payment_history

urlpatterns = [
    path('', admin_payment_list, name='admin_payment_list'),
    path('history/', payment_history, name='payment_history'),
]