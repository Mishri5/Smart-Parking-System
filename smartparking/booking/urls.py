from django.urls import path
from .views import admin_booking_list, update_booking_status

urlpatterns = [
    path('', admin_booking_list, name='admin_booking_list'),

    path(
        '<int:booking_id>/status/',
        update_booking_status,
        name='update_booking_status'
    ),

]