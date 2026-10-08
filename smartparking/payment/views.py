from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Payment
from smartparking.booking.models import Booking


# =========================================================
# PAYMENT PAGE
# =========================================================

def payment_page(request, booking_id):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login before making payment.'
        )
        return redirect('login')

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user_email=request.user.email
    )

    parking_area = booking.slot.area

    return render(
        request,
        'payment/payment.html',
        {
            'booking': booking,
            'parking_area': parking_area,
        }
    )


# =========================================================
# PAYMENT SUCCESS
# =========================================================

def payment_success(request, booking_id):

    if not request.user.is_authenticated:
        return redirect('login')

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user_email=request.user.email
    )

    if request.method != 'POST':
        return redirect(
            'payment_page',
            booking_id=booking.id
        )

    payment_method = request.POST.get(
        'payment_method'
    )

    valid_methods = [
        'upi',
        'card',
        'cash'
    ]

    if payment_method not in valid_methods:

        messages.error(
            request,
            'Please select a payment method.'
        )

        return redirect(
            'payment_page',
            booking_id=booking.id
        )

    payment_id = f'DEMO-SS{booking.id:04d}'

    payment, created = Payment.objects.get_or_create(
        booking=booking,
        defaults={
            'payment_id': payment_id,
            'user_email': request.user.email,
            'payment_method': payment_method,
            'amount': booking.total_amount,
            'status': 'successful',
        }
    )

    if not created:

        payment.user_email = request.user.email
        payment.payment_method = payment_method
        payment.amount = booking.total_amount
        payment.status = 'successful'

        payment.save()

    parking_area = booking.slot.area

    return render(
        request,
        'payment/payment_success.html',
        {
            'payment': payment,
            'booking': booking,
            'parking_area': parking_area,
        }
    )


# =========================================================
# PAYMENT HISTORY
# =========================================================

def payment_history(request):

    if not request.user.is_authenticated:

        messages.error(
            request,
            'Please login to view payment history.'
        )

        return redirect('login')

    payments = Payment.objects.filter(
        user_email=request.user.email
    ).select_related(
        'booking',
        'booking__slot',
        'booking__slot__area'
    ).order_by(
        '-payment_date',
        '-id'
    )

    return render(
        request,
        'payment/payment_history.html',
        {
            'payments': payments
        }
    )