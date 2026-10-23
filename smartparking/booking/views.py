
from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Booking
from smartparking.parking.models import ParkingSlot


# =========================================================
# HELPER - CHECK OVERLAPPING BOOKINGS
# =========================================================

def has_overlapping_booking(
    slot,
    booking_date,
    start_time,
    end_time,
    exclude_booking_id=None
):
    """
    Return True if another confirmed booking overlaps
    the selected date and time.
    """

    bookings = Booking.objects.filter(
        slot=slot,
        booking_date=booking_date,
        status='confirmed',
        start_time__lt=end_time,
        end_time__gt=start_time
    )

    if exclude_booking_id is not None:
        bookings = bookings.exclude(id=exclude_booking_id)

    return bookings.exists()


# =========================================================
# USER - BOOK PARKING SLOT
# =========================================================

@login_required(login_url='login')
def booking_page(request, slot_id):

    parking_slot = get_object_or_404(
        ParkingSlot,
        id=slot_id,
        is_active=True
    )

    parking_area = parking_slot.area

    rate = (
        30
        if str(parking_slot.slot_type).lower() == 'paid'
        else 0
    )

    if request.method == 'POST':

        vehicle_number = request.POST.get(
            'vehicle_number', ''
        ).strip()

        booking_date = request.POST.get(
            'booking_date', ''
        )

        start_time = request.POST.get(
            'start_time', ''
        )

        duration_input = request.POST.get(
            'parking_duration', ''
        )

        context = {
            'parking_slot': parking_slot,
            'parking_area': parking_area,
            'rate': rate,
            'vehicle_number': vehicle_number,
            'booking_date': booking_date,
            'start_time': start_time,
            'duration': duration_input,
        }

        # Validate required fields.
        if not all([
            vehicle_number,
            booking_date,
            start_time,
            duration_input
        ]):
            messages.error(
                request,
                'Please fill all booking details.'
            )

            return render(
                request,
                'booking/booking.html',
                context
            )

        # Parse date, time, and duration.
        try:
            duration = int(duration_input)

            booking_date_obj = datetime.strptime(
                booking_date, '%Y-%m-%d'
            ).date()

            start_time_obj = datetime.strptime(
                start_time, '%H:%M'
            ).time()

        except (ValueError, TypeError):
            messages.error(
                request,
                'Invalid booking details.'
            )

            return render(
                request,
                'booking/booking.html',
                context
            )

        # Allow a parking duration from 1 to 5 hours.
        if duration < 1 or duration > 5:
            messages.error(
                request,
                'Please select a valid parking duration.'
            )

            return render(
                request,
                'booking/booking.html',
                context
            )

        # Calculate booking start and end.
        start_datetime = datetime.combine(
            booking_date_obj,
            start_time_obj
        )

        end_datetime = start_datetime + timedelta(
            hours=duration
        )

        # Do not allow bookings that cross midnight.
        if end_datetime.date() != booking_date_obj:
            messages.error(
                request,
                'Booking cannot continue after midnight. '
                'Please select an earlier start time.'
            )

            return render(
                request,
                'booking/booking.html',
                context
            )

        end_time_obj = end_datetime.time()

        total_amount = rate * duration

        # Check availability and create the booking.
        try:
            with transaction.atomic():

                locked_slot = (
                    ParkingSlot.objects
                    .select_for_update()
                    .get(
                        id=parking_slot.id,
                        is_active=True
                    )
                )

                # IMPORTANT:
                # Do not use locked_slot.is_occupied here.
                # Availability is checked using actual bookings.

                if has_overlapping_booking(
                    locked_slot,
                    booking_date_obj,
                    start_time_obj,
                    end_time_obj
                ):
                    messages.error(
                        request,
                        'This parking slot is already booked '
                        'for the selected time.'
                    )

                    return render(
                        request,
                        'booking/booking.html',
                        context
                    )

                # Save the confirmed booking.
                booking = Booking.objects.create(
                    user_email=request.user.email,
                    slot=locked_slot,
                    vehicle_number=vehicle_number,
                    booking_date=booking_date_obj,
                    start_time=start_time_obj,
                    end_time=end_time_obj,
                    total_amount=total_amount,
                    status='confirmed'
                )

        except ParkingSlot.DoesNotExist:
            messages.error(
                request,
                'This parking slot is no longer available.'
            )

            return redirect('user_dashboard')

        messages.success(
            request,
            f'Booking confirmed successfully for slot '
            f'{parking_slot.slot_number}.'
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


# =========================================================
# USER - BOOKING SUCCESS
# =========================================================

@login_required(login_url='login')
def booking_success(request, booking_id):

    booking = get_object_or_404(
        Booking.objects.select_related(
            'slot',
            'slot__area'
        ),
        id=booking_id,
        user_email=request.user.email
    )

    parking_area = booking.slot.area

    rate = (
        30
        if str(booking.slot.slot_type).lower() == 'paid'
        else 0
    )

    start_datetime = datetime.combine(
        booking.booking_date,
        booking.start_time
    )

    end_datetime = datetime.combine(
        booking.booking_date,
        booking.end_time
    )

    duration = int(
        (end_datetime - start_datetime).total_seconds() / 3600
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
# USER - BOOKING HISTORY
# =========================================================

@login_required(login_url='login')
def booking_history(request):

    bookings = Booking.objects.filter(
        user_email=request.user.email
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
# ADMIN - VIEW ALL BOOKINGS
# =========================================================

@login_required(login_url='login')
def admin_booking_list(request):

    if not request.user.is_superuser:
        messages.error(
            request,
            'You are not authorized to access this page.'
        )

        return redirect('user_dashboard')

    bookings = Booking.objects.select_related(
        'slot',
        'slot__area'
    ).order_by('-created_at')

    return render(
        request,
        'booking/admin_booking_list.html',
        {
            'bookings': bookings
        }
    )


# =========================================================
# ADMIN - UPDATE BOOKING STATUS
# =========================================================

@login_required(login_url='login')
def update_booking_status(request, booking_id):

    if not request.user.is_superuser:
        messages.error(
            request,
            'You are not authorized to perform this action.'
        )

        return redirect('user_dashboard')

    if request.method != 'POST':
        return redirect('admin_booking_list')

    with transaction.atomic():

        booking = get_object_or_404(
            Booking.objects.select_for_update().select_related('slot'),
            id=booking_id
        )

        slot = ParkingSlot.objects.select_for_update().get(
            id=booking.slot_id
        )

        action = request.POST.get('action')

        # Vehicle arrives: mark physical occupancy.
        if action == 'check_in':

            if booking.status != 'confirmed':
                messages.error(
                    request,
                    'Only confirmed bookings can check in.'
                )

            elif slot.is_occupied:
                messages.error(
                    request,
                    'This slot is already marked occupied.'
                )

            else:
                slot.is_occupied = True
                slot.save(update_fields=['is_occupied'])

                messages.success(
                    request,
                    f'Check-in completed for slot {slot.slot_number}.'
                )

        # Vehicle leaves: release the slot.
        elif action == 'check_out':

            slot.is_occupied = False
            slot.save(update_fields=['is_occupied'])

            booking.status = 'completed'
            booking.save(update_fields=['status'])

            messages.success(
                request,
                f'Check-out completed for slot {slot.slot_number}.'
            )

        else:
            new_status = request.POST.get('status')

            if new_status in [
                'confirmed',
                'completed',
                'cancelled'
            ]:

                booking.status = new_status
                booking.save(update_fields=['status'])

                # Release the physical occupancy flag when
                # a booking is completed or cancelled.
                if new_status in ['completed', 'cancelled']:
                    slot.is_occupied = False
                    slot.save(update_fields=['is_occupied'])

                messages.success(
                    request,
                    'Booking status updated successfully.'
                )

            else:
                messages.error(
                    request,
                    'Invalid booking status.'
                )

    return redirect('admin_booking_list')
