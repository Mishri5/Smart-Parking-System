from django.urls import path

from .views import (
    booking_page,
    booking_success,
    booking_history,
)


urlpatterns = [

    # Booking form
    path(
        '<int:slot_id>/',
        booking_page,
        name='booking'
    ),

    # Booking confirmation
    path(
        'success/<int:booking_id>/',
        booking_success,
        name='booking_success'
    ),

    # My bookings
    path(
        'history/',
        booking_history,
        name='booking_history'
    ),


]