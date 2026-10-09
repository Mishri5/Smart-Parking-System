from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction

from .models import Booking
from parking.models import ParkingSlot
from payment.models import Payment

def admin_booking_list(request):
    bookings = Booking.objects.select_related(
        'slot',
        'slot__area'
    ).order_by('-created_at')

    return render(request, 'booking/admin_booking_list.html', {
        'bookings': bookings
    })

def update_booking_status(request, booking_id):

    if request.method == 'POST':

        booking = Booking.objects.select_related(
            'slot'
        ).get(id=booking_id)

        action = request.POST.get('action')

        if action == 'check_in':

            booking.slot.is_occupied = True
            booking.slot.save()

            booking.status = 'confirmed'
            booking.save()

        elif action == 'check_out':

            booking.slot.is_occupied = False
            booking.slot.save()

            booking.status = 'completed'
            booking.save()

        else:

            new_status = request.POST.get('status')

            if new_status in [
                'confirmed',
                'completed',
                'cancelled'
            ]:
                booking.status = new_status
                booking.save()

    return redirect('admin_booking_list')

def booking_page(request, slot_id):

    parking_slot = get_object_or_404(
        ParkingSlot,
        id=slot_id,
        is_active=True
    )

    parking_area = parking_slot.area

    if str(parking_slot.slot_type).lower() == 'paid':
        rate = 30
    else:
        rate = 0

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login before booking a parking slot.'
        )
        return redirect('login')

    user_email = request.user.email

    if request.method == 'POST':

        vehicle_number = request.POST.get(
            'vehicle_number',
            ''
        ).strip()

        booking_date = request.POST.get(
            'booking_date',
            ''
        )

        start_time = request.POST.get(
            'start_time',
            ''
        )

        duration = request.POST.get(
            'parking_duration',
            ''
        )

        if (
            not vehicle_number
            or not booking_date
            or not start_time
            or not duration
        ):
            messages.error(
                request,
                'Please fill all booking details.'
            )

            return render(
                request,
                'booking/booking.html',
                {
                    'parking_slot': parking_slot,
                    'parking_area': parking_area,
                    'rate': rate,
                }
            )

        try:
            duration = int(duration)

            booking_date_obj = datetime.strptime(
                booking_date,
                '%Y-%m-%d'
            ).date()

            start_time_obj = datetime.strptime(
                start_time,
                '%H:%M'
            ).time()

        except ValueError:
            messages.error(
                request,
                'Invalid booking details.'
            )

            return render(
                request,
                'booking/booking.html',
                {
                    'parking_slot': parking_slot,
                    'parking_area': parking_area,
                    'rate': rate,
                }
            )

        if duration < 1 or duration > 5:
            messages.error(
                request,
                'Please select a valid parking duration.'
            )

            return render(
                request,
                'booking/booking.html',
                {
                    'parking_slot': parking_slot,
                    'parking_area': parking_area,
                    'rate': rate,
                }
            )

        start_datetime = datetime.combine(
            booking_date_obj,
            start_time_obj
        )

        end_datetime = start_datetime + timedelta(
            hours=duration
        )

        if end_datetime.date() != booking_date_obj:
            messages.error(
                request,
                'Booking cannot continue after midnight. Please select an earlier start time.'
            )

            return render(
                request,
                'booking/booking.html',
                {
                    'parking_slot': parking_slot,
                    'parking_area': parking_area,
                    'rate': rate,
                }
            )

        end_time_obj = end_datetime.time()

        total_amount = rate * duration

        overlapping_booking = Booking.objects.filter(
            slot=parking_slot,
            booking_date=booking_date_obj,
            status='confirmed',
            start_time__lt=end_time_obj,
            end_time__gt=start_time_obj
        ).exists()

        if overlapping_booking:
            messages.error(
                request,
                'This parking slot is already booked for the selected time.'
            )

            return render(
                request,
                'booking/booking.html',
                {
                    'parking_slot': parking_slot,
                    'parking_area': parking_area,
                    'rate': rate,
                }
            )

        with transaction.atomic():
            booking = Booking.objects.create(
                user_email=user_email,
                slot=parking_slot,
                vehicle_number=vehicle_number,
                booking_date=booking_date_obj,
                start_time=start_time_obj,
                end_time=end_time_obj,
                total_amount=total_amount,
                status='confirmed'
            )

            messages.success(
            request,
            'Booking confirmed successfully!'
        )

        return redirect(
            'booking_success',
            booking_id=booking.id
        )

    return render(
        request,
        'booking/booking.html',
        {
            'parking_slot': parking_slot,
            'parking_area': parking_area,
            'rate': rate,
        }
    )
    
def booking_success(request, booking_id):

    if not request.user.is_authenticated:
        return redirect('login')

    user_email = request.user.email

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user_email=user_email
    )

    parking_area = booking.slot.area

    if str(booking.slot.slot_type).lower() == 'paid':
        rate = 30
    else:
        rate = 0

    start_datetime = datetime.combine(
        booking.booking_date,
        booking.start_time
    )

    end_datetime = datetime.combine(
        booking.booking_date,
        booking.end_time
    )

    duration = int(
        (
            end_datetime - start_datetime
        ).total_seconds() / 3600
    )

    return render(
        request,
        'booking/booking_success.html',
        {
            'booking': booking,
            'parking_area': parking_area,
            'rate': rate,
            'duration': duration,
        }
    )
    
def booking_history(request):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login to view your bookings.'
        )
        return redirect('login')

    user_email = request.user.email

    bookings = Booking.objects.filter(
        user_email=user_email
    ).select_related(
        'slot',
        'slot__area'
    ).order_by(
        '-booking_date',
        '-start_time',
        '-id'
    )

    return render(
        request,
        'booking/booking_history.html',
        {
            'bookings': bookings
        }
    )
    
def payment_page(request, booking_id):

    if not request.user.is_authenticated:
        return redirect('login')

    user_email = request.user.email

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user_email=user_email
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
    

def payment_success(request, booking_id):

    if not request.user.is_authenticated:
        return redirect('login')

    user_email = request.user.email

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user_email=user_email
    )

    if request.method != 'POST':
        return redirect(
            'payment_page',
            booking_id=booking.id
        )

    payment_method = request.POST.get('payment_method', 'upi')

    if payment_method not in ['upi', 'card', 'cash']:
        messages.error(request, 'Invalid payment method.')
        return redirect(
            'payment_page',
            booking_id=booking.id
        )

    payment_id = f"DEMO-SS{booking.id:04d}"

    payment, created = Payment.objects.get_or_create(
        booking=booking,
        defaults={
            'payment_id': payment_id,
            'user_email': user_email,
            'payment_method': payment_method,
            'amount': booking.total_amount,
            'status': 'successful',
        }
    )

    return render(
        request,
        'payment/payment_success.html',
        {
            'booking': booking,
            'parking_area': booking.slot.area,
            'payment_id': payment.payment_id,
        }
    )
