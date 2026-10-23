
from django.urls import path

from . import views


urlpatterns = [
    # User payment
    path(
        '<int:booking_id>/',
        views.payment_page,
        name='payment_page'
    ),
    path(
        '<int:booking_id>/success/',
        views.payment_success,
        name='payment_success'
    ),
    path(
        'history/',
        views.payment_history,
        name='payment_history'
    ),

    # Admin payment records
    path(
        'admin/',
        views.admin_payment_list,
        name='admin_payment_list'
    ),
]
