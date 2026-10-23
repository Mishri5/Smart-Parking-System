
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Payment
from smartparking.booking.models import Booking


# ==========================================
# USER - PAYMENT PAGE
# ==========================================

def payment_page(request, booking_id):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login before making payment.'
        )
        return redirect('login')

    booking = get_object_or_404(
        Booking.objects.select_related('slot', 'slot__area'),
        id=booking_id,
        user_email=request.user.email
    )

    parking_area = booking.slot.area

    # Prevent another payment attempt if payment already exists.
    existing_payment = Payment.objects.filter(
        booking=booking
    ).first()

    return render(
        request,
        'payment/payment.html',
        {
            'booking': booking,
            'parking_area': parking_area,
            'existing_payment': existing_payment,
        }
    )


# ==========================================
# USER - PAYMENT SUCCESS
# ==========================================

def payment_success(request, booking_id):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login before making payment.'
        )
        return redirect('login')

    booking = get_object_or_404(
        Booking.objects.select_related('slot', 'slot__area'),
        id=booking_id,
        user_email=request.user.email
    )

    if request.method != 'POST':
        return redirect(
            'payment_page',
            booking_id=booking.id
        )

    payment_method = request.POST.get('payment_method', '').lower()

    valid_methods = ['upi', 'card', 'cash']

    if payment_method not in valid_methods:
        messages.error(
            request,
            'Please select a valid payment method.'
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

    messages.success(
        request,
        f'Payment of ₹{booking.total_amount} '
        'completed successfully.'
    )

    return render(
        request,
        'payment/payment_success.html',
        {
            'payment': payment,
            'booking': booking,
            'parking_area': booking.slot.area,
        }
    )


# ==========================================
# USER - PAYMENT HISTORY
# ==========================================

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


# ==========================================
# ADMIN - ALL PAYMENT RECORDS
# ==========================================

def admin_payment_list(request):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login to access the admin page.'
        )
        return redirect('login')

    if not request.user.is_superuser:
        messages.error(
            request,
            'You are not authorized to access this page.'
        )
        return redirect('user_dashboard')

    payments = Payment.objects.select_related(
        'booking',
        'booking__slot',
        'booking__slot__area'
    ).order_by('-payment_date')

    return render(
        request,
        'payment/admin_payment_list.html',
        {
            'payments': payments
        }
    )
