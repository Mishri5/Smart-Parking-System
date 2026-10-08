from django.urls import path
from .views import (
    booking_page,
    booking_success,
    booking_history,
    payment_page,
    payment_success,
    admin_booking_list,
    update_booking_status,
)

urlpatterns = [
    
    # User booking
    path('<int:slot_id>/', booking_page, name='booking'),
    path('success/<int:booking_id>/', booking_success, name='booking_success'),
    path('history/', booking_history, name='booking_history'),
    path('payment/<int:booking_id>/', payment_page, name='payment_page'),
    path('payment-success/<int:booking_id>/', payment_success, name='payment_success'),
    
     # Admin booking
    path('', admin_booking_list, name='admin_booking_list'),

    path(
        '<int:booking_id>/status/',
        update_booking_status,
        name='update_booking_status'
    ),

]