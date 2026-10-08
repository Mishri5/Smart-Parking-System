from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction

from .models import Booking
from smartparking.parking.models import ParkingSlot


# =========================================================
# BOOKING PAGE
# =========================================================

def booking_page(request, slot_id):

    parking_slot = get_object_or_404(
        ParkingSlot,
        id=slot_id,
        is_active=True
    )

    parking_area = parking_slot.area

    # Paid parking = ₹30/hour
    # Free parking = ₹0/hour
    if str(parking_slot.slot_type).lower() == 'paid':
        rate = 30
    else:
        rate = 0

    # Check Django login
    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login before booking a parking slot.'
        )
        return redirect('login')

    # Get logged-in user's email
    user_email = request.user.email

    # =====================================================
    # POST
    # =====================================================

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

        # Check empty fields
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
                    'vehicle_number': vehicle_number,
                    'booking_date': booking_date,
                    'start_time': start_time,
                    'duration': duration,
                }
            )

        # =================================================
        # CONVERT DATA
        # =================================================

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

        # =================================================
        # DURATION
        # =================================================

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

        # =================================================
        # CALCULATE END TIME
        # =================================================

        start_datetime = datetime.combine(
            booking_date_obj,
            start_time_obj
        )

        end_datetime = start_datetime + timedelta(
            hours=duration
        )

        # Don't allow crossing midnight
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
                    'vehicle_number': vehicle_number,
                    'booking_date': booking_date,
                    'start_time': start_time,
                    'duration': duration,
                }
            )

        end_time_obj = end_datetime.time()

        # =================================================
        # CALCULATE AMOUNT
        # =================================================

        total_amount = rate * duration

        # =================================================
        # DOUBLE BOOKING CHECK
        # =================================================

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
                    'vehicle_number': vehicle_number,
                    'booking_date': booking_date,
                    'start_time': start_time,
                    'duration': duration,
                }
            )

        # =================================================
        # CREATE BOOKING
        # =================================================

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

        # Go to booking success page
        return redirect(
            'booking_success',
            booking_id=booking.id
        )

    # =====================================================
    # GET
    # =====================================================

    return render(
        request,
        'booking/booking.html',
        {
            'parking_slot': parking_slot,
            'parking_area': parking_area,
            'rate': rate,
        }
    )


# =========================================================
# BOOKING SUCCESS
# =========================================================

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


# =========================================================
# BOOKING HISTORY
# =========================================================

def booking_history(request):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login to view your bookings.'
        )
        return redirect('login')

    user_email = request.user.email

    # Get only current user's bookings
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



# =========================================================
# DEMO PAYMENT
# =========================================================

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

    # Payment page
    return render(
        request,
        'booking/payment.html',
        {
            'booking': booking,
            'parking_area': parking_area,
        }
    )


# =========================================================
# DEMO PAYMENT SUCCESS
# =========================================================

def payment_success(request, booking_id):

    if not request.user.is_authenticated:
        return redirect('login')

    user_email = request.user.email

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user_email=user_email
    )

    # Only allow payment after clicking Pay button
    if request.method != 'POST':
        return redirect(
            'payment_page',
            booking_id=booking.id
        )

    # Demo payment information
    payment_id = f"DEMO-SS{booking.id:04d}"

    return render(
        request,
        'booking/payment_success.html',
        {
            'booking': booking,
            'parking_area': booking.slot.area,
            'payment_id': payment_id,
        }
    )