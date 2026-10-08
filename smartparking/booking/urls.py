from django.urls import path

from .views import (
    booking_page,
    booking_success,
    booking_history,
    payment_page,
    payment_success,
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

    # Demo payment
    path(
        'payment/<int:booking_id>/',
        payment_page,
        name='payment_page'
    ),

    # Demo payment success
    path(
        'payment-success/<int:booking_id>/',
        payment_success,
        name='payment_success'
    ),

]