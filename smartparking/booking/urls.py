
from django.urls import path

from . import views


urlpatterns = [
    # User booking
    path(
        '<int:slot_id>/',
        views.booking_page,
        name='booking'
    ),
    path(
        'success/<int:booking_id>/',
        views.booking_success,
        name='booking_success'
    ),
    path(
        'history/',
        views.booking_history,
        name='booking_history'
    ),

    # Admin booking
    path(
        'admin/',
        views.admin_booking_list,
        name='admin_booking_list'
    ),
    path(
        'admin/<int:booking_id>/status/',
        views.update_booking_status,
        name='update_booking_status'
    ),
]
